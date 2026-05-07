"""
Development plans service entrypoint for FastAPI and AWS Lambda.
"""

import logging

from fastapi import FastAPI
from mangum import Mangum

from routes import router

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

app = FastAPI(title="Development Service")
app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


handler = Mangum(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
