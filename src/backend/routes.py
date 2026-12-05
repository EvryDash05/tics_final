# src/backend/routes.py
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Query
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import tempfile
import logging

from .models import (
    CandidateDataInput,
    CandidateEvaluation,
    CandidateRecord,
    CandidateStatus,
    AnalysisResponse,
    BatchAnalysisResponse,
    ErrorResponse,
)
from .services import recruitment_service
from .email_service import send_rejection_email

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["reclutamiento"])

# ==========================================
# ENDPOINTS DE ANÁLISIS DE CVs
# ==========================================

@router.post(
    "/analyze-cv",
    response_model=AnalysisResponse,
    summary="Analizar un único CV",
    description="Procesa un archivo CV (PDF/DOCX), extrae datos con RPA, evalúa con IA y retorna el resultado."
)
async def analyze_single_cv(
    file: UploadFile = File(..., description="Archivo CV en formato PDF o DOCX")
):
    """
    Endpoint para analizar un único CV.
    
    - **file**: Archivo CV (PDF o DOCX)
    - Retorna: Análisis completo con score, feedback y correo generado
    """
    try:
        # Validar extensión del archivo
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in ['.pdf', '.docx']:
            raise HTTPException(
                status_code=400,
                detail=f"Formato no soportado: {file_ext}. Solo se aceptan PDF y DOCX."
            )
        
        # Guardar archivo temporalmente
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        try:
            # Procesar y evaluar
            result = recruitment_service.process_and_evaluate_single_cv(
                tmp_path, 
                original_filename=file.filename
            )
            return result
        finally:
            # Limpiar archivo temporal
            os.unlink(tmp_path)
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en analyze_single_cv: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post(
    "/analyze-batch",
    response_model=BatchAnalysisResponse,
    summary="Analizar múltiples CVs",
    description="Procesa todos los CVs en una carpeta, extrae datos con RPA, evalúa con IA y retorna resultados batch."
)
async def analyze_batch_cvs(
    folder_path: str = Form(..., description="Ruta a la carpeta con CVs")
):
    """
    Endpoint para analizar múltiples CVs desde una carpeta.
    
    - **folder_path**: Ruta absoluta o relativa a la carpeta con CVs
    - Retorna: Resultados batch con estadísticas
    """
    try:
        # Validar que la carpeta existe
        if not os.path.exists(folder_path):
            raise HTTPException(
                status_code=404,
                detail=f"Carpeta no encontrada: {folder_path}"
            )
        
        # Procesar batch
        result = recruitment_service.process_and_evaluate_batch(folder_path)
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en analyze_batch_cvs: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# ENDPOINTS DE CONSULTA DE CANDIDATOS
# ==========================================

@router.get(
    "/candidates",
    response_model=List[CandidateRecord],
    summary="Obtener todos los candidatos",
    description="Retorna lista de todos los candidatos evaluados, ordenados por score descendente."
)
async def get_all_candidates():
    """Obtiene todos los candidatos de la base de datos"""
    try:
        candidates = recruitment_service.get_all_candidates()
        return candidates
    except Exception as e:
        logger.error(f"Error en get_all_candidates: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get(
    "/candidates/status/{status}",
    response_model=List[CandidateRecord],
    summary="Filtrar candidatos por estado",
    description="Retorna candidatos filtrados por estado (Entrevista o Rechazo)."
)
async def get_candidates_by_status(status: CandidateStatus):
    """Filtra candidatos por estado"""
    try:
        candidates = recruitment_service.get_candidates_by_status(status)
        return candidates
    except Exception as e:
        logger.error(f"Error en get_candidates_by_status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get(
    "/statistics",
    summary="Obtener estadísticas",
    description="Retorna estadísticas generales del proceso de reclutamiento."
)
async def get_statistics():
    """Obtiene estadísticas de candidatos"""
    try:
        stats = recruitment_service.get_statistics()
        return stats
    except Exception as e:
        logger.error(f"Error en get_statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# ENDPOINTS DE ADMINISTRACIÓN
# ==========================================

@router.delete(
    "/candidates/{email}",
    summary="Eliminar candidato",
    description="Elimina un candidato de la base de datos por email."
)
async def delete_candidate(email: str):
    """Elimina un candidato por email"""
    try:
        success = recruitment_service.delete_candidate(email)
        if not success:
            raise HTTPException(
                status_code=404,
                detail=f"Candidato con email {email} no encontrado"
            )
        return {"message": f"Candidato {email} eliminado exitosamente"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en delete_candidate: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post(
    "/candidates/{email}/send-rejection",
    summary="Enviar correo de rechazo",
    description="Envía el correo de rechazo predeterminado al candidato."
)
async def send_rejection_endpoint(email: str):
    """Envía el correo de rechazo al candidato"""
    try:
        # Buscar el candidato en la BD
        candidates = recruitment_service.get_all_candidates()
        candidate = next((c for c in candidates if c.email == email), None)
        
        if not candidate:
            raise HTTPException(status_code=404, detail="Candidato no encontrado")
        
        # Obtener el nombre del puesto desde la descripción
        job_desc = recruitment_service.load_job_description()
        position_name = job_desc.get("puesto", "la vacante")
        
        # Enviar correo
        result = await send_rejection_email(candidate.email, candidate.nombre, position_name)
        
        if result["success"]:
            return result
        else:
            raise HTTPException(status_code=500, detail=result["message"])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en send_rejection_endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ==========================================
# ENDPOINT DE HEALTH CHECK
# ==========================================

@router.get(
    "/health",
    summary="Health check",
    description="Verifica que el servicio esté funcionando correctamente."
)
async def health_check():
    """Endpoint de verificación de salud del servicio"""
    return {
        "status": "healthy",
        "service": "AutoSelect HR Backend",
        "version": "1.0.0"
    }