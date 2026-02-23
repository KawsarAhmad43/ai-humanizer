from fastapi import FastAPI
from fastapi.responses import HTMLResponse, FileResponse
from app.configs.config import settings
from api.routes import router as api_router
from app.lifecycle import lifespan
from infrastructure.logging import logger
import os

# Initialize App with lifespan
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)

# Include Routes
app.include_router(api_router, prefix=settings.API_PREFIX)

@app.get("/", response_class=HTMLResponse)
async def get_index():
    """Serves the frontend template."""
    html_path = os.path.join(os.path.dirname(__file__), "code.html")
    return FileResponse(html_path)

@app.get("/health")
def health_check():
    return {"status": "ok", "version": settings.APP_VERSION}

if __name__ == "__main__":
    import uvicorn
    # Note: Use port 7000 as per docker-compose
    uvicorn.run(app, host="0.0.0.0", port=7000)
