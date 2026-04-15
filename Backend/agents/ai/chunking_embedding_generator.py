"""Generate chunking and embedding technique options for RAG"""

from llm_client import call_llm
import json
import re


def generate_chunking_embedding_options(goal: str, answers: dict) -> dict:
    """Generate chunking and embedding technique recommendations"""
    
    context = f"Goal: {goal}\n\nUser Requirements:\n"
    for q, a in answers.items():
        if q not in ["stage", "workflow_type"]:
            context += f"- {q}: {a}\n"
    
    prompt = f"""
You are a RAG expert. Based on these requirements:

{context}

Recommend chunking and embedding techniques. Return ONLY valid JSON:

{{
  "chunking_strategies": [
    {{
      "name": "Strategy Name",
      "description": "Brief description",
      "chunk_size": "recommended size",
      "overlap": "recommended overlap",
      "best_for": "use case",
      "is_recommended": true/false
    }}
  ],
  "embedding_techniques": [
    {{
      "name": "Technique Name",
      "model": "model name",
      "dimensions": "vector dimensions",
      "description": "what it does",
      "best_for": "use case",
      "cost": "cost info",
      "is_recommended": true/false
    }}
  ]
}}

Include 3-4 options for each. Mark the best option as recommended.
"""
    
    try:
        response = call_llm(prompt, temperature=0.4, max_tokens=2000)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        
        # Fallback options
        return {
            "chunking_strategies": [
                {
                    "name": "Fixed-Size Chunking",
                    "description": "Split text into fixed-size chunks with overlap",
                    "chunk_size": "512-1024 tokens",
                    "overlap": "50-100 tokens",
                    "best_for": "General purpose, consistent document structure",
                    "is_recommended": True
                },
                {
                    "name": "Semantic Chunking",
                    "description": "Split based on semantic boundaries (paragraphs, topics)",
                    "chunk_size": "Variable (200-1500 tokens)",
                    "overlap": "Minimal",
                    "best_for": "Documents with clear topic boundaries",
                    "is_recommended": False
                },
                {
                    "name": "Recursive Chunking",
                    "description": "Hierarchical splitting with multiple separators",
                    "chunk_size": "500-1000 tokens",
                    "overlap": "100-200 tokens",
                    "best_for": "Complex documents with nested structure",
                    "is_recommended": False
                },
                {
                    "name": "Sentence-Based Chunking",
                    "description": "Split by sentences, group into chunks",
                    "chunk_size": "3-5 sentences per chunk",
                    "overlap": "1 sentence",
                    "best_for": "Short-form content, precise retrieval",
                    "is_recommended": False
                }
            ],
            "embedding_techniques": [
                {
                    "name": "OpenAI text-embedding-3-small",
                    "model": "text-embedding-3-small",
                    "dimensions": "1536",
                    "description": "Fast, cost-effective OpenAI embeddings",
                    "best_for": "Most use cases, good balance of quality and cost",
                    "cost": "$0.02 per 1M tokens",
                    "is_recommended": True
                },
                {
                    "name": "OpenAI text-embedding-3-large",
                    "model": "text-embedding-3-large",
                    "dimensions": "3072",
                    "description": "Highest quality OpenAI embeddings",
                    "best_for": "High-accuracy requirements, complex queries",
                    "cost": "$0.13 per 1M tokens",
                    "is_recommended": False
                },
                {
                    "name": "Sentence Transformers (all-MiniLM-L6-v2)",
                    "model": "all-MiniLM-L6-v2",
                    "dimensions": "384",
                    "description": "Free, open-source, runs locally",
                    "best_for": "Budget-conscious, privacy-focused projects",
                    "cost": "Free (local compute)",
                    "is_recommended": False
                },
                {
                    "name": "Cohere Embed v3",
                    "model": "embed-english-v3.0",
                    "dimensions": "1024",
                    "description": "High-quality multilingual embeddings",
                    "best_for": "Multilingual content, semantic search",
                    "cost": "$0.10 per 1M tokens",
                    "is_recommended": False
                }
            ]
        }
    except Exception as e:
        print(f"Error generating chunking/embedding options: {e}")
        return {"error": str(e)}
