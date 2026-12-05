# src/backend/ui_routes.py
from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

templates = Jinja2Templates(directory="src/backend/templates")

ui_router = APIRouter(tags=["UI"])

@ui_router.get("/", summary="Dashboard principal")
async def dashboard(request: Request):
    """Renderiza la página principal del dashboard"""
    # ✅ CORRECTO: usar context= como argumento nombrado
    return templates.TemplateResponse(request={"request": request}, name = "index.html")

@ui_router.get("/upload", summary="Página de carga de CVs")
async def upload_page(request: Request):
    """Renderiza la página de carga de CVs"""
    return templates.TemplateResponse(request={"request": request}, name = "upload.html")

@ui_router.get("/candidates/{email}", summary="Detalle de candidato")
async def candidate_detail(request: Request, email: str):
    """Renderiza la página de detalle de un candidato específico"""
    return templates.TemplateResponse(
        request={"request": request, "email": email},
        name="candidate_detail.html"
    )