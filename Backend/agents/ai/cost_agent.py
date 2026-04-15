"""AI Cost & Resource Analysis Agent"""

import json
import re
from llm_client import call_llm


def generate_ai_cost_analysis(goal: str) -> dict:
    """Generate AI project cost analysis with resource breakdown"""
    
    prompt = f"""
You are an AI/ML project cost analyst. Analyze costs for: {goal}

Return ONLY a valid JSON object:

{{
  "initial_investment": {{
    "data_acquisition": {{
      "description": "data needs",
      "estimated_cost": "$X,XXX",
      "considerations": ["consideration 1", "consideration 2"]
    }},
    "infrastructure_setup": {{
      "cloud_resources": "$X,XXX",
      "development_tools": "$XXX",
      "total": "$X,XXX"
    }},
    "team_onboarding": {{
      "training": "$X,XXX",
      "hiring": "$X,XXX",
      "total": "$X,XXX"
    }},
    "total_initial_cost": "$XX,XXX"
  }},
  "monthly_operational_costs": {{
    "compute_resources": {{
      "training_compute": "$X,XXX/month",
      "inference_compute": "$XXX/month",
      "storage": "$XXX/month",
      "total": "$X,XXX/month"
    }},
    "team_costs": {{
      "ml_engineers": "$XX,XXX/month",
      "data_scientists": "$XX,XXX/month",
      "mlops_engineers": "$X,XXX/month",
      "total": "$XX,XXX/month"
    }},
    "services_and_tools": {{
      "ml_platforms": "$XXX/month",
      "monitoring": "$XXX/month",
      "apis": "$XXX/month",
      "total": "$X,XXX/month"
    }},
    "total_monthly_cost": "$XX,XXX/month"
  }},
  "cost_scenarios": {{
    "minimum_viable_product": {{
      "timeline": "X months",
      "total_cost": "$XX,XXX",
      "monthly_maintenance": "$X,XXX/month"
    }},
    "production_scale": {{
      "timeline": "X months",
      "total_cost": "$XXX,XXX",
      "monthly_maintenance": "$XX,XXX/month"
    }},
    "enterprise_scale": {{
      "timeline": "X months",
      "total_cost": "$X,XXX,XXX",
      "monthly_maintenance": "$XXX,XXX/month"
    }}
  }},
  "cost_optimization_tips": [
    {{
      "strategy": "optimization strategy",
      "potential_savings": "$X,XXX/month",
      "trade_offs": "what you give up"
    }}
  ],
  "maintenance_costs": {{
    "model_retraining": "$X,XXX/month",
    "monitoring_and_alerts": "$XXX/month",
    "infrastructure_updates": "$XXX/month",
    "total_maintenance": "$X,XXX/month"
  }}
}}

Provide realistic AI/ML project cost estimates.
"""
    
    try:
        response = call_llm(prompt, temperature=0.2, max_tokens=3500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except Exception as e:
        return {"error": f"Failed to generate cost analysis: {str(e)}"}
