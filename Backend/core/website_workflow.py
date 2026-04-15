"""Website Workflow Executor"""

import time
import concurrent.futures


def execute_website_workflow(goal: str, user_answers: dict = None, rag_pipeline=None) -> list:
    """Execute website workflow with parallel agents"""
    try:
        from agents.website.requirements_agent import generate_requirements
        from agents.website.development_agent import generate_development_plan
        from agents.website.design_agent import generate_design_plan
        from agents.website.seo_agent import generate_seo_strategy
        from agents.website.content_agent import generate_content_strategy
        
        agents = [
            ("RequirementAgent", generate_requirements),
            ("DevPlanAgent", generate_development_plan),
            ("DesignAgent", generate_design_plan),
            ("SEOAgent", generate_seo_strategy),
            ("ContentAgent", generate_content_strategy)
        ]
        
        print(f"Starting website workflow with {len(agents)} agents")
        
        # Build enhanced goal with user answers
        enhanced_goal = goal
        if user_answers:
            answers_context = "\n\nUser Requirements:\n"
            for q, a in user_answers.items():
                if q not in ["stage", "workflow_type"]:
                    answers_context += f"- {q}: {a}\n"
            enhanced_goal += answers_context
        
        # Get context from previous steps
        context = rag_pipeline.get_relevant_context() if rag_pipeline else ""
        if context:
            enhanced_goal += f"\n\n{context}"
        
        results = []
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            future_to_agent = {}
            
            for agent_name, agent_func in agents:
                print(f"Submitting {agent_name} for execution")
                start_time = time.time()
                future = executor.submit(agent_func, enhanced_goal)
                future_to_agent[future] = (agent_name, start_time)
            
            for future in concurrent.futures.as_completed(future_to_agent, timeout=60):
                agent_name, start_time = future_to_agent[future]
                execution_time = time.time() - start_time
                
                print(f"Completed {agent_name} in {execution_time:.2f}s")
                
                # Dynamic cost calculation based on execution time and agent type
                base_costs = {
                    "RequirementAgent": 2.50,
                    "DevPlanAgent": 9.75, 
                    "DesignAgent": 5.00,
                    "SEOAgent": 3.75,
                    "ContentAgent": 4.25
                }
                
                # Add time-based cost (longer execution = higher cost)
                dynamic_cost = base_costs[agent_name] + (execution_time * 0.5)
                
                try:
                    response = future.result()
                    print(f"{agent_name} response type: {type(response)}")
                    
                    if rag_pipeline:
                        rag_pipeline.add_step_context(agent_name, response)
                    
                    results.append({
                        "agent_name": agent_name,
                        "success": True,
                        "data": response,
                        "estimated_cost": round(dynamic_cost, 2),
                        "execution_time": round(execution_time, 2)
                    })
                except Exception as e:
                    print(f"{agent_name} failed with error: {e}")
                    results.append({
                        "agent_name": agent_name,
                        "success": False,
                        "error": str(e),
                        "estimated_cost": 0,
                        "execution_time": round(execution_time, 2)
                    })
        
        print(f"Website workflow completed with {len(results)} results")
        return results
        
    except Exception as e:
        print(f"Website workflow failed: {e}")
        return [{"agent_name": "WebsiteWorkflow", "success": False, "error": str(e)}]
