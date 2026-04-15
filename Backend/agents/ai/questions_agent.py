"""AI Intelligent Analysis Agent"""

import json
import re
from llm_client import call_llm


def analyze_with_intelligent_questions(goal: str) -> dict:
    """Analyze goal by asking and answering intelligent questions"""
    
    # Stage 1: Ask intelligent questions about the goal
    questions_prompt = f"""
Analyze this AI/ML project goal: {goal}

Ask 5-7 critical questions that would help understand this project better. Return ONLY a JSON array of questions:

["question 1", "question 2", "question 3", "question 4", "question 5"]

Ask about: scope, scale, constraints, target users, success metrics, timeline, resources.
"""
    
    try:
        # Get questions
        questions_response = call_llm(questions_prompt, temperature=0.5, max_tokens=500)
        questions_response = questions_response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\[.*\]', questions_response, re.DOTALL)
        if not match:
            return {"error": "Failed to generate questions"}
        
        questions = json.loads(match.group())
        
        # Stage 2: Answer the questions based on the goal
        answers_prompt = f"""
For this AI/ML project: {goal}

Answer these questions with intelligent assumptions:
{chr(10).join([f"{i+1}. {q}" for i, q in enumerate(questions)])}

Return ONLY a valid JSON object:

{{
  "project_analysis": {{
    "refined_understanding": "detailed understanding based on answers",
    "key_insights": ["insight 1", "insight 2", "insight 3"],
    "assumptions_made": ["assumption 1", "assumption 2"],
    "recommended_focus": "what to prioritize based on analysis"
  }},
  "questions_and_answers": [
    {{
      "question": "the question",
      "answer": "intelligent answer based on the goal",
      "implication": "what this means for the project"
    }}
  ],
  "tailored_recommendations": {{
    "approach": "recommended approach based on Q&A",
    "why_this_approach": "reasoning",
    "key_considerations": ["consideration 1", "consideration 2"]
  }}
}}

Provide intelligent, context-aware answers.
"""
        
        # Get answers and analysis
        analysis_response = call_llm(answers_prompt, temperature=0.4, max_tokens=3000)
        analysis_response = analysis_response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', analysis_response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in analysis"}
            
    except Exception as e:
        return {"error": f"Failed to analyze with questions: {str(e)}"}
