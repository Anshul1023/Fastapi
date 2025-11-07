from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import traceback

def http_error_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(status_code=exc.status_code, content={
        "code": exc.status_code,
        "message": exc.detail if isinstance(exc.detail, str) else "HTTP error",
    })

def validation_error_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={
        "code": 422,
        "message": "Validation failed",
        "errors": exc.errors(),
    })

def unhandled_error_handler(request: Request, exc: Exception):
    print("Unhandled exception:", traceback.format_exc())
    return JSONResponse(status_code=500, content={"code": 500, "message": "Internal server error"})
