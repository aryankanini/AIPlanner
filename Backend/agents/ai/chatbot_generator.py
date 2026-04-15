import re
from llm_client import call_llm


def generate_chatbot_code(goal: str, user_answers: dict = None) -> dict:
    """Generate a complete functional chatbot based on user requirements"""
    
    context_parts = [f"Goal: {goal}\n"]
    if user_answers:
        context_parts.append("\nUser Requirements:\n")
        for q, a in user_answers.items():
            if q != "stage":
                context_parts.append(f"- {q}: {a}\n")
    context = "".join(context_parts)
    
    prompt = f"""
Create a FULLY FUNCTIONAL chatbot that uses the Groq API for REAL AI responses.

Requirements:
{context}

Generate a SINGLE HTML FILE with embedded CSS and JavaScript.

CRITICAL API REQUIREMENTS:
- API endpoint: https://api.groq.com/openai/v1/chat/completions
- API key: YOUR_GROQ_API_KEY (set GROQ_API_KEY environment variable)
- Request body must be:
{{
  "model": "llama-3.1-8b-instant",
  "messages": [
    {{"role": "system", "content": "You are a helpful assistant."}},
    {{"role": "user", "content": "user message here"}}
  ],
  "temperature": 0.7,
  "max_tokens": 1000
}}
- Headers: Authorization: Bearer API_KEY and Content-Type: application/json
- Response: data.choices[0].message.content

STYLING REQUIREMENTS - ONLY BLACK AND WHITE, NO OTHER COLORS:

CSS RULES (COPY EXACTLY):
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: 'Arial Black', Arial, sans-serif; background: #ffffff; color: #000000; font-weight: 700; }}

.header {{ background: #000000; color: #ffffff; padding: 20px; border-bottom: 2px solid #000000; text-align: center; }}
.header h1 {{ font-size: 24px; font-weight: 900; text-transform: uppercase; letter-spacing: 2px; }}

.chat-container {{ max-width: 800px; margin: 20px auto; background: #ffffff; border: 2px solid #000000; box-shadow: 4px 4px 0px #000000; height: 600px; display: flex; flex-direction: column; }}

.messages {{ flex: 1; overflow-y: auto; padding: 20px; background: #ffffff; }}

.message {{ margin: 10px 0; padding: 12px; border: 2px solid #000000; font-weight: 700; max-width: 70%; }}
.user-message {{ background: #000000; color: #ffffff; margin-left: auto; box-shadow: 4px 4px 0px #000000; }}
.ai-message {{ background: #ffffff; color: #000000; margin-right: auto; box-shadow: 4px 4px 0px #000000; }}

.input-area {{ display: flex; padding: 20px; border-top: 2px solid #000000; background: #ffffff; }}
.input-area input {{ flex: 1; padding: 15px; border: 2px solid #000000; background: #ffffff; color: #000000; font-weight: 700; font-family: 'Arial Black', Arial, sans-serif; box-shadow: 2px 2px 0px #000000; }}
.input-area input:focus {{ outline: none; box-shadow: 4px 4px 0px #000000; }}
.input-area button {{ padding: 15px 30px; background: #000000; color: #ffffff; border: 2px solid #000000; font-weight: 900; text-transform: uppercase; cursor: pointer; box-shadow: 4px 4px 0px #000000; margin-left: 10px; font-family: 'Arial Black', Arial, sans-serif; }}
.input-area button:hover {{ transform: translate(2px, 2px); box-shadow: 2px 2px 0px #000000; }}

.loading {{ text-align: center; padding: 10px; font-weight: 900; text-transform: uppercase; color: #000000; }}

ABSOLUTELY NO: rounded corners, gradients, colors other than #000000 and #ffffff, shadows with color, opacity, transitions with color changes.

Return ONLY the complete HTML code starting with <!DOCTYPE html>. No markdown, no explanations.
"""
    
    try:
        html_code = call_llm(prompt, temperature=0.3, max_tokens=4000)
        html_code = html_code.strip()
        html_code = html_code.replace('```html', '').replace('```', '').strip()
        
        chatbot_name = "AI CHATBOT"
        if "chatbot" in goal.lower() or "bot" in goal.lower():
            words = goal.lower().replace("chatbot", "").replace("bot", "").strip().split()
            if words:
                chatbot_name = ' '.join(words[-2:]).upper() + " CHATBOT"
        
        return {
            "html_code": html_code,
            "chatbot_name": chatbot_name,
            "description": f"A functional AI chatbot with real-time responses for: {goal}"
        }
    except Exception as e:
        return {"error": f"Failed to generate chatbot: {str(e)}"}
