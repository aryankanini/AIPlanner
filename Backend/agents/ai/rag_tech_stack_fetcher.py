"""Fetch RAG-specific tech stacks"""

from llm_client import call_llm
import json
import re


def fetch_rag_tech_stacks(goal: str, answers: dict) -> dict:
    """Generate RAG-specific tech stack recommendations"""
    
    context = f"Goal: {goal}\n\nUser Requirements:\n"
    for q, a in answers.items():
        if q != "stage":
            context += f"- {q}: {a}\n"
    
    prompt = f"""
You are a RAG architecture expert. Based on these requirements:

{context}

Recommend 3 RAG tech stacks for 2024-2025. Return ONLY valid JSON:

{{
  "recommended_stacks": [
    {{
      "stack_name": "Stack Name",
      "is_recommended": true (only for best option),
      "recommendation_reason": "why this is best",
      "use_case": "ideal for...",
      "technologies": {{
        "vector_db": {{"name": "DB name", "version": "latest"}},
        "embedding_model": {{"name": "model name", "version": "version"}},
        "llm": {{"name": "LLM name", "version": "version"}},
        "framework": {{"name": "framework", "version": "version"}},
        "document_parser": {{"name": "parser", "version": "version"}}
      }},
      "learning_curve": "Easy/Medium/Advanced",
      "popularity_2024": "High/Medium",
      "estimated_cost": "$X-Y/month"
    }}
  ],
  "trending_technologies": [
    {{"name": "tech name", "category": "Vector DB/Embedding/LLM", "why_trending": "reason"}}
  ]
}}

Focus on: LangChain, LlamaIndex, ChromaDB, Pinecone, Weaviate, FAISS, OpenAI embeddings, Sentence Transformers.
"""
    
    try:
        response = call_llm(prompt, temperature=0.4, max_tokens=2500)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        
        # Fallback stacks
        return {
            "recommended_stacks": [
                {
                    "stack_name": "LangChain + ChromaDB + OpenAI",
                    "is_recommended": True,
                    "recommendation_reason": "Most popular and well-documented RAG stack",
                    "use_case": "General-purpose RAG with excellent community support",
                    "technologies": {
                        "vector_db": {"name": "ChromaDB", "version": "0.4.x"},
                        "embedding_model": {"name": "OpenAI text-embedding-3", "version": "latest"},
                        "llm": {"name": "GPT-4", "version": "latest"},
                        "framework": {"name": "LangChain", "version": "0.1.x"},
                        "document_parser": {"name": "PyPDF2", "version": "3.0.x"}
                    },
                    "learning_curve": "Medium",
                    "popularity_2024": "Very High",
                    "estimated_cost": "$50-200/month"
                },
                {
                    "stack_name": "LlamaIndex + Pinecone + Groq",
                    "is_recommended": False,
                    "recommendation_reason": "High-performance with managed vector DB",
                    "use_case": "Production-scale RAG with fast retrieval",
                    "technologies": {
                        "vector_db": {"name": "Pinecone", "version": "latest"},
                        "embedding_model": {"name": "Sentence Transformers", "version": "2.2.x"},
                        "llm": {"name": "Llama 3.1", "version": "8B"},
                        "framework": {"name": "LlamaIndex", "version": "0.9.x"},
                        "document_parser": {"name": "Unstructured", "version": "0.11.x"}
                    },
                    "learning_curve": "Medium",
                    "popularity_2024": "High",
                    "estimated_cost": "$70-300/month"
                },
                {
                    "stack_name": "Custom + FAISS + Local LLM",
                    "is_recommended": False,
                    "recommendation_reason": "Cost-effective local solution",
                    "use_case": "Budget-conscious or privacy-focused projects",
                    "technologies": {
                        "vector_db": {"name": "FAISS", "version": "1.7.x"},
                        "embedding_model": {"name": "all-MiniLM-L6-v2", "version": "latest"},
                        "llm": {"name": "Llama 3.1 Local", "version": "8B"},
                        "framework": {"name": "Custom Python", "version": "3.10+"},
                        "document_parser": {"name": "PyMuPDF", "version": "1.23.x"}
                    },
                    "learning_curve": "Advanced",
                    "popularity_2024": "Medium",
                    "estimated_cost": "$0-50/month"
                }
            ],
            "trending_technologies": [
                {"name": "ChromaDB", "category": "Vector DB", "why_trending": "Easy to use, open-source"},
                {"name": "LangChain", "category": "Framework", "why_trending": "Industry standard for RAG"},
                {"name": "Groq", "category": "LLM Inference", "why_trending": "Fastest inference speed"},
                {"name": "Unstructured.io", "category": "Document Parser", "why_trending": "Handles any document type"}
            ]
        }
    except Exception as e:
        print(f"Error fetching RAG tech stacks: {e}")
        return {"error": str(e)}
