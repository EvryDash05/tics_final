# src/backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from .routes import router as api_router
from .ui_routes import ui_router

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Crear aplicación FastAPI
app = FastAPI(
    title="AutoSelect HR",
    description="Sistema de reclutamiento automatizado con RPA e IA Generativa",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS (ahora es opcional, pero lo dejamos por si acaso)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Incluir routers
app.include_router(api_router)  # Rutas de API: /api/v1/...
app.include_router(ui_router)   # Rutas de UI: /, /upload, etc.

# ==========================================
# EVENTOS DE INICIO Y CIERRE
# ==========================================

@app.on_event("startup")
async def startup_event():
    """Eventos que se ejecutan al iniciar la aplicación"""
    logger.info("🚀 Iniciando AutoSelect HR...")
    logger.info("📊 API Documentation: /docs")
    logger.info("🎨 UI Dashboard: http://localhost:8000/")
    logger.info("📤 Upload Page: http://localhost:8000/upload")

@app.on_event("shutdown")
async def shutdown_event():
    """Eventos que se ejecutan al cerrar la aplicación"""
    logger.info("🛑 Cerrando AutoSelect HR...")

# ==========================================
# ENDPOINT RAÍZ (REDIRECT A UI)
# ==========================================

@app.get("/api", tags=["root"])
async def api_root():
    """Endpoint raíz de la API"""
    return {
        "message": "AutoSelect HR API",
        "ui": "http://localhost:8000/",
        "docs": "/docs",
        "health": "/api/v1/health",
        "version": "1.0.0"
    }

# ==========================================
# EJECUCIÓN DIRECTA
# ==========================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )