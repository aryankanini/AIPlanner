"""AI Learning Resources & Best Practices Agent"""

import json
import re
from llm_client import call_llm


def generate_ai_learning_guide(goal: str) -> dict:
    """Generate learning resources and best practices for AI projects"""
    
    prompt = f"""
You are an AI/ML educator and expert. Create a learning guide for: {goal}

Return ONLY a valid JSON object:

{{
  "learning_path": {{
    "prerequisites": [
      {{
        "topic": "prerequisite topic",
        "why_needed": "why it's important",
        "learning_time": "X weeks/months",
        "resources": ["resource 1", "resource 2"]
      }}
    ],
    "core_concepts": [
      {{
        "concept": "core concept",
        "description": "what it is",
        "importance": "why it matters",
        "learning_resources": ["resource 1", "resource 2"]
      }}
    ],
    "advanced_topics": ["topic 1", "topic 2"]
  }},
  "best_practices": [
    {{
      "practice": "best practice",
      "why_important": "reasoning",
      "how_to_implement": "implementation approach",
      "common_mistakes": ["mistake 1", "mistake 2"]
    }}
  ],
  "recommended_tools": [
    {{
      "tool_name": "tool name",
      "purpose": "what it's for",
      "learning_curve": "Easy/Medium/Hard",
      "cost": "Free/Paid",
      "why_recommended": "reasoning"
    }}
  ],
  "practical_exercises": [
    {{
      "exercise": "hands-on exercise",
      "objective": "what you'll learn",
      "estimated_time": "X hours/days",
      "difficulty": "Beginner/Intermediate/Advanced"
    }}
  ],
  "common_challenges": [
    {{
      "challenge": "common challenge",
      "why_it_happens": "reasoning",
      "solutions": ["solution 1", "solution 2"],
      "prevention": "how to avoid"
    }}
  ],
  "community_resources": {{
    "forums": ["forum 1", "forum 2"],
    "github_repos": ["repo 1", "repo 2"],
    "research_papers": ["paper 1", "paper 2"],
    "online_courses": ["course 1", "course 2"]
  }}
}}

Provide actionable learning guidance and practical advice.
"""
    
    try:
        response = call_llm(prompt, temperature=0.5, max_tokens=3500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except Exception as e:
        return {"error": f"Failed to generate learning guide: {str(e)}"}
