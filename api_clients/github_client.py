import requests
from datetime import datetime

def extract_github_data(username: str) -> dict:
    """
    Hits the GitHub REST API to securely extract user repositories and contributed repositories (via PRs).
    Returns a unified dict with 'skills', 'repos', and 'total_activity' metadata objects.
    """
    if not username:
        return {"skills": [], "repos": [], "total_activity": 0}
        
    username = username.strip()
    headers = {
        "Accept": "application/vnd.github.v3+json",
        # "Authorization": "Bearer YOUR_PAT" # Un-comment if rate limited
    }
    
    verified_skills = set()
    raw_repos = []
    total_activity = 0
    seen_repos = set()
    
    # 1. Fetch Owned Repositories
    url_owned = f"https://api.github.com/users/{username}/repos?sort=updated&per_page=15"
    try:
        res = requests.get(url_owned, headers=headers, timeout=10)
        if res.status_code == 200:
            repos = res.json()
            total_activity += len(repos)
            for repo in repos:
                repo_name = repo.get("name", "")
                if not repo_name or repo_name.lower() in seen_repos: continue
                seen_repos.add(repo_name.lower())
                
                lang = repo.get("language")
                pushed_at = repo.get("pushed_at", "")
                
                # Activity Level calculation
                activity = "Low"
                if pushed_at:
                    try:
                        pushed_date = datetime.strptime(pushed_at, "%Y-%m-%dT%H:%M:%SZ")
                        days_ago = (datetime.utcnow() - pushed_date).days
                        if days_ago < 60: activity = "High"
                        elif days_ago < 180: activity = "Medium"
                    except:
                        pass
                
                raw_repos.append({
                    "name": repo_name,
                    "url": repo.get("html_url", ""),
                    "role": "Owner",
                    "tech_stack": lang or "Mixed",
                    "last_updated": pushed_at[:10] if pushed_at else "Unknown",
                    "activity_level": activity
                })
                
                if lang:
                    lang_n = lang.strip()
                    if "Jupyter" in lang_n: verified_skills.add("Python")
                    elif lang_n not in ['HTML', 'CSS']: verified_skills.add(lang_n)
        else:
            print(f"[GITHUB API] Failed to scrape {username} owned repos. Status: {res.status_code}")
    except Exception as e:
        print(f"[GITHUB API] Owned failure: {e}")

    # 2. Fetch Contributed Repositories via Pull Requests
    url_prs = f"https://api.github.com/search/issues?q=type:pr+author:{username}&per_page=15"
    try:
        res_pr = requests.get(url_prs, headers=headers, timeout=10)
        if res_pr.status_code == 200:
            data = res_pr.json()
            items = data.get("items", [])
            total_activity += data.get("total_count", 0)
            
            # Extract unique repository APIs from PRs
            repo_urls = list(set([item.get("repository_url") for item in items if item.get("repository_url")]))
            
            # Fetch up to 5 contributed repos natively to prevent hard rate limits
            for repo_api_url in repo_urls[:5]:
                try:
                    repo_res = requests.get(repo_api_url, headers=headers, timeout=5)
                    if repo_res.status_code == 200:
                        repo = repo_res.json()
                        repo_name = repo.get("name", "")
                        
                        if not repo_name or repo_name.lower() in seen_repos: continue
                        seen_repos.add(repo_name.lower())
                        
                        owner_login = repo.get("owner", {}).get("login", "")
                        if owner_login.lower() == username.lower(): continue # Already counted as Owner
                        
                        lang = repo.get("language")
                        pushed_at = repo.get("updated_at", "") # PR update is mostly reliable
                        
                        raw_repos.append({
                            "name": repo_name,
                            "url": repo.get("html_url", ""),
                            "role": "Contributor",
                            "tech_stack": lang or "Mixed",
                            "last_updated": pushed_at[:10] if pushed_at else "Unknown",
                            "activity_level": "High" # Active via PRs is High
                        })
                        
                        if lang:
                            lang_n = lang.strip()
                            if "Jupyter" in lang_n: verified_skills.add("Python")
                            elif lang_n not in ['HTML', 'CSS']: verified_skills.add(lang_n)
                except Exception:
                    continue
    except Exception as e:
        print(f"[GITHUB API] Contributed failure: {e}")

    return {
        "skills": list(verified_skills),
        "repos": raw_repos,
        "total_activity": total_activity
    }
