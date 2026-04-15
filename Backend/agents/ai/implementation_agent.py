"""AI Implementation Roadmap Agent"""

import json
import re
from llm_client import call_llm


def generate_ai_implementation_roadmap(goal: str) -> dict:
    """Generate AI implementation roadmap with phases and guidance"""
    
    prompt = f"""
You are a senior AI/ML engineer. Create an implementation roadmap for: {goal}

Return ONLY a valid JSON object:

{{
  "implementation_phases": [
    {{
      "phase_number": 1,
      "phase_name": "phase name",
      "duration": "X weeks/months",
      "key_objectives": ["objective 1", "objective 2"],
      "deliverables": ["deliverable 1", "deliverable 2"],
      "estimated_cost": "$X,XXX",
      "critical_decisions": [
        {{
          "decision": "decision to make",
          "options": ["option 1", "option 2"],
          "recommendation": "recommended option"
        }}
      ]
    }}
  ],
  "technology_stack": {{
    "programming_languages": ["Python", "language 2"],
    "ml_frameworks": ["TensorFlow/PyTorch/etc"],
    "tools_and_platforms": ["tool 1", "tool 2"],
    "cloud_services": ["AWS/GCP/Azure services"],
    "estimated_setup_cost": "$X,XXX"
  }},
  "team_requirements": {{
    "roles_needed": [
      {{
        "role": "role name",
        "skills_required": ["skill 1", "skill 2"],
        "time_commitment": "full-time/part-time",
        "estimated_cost": "$X,XXX/month"
      }}
    ],
    "total_team_cost": "$XX,XXX/month"
  }},
  "risk_mitigation": [
    {{
      "risk": "potential risk",
      "likelihood": "High/Medium/Low",
      "impact": "High/Medium/Low",
      "mitigation_strategy": "how to mitigate"
    }}
  ],
  "timeline_summary": {{
    "minimum_viable_product": "X months",
    "production_ready": "X months",
    "full_deployment": "X months"
  }}
}}

Provide practical, actionable roadmap.
"""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=3500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except Exception as e:
        return {"error": f"Failed to generate implementation roadmap: {str(e)}"}
