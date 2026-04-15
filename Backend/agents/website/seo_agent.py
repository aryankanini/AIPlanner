"""SEO Strategy Agent"""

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


def generate_seo_strategy(goal: str) -> dict:
    """Generate comprehensive SEO strategy using LLM"""
    
    prompt = f"""
You are an SEO specialist. Create a detailed SEO strategy for: {goal}

Generate a comprehensive SEO plan. Return ONLY a valid JSON object:

{{
  "seo_audit": {{
    "current_status": "current SEO status assessment",
    "competitive_analysis": [
      {{
        "competitor": "competitor name",
        "strengths": ["strength 1", "strength 2"],
        "weaknesses": ["weakness 1", "weakness 2"],
        "opportunities": ["opportunity 1", "opportunity 2"]
      }}
    ]
  }},
  "keyword_strategy": {{
    "primary_keywords": [
      {{
        "keyword": "keyword phrase",
        "search_volume": "monthly volume",
        "difficulty": "High/Medium/Low",
        "search_intent": "Informational/Commercial/Transactional",
        "priority": "High/Medium/Low"
      }}
    ],
    "long_tail_keywords": ["long tail keyword 1", "long tail keyword 2"],
    "local_keywords": ["local keyword 1", "local keyword 2"]
  }},
  "content_seo_strategy": {{
    "pillar_content": [
      {{
        "title": "content title",
        "target_keyword": "main keyword",
        "content_type": "blog post/landing page/guide",
        "word_count_target": "target word count",
        "internal_linking_strategy": "linking approach"
      }}
    ],
    "content_calendar": {{
      "publishing_frequency": "frequency",
      "content_themes": ["theme 1", "theme 2"]
    }}
  }},
  "technical_seo": {{
    "on_page_optimization": {{
      "title_tag_strategy": "title optimization approach",
      "meta_description_strategy": "meta description approach",
      "header_structure": "H1-H6 strategy",
      "url_structure": "URL optimization strategy"
    }},
    "technical_improvements": {{
      "site_speed_optimization": ["optimization 1", "optimization 2"],
      "mobile_optimization": ["mobile improvement 1", "mobile improvement 2"],
      "core_web_vitals": {{
        "lcp_target": "target time",
        "fid_target": "target time",
        "cls_target": "target score"
      }}
    }}
  }},
  "link_building_strategy": {{
    "internal_linking": "internal linking strategy",
    "external_link_opportunities": ["opportunity 1", "opportunity 2"],
    "content_marketing_for_links": ["strategy 1", "strategy 2"]
  }},
  "measurement_plan": {{
    "key_metrics": [
      {{
        "metric": "metric name",
        "target": "target value",
        "measurement_tool": "tool name",
        "reporting_frequency": "frequency"
      }}
    ],
    "tracking_setup": ["tracking requirement 1", "tracking requirement 2"]
  }}
}}

Provide specific, actionable SEO recommendations. No generic advice.
"""
    
    try:
        response = call_llm(prompt, temperature=0.4, max_tokens=3500)
        return _safe_parse_json(response, "SEO strategy")
    except Exception as e:
        return {"error": f"Failed to generate SEO strategy: {str(e)}"}