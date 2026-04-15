"""AI Workflow Executor"""

import time
import concurrent.futures


def _execute_parallel_agents(agents: list, final_goal: str, rag_pipeline=None) -> list:
    """Execute agents in parallel and collect results"""
    results = []
    
    base_costs = {
        "AIStrategyAgent": 6.50,
        "AIRoadmapAgent": 7.25,
        "AICostAgent": 5.75,
        "AILearningAgent": 6.00
    }
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
        future_to_agent = {}
        
        for agent_name, agent_func in agents:
            print(f"Submitting {agent_name} for execution")
            start_time = time.time()
            future = executor.submit(agent_func, final_goal)
            future_to_agent[future] = (agent_name, start_time)
        
        for future in concurrent.futures.as_completed(future_to_agent, timeout=60):
            agent_name, start_time = future_to_agent[future]
            execution_time = time.time() - start_time
            
            print(f"Completed {agent_name} in {execution_time:.2f}s")
            
            dynamic_cost = base_costs.get(agent_name, 5.00) + (execution_time * 0.5)
            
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
    
    return results


def _execute_sequential_stages(goal: str, user_answers: dict, rag_pipeline=None) -> list:
    """Execute sequential stages before parallel execution"""
    from agents.ai.questions_agent import analyze_with_intelligent_questions
    from agents.ai.tech_stack_fetcher import fetch_latest_tech_stacks
    from agents.ai.understanding_agent import generate_understanding_summary
    
    results = []
    
    # Stage 0: Generate understanding summary
    start_time = time.time()
    understanding = generate_understanding_summary(goal, user_answers)
    understanding_time = time.time() - start_time
    
    if rag_pipeline:
        rag_pipeline.add_step_context("UnderstandingAgent", understanding)
    
    results.append({
        "agent_name": "UnderstandingAgent",
        "success": "error" not in understanding,
        "data": understanding,
        "estimated_cost": round(1.50 + (understanding_time * 0.5), 2),
        "execution_time": round(understanding_time, 2)
    })
    
    # Stage 1: Intelligent analysis
    start_time = time.time()
    context = rag_pipeline.get_relevant_context() if rag_pipeline else ""
    enhanced_goal = f"{goal}\n\n{context}" if context else goal
    analysis_result = analyze_with_intelligent_questions(enhanced_goal)
    analysis_time = time.time() - start_time
    
    if rag_pipeline:
        rag_pipeline.add_step_context("AIAnalysisAgent", analysis_result)
    
    results.append({
        "agent_name": "AIAnalysisAgent",
        "success": "error" not in analysis_result,
        "data": analysis_result,
        "estimated_cost": round(4.50 + (analysis_time * 0.5), 2),
        "execution_time": round(analysis_time, 2)
    })
    
    # Extract refined understanding for other agents
    refined_goal = goal
    if "error" not in analysis_result and "project_analysis" in analysis_result:
        refined_understanding = analysis_result["project_analysis"].get("refined_understanding", "")
        if refined_understanding:
            refined_goal = f"{goal}\n\nContext: {refined_understanding}"
    
    # Stage 1.5: Fetch latest tech stacks
    start_time = time.time()
    context = rag_pipeline.get_relevant_context() if rag_pipeline else ""
    enhanced_goal = f"{goal}\n\n{context}" if context else goal
    tech_stack_result = fetch_latest_tech_stacks(enhanced_goal, user_answers)
    tech_stack_time = time.time() - start_time
    
    if rag_pipeline:
        rag_pipeline.add_step_context("TechStackResearchAgent", tech_stack_result)
    
    results.append({
        "agent_name": "TechStackResearchAgent",
        "success": "error" not in tech_stack_result,
        "data": tech_stack_result,
        "estimated_cost": round(3.50 + (tech_stack_time * 0.5), 2),
        "execution_time": round(tech_stack_time, 2)
    })
    
    # Enhance refined goal with tech stack info
    if "error" not in tech_stack_result and "recommended_stacks" in tech_stack_result:
        tech_context = f"\n\nLatest Tech Stacks: {tech_stack_result['recommended_stacks'][0]['stack_name'] if tech_stack_result['recommended_stacks'] else 'N/A'}"
        refined_goal += tech_context
    
    return results, refined_goal


def execute_ai_workflow(goal: str, user_answers: dict = None, rag_pipeline=None) -> list:
    """Execute AI workflow with intelligent analysis first"""
    try:
        from agents.ai.architecture_agent import generate_ai_strategy
        from agents.ai.implementation_agent import generate_ai_implementation_roadmap
        from agents.ai.cost_agent import generate_ai_cost_analysis
        from agents.ai.technical_specs_agent import generate_ai_learning_guide
        
        print(f"Starting AI workflow with intelligent analysis")
        
        # Execute sequential stages
        sequential_results, refined_goal = _execute_sequential_stages(goal, user_answers, rag_pipeline)
        
        # Stage 2: Parallel execution of other agents with refined goal
        agents = [
            ("AIStrategyAgent", generate_ai_strategy),
            ("AIRoadmapAgent", generate_ai_implementation_roadmap),
            ("AICostAgent", generate_ai_cost_analysis),
            ("AILearningAgent", generate_ai_learning_guide)
        ]
        
        # Get context for parallel agents
        context = rag_pipeline.get_relevant_context() if rag_pipeline else ""
        final_goal = f"{refined_goal}\n\n{context}" if context else refined_goal
        
        parallel_results = _execute_parallel_agents(agents, final_goal, rag_pipeline)
        
        results = sequential_results + parallel_results
        
        print(f"AI workflow completed with {len(results)} results")
        return results
        
    except Exception as e:
        print(f"AI workflow failed: {e}")
        return [{"agent_name": "AIWorkflow", "success": False, "error": str(e)}]
