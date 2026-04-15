"""Generate 2-layer LLM questions for chatbot projects"""

from llm_client import call_llm
import json
import re


def generate_chatbot_questions_layer1(goal: str) -> dict:
    """Generate first layer of questions for chatbot projects"""
    
    prompt = f"""You are a chatbot design expert. For this project: {goal}

Generate EXACTLY 4 critical first-layer questions to understand the chatbot requirements.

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

Focus on: purpose, target users, conversation topics, and use case."""
    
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
                    "question": "What is the primary purpose of your chatbot?",
                    "type": "textarea",
                    "placeholder": "e.g., Customer support, FAQ answering, lead generation, entertainment",
                    "why_asking": "Purpose determines conversation flows and features"
                },
                {
                    "id": 2,
                    "question": "Who are your target users?",
                    "type": "textarea",
                    "placeholder": "e.g., Customers, employees, students, general public",
                    "why_asking": "User type influences tone, complexity, and features"
                },
                {
                    "id": 3,
                    "question": "What topics should the chatbot handle?",
                    "type": "textarea",
                    "placeholder": "e.g., Product info, troubleshooting, booking, general conversation",
                    "why_asking": "Topics determine training data and knowledge base"
                },
                {
                    "id": 4,
                    "question": "What is your expected conversation complexity?",
                    "type": "select",
                    "options": ["Simple Q&A", "Multi-turn conversations", "Complex reasoning", "Not sure"],
                    "why_asking": "Complexity affects model selection and architecture"
                }
            ],
            "layer": 1
        }
    except Exception as e:
        print(f"Error generating chatbot layer 1 questions: {e}")
        return {"error": str(e)}


def generate_chatbot_questions_layer2(goal: str, layer1_answers: dict) -> dict:
    """Generate second layer of questions for chatbot projects"""
    
    context = f"Goal: {goal}\n\nFirst Layer Answers:\n"
    for q, a in layer1_answers.items():
        if q not in ["stage", "workflow_type"]:
            context += f"- {q}: {a}\n"
    
    prompt = f"""You are a chatbot design expert. Based on these answers:

{context}

Generate EXACTLY 4 detailed second-layer questions to refine the chatbot plan.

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

Focus on: technical expertise, budget, deployment platform, and data availability."""
    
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
                    "options": ["Under $1,000", "$1,000-$5,000", "$5,000-$20,000", "$20,000+", "Not sure"],
                    "why_asking": "Budget determines platform and feature selection"
                },
                {
                    "id": 3,
                    "question": "Where do you want to deploy the chatbot?",
                    "type": "select",
                    "options": ["Website", "Facebook Messenger", "WhatsApp", "Slack", "Multiple platforms", "Not sure"],
                    "why_asking": "Deployment platform affects integration and tech choices"
                },
                {
                    "id": 4,
                    "question": "Do you have existing conversation data?",
                    "type": "select",
                    "options": ["Yes, we have data", "No, starting fresh", "Not sure"],
                    "why_asking": "Existing data can improve chatbot training"
                }
            ],
            "layer": 2
        }
    except Exception as e:
        print(f"Error generating chatbot layer 2 questions: {e}")
        return {"error": str(e)}
