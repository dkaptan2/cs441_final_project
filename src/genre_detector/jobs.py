from __future__ import annotations

import traceback
import uuid
from concurrent.futures import ThreadPoolExecutor

from .config import ARTIFACTS
from .storage import LOCK, now, read_json, write_json

_executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="genre-job")


def list_jobs() -> list[dict]:
    return sorted([read_json(path) for path in (ARTIFACTS / "jobs").glob("*.json")], key=lambda job: job["created_at"], reverse=True)


def mark_interrupted() -> None:
    for job in list_jobs():
        if job["status"] in ("queued", "running"):
            job.update(status="interrupted", message="The application stopped before this job finished. Cached features are retained.")
            write_json(ARTIFACTS / "jobs" / f"{job['id']}.json", job)


def submit(title, operation, **arguments) -> dict:
    with LOCK:
        if any(job["status"] in ("queued", "running") for job in list_jobs()):
            raise ValueError("A job is already running. Let it finish before starting another.")
        job = {"id": str(uuid.uuid4()), "title": title, "status": "queued", "progress": 0, "message": "Queued", "created_at": now(), "arguments": arguments}
        path = ARTIFACTS / "jobs" / f"{job['id']}.json"
        write_json(path, job)

    def progress(message, fraction):
        job.update(message=message, progress=round(float(fraction), 4))
        write_json(path, job)

    def work():
        job.update(status="running", started_at=now())
        write_json(path, job)
        try:
            result = operation(progress=progress, **arguments)
            job.update(status="completed", progress=1, message="Completed", result=result, completed_at=now())
        except Exception as error:
            job.update(status="failed", message=str(error), traceback=traceback.format_exc(), completed_at=now())
        write_json(path, job)

    _executor.submit(work)
    return job
