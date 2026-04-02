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

@app.post("/upload_resume")
async def upload_resume(
    resume: UploadFile = File(...)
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

        # 2. Extract base level generic features (without specific skills initially)
        base_features = parse_resume(resume_text, target_role_skills=[])
        suggested_job_title = base_features.get("suggested_job_title", "Software Engineer")
        
        # 3. Fetch Job Listings from Adzuna (or Mock)
        fetched_jobs = fetch_jobs(query=suggested_job_title)
        
        # 4. Score each job against candidate
        ranked_jobs = []
        for job in fetched_jobs:
            # Re-parse resume specifically for this job's skills
            job_features = parse_resume(resume_text, target_role_skills=job["required_skills"])
            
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
