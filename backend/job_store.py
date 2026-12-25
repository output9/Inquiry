import threading
import uuid

_jobs = {}
_lock = threading.Lock()


def create_job(topic: str) -> str:
    job_id = str(uuid.uuid4())
    with _lock:
        _jobs[job_id] = {
            "job_id": job_id,
            "topic": topic,
            "status": "pending",   # pending, running, complete, error
            "stage": "queued",
            "round": None,
            "result": None,
            "notes": None,
            "error": None,
            "paper": None,
            "vector_store": None,
            "sources": None,
            "chat_session": None,
        }
    return job_id


def get_job(job_id: str):
    with _lock:
        return _jobs.get(job_id)


def update_job(job_id: str, **kwargs):
    with _lock:
        if job_id in _jobs:
            _jobs[job_id].update(kwargs)


def set_chat_session(job_id: str, session):
    with _lock:
        if job_id in _jobs:
            _jobs[job_id]["chat_session"] = session


def get_chat_session(job_id: str):
    job = get_job(job_id)
    return job["chat_session"] if job else None