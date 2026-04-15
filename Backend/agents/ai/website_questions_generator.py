"""Generate 2-layer LLM questions for website projects"""

from llm_client import call_llm
import json
import re


def generate_website_questions_layer1(goal: str) -> dict:
    """Generate first layer of questions for website projects"""
    
    prompt = f"""You are a website planning expert. For this project: {goal}

Generate EXACTLY 4 critical first-layer questions to understand the website requirements.

Return ONLY a valid JSON array:
[
  {{
    "id": 1,
    "question": "question text",
    "type": "select or textarea",
    "options": ["option1", "option2"] (only if type is select),
    "placeholder": "hint text" (only if type is textarea),
    "why_asking": "brief reason"
  }}
]

Focus on: purpose, target audience, key features, and timeline."""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=1500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\[.*\]', response, re.DOTALL)
        if match:
            questions = json.loads(match.group())
            return {"questions": questions[:4], "layer": 1}
        
        # Fallback
        return {
            "questions": [
                {
                    "id": 1,
                    "question": "What is the primary purpose of your website?",
                    "type": "textarea",
                    "placeholder": "e.g., E-commerce, portfolio, blog, SaaS, corporate site",
                    "why_asking": "Purpose determines overall structure and features"
                },
                {
                    "id": 2,
                    "question": "Who is your target audience?",
                    "type": "textarea",
                    "placeholder": "e.g., Customers, investors, students, professionals",
                    "why_asking": "Audience influences design, tone, and functionality"
                },
                {
                    "id": 3,
                    "question": "What are the 3 most important features?",
                    "type": "textarea",
                    "placeholder": "e.g., User authentication, payment processing, blog",
                    "why_asking": "Features determine technology stack and development effort"
                },
                {
                    "id": 4,
                    "question": "What is your expected timeline?",
                    "type": "select",
                    "options": ["1-2 months", "3-6 months", "6-12 months", "12+ months", "Flexible"],
                    "why_asking": "Timeline affects project scope and phasing"
                }
            ],
            "layer": 1
        }
    except Exception as e:
        print(f"Error generating website layer 1 questions: {e}")
        return {"error": str(e)}


def generate_website_questions_layer2(goal: str, layer1_answers: dict) -> dict:
    """Generate second layer of questions for website projects"""
    
    context = f"Goal: {goal}\n\nFirst Layer Answers:\n"
    for q, a in layer1_answers.items():
        if q not in ["stage", "workflow_type"]:
            context += f"- {q}: {a}\n"
    
    prompt = f"""You are a website planning expert. Based on these answers:

{context}

Generate EXACTLY 4 detailed second-layer questions to refine the website plan.

Return ONLY a valid JSON array:
[
  {{
    "id": 1,
    "question": "question text",
    "type": "select or textarea",
    "options": ["option1", "option2"] (only if type is select),
    "placeholder": "hint text" (only if type is textarea),
    "why_asking": "brief reason"
  }}
]

Focus on: technical requirements, design preferences, budget, and deployment."""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=1500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\[.*\]', response, re.DOTALL)
        if match:
            questions = json.loads(match.group())
            return {"questions": questions[:4], "layer": 2}
        
        # Fallback
        return {
            "questions": [
                {
                    "id": 1,
                    "question": "What is your technical expertise level?",
                    "type": "select",
                    "options": ["Beginner", "Intermediate", "Advanced", "Expert"],
                    "why_asking": "Determines recommended tools and frameworks"
                },
                {
                    "id": 2,
                    "question": "What is your estimated budget?",
                    "type": "select",
                    "options": ["Under $1,000", "$1,000-$5,000", "$5,000-$20,000", "$20,000+", "Not sure"],
                    "why_asking": "Budget determines hosting, tools, and development approach"
                },
                {
                    "id": 3,
                    "question": "Do you need e-commerce functionality?",
                    "type": "select",
                    "options": ["Yes, full e-commerce", "Yes, simple payments", "No, informational only", "Not sure"],
                    "why_asking": "E-commerce needs affect architecture and complexity"
                },
                {
                    "id": 4,
                    "question": "Where do you plan to host the website?",
                    "type": "select",
                    "options": ["Cloud (AWS/GCP/Azure)", "Shared hosting", "Dedicated server", "Not sure yet"],
                    "why_asking": "Hosting choice affects tech stack and scalability"
                }
            ],
            "layer": 2
        }
    except Exception as e:
        print(f"Error generating website layer 2 questions: {e}")
        return {"error": str(e)}
