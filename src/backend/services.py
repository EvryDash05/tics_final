# src/backend/services.py
import os
import json
import time
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from .models import (
    CandidateDataInput,
    CandidateEvaluation,
    CandidateRecord,
    CandidateStatus,
    AnalysisResponse,
    BatchAnalysisResponse,
    JobDescription,
)
from .database import db_manager
from .ai.analyzer import candidate_analyzer
from src.rpa_module import process_single_cv, process_folder

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RecruitmentService:
    """Servicio principal que orquesta el flujo de reclutamiento automatizado"""
    
    def __init__(self):
        self.analyzer = candidate_analyzer
        self.db = db_manager
    
    def load_job_description(self, job_path: str = "data/job_description.json") -> Dict[str, Any]:
        """Carga la descripción del puesto desde un archivo JSON"""
        try:
            with open(job_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.error(f"Archivo de descripción de puesto no encontrado: {job_path}")
            raise
        except json.JSONDecodeError as e:
            logger.error(f"Error al parsear el JSON: {e}")
            raise
    
    def process_and_evaluate_single_cv(
        self,
        cv_file_path: str,
        job_description: Optional[Dict[str, Any]] = None,
        job_skills: Optional[List[str]] = None,
        original_filename: Optional[str] = None
    ) -> AnalysisResponse:
        """
        Procesa un único CV: extracción RPA → evaluación IA → persistencia en DB.
        """
        start_time = time.time()
        
        try:
            # 1. Cargar descripción del puesto si no se proporcionó
            if job_description is None:
                job_description = self.load_job_description()
            
            # 2. Extraer datos del CV usando el módulo RPA
            logger.info(f"Procesando CV: {cv_file_path}")
            
            # Si no se proporcionan skills, usar los requisitos obligatorios del puesto
            if job_skills is None:
                job_skills = job_description.get("requisitos_tecnicos", {}).get("obligatorios", [])
            
            candidate_data_dict = process_single_cv(cv_file_path, job_skills, original_filename)
            
            logger.info(f"Procesando CV: {candidate_data_dict}")
            
            # 3. Convertir a modelo Pydantic
            candidate = CandidateDataInput(
                nombre=candidate_data_dict.get("nombre", "Desconocido"),
                email=candidate_data_dict.get("email", "no-email@unknown.com"),
                telefono=candidate_data_dict.get("telefono"),
                experiencia_anios=candidate_data_dict.get("experiencia_anios", 0),
                habilidades=candidate_data_dict.get("habilidades", []),
                ultimo_puesto=candidate_data_dict.get("ultimo_puesto"),
                empresa_actual=candidate_data_dict.get("empresa_actual"),
                archivo_origen=candidate_data_dict.get("archivo_origen", cv_file_path)
            )
            
            # 4. Evaluar con IA
            logger.info(f"Evaluando candidato: {candidate.nombre}")
            evaluation = self.analyzer.evaluate_candidate(candidate, job_description)
            
            # 5. Persistir en base de datos
            record = CandidateRecord(
                nombre=candidate.nombre,
                email=candidate.email,
                telefono=candidate.telefono,
                experiencia_anios=candidate.experiencia_anios,
                habilidades=candidate.habilidades,
                ultimo_puesto=candidate.ultimo_puesto,
                empresa_actual=candidate.empresa_actual,
                archivo_origen=candidate.archivo_origen,
                match_score=evaluation.match_score,
                status=evaluation.status,
                feedback=evaluation.feedback,
                email_subject=evaluation.email_subject,
                email_body=evaluation.email_body,
                fortalezas=evaluation.fortalezas,
                debilidades=evaluation.debilidades,
                recomendaciones=evaluation.recomendaciones
            )
            
            candidate_id = self.db.save_candidate(record)
            logger.info(f"Candidato guardado con ID: {candidate_id}")
            
            # 6. Calcular tiempo de procesamiento
            elapsed_time = time.time() - start_time
            
            return AnalysisResponse(
                candidato=candidate,
                evaluacion=evaluation,
                tiempo_procesamiento_segundos=round(elapsed_time, 2)
            )
            
        except Exception as e:
            logger.error(f"Error procesando CV {cv_file_path}: {e}")
            raise
    
    def process_and_evaluate_batch(
        self,
        cv_folder_path: str,
        job_description: Optional[Dict[str, Any]] = None,
        job_skills: Optional[List[str]] = None
    ) -> BatchAnalysisResponse:
        """
        Procesa todos los CVs en una carpeta.
        """
        start_time = time.time()
        
        try:
            # 1. Cargar descripción del puesto
            if job_description is None:
                job_description = self.load_job_description()
            
            # 2. Obtener skills del puesto
            if job_skills is None:
                job_skills = job_description.get("requisitos_tecnicos", {}).get("obligatorios", [])
            
            # 3. Procesar carpeta con RPA
            logger.info(f"Procesando carpeta: {cv_folder_path}")
            candidates_data_list = process_folder(cv_folder_path, job_skills)
            
            # 4. Evaluar cada candidato
            results = []
            total_entrevista = 0
            total_rechazo = 0
            
            for candidate_data_dict in candidates_data_list:
                try:
                    candidate = CandidateDataInput(**candidate_data_dict)
                    evaluation = self.analyzer.evaluate_candidate(candidate, job_description)
                    
                    # Persistir en DB
                    record = CandidateRecord(
                        **candidate.dict(),
                        match_score=evaluation.match_score,
                        status=evaluation.status,
                        feedback=evaluation.feedback,
                        email_subject=evaluation.email_subject,
                        email_body=evaluation.email_body,
                        fortalezas=evaluation.fortalezas,
                        debilidades=evaluation.debilidades,
                        recomendaciones=evaluation.recomendaciones
                    )
                    self.db.save_candidate(record)
                    
                    # Contar estadísticas
                    if evaluation.status == CandidateStatus.ENTREVISTA:
                        total_entrevista += 1
                    else:
                        total_rechazo += 1
                    
                    results.append(AnalysisResponse(
                        candidato=candidate,
                        evaluacion=evaluation,
                        tiempo_procesamiento_segundos=0  # Se calculará al final
                    ))
                    
                except Exception as e:
                    logger.error(f"Error procesando candidato: {e}")
                    continue
            
            # 5. Calcular tiempo total
            elapsed_time = time.time() - start_time
            
            return BatchAnalysisResponse(
                total_procesados=len(results),
                total_entrevista=total_entrevista,
                total_rechazo=total_rechazo,
                tiempo_total_segundos=round(elapsed_time, 2),
                resultados=results
            )
            
        except Exception as e:
            logger.error(f"Error procesando batch: {e}")
            raise
    
    def get_all_candidates(self) -> List[CandidateRecord]:
        """Obtiene todos los candidatos de la base de datos"""
        return self.db.get_all_candidates()
    
    def get_candidates_by_status(self, status: CandidateStatus) -> List[CandidateRecord]:
        """Filtra candidatos por estado"""
        return self.db.get_candidates_by_status(status)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Obtiene estadísticas generales"""
        return self.db.get_statistics()
    
    def delete_candidate(self, email: str) -> bool:
        """Elimina un candidato por email"""
        return self.db.delete_candidate(email)

# Singleton del servicio
recruitment_service = RecruitmentService()