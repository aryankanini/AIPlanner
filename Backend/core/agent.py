"""Core Google ADK Agent"""

from google.adk import Agent
from typing import Dict, Any
import time
from pydantic import Field
from .rag_pipeline import RAGPipeline


class GoogleADKAgent(Agent):
    """Google ADK Agent implementation"""
    
    rag: RAGPipeline = Field(default_factory=RAGPipeline)
    
    def __init__(self):
        super().__init__(name="PlannerAgent")
    
    def execute(self, goal: str, user_answers: dict = None, workflow_type: str = None) -> Dict[str, Any]:
        """Execute using Google ADK with parallel processing"""
        start_time = time.time()
        self.rag.clear()  # Clear previous context
        
        if not workflow_type:
            from .workflow_classifier import classify_workflow
            workflow_type = classify_workflow(goal)
        
        self.rag.add_step_context("WorkflowClassification", {"type": workflow_type, "goal": goal})
        
        # Execute based on workflow type
        if workflow_type == "chatbot":
            results = self._execute_chatbot_workflow(goal, user_answers)
        elif workflow_type == "rag":
            results = self._execute_rag_workflow(goal, user_answers)
        elif workflow_type == "website":
            results = self._execute_website_workflow(goal, user_answers)
        elif workflow_type == "ai":
            results = self._execute_ai_workflow(goal, user_answers)
        elif workflow_type == "simple_task":
            results = self._execute_simple_workflow(goal)
        else:
            results = self._execute_generic_workflow(goal)
        
        total_time = time.time() - start_time
        
        return {
            "goal": goal,
            "workflow_type": workflow_type,
            "steps": results,
            "summary": {
                "total_steps": len(results),
                "actual_time_seconds": total_time,
                "estimated_cost_usd": sum(r.get("estimated_cost", 0) for r in results),
                "success_rate": len([r for r in results if r.get("success", False)]) / len(results) if results else 0
            },
            "rag_context": self.rag.get_full_context()
        }
    
    def _execute_chatbot_workflow(self, goal: str, user_answers: dict = None) -> list:
        """Execute chatbot generation workflow"""
        from agents.ai.chatbot_generator import generate_chatbot_code
        
        start_time = time.time()
        context = self.rag.get_relevant_context()
        enhanced_goal = f"{goal}\n\n{context}" if context else goal
        result = generate_chatbot_code(enhanced_goal, user_answers)
        execution_time = time.time() - start_time
        
        self.rag.add_step_context("ChatbotGenerator", result)
        
        return [{
            "agent_name": "ChatbotGenerator",
            "success": "error" not in result,
            "data": result,
            "error": result.get("error"),
            "estimated_cost": 3.50,
            "execution_time": execution_time
        }]
    
    def _execute_rag_workflow(self, goal: str, user_answers: dict = None) -> list:
        """Execute RAG workflow"""
        from .rag_workflow import execute_rag_workflow
        
        # Extract tech stack and PDF context from user_answers
        tech_stack = user_answers.get("selected_tech_stack", {}) if user_answers else {}
        pdf_context = user_answers.get("pdf_context", "") if user_answers else ""
        
        return execute_rag_workflow(goal, user_answers or {}, tech_stack, pdf_context, self.rag)
    
    def _execute_website_workflow(self, goal: str, user_answers: dict = None) -> list:
        """Execute website workflow with parallel agents"""
        from .website_workflow import execute_website_workflow
        return execute_website_workflow(goal, user_answers, self.rag)
    
    def _execute_ai_workflow(self, goal: str, user_answers: dict = None) -> list:
        """Execute AI workflow with parallel agents"""
        from .ai_workflow import execute_ai_workflow
        return execute_ai_workflow(goal, user_answers, self.rag)
    
    def _execute_simple_workflow(self, goal: str) -> list:
        """Execute simple task workflow"""
        from agents.simple.instructions_agent import generate_step_instructions
        
        start_time = time.time()
        context = self.rag.get_relevant_context()
        enhanced_goal = f"{goal}\n\n{context}" if context else goal
        result = generate_step_instructions(enhanced_goal)
        execution_time = time.time() - start_time
        
        self.rag.add_step_context("SimpleTaskAgent", result.get("data", {}))
        
        return [{
            "agent_name": "SimpleTaskAgent",
            "success": result["success"],
            "data": result.get("data", {}),
            "error": result.get("error"),
            "estimated_cost": 2.00,
            "execution_time": execution_time
        }]
    
    def _execute_generic_workflow(self, goal: str) -> list:
        """Execute generic project workflow"""
        from agents.generic.planning_agent import generate_project_plan
        
        start_time = time.time()
        context = self.rag.get_relevant_context()
        enhanced_goal = f"{goal}\n\n{context}" if context else goal
        response = generate_project_plan(enhanced_goal)
        execution_time = time.time() - start_time
        
        # Check if response contains error
        if isinstance(response, dict) and "error" in response:
            return [{
                "agent_name": "PlanningAgent",
                "success": False,
                "error": response["error"],
                "estimated_cost": 0,
                "execution_time": execution_time
            }]
        
        self.rag.add_step_context("PlanningAgent", response)
        
        return [{
            "agent_name": "PlanningAgent",
            "success": True,
            "data": response,
            "estimated_cost": 8.75,
            "execution_time": execution_time
        }]
