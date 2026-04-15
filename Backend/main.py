from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from core.agent import GoogleADKAgent
from utils.document_parser import parse_document
import traceback
import json

class GoalRequest(BaseModel):
    goal: str

class AIQuestionsRequest(BaseModel):
    goal: str
    answers: dict

class ValidationSystem:
    @staticmethod
    def validate_input(text: str) -> dict:
        basic_check = ValidationSystem._validate_basic(text)
        if not basic_check["valid"]:
            return basic_check
        
        content_check = ValidationSystem._validate_content(text)
        if not content_check["valid"]:
            return content_check
        
        relevance_check = ValidationSystem._validate_planning_relevance(text)
        if not relevance_check["valid"]:
            return relevance_check
        
        return {"valid": True}
    
    @staticmethod
    def _validate_basic(text: str) -> dict:
        text = text.strip()
        if len(text) < 3:
            return {"valid": False, "reason": "Please enter at least 3 characters"}
        words = text.split()
        if len(words) < 2:
            return {"valid": False, "reason": "Please provide more details (at least 2 words)"}
        return {"valid": True}
    
    @staticmethod
    def _validate_content(text: str) -> dict:
        text_lower = text.lower().strip()
        gibberish_patterns = ['asdf', 'qwerty', 'hjkl', 'zxcv', 'mnbv', 'aaaa', 'bbbb', 'cccc', 'dddd', 'eeee', '1234', '5678', '9999', '0000']
        if any(pattern in text_lower for pattern in gibberish_patterns):
            return {"valid": False, "reason": "Please enter a meaningful request, not random characters"}
        words = text_lower.split()
        if len(words) > 1:
            unique_words = set(words)
            if len(unique_words) / len(words) < 0.5:
                return {"valid": False, "reason": "Please avoid excessive repetition in your request"}
        if len(text_lower.replace(' ', '')) < 5:
            return {"valid": False, "reason": "Please provide a more detailed request"}
        return {"valid": True}
    
    @staticmethod
    def _validate_planning_relevance(text: str) -> dict:
        text_lower = text.lower().strip()
        factual_patterns = ['is apple a fruit', 'what is', 'who is', 'when is', 'where is', 'what color', 'how old', 'what year', 'capital of', 'population of', 'definition of', 'meaning of', 'translate', 'weather in']
        if any(pattern in text_lower for pattern in factual_patterns):
            return {"valid": False, "reason": "This appears to be a factual question. Please ask for help with planning, creating, building, or organizing something."}
        casual_patterns = ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening', 'how are you', 'whats up', "what's up", 'sup', 'yo']
        if text_lower in casual_patterns or len(text_lower) <= 3:
            return {"valid": False, "reason": "Please describe a specific task, project, or goal you'd like help planning."}
        planning_keywords = ['create', 'build', 'develop', 'design', 'plan', 'organize', 'make', 'start', 'launch', 'setup', 'implement', 'project', 'website', 'app', 'business', 'strategy', 'campaign', 'event', 'workflow', 'process', 'system', 'solution', 'how to', 'steps', 'guide', 'tutorial', 'schedule', 'timeline', 'roadmap', 'framework', 'structure']
        has_planning_keyword = any(keyword in text_lower for keyword in planning_keywords)
        if not has_planning_keyword and len(text.split()) < 5 and '?' in text:
            return {"valid": False, "reason": "This seems like a general question. Please describe a project, task, or goal you need help planning or creating."}
        return {"valid": True}

app = FastAPI(title="ADK Planner")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

agent = GoogleADKAgent()
validation = ValidationSystem()

@app.post("/plan")
async def plan_goal(goal: str = Form(...), file: UploadFile = File(None)):
    try:
        document_content = ""
        if file and file.filename:
            file_content = await file.read()
            parsed_text = parse_document(file.filename, file_content)
            if parsed_text:
                document_content = f"\n\nREQUIREMENTS DOCUMENT:\n{parsed_text}"
        
        enhanced_goal = goal + document_content
        
        validation_result = validation.validate_input(goal)
        if not validation_result["valid"]:
            raise HTTPException(status_code=400, detail=validation_result["reason"])
        
        print(f"Processing goal: {goal}")
        
        from core.workflow_classifier import classify_workflow
        workflow_type = classify_workflow(enhanced_goal)
        
        # WEBSITE WORKFLOW - 2 layers of questions
        if workflow_type == "website":
            from agents.ai.website_questions_generator import generate_website_questions_layer1
            questions = generate_website_questions_layer1(enhanced_goal)
            return {
                "requires_questions": True,
                "workflow_type": "website",
                "goal": goal,
                "questions": questions.get("questions", []),
                "layer": 1
            }
        
        # AI WORKFLOW - 2 layers of questions
        if workflow_type == "ai":
            from agents.ai.ai_questions_generator import generate_ai_questions_layer1
            questions = generate_ai_questions_layer1(enhanced_goal)
            return {
                "requires_questions": True,
                "workflow_type": "ai",
                "goal": goal,
                "questions": questions.get("questions", []),
                "layer": 1
            }
        
        # CHATBOT WORKFLOW - 2 layers of questions
        if workflow_type == "chatbot":
            from agents.ai.chatbot_questions_generator import generate_chatbot_questions_layer1
            questions = generate_chatbot_questions_layer1(enhanced_goal)
            return {
                "requires_questions": True,
                "workflow_type": "chatbot",
                "goal": goal,
                "questions": questions.get("questions", []),
                "layer": 1
            }
        
        # RAG WORKFLOW - single layer of questions
        if workflow_type == "rag":
            from agents.ai.rag_question_generator import generate_rag_questions
            questions = generate_rag_questions(enhanced_goal)
            return {
                "requires_questions": True,
                "workflow_type": "rag",
                "goal": goal,
                "questions": questions.get("questions", []),
                "layer": 1
            }
        
        # For simple_task and generic workflows, execute normally
        result = agent.execute(enhanced_goal, None, workflow_type)
        print(f"Execution completed: {result['workflow_type']}")
        
        return {
            "goal": goal,
            "steps": result["steps"],
            "summary": result["summary"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error processing goal: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/plan-with-answers")
async def plan_with_answers(request: AIQuestionsRequest):
    try:
        print(f"\n=== PLAN WITH ANSWERS ===")
        print(f"Goal: {request.goal}")
        print(f"Workflow: {request.answers.get('workflow_type')}")
        print(f"Layer: {request.answers.get('layer')}")
        
        workflow_type = request.answers.get("workflow_type", "generic")
        current_layer = request.answers.get("layer", 1)
        
        # WEBSITE WORKFLOW
        if workflow_type == "website":
            if current_layer == 1:
                print(">>> WEBSITE LAYER 1 → LAYER 2")
                from agents.ai.website_questions_generator import generate_website_questions_layer2
                questions = generate_website_questions_layer2(request.goal, request.answers)
                return {
                    "requires_questions": True,
                    "workflow_type": "website",
                    "goal": request.goal,
                    "questions": questions.get("questions", []),
                    "layer": 2
                }
            else:
                print(">>> WEBSITE LAYER 2 → TECH STACKS")
                from agents.ai.tech_stack_fetcher import fetch_latest_tech_stacks
                tech_stacks = fetch_latest_tech_stacks(request.goal, request.answers)
                return {
                    "show_tech_stacks": True,
                    "workflow_type": "website",
                    "goal": request.goal,
                    "tech_stacks": tech_stacks,
                    "answers": request.answers
                }
        
        # AI WORKFLOW
        if workflow_type == "ai":
            if current_layer == 1:
                print(">>> AI LAYER 1 → LAYER 2")
                from agents.ai.ai_questions_generator import generate_ai_questions_layer2
                questions = generate_ai_questions_layer2(request.goal, request.answers)
                return {
                    "requires_questions": True,
                    "workflow_type": "ai",
                    "goal": request.goal,
                    "questions": questions.get("questions", []),
                    "layer": 2
                }
            else:
                print(">>> AI LAYER 2 → TECH STACKS")
                from agents.ai.tech_stack_fetcher import fetch_latest_tech_stacks
                tech_stacks = fetch_latest_tech_stacks(request.goal, request.answers)
                return {
                    "show_tech_stacks": True,
                    "workflow_type": "ai",
                    "goal": request.goal,
                    "tech_stacks": tech_stacks,
                    "answers": request.answers
                }
        
        # CHATBOT WORKFLOW
        if workflow_type == "chatbot":
            if current_layer == 1:
                print(">>> CHATBOT LAYER 1 → LAYER 2")
                from agents.ai.chatbot_questions_generator import generate_chatbot_questions_layer2
                questions = generate_chatbot_questions_layer2(request.goal, request.answers)
                return {
                    "requires_questions": True,
                    "workflow_type": "chatbot",
                    "goal": request.goal,
                    "questions": questions.get("questions", []),
                    "layer": 2
                }
            else:
                print(">>> CHATBOT LAYER 2 → GENERATION")
                result = agent.execute(request.goal, request.answers, "chatbot")
                return {
                    "goal": request.goal,
                    "is_chatbot": True,
                    "steps": result["steps"],
                    "summary": result["summary"]
                }
        
        # RAG WORKFLOW
        if workflow_type == "rag":
            print(">>> RAG QUESTIONS → CHUNKING/EMBEDDING")
            from agents.ai.chunking_embedding_generator import generate_chunking_embedding_options
            options = generate_chunking_embedding_options(request.goal, request.answers)
            return {
                "show_chunking_embedding": True,
                "workflow_type": "rag",
                "goal": request.goal,
                "options": options,
                "answers": request.answers
            }
        
        raise HTTPException(status_code=400, detail="Unknown workflow type")
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/proceed-chunking-embedding")
async def proceed_chunking_embedding(request: AIQuestionsRequest):
    try:
        print(">>> CHUNKING/EMBEDDING → TECH STACKS")
        
        from agents.ai.rag_tech_stack_fetcher import fetch_rag_tech_stacks
        tech_stacks = fetch_rag_tech_stacks(request.goal, request.answers)
        
        return {
            "show_tech_stacks": True,
            "workflow_type": "rag",
            "goal": request.goal,
            "tech_stacks": tech_stacks,
            "answers": request.answers
        }
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/proceed-tech-stack")
async def proceed_tech_stack(request: AIQuestionsRequest):
    try:
        workflow_type = request.answers.get("workflow_type")
        
        if workflow_type == "rag":
            print(">>> RAG TECH STACKS → PDF UPLOAD & PIPELINE")
            return {
                "show_pdf_upload": True,
                "workflow_type": "rag",
                "goal": request.goal,
                "answers": request.answers
            }
        else:
            print(f">>> {workflow_type.upper()} TECH STACKS → EXECUTION")
            result = agent.execute(request.goal, request.answers, workflow_type)
            return {
                "goal": request.goal,
                "workflow_type": workflow_type,
                "steps": result["steps"],
                "summary": result["summary"]
            }
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/execute-rag-with-pdfs")
async def execute_rag_with_pdfs(goal: str = Form(...), answers: str = Form(...), tech_stack: str = Form(...), files: list[UploadFile] = File(...)):
    try:
        print(f">>> RAG PDF UPLOAD → PIPELINE EXECUTION")
        
        answers_dict = json.loads(answers)
        tech_stack_dict = json.loads(tech_stack)
        
        pdf_contexts = []
        for file in files:
            if file.filename:
                file_content = await file.read()
                parsed_text = parse_document(file.filename, file_content)
                if parsed_text:
                    pdf_contexts.append(f"[{file.filename}]\n{parsed_text}")
        
        combined_pdf_context = "\n\n".join(pdf_contexts)
        
        answers_dict["pdf_context"] = combined_pdf_context
        answers_dict["selected_tech_stack"] = tech_stack_dict
        
        result = agent.execute(goal, answers_dict)
        
        return {
            "goal": goal,
            "is_rag_project": True,
            "pdf_count": len(files),
            "steps": result["steps"],
            "summary": result["summary"]
        }
        
    except Exception as e:
        print(f"Error: {e}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/health")
def health_check():
    return {"status": "healthy", "framework": "Google ADK"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
