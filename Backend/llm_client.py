from groq import Groq
import os

client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

_cache = {}

def call_llm(prompt: str, temperature: float = 0.3, max_tokens: int = 4000) -> str:
    """Call LLM with configurable parameters"""
    cache_key = hash(prompt + str(temperature))
    if cache_key in _cache:
        return _cache[cache_key]
    
    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            max_tokens=max_tokens,
            temperature=temperature,
            top_p=0.9
        )
        result = response.choices[0].message.content
        _cache[cache_key] = result
        return result
    except Exception as e:
        print(f"LLM call failed: {e}")
        return '{"error": "LLM timeout or failure"}'