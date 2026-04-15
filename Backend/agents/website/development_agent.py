"""Development Planning Agent"""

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


def generate_development_plan(goal: str) -> dict:
    """Generate comprehensive development plan using LLM"""
    
    prompt = f"""
You are a senior software architect. Create a detailed development plan for: {goal}

Generate a comprehensive technical plan. Return ONLY a valid JSON object:

{{
  "architecture_overview": {{
    "architectural_pattern": "specific pattern name",
    "development_approach": "methodology description",
    "scalability_strategy": "how it will scale",
    "data_flow_design": "data flow description"
  }},
  "technology_stack": {{
    "frontend_technologies": {{
      "framework": "specific framework and version",
      "programming_language": "language and version",
      "styling_solution": "CSS framework/solution",
      "state_management": "state management solution",
      "build_tools": ["tool 1", "tool 2"]
    }},
    "backend_technologies": {{
      "runtime_environment": "runtime and version",
      "web_framework": "framework name",
      "database_system": "database type and name",
      "authentication_method": "auth solution",
      "api_design": "API architecture type"
    }},
    "deployment_infrastructure": {{
      "hosting_platform": "hosting solution",
      "ci_cd_pipeline": "CI/CD tools",
      "monitoring_tools": ["monitoring solution 1", "solution 2"],
      "cdn_solution": "CDN provider"
    }}
  }},
  "development_phases": [
    {{
      "phase_name": "phase name",
      "duration_weeks": "number of weeks",
      "team_size": "number of people",
      "key_tasks": [
        {{
          "task_name": "task name",
          "estimated_days": "number of days",
          "deliverable": "what will be delivered",
          "dependencies": ["dependency 1"]
        }}
      ],
      "phase_deliverables": ["deliverable 1", "deliverable 2"],
      "success_criteria": ["criteria 1", "criteria 2"]
    }}
  ],
  "quality_assurance": {{
    "testing_strategy": ["testing type 1", "testing type 2"],
    "code_quality_tools": ["tool 1", "tool 2"],
    "performance_benchmarks": {{
      "load_time_target": "target time",
      "performance_score_target": "target score"
    }}
  }},
  "risk_assessment": [
    {{
      "risk_description": "risk description",
      "probability": "High/Medium/Low",
      "impact": "High/Medium/Low",
      "mitigation_strategy": "how to mitigate"
    }}
  ]
}}

Provide specific, detailed technical information. No generic placeholders.
"""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=3500)
        return _safe_parse_json(response, "development plan")
    except Exception as e:
        return {"error": f"Failed to generate development plan: {str(e)}"}