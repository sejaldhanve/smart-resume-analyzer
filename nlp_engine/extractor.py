import spacy
import pdfplumber
import re
from io import BytesIO

# Load spaCy model (we'll ensure this is downloaded in the env)
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import spacy.cli
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """Extracts text from a uploaded PDF file."""
    text = ""
    try:
        with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def parse_resume(text: str, target_role_skills: list = None):
    """
    Parses resume text to extract Education, Experience, and SkillsMatch.
    Returns gap analysis (missing skills).
    """
    doc = nlp(text)
    text_lower = text.lower()
    
    # 1. Extract Education
    education = "HighSchool"
    
    def contains_word(words, text):
        return any(re.search(r'\b' + re.escape(w) + r'\b', text) for w in words)
        
    if contains_word(["phd", "ph.d", "doctorate"], text_lower):
        education = "Masters/PhD"
    elif contains_word(["master", "masters", "m.sc", "msc", "m.a", "ma", "mba", "m.tech", "mtech"], text_lower):
        education = "Masters/PhD"
    elif contains_word(["bachelor", "bachelors", "b.sc", "bsc", "b.a", "ba", "b.tech", "btech", "degree"], text_lower):
        education = "Bachelors"

    # 2. Extract Experience (Looking for explicit spans)
    experience_years = 0.0
    
    # Check for direct year phrasing like "5 years"
    matches = re.findall(r'(\d+)(?:\+?)\s*(?:years|yrs|year)', text_lower)
    if matches:
        experience_years = float(max([int(m) for m in matches]))
        
    # Check for direct month phrasing like "6 months"
    month_matches = re.findall(r'(\d+)(?:\+?)\s*(?:months|mos|month)', text_lower)
    if month_matches and experience_years == 0.0:
        experience_years = float(max([int(m) for m in month_matches])) / 12.0
    
    # Safe fallback: If they explicitly list "intern" or "internship", but didn't list explicit duration, assume 0.5 years (6 months proxy)
    if experience_years == 0.0 and ("intern" in text_lower or "internship" in text_lower):
        experience_years = 0.5

    if experience_years == 0:
        experience = "Entry"
    elif experience_years <= 1.0:
        experience = "Junior"
    elif experience_years <= 3.0:
        experience = "Intermediate"
    else:
        experience = "Senior"

    # 3. Extract SkillsMatch and Missing Skills
    skills_match = "Low"
    missing_skills = []
    
    # Normalize string function
    def norm(s):
        s = s.lower().replace(".js", "").replace("js", "")
        return re.sub(r'[^a-z0-9]', '', s)
        
    text_norm = norm(text_lower)

    if target_role_skills:
        found_count = 0
        for raw_skill in target_role_skills:
            skill = raw_skill.strip()
            if not skill: continue
            
            s_lower = skill.lower()
            s_clean = norm(s_lower)
            
            # Simple substring check against normalized and cleaned text
            if s_lower in text_lower or s_clean in text_norm:
                found_count += 1
            else:
                # Try finding substantial root words
                words = [w for w in re.split(r'[\s\-]+', s_lower) if len(w) > 3]
                if words and any(w in text_lower for w in words):
                    found_count += 1
                else:
                    if skill not in missing_skills:
                        missing_skills.append(skill)
                
        match_ratio = found_count / len(target_role_skills)
        if match_ratio >= 0.7:
            skills_match = "High"
        elif match_ratio >= 0.3:
            skills_match = "Medium"
        else:
            skills_match = "Low"
    else:
        match_ratio = 1.0 # Default High
        skills_match = "N/A"
            
    # 4. DomainMatch and Title Inference
    domain_keywords = ["software", "developer", "engineer", "data", "analyst"]
    found_domain_kws = sum(1 for kw in domain_keywords if kw in text_lower)
    
    if found_domain_kws >= 2:
        domain_match = "Strong Match"
    elif found_domain_kws == 1:
        domain_match = "Moderate Match"
    else:
        domain_match = "Weak Match"
    
    suggested_job_title = "Software Engineer" # Default
    if contains_word(["react", "angular", "vue", "frontend", "ui/ux", "html", "css", "javascript"], text_lower):
        suggested_job_title = "Frontend Developer"
    elif contains_word(["machine learning", "data science", "tensorflow", "pytorch", "nlp", "artificial intelligence", "ai", "pandas"], text_lower):
        suggested_job_title = "Data Scientist"
    elif contains_word(["backend", "django", "spring boot", "node.js"], text_lower) and not contains_word(["react", "frontend"], text_lower):
        suggested_job_title = "Backend Engineer"
    elif contains_word(["fullstack", "full stack", "full-stack"], text_lower):
        suggested_job_title = "Full Stack Engineer"
    elif contains_word(["manager", "product manager", "scrum", "agile", "leadership"], text_lower):
        suggested_job_title = "Product Manager"
    elif contains_word(["data analyst", "powerbi", "tableau", "visualization", "excel"], text_lower):
        suggested_job_title = "Data Analyst"
    elif contains_word(["cloud", "aws", "azure", "devops", "kubernetes", "docker", "ci/cd"], text_lower):
        suggested_job_title = "DevOps Engineer"
    
    # 5. Extract Plausible Projects (Heuristic)
    extracted_projects = []
    for line in text.split('\n'):
        clean_line = line.strip()
        if not clean_line or len(clean_line) > 60: continue
        
        # Look for typical project boundaries, titles, or explicit labels
        lower_line = clean_line.lower()
        if "project" in lower_line or " app " in lower_line or "application" in lower_line or "dashboard" in lower_line:
            clean_title = re.sub(r'[^a-zA-Z0-9\s\-]', '', clean_line).strip()
            if 5 < len(clean_title) < 50:
                extracted_projects.append(clean_title)

    # 6. Extract Raw Universal Skills explicitly for the Analysis View
    standard_skills_db = [
        "python", "javascript", "react", "node.js", "java", "c++", "c#", "html", "css", 
        "sql", "nosql", "mongodb", "postgresql", "mysql", "docker", "kubernetes", "aws", 
        "azure", "gcp", "git", "github", "ci/cd", "linux", "typescript", "angular", "vue",
        "django", "flask", "spring boot", "ruby on rails", "php", "laravel", "go", "rust",
        "swift", "kotlin", "tensorflow", "pytorch", "pandas", "numpy", "scikit-learn"
    ]
    extracted_skills_list = set()
    for s in standard_skills_db:
        if s == "go":
            if re.search(r'\bgo\b', text_lower): extracted_skills_list.add("Go")
        elif s == "java":
            if re.search(r'\bjava\b', text_lower): extracted_skills_list.add("Java")
        elif s == "c++":
            if "c++" in text_lower: extracted_skills_list.add("C++")
        elif s == "c#":
            if "c#" in text_lower: extracted_skills_list.add("C#")
        elif s in text_lower:
            extracted_skills_list.add(s.title())

    return {
        "suggested_job_title": suggested_job_title,
        "education": education,
        "experience": experience,
        "skills_match": skills_match,
        "domain_match": domain_match,
        "raw_years_found": experience_years,
        "missing_skills": missing_skills,
        "raw_match_ratio": match_ratio,
        "extracted_projects": list(set(extracted_projects)),
        "extracted_skills": list(extracted_skills_list)
    }
