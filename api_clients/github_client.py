import requests

def extract_github_data(username: str) -> dict:
    """
    Hits the GitHub REST API to securely extract all languages across public repositories natively.
    Returns a unified dict with 'skills' and literal 'repos' metadata objects.
    """
    if not username:
        return {"skills": [], "repos": []}
        
    url = f"https://api.github.com/users/{username.strip()}/repos"
    headers = {
        "Accept": "application/vnd.github.v3+json",
        # Optionally add Authorization token if rate limits become an issue
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        
        if response.status_code != 200:
            print(f"[GITHUB API] Failed to scrape {username}. Status: {response.status_code}")
            return {"skills": [], "repos": []}
            
        repos = response.json()
        verified_skills = set()
        raw_repos = []
        
        for repo in repos:
            lang = repo.get("language")
            # Log formal repo mapping
            raw_repos.append({
                "name": repo.get("name", ""),
                "html_url": repo.get("html_url", "")
            })
            
            if lang:
                # Normalize mapping slightly to match NLP structures
                # GitHub returns exact case (e.g. 'Jupyter Notebook', 'HTML')
                lang_n = lang.strip()
                if "Jupyter" in lang_n:
                    verified_skills.add("Python")
                elif lang_n not in ['HTML', 'CSS']:  # Ignore basic markup as core skills
                    verified_skills.add(lang_n)
                    
        return {
            "skills": list(verified_skills),
            "repos": raw_repos
        }
    except Exception as e:
        print(f"[GITHUB API] Network fault querying {username}: {e}")
        return {"skills": [], "repos": []}
