import json
from typing import List, Dict, Any
from datetime import datetime, timezone


class RAGPipeline:
    
    def __init__(self):
        self.context_store = []
        self.embeddings_cache = {}
    
    def add_step_context(self, step_name: str, step_data: Dict[str, Any], metadata: Dict = None):
        context_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "step_name": step_name,
            "data": step_data,
            "metadata": metadata or {},
            "summary": self._extract_summary(step_data)
        }
        self.context_store.append(context_entry)
        return context_entry
    
    def get_relevant_context(self, query: str = None, last_n: int = 3) -> str:
        if not self.context_store:
            return ""
        
        recent_steps = self.context_store[-last_n:]
        
        context_parts = ["PREVIOUS EXECUTION CONTEXT:\n"]
        for step in recent_steps:
            context_parts.append(f"[{step['step_name']}]")
            context_parts.append(f"{step['summary']}\n")
        
        return "\n".join(context_parts)
    
    def get_full_context(self) -> List[Dict]:
        """Get all stored context"""
        return self.context_store
    
    def _extract_summary(self, data: Dict) -> str:
        if isinstance(data, dict):
            summary_parts = []
            for key, value in list(data.items())[:3]:
                if isinstance(value, (str, int, float, bool)):
                    summary_parts.append(f"{key}: {str(value)[:200]}")
                elif isinstance(value, list) and value:
                    summary_parts.append(f"{key}: {len(value)} items")
            return " | ".join(summary_parts)
        return str(data)[:500]
    
    def clear(self):
        self.context_store = []
        self.embeddings_cache = {}
