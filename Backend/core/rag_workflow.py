
import time


def execute_rag_workflow(goal: str, user_answers: dict, tech_stack: dict, pdf_context: str = "", rag_pipeline=None) -> list:
    
    try:
        from agents.ai.rag_pipeline_builder import generate_rag_pipeline_plan
        
        print(f"Starting RAG workflow")
        results = []

        start_time = time.time()
        
        pipeline_plan = generate_rag_pipeline_plan(goal, user_answers, tech_stack, pdf_context)
        execution_time = time.time() - start_time
        
        if rag_pipeline:
            rag_pipeline.add_step_context("RAGPipelineBuilder", pipeline_plan)
        
        results.append({
            "agent_name": "RAGPipelineBuilder",
            "success": "error" not in pipeline_plan,
            "data": pipeline_plan,
            "estimated_cost": round(5.00 + (execution_time * 0.5), 2),
            "execution_time": round(execution_time, 2)
        })
        
        print(f"RAG workflow completed with {len(results)} results")
        return results
        
    except Exception as e:
        print(f"RAG workflow failed: {e}")
        return [{"agent_name": "RAGWorkflow", "success": False, "error": str(e)}]
