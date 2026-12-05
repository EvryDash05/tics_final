import os
import csv
import pandas as pd
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# ==========================================
# 1. DATA SINTÉTICA (5 Postulantes)
# ==========================================
candidates_data = [
    {
        "nombre_completo": "Ever Joel Ccencho Santacruz",
        "email": "ccenchosantacruzever@gmail.com",
        "perfil_profesional": "Egresado de Ingeniería de Software (UTP) con experiencia práctica en desarrollo backend, diseño e integración de APIs REST y gestión de bases de datos relacionales (SQL). Conocimientos en JavaScript, TypeScript, Node.js, NestJS, arquitectura modular y control de versiones con Git. Enfocado en escribir código limpio y aprovechar herramientas de IA generativa.",
        "empresa": "Millennial S.A.C",
        "cargo": "Practicante en Desarrollo de Software & Datos",
        "fecha_inicio_exp": "Marzo 2025",
        "fecha_fin_exp": "Enero 2026",
        "responsabilidades": "Desarrollo, integración y validación de APIs REST con Python/FastAPI y TypeScript; Gestión y consultas en bases de datos SQL Server para sector financiero; Desarrollo web con TypeScript y Next.js; Consumo de APIs en aplicación móvil con React Native; Participación en ceremonias Scrum y documentación técnica UML.",
        "universidad": "Universidad Tecnológica del Perú (UTP)",
        "carrera": "Ingeniería de Software",
        "estado_academico": "Egresado",
        "fecha_inicio_edu": "Marzo 2022",
        "fecha_fin_edu": "Diciembre 2026",
        "habilidades_tecnicas": "TypeScript, JavaScript, Node.js, NestJS, Python, FastAPI, Java, Spring Boot, C#, .NET, SQL Server, PostgreSQL, MySQL, Git, GitHub, Angular, Next.js, React Native, Scrum, UML, APIs RESTful, Postman, Swagger",
        "certificados": "Bases de Datos SQL & Consultas Analíticas (Desafío Latam); Lógica y Desarrollo con JavaScript (Desafío Latam)",
        "idiomas": "Español: Nativo; Inglés: Intermedio",
        "anios_experiencia": 1
    },
    {
        "nombre_completo": "Valeria Rojas Mendoza",
        "email": "valeria.rojas.dev@gmail.com",
        "perfil_profesional": "Ingeniera de Software con 6 años de experiencia en desarrollo backend y arquitectura de microservicios. Especializada en Python, Django, Flask y despliegue en AWS. Experiencia liderando equipos técnicos y migrando sistemas monolíticos a arquitecturas basadas en contenedores Docker.",
        "empresa": "TechPeru Solutions",
        "cargo": "Senior Backend Developer",
        "fecha_inicio_exp": "Febrero 2020",
        "fecha_fin_exp": "Actualidad",
        "responsabilidades": "Liderazgo técnico de equipo de 5 desarrolladores backend; Diseño e implementación de microservicios con Django REST Framework; Migración de infraestructura on-premise a AWS (EC2, S3, RDS); Implementación de pipelines CI/CD con GitHub Actions y Docker; Optimización de consultas SQL y reducción de latencia en APIs.",
        "universidad": "Universidad Nacional de Ingeniería (UNI)",
        "carrera": "Ingeniería de Sistemas",
        "estado_academico": "Bachiller",
        "fecha_inicio_edu": "Marzo 2015",
        "fecha_fin_edu": "Diciembre 2019",
        "habilidades_tecnicas": "Python, Django, Flask, FastAPI, AWS, Docker, Kubernetes, PostgreSQL, Redis, Celery, Git, GitHub Actions, Jenkins, Linux, Microservicios, APIs RESTful, GraphQL, TDD, Pytest",
        "certificados": "AWS Certified Developer Associate; Django Advanced Patterns (Udemy); Docker & Kubernetes: The Practical Guide",
        "idiomas": "Español: Nativo; Inglés: Avanzado",
        "anios_experiencia": 6
    },
    {
        "nombre_completo": "Diego Fernández Quispe",
        "email": "diego.fernandez.q@hotmail.com",
        "perfil_profesional": "Desarrollador Full Stack Junior con 1 año de experiencia en desarrollo web moderno. Especializado en el stack MERN (MongoDB, Express, React, Node.js). Experiencia en creación de interfaces responsivas con React y desarrollo de APIs REST con Node.js y Express.",
        "empresa": "WebStudio Peru",
        "cargo": "Junior Full Stack Developer",
        "fecha_inicio_exp": "Junio 2025",
        "fecha_fin_exp": "Actualidad",
        "responsabilidades": "Desarrollo de interfaces de usuario con React y hooks personalizados; Construcción de APIs REST con Node.js y Express; Integración con bases de datos MongoDB y operaciones CRUD; Implementación de autenticación JWT; Colaboración en sprints ágiles con metodología Scrum.",
        "universidad": "Universidad de Lima",
        "carrera": "Ingeniería Informática",
        "estado_academico": "Estudiante (9no ciclo)",
        "fecha_inicio_edu": "Marzo 2022",
        "fecha_fin_edu": "Diciembre 2026",
        "habilidades_tecnicas": "JavaScript, TypeScript, React, Node.js, Express, MongoDB, MySQL, HTML5, CSS3, Tailwind CSS, Git, GitHub, REST APIs, JWT, Scrum, Figma",
        "certificados": "JavaScript Moderno con React (Udemy); Node.js: De cero a experto (Udemy)",
        "idiomas": "Español: Nativo; Inglés: Básico",
        "anios_experiencia": 1
    },
    {
        "nombre_completo": "Camila Torres Álvarez",
        "email": "camila.torres.alvarez@gmail.com",
        "perfil_profesional": "Ingeniera de Software con 3 años de experiencia en desarrollo de aplicaciones empresariales con Java y Spring Boot. Especializada en arquitectura en capas, patrones de diseño y desarrollo frontend con Angular. Experiencia en el sector bancario implementando sistemas de gestión de préstamos.",
        "empresa": "Banco Digital del Perú",
        "cargo": "Software Developer",
        "fecha_inicio_exp": "Agosto 2023",
        "fecha_fin_exp": "Actualidad",
        "responsabilidades": "Desarrollo de microservicios con Spring Boot y Spring Security; Implementación de APIs REST para sistema de gestión de préstamos bancarios; Desarrollo de interfaces con Angular 15+ y RxJS; Diseño de base de datos relacional en MySQL; Integración con pasarelas de pago; Pruebas unitarias con JUnit y Mockito.",
        "universidad": "Pontificia Universidad Católica del Perú (PUCP)",
        "carrera": "Ingeniería de Sistemas",
        "estado_academico": "Bachiller",
        "fecha_inicio_edu": "Marzo 2018",
        "fecha_fin_edu": "Julio 2023",
        "habilidades_tecnicas": "Java, Spring Boot, Spring Security, Angular, TypeScript, MySQL, PostgreSQL, Hibernate, JPA, Maven, Git, GitLab, JUnit, Mockito, REST APIs, SOAP, Microservicios, UML, Scrum",
        "certificados": "Spring Boot & Frameworks (Udemy); Angular - The Complete Guide (Udemy); Java Programming Masterclass",
        "idiomas": "Español: Nativo; Inglés: Intermedio",
        "anios_experiencia": 3
    },
    {
        "nombre_completo": "Sebastián Huamán Paredes",
        "email": "sebastian.huaman.paredes@gmail.com",
        "perfil_profesional": "Ingeniero de Software Senior con 8 años de experiencia en desarrollo backend, ciencia de datos e inteligencia artificial. Especializado en Python, Machine Learning, TensorFlow y despliegue de modelos en AWS. Experiencia liderando proyectos de analítica predictiva y automatización inteligente.",
        "empresa": "DataTech Analytics",
        "cargo": "Senior ML Engineer",
        "fecha_inicio_exp": "Enero 2018",
        "fecha_fin_exp": "Actualidad",
        "responsabilidades": "Diseño e implementación de modelos de Machine Learning para predicción de churn; Desarrollo de pipelines de datos con Apache Airflow y Spark; Despliegue de modelos ML en AWS SageMaker; Construcción de APIs REST con FastAPI para servir modelos en producción; Liderazgo técnico de equipo de data scientists.",
        "universidad": "Universidad Nacional Mayor de San Marcos (UNMSM)",
        "carrera": "Ingeniería de Sistemas",
        "estado_academico": "Maestro",
        "fecha_inicio_edu": "Marzo 2013",
        "fecha_fin_edu": "Diciembre 2017",
        "habilidades_tecnicas": "Python, TensorFlow, PyTorch, Scikit-learn, Pandas, NumPy, FastAPI, Flask, AWS, SageMaker, Lambda, S3, Apache Spark, Airflow, PostgreSQL, MongoDB, Docker, Kubernetes, Git, MLOps, REST APIs, RPA",
        "certificados": "AWS Certified Machine Learning Specialty; TensorFlow Developer Certificate; Deep Learning Specialization (Coursera)",
        "idiomas": "Español: Nativo; Inglés: Avanzado; Portugués: Básico",
        "anios_experiencia": 8
    }
]

# ==========================================
# 2. GENERACIÓN DEL CSV
# ==========================================
def generate_csv():
    csv_path = "data/candidates_data.csv"
    os.makedirs("data", exist_ok=True)
    
    # Usamos pandas para crear y guardar el CSV fácilmente
    df = pd.DataFrame(candidates_data)
    df.to_csv(csv_path, index=False, encoding='utf-8')
    print(f"✅ CSV generado exitosamente en: {csv_path}")
    return csv_path

# ==========================================
# 3. GENERACIÓN DE CVs EN DOCX
# ==========================================
def generate_docx_cv(candidate, output_path):
    doc = Document()
    
    # Encabezado
    name_para = doc.add_paragraph()
    name_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    name_run = name_para.add_run(candidate['nombre_completo'])
    name_run.bold = True
    name_run.font.size = Pt(16)
    
    email_para = doc.add_paragraph()
    email_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    email_run = email_para.add_run(candidate['email'])
    email_run.font.size = Pt(10)
    email_run.font.color.rgb = None # Color automático
    
    doc.add_paragraph() # Espacio
    
    # Función auxiliar para secciones
    def add_section(title, content, is_list=False):
        doc.add_heading(title, level=2)
        if is_list:
            # Separar por punto y coma o coma para hacer lista
            items = [item.strip() for item in content.replace(';', '\n').split('\n') if item.strip()]
            for item in items:
                doc.add_paragraph(item, style='List Bullet')
        else:
            doc.add_paragraph(content)

    add_section('Perfil Profesional', candidate['perfil_profesional'])
    
    doc.add_heading('Experiencia Profesional', level=2)
    doc.add_paragraph(f"{candidate['cargo']} | {candidate['empresa']}")
    doc.add_paragraph(f"{candidate['fecha_inicio_exp']} - {candidate['fecha_fin_exp']}")
    add_section('Responsabilidades', candidate['responsabilidades'], is_list=True)
    
    doc.add_heading('Educación', level=2)
    doc.add_paragraph(f"{candidate['carrera']} - {candidate['estado_academico']}")
    doc.add_paragraph(f"{candidate['universidad']}")
    doc.add_paragraph(f"{candidate['fecha_inicio_edu']} - {candidate['fecha_fin_edu']}")
    
    add_section('Habilidades Técnicas', candidate['habilidades_tecnicas'], is_list=True)
    
    doc.add_heading('Certificados e Idiomas', level=2)
    doc.add_paragraph(f"Certificados: {candidate['certificados']}")
    doc.add_paragraph(f"Idiomas: {candidate['idiomas']}")
    
    doc.save(output_path)
    print(f"  📄 DOCX creado: {output_path}")

# ==========================================
# 4. GENERACIÓN DE CVs EN PDF
# ==========================================
def generate_pdf_cv(candidate, output_path):
    doc = SimpleDocTemplate(output_path, pagesize=letter,
                            rightMargin=50, leftMargin=50,
                            topMargin=50, bottomMargin=50)
    story = []
    styles = getSampleStyleSheet()
    
    # Estilos personalizados
    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Heading1'],
        fontSize=16, alignment=1, spaceAfter=6
    )
    subtitle_style = ParagraphStyle(
        'CustomSubtitle', parent=styles['Normal'],
        fontSize=10, alignment=1, spaceAfter=12
    )

    # Encabezado
    story.append(Paragraph(candidate['nombre_completo'], title_style))
    story.append(Paragraph(candidate['email'], subtitle_style))
    
    def add_section_pdf(title, content, is_list=False):
        story.append(Paragraph(title, styles['Heading2']))
        if is_list:
            items = [item.strip() for item in content.replace(';', '<br/>• ').split('<br/>') if item.strip()]
            list_text = "• " + "<br/>• ".join(items)
            story.append(Paragraph(list_text, styles['Normal']))
        else:
            story.append(Paragraph(content, styles['Normal']))
        story.append(Spacer(1, 0.1*inch))

    add_section_pdf('Perfil Profesional', candidate['perfil_profesional'])
    
    story.append(Paragraph('Experiencia Profesional', styles['Heading2']))
    story.append(Paragraph(f"<b>{candidate['cargo']}</b> | {candidate['empresa']}", styles['Normal']))
    story.append(Paragraph(f"{candidate['fecha_inicio_exp']} - {candidate['fecha_fin_exp']}", styles['Normal']))
    add_section_pdf('Responsabilidades', candidate['responsabilidades'], is_list=True)
    
    story.append(Paragraph('Educación', styles['Heading2']))
    story.append(Paragraph(f"{candidate['carrera']} - {candidate['estado_academico']}", styles['Normal']))
    story.append(Paragraph(candidate['universidad'], styles['Normal']))
    story.append(Paragraph(f"{candidate['fecha_inicio_edu']} - {candidate['fecha_fin_edu']}", styles['Normal']))
    
    add_section_pdf('Habilidades Técnicas', candidate['habilidades_tecnicas'], is_list=True)
    
    story.append(Paragraph('Certificados e Idiomas', styles['Heading2']))
    story.append(Paragraph(f"<b>Certificados:</b> {candidate['certificados']}", styles['Normal']))
    story.append(Paragraph(f"<b>Idiomas:</b> {candidate['idiomas']}", styles['Normal']))
    
    doc.build(story)
    print(f"  📕 PDF creado: {output_path}")

# ==========================================
# 5. EJECUCIÓN PRINCIPAL
# ==========================================
if __name__ == "__main__":
    print("🚀 Iniciando generación de data sintética y CVs...\n")
    
    # 1. Generar CSV
    csv_path = generate_csv()
    
    # 2. Leer CSV (Simulando que el RPA leería esto o que viene de una BD)
    df = pd.read_csv(csv_path)
    
    # 3. Crear carpeta de salida
    output_dir = "data/sample_cvs"
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"\n📂 Generando CVs en: {output_dir}\n")
    
    # 4. Generar archivos para cada candidato
    for index, row in df.iterrows():
        # Limpiar nombre para usarlo en el nombre del archivo
        safe_name = row['nombre_completo'].split()[0].lower()
        
        # Generar DOCX
        docx_path = os.path.join(output_dir, f"cv_{index+1}_{safe_name}.docx")
        generate_docx_cv(row.to_dict(), docx_path)
        
        # Generar PDF
        pdf_path = os.path.join(output_dir, f"cv_{index+1}_{safe_name}.pdf")
        generate_pdf_cv(row.to_dict(), pdf_path)
        
    print("\n✅ ¡Proceso completado! Tienes 5 DOCX y 5 PDF listos para probar el RPA.")