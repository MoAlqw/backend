from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
from app.db.init import init_db

from app.api.inspections import router as inspections_router

init_db()

logger = logging.getLogger(__name__)

app = FastAPI(title="MyCar Backend")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def all_exception_handler(request: Request, exc: Exception):
    logger.error("Unhandled exception", exc_info=exc)

    return JSONResponse(
        status_code=500,
        content={"error": "internal_server_error"}
    )


app.mount("/media", StaticFiles(directory="media"), name="media")


app.include_router(inspections_router, prefix="/api/v1")
