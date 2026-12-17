from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.routes import auth, days, reasons, tickets
from app.services.errors import ServiceError
from app.services.queue import IllegalTransition

app = FastAPI(title="DZ-MedQueue API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip().rstrip("/") for o in settings.cors_origins.split(",")],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.exception_handler(ServiceError)
def service_error(_: Request, error: ServiceError):
    return JSONResponse({"detail": str(error)}, status_code=error.status_code)


@app.exception_handler(IllegalTransition)
def illegal_transition(_: Request, error: IllegalTransition):
    return JSONResponse({"detail": str(error)}, status_code=409)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}


for module in (auth, days, tickets, reasons):
    app.include_router(module.router)
