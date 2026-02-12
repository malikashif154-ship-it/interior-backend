from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import tryon

app = FastAPI(title="Interior Redesign API", version="1.0.0")

# ✅ CRITICAL – Allow your mobile app to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],            # For development only – restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the router with /api prefix (matches your existing code)
app.include_router(tryon.router, prefix="/api")

# Health check endpoint (useful for testing)
@app.get("/")
async def root():
    return {"message": "Interior Redesign API is running", "status": "ok"}