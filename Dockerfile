# 1. Imagen base oficial de Python (ligera)
FROM python:3.12-slim

# 2. Variables de entorno para evitar que Python genere archivos .pyc y buffer outputs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Directorio de trabajo dentro del contenedor
WORKDIR /app

# 4. Copiar solo el archivo de dependencias primero (para aprovechar la caché de Docker)
COPY requirements.txt .

# 5. Instalar dependencias
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# 6. Copiar el resto del código fuente
COPY . .

# 7. Crear directorios necesarios para la app (data, templates, etc.)
RUN mkdir -p data/sample_cvs src/backend/templates

# 8. Exponer el puerto en el que corre FastAPI
EXPOSE 8000

# 9. Comando para iniciar la aplicación
CMD ["uvicorn", "src.backend.main:app", "--host", "0.0.0.0", "--port", "8000"]