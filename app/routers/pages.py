import os

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app import config
from app.utils.network import get_local_ip

router = APIRouter(tags=["pages"])


def _load_html(file_name: str) -> str:
    """Load an HTML file from the templates directory and return its content as a string."""
    path = os.path.join(config.TEMPLATES_DIR, file_name)
    if not os.path.exists(path):
        return f"Erro: Arquivo {file_name} não encontrado."
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
    return content.replace("{{IP_DINAMICO}}", get_local_ip())


@router.get("/", response_class=HTMLResponse)
async def home():
    return _load_html("static/index.html")


@router.get("/mobile", response_class=HTMLResponse)
async def mobile():
    return _load_html("static/mobile.html")
