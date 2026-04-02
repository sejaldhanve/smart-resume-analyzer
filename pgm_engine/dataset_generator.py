import pandas as pd
import random
import os

def generate_synthetic_dataset(num_samples=2000, output_path="synthetic_dataset.csv"):
    data = []
    
    edu_choices = ['HighSchool', 'Bachelors', 'Masters/PhD']
    exp_choices = ['Entry', 'Mid', 'Senior']
    skill_choices = ['Low', 'Medium', 'High']
    domain_choices = ['No', 'Yes']

    for _ in range(num_samples):
        # 1. Randomly sample evidence nodes
        edu = random.choice(edu_choices)
        exp = random.choice(exp_choices)
        skill = random.choice(skill_choices)
        domain = random.choice(domain_choices)
        
        # 2. Heuristic to define the "true" target (JobFit)
        # We assign points to emulate reality so the MLE can learn sensible probabilties
        edu_score = edu_choices.index(edu)
        exp_score = exp_choices.index(exp)
        skill_score = skill_choices.index(skill)
        domain_score = 2 if domain == 'Yes' else 0
        
        total_score = edu_score + exp_score + skill_score + domain_score
        
        # Add some randomness/noise to the label so it isn't completely deterministic
        noise = random.uniform(-1, 1)
        adjusted_score = total_score + noise
        
        if adjusted_score < 3.5:
            fit = 'Low'
        elif adjusted_score < 6:
            fit = 'Medium'
        else:
            fit = 'High'
            
        data.append({
            'Education': edu,
            'Experience': exp,
            'SkillsMatch': skill,
            'DomainMatch': domain,
            'JobFit': fit
        })

    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False)
    print(f"Generated {num_samples} samples at {output_path}")
    print(df['JobFit'].value_counts())

if __name__ == "__main__":
    generate_synthetic_dataset()
