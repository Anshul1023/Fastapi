from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import text
from slowapi.middleware import SlowAPIMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.db.session import get_db
from app.api.v1.auth import router as auth_router
from app.api.v1.posts import router as posts_router
from app.core.infra import limiter
from app.middleware.logging import RequestLoggingMiddleware
from app.core.errors import http_error_handler, validation_error_handler, unhandled_error_handler
from app.observability.metrics import install_metrics

app = FastAPI(title="FastAPI High-Performance API")


# rate-limiter
app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)

# request logging
app.add_middleware(RequestLoggingMiddleware)

# CORS
origins = ["http://localhost:3000", "http://127.0.0.1:3000"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# exception handlers
app.add_exception_handler(StarletteHTTPException, http_error_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)
app.add_exception_handler(Exception, unhandled_error_handler)

# v1 routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(posts_router, prefix="/api/v1")



install_metrics(app)

# health
@app.get("/health/live")
def live():
    return {"status": "ok"}

@app.get("/health/ready")
def ready(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}
