
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from agent import Agent
from db import get_schema_snapshot

load_dotenv()
app = FastAPI(title="AI MySQL Agent API", version="1.0.0")
origins = os.getenv("CORS_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
agent = Agent()

class TaskRequest(BaseModel):
    prompt: str
    export: str | None = None

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.get("/schema")
def schema():
    return get_schema_snapshot()

@app.post("/propose")
def propose(req: TaskRequest):
    schema = get_schema_snapshot()
    proposal = agent.propose(req.prompt, schema)
    plan = agent.plan(req.prompt, proposal)
    return {"proposal": proposal, "plan": plan}

@app.post("/run")
def run(req: TaskRequest):
    payload = agent.run_task(req.prompt, export=req.export)
    if isinstance(payload.get("result"), list):
        payload["result"] = [list(r) if not isinstance(r, list) else r for r in payload["result"]]
    return payload
