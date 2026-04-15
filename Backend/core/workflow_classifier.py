"""Workflow Classifier - Routes user goals to appropriate workflows"""

from llm_client import call_llm
import json
import re


# Strong keyword definitions - these are definitive indicators
STRONG_KEYWORDS = {
    "rag": {
        "primary": ["rag", "retrieval augmented generation", "document retrieval", "pdf search"],
        "secondary": ["semantic search", "vector database", "embeddings", "knowledge base", "document qa"]
    },
    "chatbot": {
        "primary": ["chatbot", "chat bot", "conversational ai", "chat interface", "messaging bot"],
        "secondary": ["virtual assistant", "dialogue system", "conversation", "interactive chat", "customer service bot"]
    },
    "website": {
        "primary": ["website", "web app", "landing page", "web development"],
        "secondary": ["frontend", "react", "vue", "angular", "web design", "web page"]
    },
    "ai": {
        "primary": ["machine learning", "ml model", "neural network", "deep learning", "train model", "ai model",
                    "llm", "large language model", "computer vision", "nlp", "natural language processing",
                    "recommendation system", "classification model", "object detection", "sentiment analysis",
                    "predictive model", "ai pipeline", "model training", "fine-tuning", "ai system", "ai solution",
                    "ai application", "ai app", "ai platform", "ai tool", "ai agent", "ai assistant",
                    "generative ai", "gen ai", "ai powered", "ai-powered", "build ai", "create ai", "develop ai"],
        "secondary": ["model", "training data", "inference", "dataset", "accuracy", "prediction"]
    }
}

# Weak keywords - only used if no strong keywords found
WEAK_KEYWORDS = {
    "simple_task": ["how to", "recipe", "tutorial", "steps", "guide"],
}


def classify_workflow(goal: str) -> str:
    """
    Classify user goal into workflow type.
    
    Strategy:
    1. Check for STRONG keywords (definitive matches)
    2. Check for WEAK keywords (secondary indicators)
    3. Use LLM only for ambiguous cases
    """
    goal_lower = goal.lower()
    
    # Step 1: Check for strong keyword matches
    for workflow_type, keywords_dict in STRONG_KEYWORDS.items():
        if _has_strong_keywords(goal_lower, keywords_dict):
            print(f"[MATCH] STRONG: {workflow_type.upper()}")
            return workflow_type
    
    # Step 2: Check for weak keyword matches
    for workflow_type, keywords in WEAK_KEYWORDS.items():
        if any(kw in goal_lower for kw in keywords):
            print(f"[MATCH] WEAK: {workflow_type.upper()}")
            return workflow_type
    
    # Step 3: Use LLM for ambiguous cases
    print("[LLM] No strong keywords found, using LLM for classification...")
    llm_result = _classify_with_llm(goal)
    if llm_result:
        return llm_result
    
    # Step 4: Default fallback
    print("[DEFAULT] GENERIC")
    return "generic"


def _has_strong_keywords(goal_lower: str, keywords_dict: dict) -> bool:
    """Check if goal has strong keywords for a workflow type"""
    primary = keywords_dict.get("primary", [])
    secondary = keywords_dict.get("secondary", [])
    
    # If any primary keyword matches, it's a strong match
    if any(kw in goal_lower for kw in primary):
        return True
    
    # If multiple secondary keywords match, it's also strong
    secondary_matches = sum(1 for kw in secondary if kw in goal_lower)
    if secondary_matches >= 2:
        return True
    
    return False


def _classify_with_llm(goal: str) -> str:
    """Use LLM to classify ambiguous goals"""
    prompt = _build_llm_prompt(goal)
    
    try:
        response = call_llm(prompt, temperature=0.1, max_tokens=200)
        result = _parse_response(response)
        
        if result:
            workflow_type = result.get("workflow_type", "generic")
            confidence = result.get("confidence", "low")
            
            print(f"[LLM] CLASSIFICATION: {workflow_type.upper()} ({confidence})")
            
            # Validate LLM result against keywords as sanity check
            workflow_type = _validate_llm_result(goal, workflow_type)
            return workflow_type
        
        print("[LLM] parsing failed")
        return None
        
    except Exception as e:
        print(f"[LLM] error: {e}")
        return None


def _build_llm_prompt(goal: str) -> str:
    """Build LLM classification prompt"""
    return f"""You are a workflow classifier. Classify this goal into ONE category.

Goal: "{goal}"

IMPORTANT - Key Differences:
- "chatbot": User wants to BUILD/CREATE a chat interface. Users will CHAT with it. Examples: "create a chatbot", "build a conversational AI", "make a chat bot"
- "ai": User wants to BUILD/TRAIN AI models or algorithms. Examples: "build an ML model", "create a neural network", "train a deep learning model"
- "rag": User wants document search/retrieval system. Examples: "search my PDFs", "create a knowledge base", "build a RAG system"
- "website": User wants to build a website or web app. Examples: "create a website", "build a landing page", "develop a web app"
- "simple_task": User wants step-by-step instructions. Examples: "how to make coffee", "recipe for pasta", "tutorial on X"
- "generic": Everything else

RULES:
1. If goal mentions CHAT, CONVERSATION, or MESSAGING → "chatbot"
2. If goal mentions BUILDING/TRAINING AI/ML/MODELS → "ai"
3. If goal mentions DOCUMENTS/PDFs/KNOWLEDGE → "rag"
4. If goal mentions WEBSITE/WEB/FRONTEND → "website"
5. If goal is asking HOW TO do something → "simple_task"
6. Otherwise → "generic"

Respond ONLY with JSON (no markdown):
{{"workflow_type": "category", "confidence": "high/medium/low"}}"""


def _parse_response(response: str) -> dict:
    """Parse LLM response"""
    response = response.replace('```json', '').replace('```', '').strip()
    match = re.search(r'\{.*\}', response, re.DOTALL)
    
    if match:
        try:
            return json.loads(match.group())
        except json.JSONDecodeError:
            return None
    return None


def _validate_llm_result(goal: str, workflow_type: str) -> str:
    """Validate LLM result against keywords"""
    goal_lower = goal.lower()
    
    # If LLM says AI but goal has chatbot keywords, override
    if workflow_type == "ai":
        chatbot_keywords = ["chatbot", "chat bot", "conversational", "chat interface", "messaging bot", "virtual assistant", "dialogue", "conversation"]
        if any(kw in goal_lower for kw in chatbot_keywords):
            print("[OVERRIDE] LLM said 'ai' but detected chatbot keywords -> CHATBOT")
            return "chatbot"
        
        # If LLM says AI but goal has website keywords, override
        website_keywords = ["website", "web app", "landing page", "frontend", "react", "vue", "angular"]
        if any(kw in goal_lower for kw in website_keywords):
            print("[OVERRIDE] LLM said 'ai' but detected website keywords -> WEBSITE")
            return "website"
    
    return workflow_type
                                                                                                                                                                                                        