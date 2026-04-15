"""Generate 2-layer LLM questions for AI/ML projects"""

from llm_client import call_llm
import json
import re


def generate_ai_questions_layer1(goal: str) -> dict:
    """Generate first layer of questions for AI projects"""
    
    prompt = f"""You are an AI/ML expert. For this project: {goal}

Generate EXACTLY 4 critical first-layer questions to understand the AI requirements.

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

Focus on: project goal, input data type, expected output, and use case."""
    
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
                    "question": "What is your main goal for this AI project?",
                    "type": "textarea",
                    "placeholder": "e.g., Predict customer churn, classify images, generate text",
                    "why_asking": "Goal determines the type of AI model needed"
                },
                {
                    "id": 2,
                    "question": "What type of input data will you use?",
                    "type": "select",
                    "options": ["Text", "Images", "Audio", "Tabular/CSV", "Time series", "Mixed"],
                    "why_asking": "Input type determines model architecture"
                },
                {
                    "id": 3,
                    "question": "What output do you expect?",
                    "type": "textarea",
                    "placeholder": "e.g., Predictions, classifications, recommendations, generated content",
                    "why_asking": "Output type shapes model design and evaluation"
                },
                {
                    "id": 4,
                    "question": "Do you have training data available?",
                    "type": "select",
                    "options": ["Yes, large dataset", "Yes, small dataset", "No, need to collect", "Not sure"],
                    "why_asking": "Data availability affects model selection and approach"
                }
            ],
            "layer": 1
        }
    except Exception as e:
        print(f"Error generating AI layer 1 questions: {e}")
        return {"error": str(e)}


def generate_ai_questions_layer2(goal: str, layer1_answers: dict) -> dict:
    """Generate second layer of questions for AI projects"""
    
    context = f"Goal: {goal}\n\nFirst Layer Answers:\n"
    for q, a in layer1_answers.items():
        if q not in ["stage", "workflow_type"]:
            context += f"- {q}: {a}\n"
    
    prompt = f"""You are an AI/ML expert. Based on these answers:

{context}

Generate EXACTLY 4 detailed second-layer questions to refine the AI plan.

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

Focus on: technical expertise, budget, timeline, and deployment requirements."""
    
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
                    "why_asking": "Determines recommended tools and complexity"
                },
                {
                    "id": 2,
                    "question": "What is your estimated budget?",
                    "type": "select",
                    "options": ["Under $5,000", "$5,000-$20,000", "$20,000-$50,000", "$50,000+", "Not sure"],
                    "why_asking": "Budget affects infrastructure and tool selection"
                },
                {
                    "id": 3,
                    "question": "What is your expected timeline?",
                    "type": "select",
                    "options": ["1-3 months", "3-6 months", "6-12 months", "12+ months", "Flexible"],
                    "why_asking": "Timeline affects project scope and phasing"
                },
                {
                    "id": 4,
                    "question": "Where will you deploy the model?",
                    "type": "select",
                    "options": ["Cloud (AWS/GCP/Azure)", "Local server", "Edge devices", "Mobile app", "Not sure"],
                    "why_asking": "Deployment target influences architecture"
                }
            ],
            "layer": 2
        }
    except Exception as e:
        print(f"Error generating AI layer 2 questions: {e}")
        return {"error": str(e)}
