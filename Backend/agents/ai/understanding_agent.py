import json
import re
from llm_client import call_llm


def generate_understanding_summary(goal: str, user_answers: dict = None, document_content: str = None) -> dict:
    
    # Build context from all inputs
    context_parts = [f"Original Goal: {goal}\n\n"]
    
    if user_answers:
        context_parts.append("User Answers:\n")
        for question, answer in user_answers.items():
            if question != "stage":
                context_parts.append(f"- {question}: {answer}\n")
        context_parts.append("\n")
    
    if document_content:
        context_parts.append("Requirements Document Provided: Yes\n\n")
    
    context = "".join(context_parts)
    
    prompt = f"""
Based on the following user inputs, provide a comprehensive summary in a conversational tone.

{context}

Return ONLY valid JSON:

{{
  "what_we_understood": "Clear paragraph explaining what the user wants to build and why",
  "your_choices": [
    {{
      "category": "Budget/Timeline/Technical Level/etc",
      "choice": "What they chose",
      "impact": "How this affects the plan"
    }}
  ],
  "key_requirements": [
    "requirement 1",
    "requirement 2",
    "requirement 3"
  ],
  "our_approach": "Brief explanation of how we'll approach this based on their inputs"
}}

Be conversational and specific. Make it feel like you're talking to the user.
"""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=1500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except json.JSONDecodeError as e:
        print(f"Error: Failed to parse JSON response: {e}")
        return {"error": f"Failed to generate understanding: {str(e)}"}
    except Exception as e:
        print(f"Error: Failed to generate understanding: {e}")
        return {"error": f"Failed to generate understanding: {str(e)}"}
