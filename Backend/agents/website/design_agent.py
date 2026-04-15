"""Design Planning Agent"""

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


def generate_design_plan(goal: str) -> dict:
    """Generate comprehensive design plan using LLM"""
    
    prompt = f"""
You are a senior UX/UI designer. Create a detailed design system for: {goal}

Return ONLY a valid JSON object (no code blocks, no extra text):

{{
  "design_philosophy": {{
    "design_approach": "specific design approach",
    "brand_personality": ["trait 1", "trait 2", "trait 3"],
    "visual_hierarchy_strategy": "hierarchy approach",
    "user_experience_principles": ["principle 1", "principle 2"]
  }},
  "color_palette": {{
    "primary_colors": {{
      "primary_main": "#hexcode",
      "primary_light": "#hexcode",
      "primary_dark": "#hexcode"
    }},
    "secondary_colors": {{
      "secondary_main": "#hexcode",
      "secondary_light": "#hexcode",
      "secondary_dark": "#hexcode"
    }},
    "accent_colors": {{
      "success": "#hexcode",
      "warning": "#hexcode",
      "error": "#hexcode",
      "info": "#hexcode"
    }}
  }},
  "typography_system": {{
    "font_families": {{
      "primary_font": "font name",
      "secondary_font": "font name"
    }},
    "font_scale": {{
      "heading_1": {{"size": "size", "weight": "weight"}},
      "body_regular": {{"size": "size", "weight": "weight"}}
    }}
  }},
  "layout_system": {{
    "grid_structure": "grid system description",
    "breakpoints": {{
      "mobile": "breakpoint",
      "desktop": "breakpoint"
    }}
  }}
}}

Provide specific design details with actual color codes. No placeholder values.
"""
    
    try:
        response = call_llm(prompt, temperature=0.6, max_tokens=2500)
        return _safe_parse_json(response, "design plan")
    except Exception as e:
        return {"error": f"Failed to generate design plan: {str(e)}"}