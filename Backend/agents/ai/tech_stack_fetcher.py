import json
import re
import requests
from llm_client import call_llm


def _fetch_npm_package_info(package_name: str) -> dict:
    """Fetch latest version from npm registry"""
    try:
        response = requests.get(f"https://registry.npmjs.org/{package_name}", timeout=5)
        if response.status_code == 200:
            data = response.json()
            latest_version = data.get('dist-tags', {}).get('latest', 'N/A')
            return {
                "name": package_name,
                "version": latest_version,
                "downloads": "N/A"  
            }
    except requests.RequestException as e:
        print(f"Warning: Failed to fetch npm package {package_name}: {e}")
    except ValueError as e:
        print(f"Warning: Invalid JSON response for npm package {package_name}: {e}")
    return {"name": package_name, "version": "N/A", "downloads": "N/A"}


def _fetch_pypi_package_info(package_name: str) -> dict:
    """Fetch latest version from PyPI"""
    try:
        response = requests.get(f"https://pypi.org/pypi/{package_name}/json", timeout=5)
        if response.status_code == 200:
            data = response.json()
            latest_version = data.get('info', {}).get('version', 'N/A')
            return {
                "name": package_name,
                "version": latest_version
            }
    except requests.RequestException as e:
        print(f"Warning: Failed to fetch PyPI package {package_name}: {e}")
    except ValueError as e:
        print(f"Warning: Invalid JSON response for PyPI package {package_name}: {e}")
    return {"name": package_name, "version": "N/A"}


def _fetch_real_tech_versions(project_type: str) -> str:
    """Fetch real-time versions of relevant packages based on project type"""

    is_website = any(kw in project_type.lower() for kw in ['website', 'web', 'frontend'])

    if is_website:
        npm_packages = ["react", "next", "vue", "vite", "tailwindcss", "typescript"]
        pypi_packages = ["django", "fastapi", "flask", "sqlalchemy", "alembic"]
    else:
        npm_packages = ["langchain", "@langchain/core", "ai", "@pinecone-database/pinecone", "openai", "@anthropic-ai/sdk"]
        pypi_packages = ["langchain", "llama-index", "openai", "anthropic", "chromadb", "transformers", "sentence-transformers"]

    tech_data = "\n\nREAL-TIME PACKAGE VERSIONS (fetched from npm/PyPI):\n"

    tech_data += "\nJavaScript/TypeScript Packages:\n"
    npm_results = []
    for pkg in npm_packages[:4]:
        info = _fetch_npm_package_info(pkg)
        npm_results.append(f"- {info['name']}: v{info['version']}")
    tech_data += "\n".join(npm_results) + "\n"

    tech_data += "\nPython Packages:\n"
    pypi_results = []
    for pkg in pypi_packages[:5]:
        info = _fetch_pypi_package_info(pkg)
        pypi_results.append(f"- {info['name']}: v{info['version']}")
    tech_data += "\n".join(pypi_results) + "\n"

    return tech_data


def fetch_latest_tech_stacks(goal: str, user_answers: dict = None) -> dict:
    """Fetch and analyze latest tech stacks based on project type"""

    project_type = _extract_project_type(goal)
    tech_level = user_answers.get("What is your technical expertise level?", "Intermediate") if user_answers else "Intermediate"
    budget = user_answers.get("What is your estimated budget?", "Not sure yet") if user_answers else "Not sure yet"
    timeline = user_answers.get("What is your expected timeline?", "Flexible") if user_answers else "Flexible"

    real_versions = _fetch_real_tech_versions(project_type)
    is_website = any(kw in project_type.lower() for kw in ['website', 'web', 'frontend'])

    if is_website:
        stack_examples = "'React + Next.js Stack', 'Vue + Nuxt Stack', 'Django Full-Stack'"
        tech_focus = "frontend framework, backend framework, database, hosting, and CSS solution"
        tech_list = "React, Next.js, Vue, Nuxt, Angular, Svelte, Django, FastAPI, Node.js, PostgreSQL, MongoDB, Tailwind CSS, Vercel, Netlify, AWS Amplify"
    else:
        stack_examples = "'Modern LLM Stack', 'Production ML Pipeline', 'Open Source AI Stack'"
        tech_focus = "LLM framework, vector database, orchestration, deployment, and monitoring"
        tech_list = "LangChain, LlamaIndex, Pinecone, Weaviate, Chroma, OpenAI API, Anthropic Claude, Google Gemini, Hugging Face, Modal, Replicate"

    prompt = f"""
You are a tech stack expert for {project_type} projects.

Project: {goal}
Project Type: {project_type}
User Level: {tech_level}
Budget: {budget}
Timeline: {timeline}
{real_versions}

Provide the LATEST and MOST RECOMMENDED tech stacks for this project.
USE THE REAL-TIME VERSIONS PROVIDED ABOVE when specifying package versions.

Return ONLY valid JSON:

{{
  "recommended_stacks": [
    {{
      "stack_name": "Stack name (e.g., {stack_examples})",
      "use_case": "When to use this stack",
      "is_recommended": true or false,
      "recommendation_reason": "Why this is recommended for this specific project",
      "technologies": {{
        "primary": {{"name": "main technology", "version": "latest version", "why": "reason"}},
        "secondary": {{"name": "supporting tech", "version": "version", "why": "reason"}},
        "database": {{"name": "database", "version": "version", "why": "reason"}},
        "deployment": {{"name": "platform", "version": "version", "why": "reason"}},
        "tooling": {{"name": "dev tools", "version": "version", "why": "reason"}}
      }},
      "pros": ["pro 1", "pro 2"],
      "cons": ["con 1", "con 2"],
      "estimated_cost": "cost range",
      "learning_curve": "Easy/Medium/Hard",
      "popularity_2024": "High/Medium/Low"
    }}
  ],
  "trending_technologies": [
    {{
      "name": "technology name",
      "category": "category",
      "release_date": "2024-XX",
      "why_trending": "reason",
      "github_stars": "approximate count",
      "use_cases": ["use case 1", "use case 2"]
    }}
  ]
}}

Provide exactly 3 stacks focused on {tech_focus}.
Mark ONLY ONE as is_recommended: true.
Focus on: {tech_list}.
"""

    try:
        response = call_llm(prompt, temperature=0.4, max_tokens=4000)
        response = response.replace('```json', '').replace('```', '').strip()
        match = re.search(r'\{.*\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
        else:
            return {"error": "No JSON found in response"}
    except json.JSONDecodeError as e:
        return {"error": f"Failed to parse tech stacks response: {str(e)}"}
    except Exception as e:
        return {"error": f"Failed to fetch tech stacks: {str(e)}"}


def _extract_project_type(goal: str) -> str:
    """Extract project type from goal"""
    goal_lower = goal.lower()

    if any(kw in goal_lower for kw in ['website', 'web app', 'landing page', 'web development', 'frontend', 'react', 'vue', 'angular']):
        return "Website/Web App"
    elif any(kw in goal_lower for kw in ['chatbot', 'chat', 'conversational']):
        return "Chatbot/Conversational AI"
    elif any(kw in goal_lower for kw in ['rag', 'retrieval', 'document', 'knowledge']):
        return "RAG/Knowledge Base"
    elif any(kw in goal_lower for kw in ['image', 'vision', 'computer vision']):
        return "Computer Vision"
    elif any(kw in goal_lower for kw in ['nlp', 'text', 'language']):
        return "NLP/Text Processing"
    elif any(kw in goal_lower for kw in ['recommendation', 'recommender']):
        return "Recommendation System"
    elif any(kw in goal_lower for kw in ['agent', 'autonomous']):
        return "AI Agent/Autonomous System"
    else:
        return "General AI/ML"
