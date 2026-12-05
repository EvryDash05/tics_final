# src/backend/models.py
from pydantic import BaseModel, EmailStr, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

# ==========================================
# ENUMS Y TIPOS PERSONALIZADOS
# ==========================================

class CandidateStatus(str, Enum):
    """Estados posibles de un candidato después de la evaluación"""
    ENTREVISTA = "Entrevista"
    RECHAZO = "Rechazo"
    PENDIENTE = "Pendiente"

class EvaluationCriteria(str, Enum):
    """Criterios de evaluación utilizados por la IA"""
    EXPERIENCIA = "experiencia"
    HABILIDADES_TECNICAS = "habilidades_tecnicas"
    EDUCACION = "educacion"
    HABILIDADES_BLANDAS = "habilidades_blandas"

# ==========================================
# MODELOS DE ENTRADA (REQUEST)
# ==========================================

class JobDescription(BaseModel):
    """Modelo para la descripción del puesto objetivo"""
    puesto: str
    experiencia_minima_anios: int = Field(..., ge=0, le=50)
    requisitos_tecnicos_obligatorios: List[str]
    requisitos_tecnicos_deseables: Optional[List[str]] = []
    habilidades_blandas: Optional[List[str]] = []

class CVAnalysisRequest(BaseModel):
    """Request para analizar uno o múltiples CVs"""
    cv_files: List[str] = Field(..., description="Lista de rutas a archivos CV")
    job_description: Optional[JobDescription] = None

class CandidateDataInput(BaseModel):
    """Datos estructurados de un candidato (salida del RPA)"""
    nombre: str
    email: str
    telefono: Optional[str] = None
    experiencia_anios: int = Field(..., ge=0, le=50)
    habilidades: List[str]
    ultimo_puesto: Optional[str] = None
    empresa_actual: Optional[str] = None
    archivo_origen: str

# ==========================================
# MODELOS DE SALIDA (RESPONSE)
# ==========================================

class CandidateEvaluation(BaseModel):
    """Resultado de la evaluación de IA para un candidato"""
    match_score: int = Field(..., ge=0, le=100, description="Puntaje de coincidencia 0-100")
    status: CandidateStatus
    feedback: str = Field(..., description="Justificación de la evaluación")
    email_subject: str = Field(..., description="Asunto del correo personalizado")
    email_body: str = Field(..., description="Cuerpo del correo personalizado")
    fortalezas: List[str] = Field(default_factory=list)
    debilidades: List[str] = Field(default_factory=list)
    recomendaciones: List[str] = Field(default_factory=list)

class AnalysisResponse(BaseModel):
    """Respuesta completa del análisis de un candidato"""
    candidato: CandidateDataInput
    evaluacion: CandidateEvaluation
    procesado_en: datetime = Field(default_factory=datetime.now)
    tiempo_procesamiento_segundos: float

class BatchAnalysisResponse(BaseModel):
    """Respuesta para análisis de múltiples CVs"""
    total_procesados: int
    total_entrevista: int
    total_rechazo: int
    tiempo_total_segundos: float
    resultados: List[AnalysisResponse]

# ==========================================
# MODELOS DE BASE DE DATOS
# ==========================================

class CandidateRecord(BaseModel):
    """Modelo para persistir candidatos en la base de datos"""
    id: Optional[int] = None
    nombre: str
    email: str
    telefono: Optional[str] = None
    experiencia_anios: int
    habilidades: List[str]
    ultimo_puesto: Optional[str] = None
    empresa_actual: Optional[str] = None
    archivo_origen: str
    match_score: int
    status: CandidateStatus
    feedback: str
    email_subject: str
    email_body: str
    fortalezas: List[str] = []
    debilidades: List[str] = []
    recomendaciones: List[str] = []
    creado_en: datetime = Field(default_factory=datetime.now)
    actualizado_en: Optional[datetime] = None

    class Config:
        json_schema_extra = {
            "example": {
                "nombre": "Ever Joel Ccencho Santacruz",
                "email": "ccenchosantacruzever@gmail.com",
                "experiencia_anios": 1,
                "habilidades": ["Python", "FastAPI", "TypeScript"],
                "match_score": 75,
                "status": "Entrevista"
            }
        }

# ==========================================
# MODELOS DE ERROR
# ==========================================

class ErrorResponse(BaseModel):
    """Modelo estandarizado para errores"""
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None

class ValidationError(BaseModel):
    """Modelo para errores de validación"""
    field: str
    message: str
    value: Any