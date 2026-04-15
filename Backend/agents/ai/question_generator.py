"""Generate intelligent questions for AI projects"""

import json
import re
from llm_client import call_llm


def generate_questions_for_user(goal: str) -> dict:
    """Generate questions for user to answer"""
    
    return {
        "questions": [
            {
                "id": 1,
                "question": "What is your main aim and motivation for building this AI project?",
                "type": "textarea",
                "why_asking": "Understanding your goals helps us tailor the solution to your needs"
            },
            {
                "id": 2,
                "question": "What kind of input will your AI system receive?",
                "type": "textarea",
                "placeholder": "Describe the input data type, format, and source (e.g., text from users, images, audio files, CSV data, etc.)",
                "why_asking": "Input type determines the architecture and model selection"
            },
            {
                "id": 3,
                "question": "What output or result do you expect from the AI?",
                "type": "textarea",
                "placeholder": "Describe what the AI should produce (e.g., predictions, classifications, generated text, recommendations, etc.)",
                "why_asking": "Expected output shapes the model design and evaluation metrics"
            },
            {
                "id": 4,
                "question": "What is your technical expertise level?",
                "type": "select",
                "options": ["Beginner", "Intermediate", "Advanced", "Expert"],
                "why_asking": "This helps us recommend appropriate tools and complexity"
            },
            {
                "id": 5,
                "question": "What is your estimated budget range?",
                "type": "select",
                "options": ["Under $1,000", "$1,000 - $5,000", "$5,000 - $20,000", "$20,000+", "Not sure yet"],
                "why_asking": "Budget determines infrastructure and resource recommendations"
            },
            {
                "id": 6,
                "question": "What is your expected timeline?",
                "type": "select",
                "options": ["1-2 months", "3-6 months", "6-12 months", "12+ months", "Flexible"],
                "why_asking": "Timeline affects project scope and phasing"
            },
            {
                "id": 7,
                "question": "Where do you plan to deploy this AI system?",
                "type": "select",
                "options": ["Cloud (AWS/GCP/Azure)", "Local server", "Edge devices", "Mobile app", "Not sure yet"],
                "why_asking": "Deployment target influences architecture and optimization strategies"
            }
        ]
    }

