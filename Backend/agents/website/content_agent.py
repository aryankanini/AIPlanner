"""Content Strategy Agent"""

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
        # Remove trailing commas before } or ]
        raw = re.sub(r',\s*([}\]])', r'\1', raw)
        # Replace smart quotes
        raw = raw.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
        try:
            return json.loads(raw)
        except json.JSONDecodeError as e:
            return {"error": f"Failed to parse {context}: {str(e)}"}

def generate_content_strategy(goal: str) -> dict:
    """Generate comprehensive content strategy using LLM"""
    
    prompt = f"""
You are a content strategist. Create a detailed content strategy for: {goal}

Return ONLY a valid JSON object (no code blocks, no extra text):

{{
  "content_audit": {{
    "current_content_status": "assessment of existing content",
    "content_gaps": ["gap 1", "gap 2", "gap 3"],
    "competitor_analysis": [
      {{
        "competitor": "competitor name",
        "content_strengths": ["strength 1", "strength 2"],
        "content_opportunities": ["opportunity 1", "opportunity 2"]
      }}
    ]
  }},
  "content_pillars": [
    {{
      "pillar_name": "content pillar name",
      "description": "pillar description",
      "target_audience": "audience description",
      "content_types": ["type 1", "type 2"],
      "publishing_frequency": "frequency"
    }}
  ],
  "content_calendar": {{
    "monthly_themes": [
      {{
        "month": "month name",
        "theme": "theme name",
        "focus_area": "focus description"
      }}
    ],
    "content_distribution": {{
      "blog_posts": "percentage",
      "case_studies": "percentage"
    }}
  }},
  "distribution_strategy": {{
    "owned_channels": [
      {{
        "channel_name": "channel name",
        "content_focus": "content focus",
        "posting_schedule": "schedule"
      }}
    ]
  }}
}}

Provide specific, actionable content strategies. No generic recommendations.
"""
    
    try:
        response = call_llm(prompt, temperature=0.5, max_tokens=3000)
        return _safe_parse_json(response, "content strategy")
    except Exception as e:
        return {"error": f"Failed to generate content strategy: {str(e)}"}