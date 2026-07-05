from config import MODEL
import json
import re


def clean_json(text):
    # remove ```json blocks if present
    text = text.replace("```json", "").replace("```", "")

    # extract only JSON part
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return match.group(0)

    return text


def analyze_profile(github, kaggle):

    prompt = f"""
Return ONLY valid JSON. No explanation. No markdown.

Schema:
{{
  "overall_score": number,
  "experience_level": "Beginner | Intermediate | Advanced",
  "summary": "string",
  "strengths": ["string"],
  "weaknesses": ["string"],
  "job_roles": ["string"],
  "ratings": {{
    "programming": number,
    "ml": number,
    "data_science": number,
    "portfolio": number
  }}
}}

Candidate:
GitHub: {github}
Kaggle: {kaggle}
"""

    response = MODEL.generate_content(prompt)

    return clean_json(response.text)
