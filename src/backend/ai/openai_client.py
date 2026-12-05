# src/backend/ai/openai_client.py
import os
import json
import time
import logging
from typing import Dict, Any, Optional
from openai import OpenAI, APIError, RateLimitError, APIConnectionError, APITimeoutError

from dotenv import load_dotenv

# Cargar variables de entorno desde la raíz del proyecto
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OpenAIClient:
    """Cliente wrapper para la API de OpenAI con manejo de errores y reintentos"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("❌ OPENAI_API_KEY no está configurada en las variables de entorno")
        
        self.client = OpenAI(api_key=self.api_key,base_url="https://openrouter.ai/api/v1")
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.max_retries = int(os.getenv("OPENAI_MAX_RETRIES", "3"))
        self.timeout = int(os.getenv("OPENAI_TIMEOUT", "30"))
    
    def chat_completion(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 1000,
        response_format: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Realiza una llamada a la API de OpenAI con reintentos automáticos.
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Intento {attempt + 1}/{self.max_retries} - Llamando a OpenAI API...")
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=self.timeout,
                    response_format=response_format or {"type": "text"}
                )
                
                content = response.choices[0].message.content.strip()
                
                # Parsear JSON si se solicitó ese formato
                if response_format and response_format.get("type") == "json_object":
                    try:
                        return json.loads(content)
                    except json.JSONDecodeError as e:
                        logger.error(f"Error parseando JSON: {e}")
                        logger.error(f"Contenido recibido: {content}")
                        return {"error": "Invalid JSON response", "raw": content}
                
                return {"content": content}
                
            except RateLimitError as e:
                logger.warning(f"Rate limit exceeded. Esperando antes de reintentar...")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    raise Exception(f"Rate limit exceeded after {self.max_retries} attempts: {str(e)}")
                    
            except APITimeoutError as e:
                logger.warning(f"Timeout en la llamada a la API. Reintentando...")
                if attempt < self.max_retries - 1:
                    continue
                else:
                    raise Exception(f"API timeout after {self.max_retries} attempts: {str(e)}")
                    
            except APIConnectionError as e:
                logger.warning(f"Error de conexión. Reintentando...")
                if attempt < self.max_retries - 1:
                    time.sleep(1)
                    continue
                else:
                    raise Exception(f"Connection error after {self.max_retries} attempts: {str(e)}")
                    
            except APIError as e:
                logger.error(f"Error de API de OpenAI: {e}")
                if attempt < self.max_retries - 1:
                    continue
                else:
                    raise Exception(f"API error after {self.max_retries} attempts: {str(e)}")
                    
            except Exception as e:
                logger.error(f"Error inesperado: {e}")
                raise Exception(f"Unexpected error: {str(e)}")
    
    def test_connection(self) -> bool:
        """Prueba la conexión con la API de OpenAI"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Di solo 'OK'"}],
                max_tokens=5
            )
            return True
        except Exception as e:
            logger.error(f"Error de conexión con OpenAI: {e}")
            return False

# Singleton del cliente
openai_client = OpenAIClient()