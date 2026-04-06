from fastapi import FastAPI, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import json

from nlp_engine.extractor import extract_text_from_pdf, parse_resume
from pgm_engine.bayesian_model import predict_job_fit

app = FastAPI(title="Resume Job Matcher API")

# Mount the static directory for the frontend layer
app.mount("/static", StaticFiles(directory="static"), name="static")

from api_clients.adzuna_client import fetch_jobs
from api_clients.aws_services import aws_service
from api_clients.github_client import extract_github_data
from pydantic import BaseModel
from typing import Optional
from pgm_engine.decision_network import CoverLetterDecisionNetwork
from pgm_engine.condition_generator import ConditionBasedGenerator

decision_net = CoverLetterDecisionNetwork()
condition_gen = ConditionBasedGenerator()

class CoverLetterRequest(BaseModel):
    match_category: str
    match_score: float
    experience_years: float
    domain_match: float
    skills_matched: list[str]
    missing_skills: list[str]



@app.post("/upload_resume")
async def upload_resume(
    resume: UploadFile = File(...),
    github_username: Optional[str] = Form(None)
):
    try:
        # 1. Read file and extract text
        file_bytes = await resume.read()
        
        if resume.filename.endswith(".pdf"):
            resume_text = extract_text_from_pdf(file_bytes)
        else:
            # Assume text/plain
            resume_text = file_bytes.decode('utf-8')
            
        if not resume_text.strip():
            return JSONResponse(status_code=400, content={"error": "Could not extract text from the file."})

        # --- AWS INTEGRATION ---
        # 1. Upload raw payload to Amazon S3
        s3_key = aws_service.upload_resume_s3(file_bytes, resume.filename)

        # 2. Extract base level generic features
        base_features = parse_resume(resume_text, target_role_skills=[])
        suggested_job_title = base_features.get("suggested_job_title", "Software Engineer")
        
        # 3. Log Profile to Amazon DynamoDB
        aws_service.put_candidate_profile(base_features, s3_key)
        
        # 3. Fetch Job Listings from Adzuna (or Mock)
        fetched_jobs = fetch_jobs(query=suggested_job_title)
        
        # --- GITHUB INTEGRATION ---
        verified_github_skills = []
        verified_github_projects = []
        all_github_repos = []
        unverified_resume_projects = base_features.get("extracted_projects", [])
        
        if github_username:
            github_data = extract_github_data(github_username)
            verified_github_skills = github_data.get("skills", [])
            raw_repo_list = github_data.get("repos", [])
            all_github_repos = raw_repo_list
            base_features["github_total_activity"] = github_data.get("total_activity", 0)
            
            # --- NLP BI-DIRECTIONAL PROJECT VALIDATION (FUZZY LOGIC) ---
            normalized_resume = resume_text.lower()
            from thefuzz import fuzz
            
            matched_resume_projects = []
            
            for repo in raw_repo_list:
                repo_name = repo.get("name", "")
                if not repo_name: continue
                
                clean_repo = repo_name.replace("-", " ").replace("_", " ").lower()
                is_matched = False
                
                if clean_repo in normalized_resume and len(clean_repo) > 3:
                    is_matched = True
                else:
                    for rp in unverified_resume_projects:
                        if fuzz.token_set_ratio(clean_repo, rp) > 75:
                            is_matched = True
                            matched_resume_projects.append(rp)
                            break
                            
                if is_matched:
                    verified_github_projects.append({
                        "name": repo_name,
                        "url": repo.get("url", "#"),
                        "role": repo.get("role", "Owner"),
                        "activity_level": repo.get("activity_level", "Unknown"),
                        "tech_stack": repo.get("tech_stack", "Mixed"),
                        "last_updated": repo.get("last_updated", "Unknown"),
                        "confidence": "Verified via GitHub ✔"
                    })
            
            unverified_resume_projects = [p for p in unverified_resume_projects if p not in matched_resume_projects]
            
            base_features["github_verified_skills"] = verified_github_skills
            base_features["github_verified_projects"] = verified_github_projects
            base_features["all_github_repos"] = all_github_repos
            base_features["unverified_resume_projects"] = unverified_resume_projects
        
        # 4. Score each job against candidate
        ranked_jobs = []
        for job in fetched_jobs:
            # Re-parse resume specifically for this job's skills
            job_features = parse_resume(resume_text, target_role_skills=job["required_skills"])
            
            # --- GITHUB SKILLS INJECTION PIPELINE ---
            for g_skill in verified_github_skills:
                for req_skill in job["required_skills"]:
                    if g_skill.lower() == req_skill.lower() and req_skill in job_features.get("missing_skills", []):
                        job_features["missing_skills"].remove(req_skill)
                        # Artificially jump the raw match ratio by 15% globally for explicitly verifying a required skill via GitHub Repos
                        job_features["raw_match_ratio"] = min(1.0, job_features.get("raw_match_ratio", 0) + 0.15)
            
            evidence = {
                "Education": job_features["education"],
                "Experience": job_features["experience"],
                "SkillsMatch": job_features["skills_match"],
                "DomainMatch": job_features["domain_match"]
            }
            
            job_fit_probs = predict_job_fit(evidence)
            
            # Combine Bayesian probabilities and NLP raw ratio to guarantee a balanced non-zero normalized percentage
            nlp_ratio = job_features.get("raw_match_ratio", 0)
            bayes_score = job_fit_probs.get("High", 0) * 1 + job_fit_probs.get("Medium", 0) * 0.5
            
            # Weighted average between pure NLP match (60%) and Bayesian structural inference (40%)
            match_score_pct = round(((nlp_ratio * 0.6) + (bayes_score * 0.4)) * 100, 1)
            
            # Enforce rigid categories based purely on final percentage as requested
            if match_score_pct >= 70:
                best_fit_category = "High"
            elif match_score_pct >= 30:
                best_fit_category = "Medium"
            else:
                best_fit_category = "Low"
            
            # Attach details to the job response
            job["match_score"] = match_score_pct
            job["missing_skills"] = job_features["missing_skills"]
            job["best_fit_category"] = best_fit_category
            job["location"] = job.get("location", "Remote / Unknown")
            
            # Add to list only if match score is > 25%
            if match_score_pct >= 25.0:
                ranked_jobs.append(job)

        # 5. Rank by match score (Descending)
        ranked_jobs.sort(key=lambda x: x["match_score"], reverse=True)
        
        no_strong_matches = len(ranked_jobs) == 0

        result = {
            "base_features": base_features,
            "jobs": ranked_jobs,
            "no_strong_matches": no_strong_matches
        }
        
        return result

    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"error": str(e)})

# Redirect root to static index.html
from fastapi.responses import RedirectResponse
@app.get("/")
async def root():
    return RedirectResponse(url="/static/index.html")

@app.post("/generate_cover_letter_pgm")
async def generate_cover_letter_pgm(req: CoverLetterRequest):
    try:
        # Assemble via Condition Generator and Retrieve Trace Logic
        result_dict = condition_gen.generate_letter(
            skills_matched=req.skills_matched,
            skills_missing=req.missing_skills,
            experience_years=req.experience_years,
            domain_match=req.domain_match,
            match_score=req.match_score
        )

        # Package weighting constants for the UI logic pane
        result_dict["weights"] = {
            "skills": "60%",
            "experience": "25%",
            "education": "15%"
        }
        
        return {"cover_letter": result_dict["cover_letter"], "pgm_reasoning": result_dict}
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"error": str(e)})

from fastapi import Response

class SpeechRequest(BaseModel):
    text: str

@app.post("/synthesize_audio")
async def synthesize_audio(req: SpeechRequest):
    """Hits Amazon Polly APIs to return real-time text-to-speech generation"""
    try:
        mp3_bytes = aws_service.synthesize_speech(req.text)
        return Response(content=mp3_bytes, media_type="audio/mpeg")
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/cloud_history")
async def cloud_history():
    """Fetches all past Candidate Profiles from DynamoDB and generates presigned S3 links."""
    try:
        items = aws_service.get_history()
        for item in items:
            if 's3_key' in item and item['s3_key']:
                item['download_url'] = aws_service.get_presigned_url(item['s3_key'])
            else:
                item['download_url'] = "#"
        return {"history": items}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

class EmailRequest(BaseModel):
    recipient: str
    letter_text: str

@app.post("/send_email_ses")
async def send_email_ses(req: EmailRequest):
    """Sends the final generated sequence through AWS SES mapping."""
    try:
        aws_service.send_email_ses(req.recipient, req.letter_text)
        return {"message": f"Cover Letter successfully dispatched to {req.recipient} via Amazon SES!"}
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

class ManualProjectRequest(BaseModel):
    url: str

import requests

@app.post("/validate_manual_project")
async def validate_manual_project(req: ManualProjectRequest):
    try:
        url_stripped = req.url.strip().rstrip("/")
        if "github.com/" not in url_stripped:
            return JSONResponse(status_code=400, content={"error": "Must be a valid GitHub URL."})
            
        parts = url_stripped.split("github.com/")
        if len(parts) == 2:
            repo_path = parts[1]
            api_url = f"https://api.github.com/repos/{repo_path}"
            headers = {"Accept": "application/vnd.github.v3+json"}
            res = requests.get(api_url, headers=headers, timeout=5)
            if res.status_code == 200:
                repo = res.json()
                return {
                    "name": repo.get("name"),
                    "url": repo.get("html_url"),
                    "role": "Manually Linked",
                    "activity_level": "Valid",
                    "tech_stack": repo.get("language") or "Mixed",
                    "last_updated": repo.get("pushed_at", "")[:10] if repo.get("pushed_at") else "Unknown",
                    "confidence": "Self-declared ⚠"
                }
        return JSONResponse(status_code=400, content={"error": "Repository not found or private."})
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
