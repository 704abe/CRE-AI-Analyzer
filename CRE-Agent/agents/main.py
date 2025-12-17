from fastapi import FastAPI
from pydantic import BaseModel
from google.genai.types import Content, Part
from google.adk.runners import Runner
from google.adk.sessions.in_memory_session_service import InMemorySessionService
from google.adk.agents.run_config import RunConfig
from .agent import root_agent
import uuid

app = FastAPI()

class AgentRequest(BaseModel):
    prompt: str
    session_id: str = None  # Optional - to continue conversations

# Session service is required
session_service = InMemorySessionService()

runner = Runner(
    app_name="cre-ai-analyzer",
    agent=root_agent,
    session_service=session_service
)

run_config = RunConfig()

@app.get("/")
async def root():
    return {
        "message": "CRE AI Analyzer API",
        "endpoints": {
            "POST /invoke": "Send a prompt to the agent"
        }
    }

@app.post("/invoke")
async def run_agent_endpoint(request: AgentRequest):
    user_id = "user-1"
    
    # Use provided session_id or create new one
    session_id = request.session_id or str(uuid.uuid4())
    
    # Check if session exists, if not create it
    existing_session = await session_service.get_session(
        app_name="cre-ai-analyzer",
        user_id=user_id,
        session_id=session_id
    )
    
    if not existing_session:
        # Create new session with keyword arguments
        await session_service.create_session(
            app_name="cre-ai-analyzer",
            user_id=user_id,
            session_id=session_id
        )
    
    user_message = Content(role="user", parts=[Part(text=request.prompt)])
    
    final_text = ""
    
    try:
        async for event in runner.run_async(
            user_id=user_id,
            session_id=session_id,
            new_message=user_message,
            run_config=run_config,
        ):
            if event.is_final_response():
                if getattr(event, "content", None) and getattr(event.content, "parts", None):
                    final_text = "".join([getattr(p, "text", "") or "" for p in event.content.parts])
                else:
                    final_text = str(event)
                break
    except Exception as e:
        import traceback
        return {
            "error": str(e),
            "traceback": traceback.format_exc(),
            "session_id": session_id
        }
    
    return {
        "result": final_text,
        "session_id": session_id  # Return so client can continue conversation
    }