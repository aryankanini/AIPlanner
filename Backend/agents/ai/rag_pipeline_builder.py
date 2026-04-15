"""RAG Pipeline Builder Agent"""

from llm_client import call_llm
import json
import re


def generate_rag_pipeline_plan(goal: str, answers: dict, tech_stack: dict, pdf_context: str = "") -> dict:
    """Generate complete RAG pipeline implementation plan"""
    
    context_parts = [f"Goal: {goal}\n\nUser Requirements:\n"]
    for q, a in answers.items():
        if q not in ["stage", "workflow_type", "pdf_context", "selected_tech_stack"]:
            context_parts.append(f"- {q}: {a}\n")
    context = "".join(context_parts)
    
    stack_info = f"\nSelected Tech Stack: {tech_stack.get('stack_name', 'N/A')}\n"
    if 'technologies' in tech_stack:
        stack_info += "Technologies:\n"
        for key, val in tech_stack['technologies'].items():
            stack_info += f"- {key}: {val.get('name', 'N/A')}\n"
    
    # Add chunking and embedding info
    chunking_info = ""
    if "selected_chunking" in answers:
        chunking = answers["selected_chunking"]
        chunking_info = f"\nChunking Strategy: {chunking.get('name', 'N/A')}\n"
        chunking_info += f"- Chunk Size: {chunking.get('chunk_size', 'N/A')}\n"
        chunking_info += f"- Overlap: {chunking.get('overlap', 'N/A')}\n"
    
    embedding_info = ""
    if "selected_embedding" in answers:
        embedding = answers["selected_embedding"]
        embedding_info = f"\nEmbedding Technique: {embedding.get('name', 'N/A')}\n"
        embedding_info += f"- Model: {embedding.get('model', 'N/A')}\n"
        embedding_info += f"- Dimensions: {embedding.get('dimensions', 'N/A')}\n"
    
    pdf_info = ""
    if pdf_context:
        pdf_info = f"\n\nUploaded Documents Context:\n{pdf_context[:2000]}\n"
    
    prompt = f"""
You are a RAG pipeline architect. Create a detailed implementation plan.

{context}
{stack_info}
{chunking_info}
{embedding_info}
{pdf_info}

IMPORTANT: Use the EXACT chunking strategy and embedding technique specified above in your implementation plan.

Return ONLY valid JSON:

{{
  "pipeline_architecture": {{
    "overview": "high-level description",
    "components": [
      {{
        "name": "component name",
        "purpose": "what it does",
        "implementation": "how to implement"
      }}
    ],
    "data_flow": ["step 1", "step 2", "step 3"]
  }},
  "implementation_phases": [
    {{
      "phase": "Phase 1: Setup",
      "duration": "X weeks",
      "tasks": [
        {{
          "task": "task name",
          "description": "details",
          "code_example": "code snippet if applicable"
        }}
      ]
    }}
  ],
  "document_processing": {{
    "ingestion_strategy": "how to ingest documents",
    "chunking_strategy": "how to chunk text",
    "embedding_approach": "how to create embeddings",
    "storage_structure": "how to store in vector DB"
  }},
  "retrieval_strategy": {{
    "search_method": "similarity search method",
    "reranking": "reranking approach",
    "context_window": "how much context to retrieve",
    "optimization": "performance optimization tips"
  }},
  "code_structure": {{
    "files": [
      {{
        "filename": "file.py",
        "purpose": "what it does",
        "key_functions": ["function1", "function2"]
      }}
    ]
  }},
  "deployment_guide": {{
    "infrastructure": "infrastructure needs",
    "environment_setup": ["step 1", "step 2"],
    "monitoring": "how to monitor the pipeline"
  }},
  "cost_estimate": {{
    "setup_cost": "$X",
    "monthly_operational": "$Y",
    "scaling_considerations": "cost scaling info"
  }}
}}

Be specific and actionable. Include code examples where helpful.
"""
    
    try:
        response = call_llm(prompt, temperature=0.3, max_tokens=4000)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        return {"error": "Failed to parse response"}
    except json.JSONDecodeError as e:
        print(f"Error: Failed to parse JSON response: {e}")
        return {"error": f"Failed to generate RAG pipeline: {str(e)}"}
    except Exception as e:
        print(f"Error: Failed to generate RAG pipeline: {e}")
        return {"error": f"Failed to generate RAG pipeline: {str(e)}"}
