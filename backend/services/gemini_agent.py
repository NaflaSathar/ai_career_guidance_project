# services/gemini_agent.py
import os, json, re
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def get_model():
    for m in genai.list_models():
        if "generateContent" in m.supported_generation_methods:
            return genai.GenerativeModel(
                m.name,
                system_instruction="Return ONLY valid JSON. No explanations."
            )
    raise RuntimeError("No usable Gemini model found")

model = get_model()

def extract_json(text: str):
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("Invalid JSON from Gemini")
    return json.loads(match.group())

def generate_questions(skill_name: str, level: str, job_role: str):
    prompt = f"""
Generate EXACTLY 5 multiple-choice questions.

Skill: {skill_name}
Job Role: {job_role}
Level: {level}

Return ONLY JSON:
{{
  "questions": [
    {{
      "id": 1,
      "question": "text",
      "options": {{
        "A": "option",
        "B": "option",
        "C": "option",
        "D": "option"
      }},
      "correct_answer": "A",
      "user_answer": null,
      "is_correct": null
    }}
  ]
}}
"""
    response = model.generate_content(prompt)
    return extract_json(response.text)
