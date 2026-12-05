# src/backend/ai/analyzer.py
import time
import logging
from typing import Dict, Any, List

from .openai_client import openai_client
from .prompts import SYSTEM_PROMPT_EVALUATOR, create_evaluation_prompt
from ..models import CandidateDataInput, CandidateEvaluation, CandidateStatus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CandidateAnalyzer:
    """Analizador de candidatos usando IA Generativa"""
    
    def __init__(self):
        self.client = openai_client
    
    def evaluate_candidate(
        self,
        candidate: CandidateDataInput,
        job_description: Dict[str, Any]
    ) -> CandidateEvaluation:
        """
        Evalúa un candidato usando la API de OpenAI.
        
        Args:
            candidate: Datos estructurados del candidato (del RPA)
            job_description: Descripción del puesto objetivo
        
        Returns:
            Objeto CandidateEvaluation con el resultado
        """
        start_time = time.time()
        
        try:
            # 1. Construir el prompt de evaluación
            user_prompt = create_evaluation_prompt(
                candidate_data=candidate.dict(),
                job_description=job_description
            )
            
            # 2. Llamar a la API de OpenAI
            logger.info(f"Evaluando candidato: {candidate.nombre}")
            
            response = self.client.chat_completion(
                system_prompt=SYSTEM_PROMPT_EVALUATOR,
                user_prompt=user_prompt,
                temperature=0.3,
                max_tokens=1500,
                response_format={"type": "json_object"}
            )
            
            # 3. Validar y parsear la respuesta
            if "error" in response:
                logger.error(f"Error en la respuesta de IA: {response['error']}")
                return self._create_fallback_evaluation(candidate)
            
            # 4. Mapear la respuesta al modelo Pydantic
            evaluation = CandidateEvaluation(
                match_score=response.get("match_score", 0),
                status=CandidateStatus(response.get("status", "Rechazo")),
                feedback=response.get("feedback", "Sin feedback disponible"),
                email_subject=response.get("email_subject", f"Evaluación de candidato: {candidate.nombre}"),
                email_body=response.get("email_body", "Sin correo generado"),
                fortalezas=response.get("fortalezas", []),
                debilidades=response.get("debilidades", []),
                recomendaciones=response.get("recomendaciones", [])
            )
            
            # 5. Validar consistencia
            if evaluation.match_score >= 70 and evaluation.status != CandidateStatus.ENTREVISTA:
                evaluation.status = CandidateStatus.ENTREVISTA
            elif evaluation.match_score < 70 and evaluation.status != CandidateStatus.RECHAZO:
                evaluation.status = CandidateStatus.RECHAZO
            
            elapsed_time = time.time() - start_time
            logger.info(f"Candidato {candidate.nombre} evaluado en {elapsed_time:.2f}s - Score: {evaluation.match_score}")
            
            return evaluation
            
        except Exception as e:
            logger.error(f"Error evaluando candidato {candidate.nombre}: {e}")
            return self._create_fallback_evaluation(candidate)
    
    def evaluate_batch(
        self,
        candidates: List[CandidateDataInput],
        job_description: Dict[str, Any]
    ) -> List[CandidateEvaluation]:
        """
        Evalúa múltiples candidatos en secuencia.
        (Para producción, se podría implementar con asyncio para llamadas paralelas)
        """
        evaluations = []
        for candidate in candidates:
            evaluation = self.evaluate_candidate(candidate, job_description)
            evaluations.append(evaluation)
        return evaluations
    
    def _create_fallback_evaluation(self, candidate: CandidateDataInput) -> CandidateEvaluation:
        """
        Crea una evaluación básica cuando la IA falla.
        Útil para mantener el sistema funcional ante errores de API.
        """
        logger.warning(f"Usando evaluación fallback para {candidate.nombre}")
        
        # Evaluación básica basada en reglas simples
        score = 50  # Score neutral por defecto
        
        # Ajustar según años de experiencia (ejemplo simple)
        if candidate.experiencia_anios >= 5:
            score += 20
        elif candidate.experiencia_anios >= 3:
            score += 10
        
        # Ajustar según cantidad de habilidades
        if len(candidate.habilidades) >= 10:
            score += 15
        elif len(candidate.habilidades) >= 5:
            score += 10
        
        score = min(score, 100)
        status = CandidateStatus.ENTREVISTA if score >= 70 else CandidateStatus.RECHAZO
        
        return CandidateEvaluation(
            match_score=score,
            status=status,
            feedback=f"Evaluación automática por error de IA. Candidato con {candidate.experiencia_anios} años de experiencia y {len(candidate.habilidades)} habilidades detectadas.",
            email_subject=f"Actualización sobre tu postulación - {candidate.nombre}",
            email_body=f"Estimado/a {candidate.nombre},\n\nHemos recibido tu CV y lo estamos procesando. Te contactaremos pronto con más detalles.\n\nSaludos cordiales,\nEquipo de RR.HH.",
            fortalezas=[],
            debilidades=[],
            recomendaciones=[]
        )

# Singleton del analizador
candidate_analyzer = CandidateAnalyzer()