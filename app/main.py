import logging
import os
import time
import uuid

from fastapi import FastAPI, HTTPException, Request

from app.core.config import check_runtime_readiness
from app.core.logging_config import setup_logging
from app.schemas import (
    AskRequest,
    AskResponse,
    UploadPdfRequest,
    UploadPdfResponse,
    UploadTextRequest,
    UploadTextResponse,
)

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI(title="RAG Knowledge Base Engineering")


@app.middleware("http")
async def log_request(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    start_time = time.perf_counter()
    response = await call_next(request)
    duration_ms = int((time.perf_counter() - start_time) * 1000)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request completed, request_id=%s, method=%s, path=%s, status_code=%s, duration_ms=%s",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )
    return response


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/ready")
def ready():
    result = check_runtime_readiness()
    if not result["ready"]:
        raise HTTPException(status_code=503, detail=result)
    return result


@app.post("/upload_text", response_model=UploadTextResponse)
def upload_text(req: UploadTextRequest):
    if not req.filename.strip():
        raise HTTPException(status_code=400, detail="filename cannot be empty")
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="text cannot be empty")

    try:
        from app.services.knowledge_base import KnowledgeBaseService

        service = KnowledgeBaseService()
        result = service.upload_text(
            req.text,
            req.filename,
            strategy=req.strategy,
        )
        logger.info("upload text success, filename=%s", req.filename)
        return {
            "message": result["message"],
            "filename": req.filename,
            "chunks": result["chunks"],
            "status": result["status"],
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("upload text failed, filename=%s", req.filename)
        raise HTTPException(status_code=500, detail="upload text failed") from exc


@app.post("/upload_pdf", response_model=UploadPdfResponse)
def upload_pdf(req: UploadPdfRequest):
    if not req.file_path.strip():
        raise HTTPException(status_code=400, detail="file_path cannot be empty")
    if not os.path.exists(req.file_path):
        raise HTTPException(status_code=400, detail="file_path does not exist")

    try:
        from app.services.knowledge_base import KnowledgeBaseService

        service = KnowledgeBaseService()
        result = service.upload_pdf(req.file_path)
        logger.info("upload pdf success, file_path=%s", req.file_path)
        return {
            "message": result["message"],
            "file_path": req.file_path,
            "chunks": result["chunks"],
            "status": result["status"],
        }
    except Exception as exc:
        logger.exception("upload pdf failed, file_path=%s", req.file_path)
        raise HTTPException(status_code=500, detail="upload pdf failed") from exc


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="query cannot be empty")

    try:
        from app.services.rag_query import KnowledgeQueryService

        service = KnowledgeQueryService()
        result = service.ask(req.query, top_k=req.top_k, max_score=req.max_score)
        logger.info(
            "ask success, query=%s, top_k=%s, max_score=%s",
            req.query,
            req.top_k,
            req.max_score,
        )
        return {
            "answer": result["answer"],
            "sources": result["sources"],
        }
    except Exception as exc:
        logger.exception("ask failed, query=%s", req.query)
        raise HTTPException(status_code=500, detail="ask failed") from exc
