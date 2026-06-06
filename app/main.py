from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import config
from app.routers import pages, translation, websocket


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(title="Llama 3 Translator Robot", version="1.0")

    # Static files for frontend assets (HTML, CSS, JS)
    app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")

    # Static files for generated audio (MP3)
    app.mount("/static/audios", StaticFiles(directory=config.AUDIO_DIR), name="audios")

    # Include API routers for different functionalities
    app.include_router(pages.router)
    app.include_router(translation.router)
    app.include_router(websocket.router)

    return app


app = create_app()
