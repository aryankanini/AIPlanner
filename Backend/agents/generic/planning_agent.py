"""Project Planning Agent"""

import json
import re
from llm_client import call_llm


def generate_project_plan(goal: str) -> dict:
    """Generate project plan using LLM"""
    
    prompt = f"""
Create a comprehensive project plan for: {goal}

Return ONLY a valid JSON object (no code blocks, no extra text):

{{
  "project_overview": {{
    "name": "project name",
    "description": "project description",
    "objectives": ["objective 1", "objective 2"],
    "scope": "project scope"
  }},
  "phases": [
    {{
      "phase_name": "phase name",
      "duration": "duration",
      "tasks": ["task 1", "task 2"],
      "deliverables": ["deliverable 1", "deliverable 2"],
      "resources": ["resource 1", "resource 2"]
    }}
  ],
  "timeline": {{
    "start_date": "estimated start",
    "end_date": "estimated end",
    "milestones": ["milestone 1", "milestone 2"]
  }},
  "resources": {{
    "team_members": ["role 1", "role 2"],
    "tools": ["tool 1", "tool 2"],
    "budget": "budget estimate"
  }},
  "success_criteria": ["criteria 1", "criteria 2"]
}}

Provide specific project details.
"""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=3000)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except Exception as e:
        return {"error": f"Failed to generate project plan: {str(e)}"}