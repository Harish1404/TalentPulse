import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers from sub-services
from auth.routes import router as auth_router
from analytics.routes import router as analytics_router
from employees.routes import router as employees_router
from performance.routes import router as performance_router
from competencies.routes import router as competencies_router
from training.routes import router as training_router
from development.routes import router as development_router

app = FastAPI(title="TalentPulse Unified API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers with prefixes
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(analytics_router, prefix="/api/analytics", tags=["analytics"])
app.include_router(employees_router, prefix="/api/employees", tags=["employees"])
app.include_router(performance_router, prefix="/api/performance", tags=["performance"])
app.include_router(competencies_router, prefix="/api/competencies", tags=["competencies"])
app.include_router(training_router, prefix="/api/training", tags=["training"])
app.include_router(development_router, prefix="/api/development", tags=["development"])

@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
