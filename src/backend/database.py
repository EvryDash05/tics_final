# src/backend/database.py
import sqlite3
import json
from datetime import datetime
from typing import List, Optional, Dict, Any
from pathlib import Path

from .models import CandidateRecord, CandidateStatus

class DatabaseManager:
    """Gestor de base de datos SQLite para persistir candidatos"""
    
    def __init__(self, db_path: str = "data/candidates.db"):
        """Inicializa la conexión y crea las tablas si no existen"""
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()
    
    def _create_tables(self):
        """Crea la tabla de candidatos si no existe"""
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS candidates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                telefono TEXT,
                experiencia_anios INTEGER NOT NULL,
                habilidades TEXT NOT NULL,
                ultimo_puesto TEXT,
                empresa_actual TEXT,
                archivo_origen TEXT NOT NULL,
                match_score INTEGER NOT NULL,
                status TEXT NOT NULL,
                feedback TEXT NOT NULL,
                email_subject TEXT NOT NULL,
                email_body TEXT NOT NULL,
                fortalezas TEXT,
                debilidades TEXT,
                recomendaciones TEXT,
                creado_en TEXT NOT NULL,
                actualizado_en TEXT
            )
        """)
        self.conn.commit()
    
    def save_candidate(self, candidate: CandidateRecord) -> int:
        """Guarda un candidato y retorna su ID"""
        cursor = self.conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO candidates (
                    nombre, email, telefono, experiencia_anios, habilidades,
                    ultimo_puesto, empresa_actual, archivo_origen,
                    match_score, status, feedback, email_subject, email_body,
                    fortalezas, debilidades, recomendaciones, creado_en
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                candidate.nombre,
                candidate.email,
                candidate.telefono,
                candidate.experiencia_anios,
                json.dumps(candidate.habilidades, ensure_ascii=False),
                candidate.ultimo_puesto,
                candidate.empresa_actual,
                candidate.archivo_origen,
                candidate.match_score,
                candidate.status.value,
                candidate.feedback,
                candidate.email_subject,
                candidate.email_body,
                json.dumps(candidate.fortalezas, ensure_ascii=False),
                json.dumps(candidate.debilidades, ensure_ascii=False),
                json.dumps(candidate.recomendaciones, ensure_ascii=False),
                candidate.creado_en.isoformat()
            ))
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            # Si el email ya existe, actualizamos el registro
            return self.update_candidate(candidate)
    
    def update_candidate(self, candidate: CandidateRecord) -> int:
        """Actualiza un candidato existente basado en el email"""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE candidates SET
                nombre=?, telefono=?, experiencia_anios=?, habilidades=?,
                ultimo_puesto=?, empresa_actual=?, archivo_origen=?,
                match_score=?, status=?, feedback=?, email_subject=?, email_body=?,
                fortalezas=?, debilidades=?, recomendaciones=?, actualizado_en=?
            WHERE email=?
        """, (
            candidate.nombre,
            candidate.telefono,
            candidate.experiencia_anios,
            json.dumps(candidate.habilidades, ensure_ascii=False),
            candidate.ultimo_puesto,
            candidate.empresa_actual,
            candidate.archivo_origen,
            candidate.match_score,
            candidate.status.value,
            candidate.feedback,
            candidate.email_subject,
            candidate.email_body,
            json.dumps(candidate.fortalezas, ensure_ascii=False),
            json.dumps(candidate.debilidades, ensure_ascii=False),
            json.dumps(candidate.recomendaciones, ensure_ascii=False),
            datetime.now().isoformat(),
            candidate.email
        ))
        self.conn.commit()
        return cursor.rowcount
    
    def get_all_candidates(self) -> List[CandidateRecord]:
        """Retorna todos los candidatos ordenados por score descendente"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates ORDER BY match_score DESC")
        rows = cursor.fetchall()
        return [self._row_to_candidate(row) for row in rows]
    
    def get_candidate_by_email(self, email: str) -> Optional[CandidateRecord]:
        """Busca un candidato por email"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM candidates WHERE email=?", (email,))
        row = cursor.fetchone()
        return self._row_to_candidate(row) if row else None
    
    def get_candidates_by_status(self, status: CandidateStatus) -> List[CandidateRecord]:
        """Filtra candidatos por estado (Entrevista/Rechazo)"""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT * FROM candidates WHERE status=? ORDER BY match_score DESC",
            (status.value,)
        )
        rows = cursor.fetchall()
        return [self._row_to_candidate(row) for row in rows]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retorna estadísticas generales de los candidatos"""
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) as total FROM candidates")
        total = cursor.fetchone()['total']
        
        cursor.execute("SELECT COUNT(*) as count FROM candidates WHERE status='Entrevista'")
        entrevista = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM candidates WHERE status='Rechazo'")
        rechazo = cursor.fetchone()['count']
        
        cursor.execute("SELECT AVG(match_score) as avg_score FROM candidates")
        avg_score = cursor.fetchone()['avg_score'] or 0
        
        cursor.execute("SELECT MAX(match_score) as max_score FROM candidates")
        max_score = cursor.fetchone()['max_score'] or 0
        
        return {
            "total_candidatos": total,
            "total_entrevista": entrevista,
            "total_rechazo": rechazo,
            "score_promedio": round(avg_score, 2),
            "score_maximo": max_score,
            "tasa_aprobacion": round((entrevista / total * 100), 2) if total > 0 else 0
        }
    
    def delete_candidate(self, email: str) -> bool:
        """Elimina un candidato por email"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM candidates WHERE email=?", (email,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def _row_to_candidate(self, row: sqlite3.Row) -> CandidateRecord:
        """Convierte una fila de SQLite en un modelo CandidateRecord"""
        return CandidateRecord(
            id=row['id'],
            nombre=row['nombre'],
            email=row['email'],
            telefono=row['telefono'],
            experiencia_anios=row['experiencia_anios'],
            habilidades=json.loads(row['habilidades']),
            ultimo_puesto=row['ultimo_puesto'],
            empresa_actual=row['empresa_actual'],
            archivo_origen=row['archivo_origen'],
            match_score=row['match_score'],
            status=CandidateStatus(row['status']),
            feedback=row['feedback'],
            email_subject=row['email_subject'],
            email_body=row['email_body'],
            fortalezas=json.loads(row['fortalezas']) if row['fortalezas'] else [],
            debilidades=json.loads(row['debilidades']) if row['debilidades'] else [],
            recomendaciones=json.loads(row['recomendaciones']) if row['recomendaciones'] else [],
            creado_en=datetime.fromisoformat(row['creado_en']),
            actualizado_en=datetime.fromisoformat(row['actualizado_en']) if row['actualizado_en'] else None
        )
    
    def close(self):
        """Cierra la conexión a la base de datos"""
        self.conn.close()

# Singleton para reutilizar la conexión
db_manager = DatabaseManager()