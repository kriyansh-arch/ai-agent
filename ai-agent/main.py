"""
AI Agent: Gemini-powered chat with WhatsApp & Discord and daily scheduled messages.
Run 24/7 on a cloud server so messages send even when your PC is off.
"""
import logging
from contextlib import asynccontextmanager

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from config import GEMINI_MODELS
from gemini_client import chat as gemini_chat, get_model, set_model, get_available_models
from discord_client import send_message_sync as discord_send
from whatsapp_client import send_message as whatsapp_send
from scheduler import start_scheduler, stop_scheduler
from scheduler_store import get_all, add, remove, toggle as schedule_toggle
from chats_store import get_all as get_chats, get_one as get_chat, create as create_chat, update as update_chat, append_messages, delete as delete_chat
from gems_store import get_all as get_gems, get_one as get_gem, create as create_gem, update as update_gem, delete as delete_gem

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(
    title="AI Agent",
    description="Gemini AI + WhatsApp & Discord + daily scheduled messages",
    lifespan=lifespan,
)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


# --- Request/response models ---
class ChatRequest(BaseModel):
    message: str
    system_instruction: str = ""
    chat_id: str = ""
    gem_id: str = ""


class SendRequest(BaseModel):
    to: str  # Discord user ID or WhatsApp number
    message: str


class ScheduleRequest(BaseModel):
    platform: str  # "discord" | "whatsapp"
    target: str
    time_utc: str  # "HH:MM"
    message_template: str = ""
    use_ai: bool = True


class ModelRequest(BaseModel):
    model: str


class ChatCreate(BaseModel):
    name: str = "New chat"
    gem_id: str = ""


class ChatUpdate(BaseModel):
    name: str | None = None
    gem_id: str | None = None


class GemCreate(BaseModel):
    name: str
    system_instruction: str


class GemUpdate(BaseModel):
    name: str | None = None
    system_instruction: str | None = None


# --- Routes ---
@app.get("/")
def root():
    """Serve the chat UI (index.html)."""
    index_path = Path(__file__).parent / "index.html"
    if index_path.exists():
        return FileResponse(index_path, media_type="text/html")
    return {"app": "AI Agent", "docs": "/docs"}


@app.post("/chat", response_model=dict)
def post_chat(req: ChatRequest):
    """Send a message to the AI. Optionally use chat_id (for history) and gem_id (for system instruction)."""
    system = req.system_instruction
    history = None
    chat_id = req.chat_id or None
    if req.gem_id:
        gem = get_gem(req.gem_id)
        if gem:
            system = gem.get("systemInstruction", system)
    if chat_id:
        ch = get_chat(chat_id)
        if ch:
            history = ch.get("messages", [])
    reply = gemini_chat(req.message, system_instruction=system, history=history)
    if chat_id and get_chat(chat_id):
        append_messages(chat_id, req.message, reply)
    return {"reply": reply, "model": get_model(), "chat_id": chat_id}


@app.get("/chats")
def list_chats():
    return {"chats": get_chats()}


@app.post("/chats")
def create_chat_route(body: ChatCreate):
    chat = create_chat(name=body.name, gem_id=body.gem_id)
    return {"chat": chat}


@app.get("/chats/{chat_id}")
def get_chat_route(chat_id: str):
    ch = get_chat(chat_id)
    if not ch:
        raise HTTPException(404, "Chat not found")
    return {"chat": ch}


@app.patch("/chats/{chat_id}")
def patch_chat_route(chat_id: str, body: ChatUpdate):
    if not update_chat(chat_id, name=body.name, gem_id=body.gem_id):
        raise HTTPException(404, "Chat not found")
    return {"chat": get_chat(chat_id)}


@app.delete("/chats/{chat_id}")
def delete_chat_route(chat_id: str):
    if not delete_chat(chat_id):
        raise HTTPException(404, "Chat not found")
    return {"status": "deleted"}


@app.get("/gems")
def list_gems():
    return {"gems": get_gems()}


@app.post("/gems")
def create_gem_route(body: GemCreate):
    gem = create_gem(name=body.name, system_instruction=body.system_instruction)
    return {"gem": gem}


@app.get("/gems/{gem_id}")
def get_gem_route(gem_id: str):
    g = get_gem(gem_id)
    if not g:
        raise HTTPException(404, "Gem not found")
    return {"gem": g}


@app.patch("/gems/{gem_id}")
def patch_gem_route(gem_id: str, body: GemUpdate):
    if not update_gem(gem_id, name=body.name, system_instruction=body.system_instruction):
        raise HTTPException(404, "Gem not found")
    return {"gem": get_gem(gem_id)}


@app.delete("/gems/{gem_id}")
def delete_gem_route(gem_id: str):
    if not delete_gem(gem_id):
        raise HTTPException(404, "Gem not found")
    return {"status": "deleted"}


@app.get("/models")
def list_models():
    """List available Gemini models."""
    return {"models": get_available_models(), "current": get_model()}


@app.post("/model")
def set_current_model(req: ModelRequest):
    """Switch the active Gemini model (e.g. gemini-2.5-pro, gemini-2.5-flash)."""
    if set_model(req.model):
        return {"current": get_model()}
    raise HTTPException(400, f"Unknown model. Choose from: {get_available_models()}")


@app.post("/send/discord")
def send_discord(req: SendRequest):
    """Send a DM to a Discord user by their user ID."""
    result = discord_send(req.to, req.message)
    if result != "OK":
        raise HTTPException(400, result)
    return {"status": "sent"}


@app.post("/send/whatsapp")
def send_whatsapp(req: SendRequest):
    """Send a WhatsApp message (to = phone in E.164, e.g. +1234567890)."""
    result = whatsapp_send(req.to, req.message)
    if result != "OK":
        raise HTTPException(400, result)
    return {"status": "sent"}


@app.get("/schedules")
def list_schedules():
    """List all scheduled daily messages."""
    return {"schedules": get_all()}


@app.post("/schedules")
def create_schedule(req: ScheduleRequest):
    """Add a daily message at time_utc (HH:MM in UTC)."""
    if req.platform not in ("discord", "whatsapp"):
        raise HTTPException(400, "platform must be 'discord' or 'whatsapp'")
    # Basic time check
    parts = req.time_utc.split(":")
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        raise HTTPException(400, "time_utc must be HH:MM (e.g. 14:30)")
    entry = add(req.platform, req.target, req.time_utc, req.message_template, req.use_ai)
    return {"schedule": entry}


@app.delete("/schedules/{schedule_id}")
def delete_schedule(schedule_id: str):
    if not remove(schedule_id):
        raise HTTPException(404, "Schedule not found")
    return {"status": "deleted"}


class SchedulePatch(BaseModel):
    enabled: bool = True


@app.patch("/schedules/{schedule_id}")
def patch_schedule(schedule_id: str, body: SchedulePatch):
    if not schedule_toggle(schedule_id, body.enabled):
        raise HTTPException(404, "Schedule not found")
    return {"status": "updated", "enabled": body.enabled}


if __name__ == "__main__":
    import uvicorn
    from config import HOST, PORT
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
