import pandas as pd
import requests
import io
import os
import random
import sys

# Ensure parent directory is in path to import nlp_engine
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from nlp_engine.extractor import parse_resume

def process_real_dataset(output_path="real_dataset.csv"):
    url = "https://raw.githubusercontent.com/anukalp-mishra/Resume-Screening/main/resume_dataset.csv"
    print(f"Downloading dataset from {url}...")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
    except Exception as e:
        print(f"Failed to download dataset. Using synthetic logic fallback. {e}")
        return
        
    df_raw = pd.read_csv(io.StringIO(response.text))
    print(f"Downloaded {len(df_raw)} records. Beginning NLP pipeline extraction...")
    
    # Map high level categories to typical required skills for simulation
    category_skills_map = {
        'Data Science': ['python', 'machine learning', 'data', 'sql', 'statistics'],
        'HR': ['communication', 'management', 'recruitment', 'hr'],
        'Advocate': ['law', 'legal', 'advocate'],
        'Arts': ['design', 'art', 'creative'],
        'Web Designing': ['html', 'css', 'javascript', 'design', 'react'],
        'Mechanical Engineer': ['cad', 'solidworks', 'mechanical', 'design'],
        'Sales': ['sales', 'communication', 'marketing'],
        'Health and fitness': ['health', 'fitness', 'training'],
        'Civil Engineer': ['civil', 'autocad', 'design', 'construction'],
        'Java Developer': ['java', 'spring', 'sql'],
        'Business Analyst': ['analysis', 'business', 'sql'],
        'SAP Developer': ['sap', 'abap'],
        'Automation Testing': ['testing', 'selenium', 'automation'],
        'Electrical Engineering': ['electrical', 'circuit', 'engineering'],
        'Operations Manager': ['operations', 'management', 'leadership'],
        'Python Developer': ['python', 'django', 'sql'],
        'DevOps Engineer': ['aws', 'docker', 'kubernetes', 'linux'],
        'Network Security Engineer': ['security', 'network', 'firewall'],
        'PMO': ['project management', 'pmo', 'agile'],
        'Database': ['sql', 'database', 'oracle'],
        'Hadoop': ['hadoop', 'big data', 'spark'],
        'ETL Developer': ['etl', 'sql', 'data'],
        'DotNet Developer': ['c#', '.net', 'sql'],
        'Blockchain': ['blockchain', 'crypto', 'smart contracts'],
        'Testing': ['testing', 'qa', 'quality']
    }

    processed_data = []
    
    edu_choices = ['HighSchool', 'Bachelors', 'Masters/PhD']
    exp_choices = ['Entry', 'Junior', 'Intermediate', 'Senior']
    skill_choices = ['N/A', 'Low', 'Medium', 'High']
    domain_choices = ['Weak Match', 'Moderate Match', 'Strong Match']

    for index, row in df_raw.iterrows():
        cat = row.get('Category', '')
        text = str(row.get('Resume', ''))
        
        target_skills = category_skills_map.get(cat, ['communication', 'teamwork', 'computer'])
        
        # Pass unstructured text into our NLP extractor
        parsed = parse_resume(text, target_role_skills=target_skills)
        
        # Extracted features
        edu = parsed['education']
        exp = parsed['experience']
        skill = parsed['skills_match']
        domain = parsed['domain_match']
        
        # Calculate Heuristic true JobFit so our parameters have a label to learn from.
        # We assign points to emulate reality.
        edu_score = edu_choices.index(edu)
        exp_score = exp_choices.index(exp) * 0.8
        skill_score = skill_choices.index(skill) if skill in skill_choices else 0
        domain_score = domain_choices.index(domain)
        
        total_score = edu_score + exp_score + skill_score + domain_score
        noise = random.uniform(-1.5, 1.5)
        adjusted_score = total_score + noise
        
        if adjusted_score < 3:
            fit = 'Low'
        elif adjusted_score < 5.5:
            fit = 'Medium'
        else:
            fit = 'High'
            
        processed_data.append({
            'Education': edu,
            'Experience': exp,
            'SkillsMatch': skill,
            'DomainMatch': domain,
            'JobFit': fit
        })

    df_processed = pd.DataFrame(processed_data)
    
    # Save Output
    out_path = os.path.join(os.path.dirname(__file__), '..', output_path)
    df_processed.to_csv(out_path, index=False)
    
    print(f"Successfully processed and generated robust categorical dataset at {output_path}")
    print(df_processed['JobFit'].value_counts())

if __name__ == "__main__":
    process_real_dataset()
