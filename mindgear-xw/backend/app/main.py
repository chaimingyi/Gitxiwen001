from __future__ import annotations

import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import report, session, source
from app.services.openai_client import get_model, get_openai_client


load_dotenv()


def build_app() -> FastAPI:
    app = FastAPI(title="MindGear XW API", version="0.1.0")

    origins = [
        origin.strip()
        for origin in os.getenv("MINDGEAR_ALLOWED_ORIGINS", "http://localhost:5173").split(",")
        if origin.strip()
    ]

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(source.router, prefix="/api/source", tags=["source"])
    app.include_router(session.router, prefix="/api/session", tags=["session"])
    app.include_router(report.router, prefix="/api/report", tags=["report"])

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "mindgear-xw"}

    @app.get("/api/health/openai")
    def openai_health() -> dict[str, str]:
        client = get_openai_client()
        if not client:
            return {"status": "error", "message": "OPENAI_API_KEY is missing."}

        try:
            response = client.chat.completions.create(
                model=get_model(),
                messages=[
                    {"role": "system", "content": "Return a two-word health check."},
                    {"role": "user", "content": "Say OK."},
                ],
                max_tokens=20,
                temperature=0,
            )
            return {
                "status": "ok",
                "model": get_model(),
                "message": response.choices[0].message.content or "",
            }
        except Exception as exc:
            return {
                "status": "error",
                "model": get_model(),
                "error_type": type(exc).__name__,
                "message": str(exc),
            }

    return app


app = build_app()
