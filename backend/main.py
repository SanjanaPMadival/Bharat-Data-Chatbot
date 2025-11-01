from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.auth_routes import router as auth_router
from routes.query_routes import router as query_router
from database import connect_to_mongodb

app = FastAPI(title="Bharat Data Insights API")

# Configure allowed origins for CORS
allowed_origins = [
    "http://localhost:5173",  # Frontend Vite default port
    "http://localhost:8080",  # Alternative port
    "http://localhost:8081",  # Current frontend port
]

# Configure CORS with more specific settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization", "Accept"],
    expose_headers=["Content-Length"],
    max_age=600,  # Cache preflight requests for 10 minutes
)

# Include routers with prefixes
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(query_router, prefix="/api/query", tags=["query"])

# MongoDB connection on startup
@app.on_event("startup")
async def startup_db_client():
    await connect_to_mongodb()

# Include routers
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(query_router, prefix="/api/query", tags=["query"])

@app.get("/")
async def root():
    return {"message": "Welcome to Bharat Data Insights API"}