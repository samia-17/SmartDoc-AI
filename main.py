from fastapi import FastAPI

from routes.documents import router as documents_router
from routes.ai import router as ai_router


app = FastAPI(
    title="SmartDoc AI",
    description="AI-powered Documents API",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


app.include_router(documents_router)
app.include_router(ai_router)