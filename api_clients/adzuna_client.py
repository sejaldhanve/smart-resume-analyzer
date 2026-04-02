import requests
import os
import random

ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID", "d5823c0a")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY", "81f65b2ca0fb26737a012d8d000414e6")

def fetch_jobs(query="Software Engineer"):
    """
    Fetches job listings from Adzuna API.
    If API keys are missing, returns realistic mock data.
    """
    if ADZUNA_APP_ID and ADZUNA_APP_KEY:
        try:
            url = f"https://api.adzuna.com/v1/api/jobs/in/search/1"
            params = {
                "app_id": ADZUNA_APP_ID,
                "app_key": ADZUNA_APP_KEY,
                "results_per_page": 30, # Fetch more to allow for severe skill deduplication
                "what": query,
                "content-type": "application/json"
            }
            response = requests.get(url, params=params)
            if response.status_code == 200:
                data = response.json()
                results = []
                seen_urls = set()
                seen_role_tags = set()
                
                for job in data.get("results", []):
                    # Stop if we have 5 unique jobs
                    if len(results) >= 5:
                        break
                        
                    job_url = job.get("redirect_url")
                    title = job.get("title", "").strip().lower()
                    company = job.get("company", {}).get("display_name", "Unknown").strip().lower()
                    role_tag = f"{title}_{company}"
                    
                    # Deduplicate by URL or exact Title+Company match
                    if not job_url or job_url in seen_urls or role_tag in seen_role_tags:
                        continue
                        
                    seen_urls.add(job_url)
                    seen_role_tags.add(role_tag)
                    
                    # Extract skills using a broader dictionary against both Title and Description
                    desc_text = (job.get("title", "") + " " + job.get("description", "")).lower()
                    
                    master_skills_db = [
                        # Core Languages
                        "python", "java", "c++", "c", "c#", ".net", "javascript", "typescript", "ruby", "php", "go", "golang", 
                        "rust", "swift", "kotlin", "scala", "perl", "r", "dart", "shell", "bash",
                        # Frontend & Web
                        "react", "angular", "vue", "node.js", "django", "flask", "spring", "spring boot", "html", "css", 
                        "sass", "less", "bootstrap", "tailwind", "jquery", "next.js", "nuxt", "svelte", "graphql", "rest api", "api",
                        # Databases & Data
                        "sql", "nosql", "mongodb", "postgresql", "mysql", "oracle", "sql server", "redis", "cassandra", 
                        "dynamodb", "elasticsearch", "neo4j", "kafka", "rabbitmq", "data analysis", "data modeling",
                        # Cloud & DevOps
                        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "linux", "unix", "git", "ci/cd", 
                        "jenkins", "gitlab", "github actions", "terraform", "ansible", "puppet", "chef", "nginx", "apache",
                        # ML/AI & Big Data
                        "machine learning", "deep learning", "ai", "artificial intelligence", "nlp", "computer vision", 
                        "data science", "pandas", "numpy", "tensorflow", "pytorch", "scikit-learn", "keras", "hadoop", 
                        "spark", "tableau", "powerbi", "matplotlib", "seaborn",
                        # Methodologies & Soft Skills
                        "agile", "scrum", "kanban", "communication", "leadership", "problem solving", "teamwork", 
                        "project management", "time management", "architecture", "system design", "testing", "tdd", "qa"
                    ]
                    
                    extracted_skills = []
                    for s in master_skills_db:
                        # use word boundaries to avoid partial matches
                        import re
                        if re.search(r'\b' + re.escape(s) + r'\b', desc_text):
                            extracted_skills.append(s)
                            
                    # Intelligent Fallback based on Job Title context if snippet is too short
                    if not extracted_skills:
                        title_str = job.get("title", "").lower()
                        if "frontend" in title_str or "ui" in title_str:
                            extracted_skills = ["javascript", "html", "css", "react"]
                        elif "backend" in title_str:
                            extracted_skills = ["python", "java", "sql", "api"]
                        elif "data" in title_str:
                            extracted_skills = ["sql", "python", "data analysis"]
                        elif "manager" in title_str or "lead" in title_str:
                            extracted_skills = ["leadership", "agile", "communication"]
                        elif "software" in title_str or "engineer" in title_str:
                            extracted_skills = ["java", "python", "api", "spring boot", "sql"]
                        else:
                            extracted_skills = ["communication", "teamwork", "problem solving"]
                            
                    location_display = job.get("location", {}).get("display_name", "Remote / Unknown")
                    
                    # Deduplicate by Skill Signatures to prevent "visually clone" job cards
                    skill_signature = "_".join(sorted(extracted_skills))
                    if skill_signature in seen_role_tags: # using same set for brevity or new set
                        continue
                        
                    seen_role_tags.add(skill_signature)
                
                    results.append({
                        "title": job.get("title"),
                        "company": job.get("company", {}).get("display_name", "Unknown"),
                        "location": location_display,
                        "description": job.get("description"),
                        "url": job_url,
                        "required_skills": list(set(extracted_skills))
                    })
                return results
            else:
                print(f"Adzuna API Error: {response.status_code}")
                # Fallthrough to mock data
        except Exception as e:
            print(f"Adzuna API Request Failed: {e}")
            # Fallthrough to mock data
            
    # Mock fallback Data
    return [
        {
            "title": "Senior Python Backend Engineer",
            "company": "TechNova Solutions",
            "description": "Looking for an experienced Python developer with AWS and SQL skills.",
            "url": "https://www.google.com/search?q=Senior+Python+Backend+Engineer+jobs",
            "required_skills": ["python", "aws", "sql", "docker"]
        },
        {
            "title": "Data Scientist",
            "company": "DataCorp Analytics",
            "description": "Seeking ML expert fluent in Python and data visualization.",
            "url": "https://www.google.com/search?q=Data+Scientist+jobs",
            "required_skills": ["python", "machine learning", "sql"]
        },
        {
            "title": "Full Stack Developer",
            "company": "StartupX",
            "description": "Needs React, Node, and Python. Cloud deployment is a plus.",
            "url": "https://www.google.com/search?q=Full+Stack+Developer+jobs",
            "required_skills": ["python", "react", "aws"]
        },
        {
            "title": "Junior Python Developer",
            "company": "Webify Inc",
            "description": "Entry level Python Dev. Willing to learn.",
            "url": "https://www.google.com/search?q=Junior+Python+Developer+jobs",
            "required_skills": ["python"]
        },
        {
            "title": "Machine Learning Engineer",
            "company": "AI Foundry",
            "description": "Build deep learning models using Docker and AWS.",
            "url": "https://www.google.com/search?q=Machine+Learning+Engineer+jobs",
            "required_skills": ["python", "machine learning", "docker", "aws"]
        }
    ]
