import asyncio
import json

from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.job_store import create_job, get_job, set_chat_session, get_chat_session
from backend.pipeline import run_pipeline
from backend.agents.chat_agent import ChatSession

router = APIRouter()


class StartRequest(BaseModel):
    topic: str


class ChatRequest(BaseModel):
    message: str


@router.post("/research/start")
def start_research(req: StartRequest, background_tasks: BackgroundTasks):
    job_id = create_job(req.topic)
    background_tasks.add_task(run_pipeline, job_id, req.topic)
    return {"job_id": job_id}


@router.get("/research/{job_id}/stream")
async def stream_progress(job_id: str):
    async def event_generator():
        last_sent = None
        while True:
            job = get_job(job_id)
            if job is None:
                yield f"data: {json.dumps({'stage': 'error', 'message': 'job not found'})}\n\n"
                return

            current = {"stage": job["stage"], "round": job.get("round"), "status": job["status"]}
            if current != last_sent:
                yield f"data: {json.dumps(current)}\n\n"
                last_sent = current

            if job["status"] in ("complete", "error"):
                return

            await asyncio.sleep(1)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/research/{job_id}/result")
def get_result(job_id: str):
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job["status"] == "error":
        raise HTTPException(status_code=500, detail=job.get("error", "Unknown error"))
    if job["status"] != "complete":
        return {"status": job["status"], "stage": job["stage"]}
    return job["result"]


@router.get("/research/{job_id}/notes")
def get_notes(job_id: str):
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job["status"] != "complete":
        raise HTTPException(status_code=409, detail="Job not yet complete")
    return job["notes"]


@router.post("/research/{job_id}/chat")
def chat(job_id: str, req: ChatRequest):
    job = get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found")
    if job["status"] != "complete":
        raise HTTPException(status_code=409, detail="Job not yet complete")

    session = get_chat_session(job_id)
    if session is None:
        session = ChatSession(job["paper"], job["vector_store"], job["sources"])
        set_chat_session(job_id, session)

    answer = session.ask(req.message)
    return {"answer": answer}