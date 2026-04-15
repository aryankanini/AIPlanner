"""Step Instructions Agent"""

import json
import re
from llm_client import call_llm


def generate_step_instructions(goal: str) -> dict:
    """Generate step-by-step instructions using LLM"""
    
    prompt = f"""
Provide detailed step-by-step instructions for: {goal}

Return ONLY a valid JSON object (no code blocks, no extra text):

{{
  "task": "task name/description",
  "detailed_steps": [
    {{
      "step_number": 1,
      "title": "step title",
      "description": "detailed description",
      "estimated_time": "time estimate",
      "materials_needed": ["material 1", "material 2"],
      "tips": ["tip 1", "tip 2"]
    }}
  ],
  "total_estimated_time": "total time",
  "difficulty_level": "Easy/Medium/Hard",
  "prerequisites": ["prerequisite 1", "prerequisite 2"]
}}

Provide specific, actionable instructions.
"""
    
    try:
        response = call_llm(prompt, temperature=0.4, max_tokens=2500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            output_data = json.loads(match.group())
            return {"success": True, "data": output_data}
        else:
            return {"success": False, "error": "No JSON found in response"}
    except Exception as e:
        return {"success": False, "error": f"Failed to generate instructions: {str(e)}"}