import requests
import json

url = "http://127.0.0.1:8000/upload_resume"
resume_text = b"Experienced Python Software Developer with 6 years of experience.\nSkills: Python, Machine Learning, backend, communication.\nEducation: M.Sc in Computer Science."
files = {'resume': ('resume.txt', resume_text, 'text/plain')}
data = {'target_job_title': 'Software Engineer'}

try:
    print("Sending POST request to:", url)
    response = requests.post(url, files=files, data=data)
    print("STATUS CODE:", response.status_code)
    try:
        print("RESPONSE:", json.dumps(response.json(), indent=2))
    except Exception as je:
        print("Raw text:", response.text)
except Exception as e:
    print("ERROR:", e)
