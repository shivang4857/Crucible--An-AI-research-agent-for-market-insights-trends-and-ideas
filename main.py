import json

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from config import AGENT_COUNT
from graphs.workflow import run_validation, stream_validation

app = FastAPI(title="Crucible — 9-Agent Idea Validation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ValidationRequest(BaseModel):
    idea: str | None = Field(default=None, description="Business idea to validate")
    startup_idea: str | None = Field(default=None, description="Legacy request field")
    business_model: str = Field(default="B2B SaaS", description="B2B SaaS, D2C, Marketplace, or Other")

    def normalized_idea(self) -> str:
        value = self.idea or self.startup_idea
        if not value or not value.strip():
            raise ValueError("idea is required")
        return value.strip()


@app.get("/")
def read_root():
    return {"message": "Welcome to Crucible", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "ok", "agents": AGENT_COUNT}


@app.post("/validate")
async def validate(request: ValidationRequest):
    try:
        result = run_validation(request.normalized_idea(), request.business_model)
        return JSONResponse(status_code=200, content=result)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.post("/validate/stream")
async def validate_stream(request: ValidationRequest):
    async def event_stream():
        try:
            async for update in stream_validation(request.normalized_idea(), request.business_model):
                yield f"data: {json.dumps(update, default=str)}\n\n"
            yield "event: done\ndata: {}\n\n"
        except Exception as exc:
            yield f"event: error\ndata: {json.dumps({'detail': str(exc)})}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
