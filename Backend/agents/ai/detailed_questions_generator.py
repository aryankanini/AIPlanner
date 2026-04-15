import json
import re
from llm_client import call_llm


def generate_detailed_questions(goal: str, initial_answers: dict) -> dict:
    """Generate detailed technical questions based on initial answers"""
    
    answers_context = "\n".join([f"- {q}: {a}" for q, a in initial_answers.items() if q != "stage"])
    
    prompt = f"""
For this AI/ML project: {goal}

Based on these initial answers:
{answers_context}

Generate 5 detailed technical questions to understand implementation preferences.

Return ONLY a valid JSON object:

{{
  "questions": [
    {{
      "id": 1,
      "question": "specific technical question",
      "type": "select",
      "options": ["option 1", "option 2", "option 3", "option 4"],
      "why_asking": "why this matters"
    }}
  ]
}}

Ask about:
- Programming language preference
- LLM/AI model choice (GPT-4, Claude, Gemini, Llama, custom, etc.)
- ML/AI framework (TensorFlow, PyTorch, LangChain, Hugging Face, etc.)
- Database needs (vector DB, traditional DB, etc.)
- Interface type (web, mobile, API, CLI, etc.)

Make questions relevant to their specific project and initial answers.
"""
    
    try:
        response = call_llm(prompt, temperature=0.5, max_tokens=1500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except Exception as e:
        return {"error": f"Failed to generate detailed questions: {str(e)}"}
