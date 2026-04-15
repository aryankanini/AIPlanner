"""AI Strategy & Requirements Agent"""

import json
import re
from llm_client import call_llm


def generate_ai_strategy(goal: str) -> dict:
    """Generate AI project strategy with key questions and recommendations"""
    
    prompt = f"""
You are a senior AI/ML architect. Analyze this AI project: {goal}

First, ask critical questions to understand the project better, then provide strategic recommendations.

Return ONLY a valid JSON object:

{{
  "project_understanding": {{
    "project_type": "specific AI/ML project type",
    "primary_goal": "main objective",
    "complexity_level": "Beginner/Intermediate/Advanced/Research-level",
    "estimated_timeline": "X-X months"
  }},
  "key_questions_to_consider": [
    {{
      "question": "critical question about the project",
      "why_it_matters": "why this question is important",
      "impact_on_approach": "how answer affects implementation"
    }}
  ],
  "recommended_approach": {{
    "strategy": "recommended strategy",
    "reasoning": "why this approach",
    "alternatives": ["alternative 1", "alternative 2"],
    "estimated_cost_range": "$X,XXX - $XX,XXX"
  }},
  "data_requirements": {{
    "data_needed": "type and amount of data",
    "data_sources": ["source 1", "source 2"],
    "data_preparation": "preparation approach",
    "estimated_cost": "$X,XXX"
  }},
  "model_recommendations": {{
    "model_type": "recommended model type",
    "why_this_model": "reasoning",
    "training_approach": "training strategy",
    "alternatives": ["alternative model 1", "alternative model 2"]
  }},
  "success_criteria": [
    {{
      "metric": "success metric",
      "target": "target value",
      "measurement_method": "how to measure"
    }}
  ]
}}

Provide thoughtful, question-driven analysis.
"""
    
    try:
        response = call_llm(prompt, temperature=0.4, max_tokens=3500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except Exception as e:
        return {"error": f"Failed to generate AI strategy: {str(e)}"}
