from fastapi import FastAPI
from sqlalchemy import text

from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from app.routers.auth import router as auth_router, limiter
from app.database import engine


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

app = FastAPI(
    title="Campus Life Tracker API",
    description="Backend API for managing student campus life.",
    version="1.0.0"
)


# ==========================================
# RATE LIMITING
# ==========================================

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


# ==========================================
# ROUTERS
# ==========================================

app.include_router(auth_router)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Campus Life Tracker API is running!",
        "status": "success",
        "documentation": "/docs"
    }


# ==========================================
# DATABASE CONNECTION TEST
# ==========================================

@app.get("/test-db")
def test_database():

    try:

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "Database connection successful!"
        }

    except Exception:

        return {
            "status": "error",
            "message": "Database connection failed."
        }