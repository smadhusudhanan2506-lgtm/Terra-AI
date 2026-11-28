"""
Vercel Serverless Function entrypoint for TERRA AI FastAPI backend.
"""

import sys
import traceback
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from api._main import app  # noqa: E402, F401
except Exception as exc:
    from fastapi import FastAPI
    from fastapi.responses import JSONResponse

    err_trace = traceback.format_exc()
    app = FastAPI(title="TERRA AI Fallback")

    @app.api_route("/{full_path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
    def startup_error(full_path: str = ""):
        return JSONResponse(
            status_code=500,
            content={"error": str(exc), "traceback": err_trace},
        )
