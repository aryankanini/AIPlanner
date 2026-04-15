"""Requirements Analysis Agent"""

import json
import re
from llm_client import call_llm


def _safe_parse_json(response: str, context: str = "") -> dict:
    response = response.replace('```json', '').replace('```', '').strip()
    match = re.search(r'\{.*\}', response, re.DOTALL)
    if not match:
        return {"error": f"No JSON found in {context} response"}
    raw = match.group()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        raw = re.sub(r',\s*([}\]])', r'\1', raw)
        raw = raw.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            return {"error": f"Failed to parse {context}: {str(e)}"}


def generate_requirements(goal: str) -> dict:
    """Generate comprehensive requirements using LLM"""
    
    prompt = f"""
You are a business analyst. Analyze this project: {goal}

Generate a comprehensive requirements document. Return ONLY a valid JSON object with detailed information:

{{
  "project_overview": {{
    "project_type": "specific type of project",
    "industry": "target industry",
    "project_scale": "small/medium/large scale description",
    "estimated_timeline": "timeline estimate",
    "primary_objective": "main goal description"
  }},
  "stakeholder_analysis": {{
    "primary_audience": "main target users",
    "secondary_audience": "secondary users",
    "user_personas": [
      {{
        "name": "persona name",
        "role": "their role",
        "goals": ["goal 1", "goal 2"],
        "pain_points": ["pain point 1", "pain point 2"],
        "technical_level": "beginner/intermediate/advanced"
      }}
    ]
  }},
  "functional_requirements": {{
    "core_features": [
      {{
        "feature_name": "feature name",
        "description": "detailed description",
        "priority": "High/Medium/Low",
        "complexity": "Low/Medium/High",
        "user_story": "As a user, I want..."
      }}
    ],
    "advanced_features": ["feature 1", "feature 2"],
    "integration_requirements": ["integration 1", "integration 2"]
  }},
  "technical_requirements": {{
    "performance_targets": {{
      "page_load_time": "target time",
      "concurrent_users": "number",
      "uptime_requirement": "percentage",
      "response_time": "target time"
    }},
    "compatibility_requirements": {{
      "browsers": ["browser list"],
      "devices": ["device types"],
      "operating_systems": ["OS list"]
    }},
    "security_requirements": ["requirement 1", "requirement 2"]
  }},
  "business_objectives": {{
    "primary_goals": ["goal 1", "goal 2"],
    "success_metrics": [
      {{
        "metric_name": "metric",
        "target_value": "target",
        "measurement_method": "how to measure",
        "timeframe": "when to achieve"
      }}
    ],
    "roi_expectations": "expected return on investment"
  }}
}}

Provide detailed, specific information for this project. No placeholder text.
"""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=3000)
        return _safe_parse_json(response, "requirements")
    except Exception as e:
        return {"error": f"Failed to generate requirements: {str(e)}"}