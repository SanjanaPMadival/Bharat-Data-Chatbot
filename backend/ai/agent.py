import asyncio
from typing import Dict
import re
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables at module level
root_dir = Path(__file__).resolve().parent.parent.parent
env_path = root_dir / '.env'
print(f"Agent loading .env from: {env_path}")
load_dotenv(env_path)

# Import after env vars are loaded
from .analysis_tool import DataAnalysisTool
from .gemini_model import GeminiAgent

# Shared instance of the DataAnalysisTool
analysis_tool_instance = None

def _is_small_talk(question: str) -> bool:
    """Identify if a question is small talk or a simple greeting."""
    q = question.lower().strip()
    small_talk_keywords = [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good evening",
        "how are you",
        "thanks",
        "thank you",
        "bye",
    ]
    if len(q) < 60 and any(kw in q for kw in small_talk_keywords):
        return True
    # Simple math or trivial questions treated as small talk
    trivial_patterns = [r"^what is \d+\+\d+", r"^what is \d+ - \d+", r"^what is 2\+2"]
    for p in trivial_patterns:
        if re.search(p, q):
            return True
    return False


async def get_ai_response(question: str, provider: str = None) -> Dict:
    """
    Entry point used by `routes/query_routes.py`.
    - For simple conversational queries, return a brief direct reply.
    - For complex, data-heavy queries, call the DataAnalysisTool.

    Returns a dict with keys: 'answer' (str) and optional 'sources' (list).
    """
    global analysis_tool_instance
    
    if analysis_tool_instance is None:
        print("Initializing DataAnalysisTool instance...")
        analysis_tool_instance = DataAnalysisTool()

    try:
        if _is_small_talk(question):
            # Use Gemini for casual conversation with personality
            if not analysis_tool_instance.gemini_agent:
                analysis_tool_instance.gemini_agent = GeminiAgent()
                
            prompt = f"""You are Samarth, a friendly AI assistant focused on Indian agriculture and climate data.
            Context: This is a casual conversation. Be friendly and conversational.
            If the user says hi or hello, introduce yourself warmly and mention you can help with agriculture and climate queries.
            If they say thanks or goodbye, respond warmly and invite them back for more agriculture/climate discussions.
            
            User message: {question}
            
            Respond naturally and briefly."""
            
            result = await analysis_tool_instance.gemini_agent.get_response(prompt)
        else:
            # For data-heavy questions, run the full analysis
            result = await analysis_tool_instance.run_analysis(question)
        
        return {
            "answer": result if isinstance(result, str) else str(result),
            "sources": []
        }
    except Exception as e:
        print(f"Error in get_ai_response: {e}")
        return {
            "answer": f"I apologize, but I encountered an error while processing your request. Error: {str(e)}",
            "sources": []
        }
