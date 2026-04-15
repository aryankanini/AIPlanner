"""Generate questions for RAG projects"""

from llm_client import call_llm
import json
import re


def generate_rag_questions(goal: str) -> dict:
    """Generate 5 important questions for RAG pipeline"""
    
    prompt = f"""
You are a RAG (Retrieval Augmented Generation) expert. For this project: {goal}

Generate EXACTLY 5 critical questions to understand the RAG requirements.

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

Focus on: document types, query patterns, retrieval needs, scale, and use case.
"""
    
    try:
        response = call_llm(prompt, temperature=0.4, max_tokens=1500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\[.*\]', response, re.DOTALL)
        if match:
            questions = json.loads(match.group())
            return {"questions": questions[:5]}
        
        # Fallback questions
        return {
            "questions": [
                {
                    "id": 1,
                    "question": "What type of documents will you be working with?",
                    "type": "select",
                    "options": ["PDFs", "Text files", "Web pages", "Mixed formats"],
                    "why_asking": "Document type determines parsing strategy"
                },
                {
                    "id": 2,
                    "question": "What is the expected volume of documents?",
                    "type": "select",
                    "options": ["< 100 documents", "100-1000 documents", "1000-10000 documents", "10000+ documents"],
                    "why_asking": "Scale affects infrastructure and vector DB choice"
                },
                {
                    "id": 3,
                    "question": "What kind of queries will users ask?",
                    "type": "textarea",
                    "placeholder": "e.g., 'Find specific facts', 'Summarize topics', 'Compare information'",
                    "why_asking": "Query patterns influence retrieval and generation strategy"
                },
                {
                    "id": 4,
                    "question": "Do you need real-time updates or batch processing?",
                    "type": "select",
                    "options": ["Real-time updates", "Batch processing", "Both"],
                    "why_asking": "Update frequency affects pipeline architecture"
                },
                {
                    "id": 5,
                    "question": "What is your deployment preference?",
                    "type": "select",
                    "options": ["Cloud (AWS/GCP/Azure)", "Local/On-premise", "Hybrid", "Not sure"],
                    "why_asking": "Deployment affects tech stack and cost"
                }
            ]
        }
    except Exception as e:
        print(f"Error generating RAG questions: {e}")
        return {"error": str(e)}
