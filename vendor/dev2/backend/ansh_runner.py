from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError

# DEV-2 imports (same package as yesterday)
from app.api.health import router as health_router
from app.api.v1.endpoints.users import router as users_router   # already has /api/v1
from app.api.v1.routers.auth import router as auth_router       # we mount this under /api/v1/auth

class ErrorResponse(BaseModel):
    error: str
    detail: str

app = FastAPI()
app.include_router(health_router)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.exception_handler(IntegrityError)
async def handle_integrity_error(request: Request, exc: IntegrityError):
    return JSONResponse(status_code=409, content=ErrorResponse(error="duplicate", detail="Email already exists").model_dump())

@app.exception_handler(HTTPException)
async def handle_http_exception(request: Request, exc: HTTPException):
    code = "not_found" if exc.status_code == 404 else "http_error"
    return JSONResponse(status_code=exc.status_code, content=ErrorResponse(error=code, detail=str(exc.detail)).model_dump())

@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content=ErrorResponse(error="validation_error", detail="Invalid request payload").model_dump())

# users router already has prefix="/api/v1"
app.include_router(users_router)

# auth exactly like yesterday: /api/v1/auth/login
app.include_router(auth_router, prefix="/api/v1/auth")
