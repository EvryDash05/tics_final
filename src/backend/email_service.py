# src/backend/email_service.py
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import logging

load_dotenv()
logger = logging.getLogger(__name__)

def get_rejection_template(candidate_name: str, position_name: str):
    """Retorna el asunto y cuerpo del correo de rechazo predeterminado."""
    subject = f"Resultado de tu postulación para {position_name}"
    body = f"""Estimado/a {candidate_name},

Gracias por tu interés en la posición de {position_name} en AutoSelect HR.

Tras evaluar cuidadosamente tu perfil, lamentamos informarte que en esta ocasión no has sido seleccionado para continuar en el proceso de selección. Buscamos un perfil que se alinee más estrechamente con los requisitos específicos de experiencia y habilidades técnicas para esta vacante.

Agradecemos el tiempo y esfuerzo dedicados a tu postulación. Te deseamos mucho éxito en tu carrera profesional.

Atentamente,
El equipo de AutoSelect HR"""
    return subject, body

async def send_rejection_email(candidate_email: str, candidate_name: str, position_name: str) -> dict:
    """Envía el correo de rechazo usando SMTP (Mailtrap)."""
    subject, body = get_rejection_template(candidate_name, position_name)
    
    msg = MIMEMultipart()
    msg['From'] = os.getenv("SMTP_FROM", "noreply@autoselect-hr.com")
    msg['To'] = candidate_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain', 'utf-8'))
    
    try:
        # Conexión SMTP
        server = smtplib.SMTP(os.getenv("SMTP_HOST"), int(os.getenv("SMTP_PORT")))
        server.starttls()
        server.login(os.getenv("SMTP_USER"), os.getenv("SMTP_PASSWORD"))
        server.send_message(msg)
        server.quit()
        
        logger.info(f"✅ Correo de rechazo enviado a {candidate_email}")
        return {"success": True, "message": f"Correo enviado a {candidate_email}"}
    except Exception as e:
        logger.error(f"❌ Error enviando correo a {candidate_email}: {e}")
        return {"success": False, "message": str(e)}