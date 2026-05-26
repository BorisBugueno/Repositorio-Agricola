"""
config.py
=========
Configuración central del Repositorio Digital.

Todo lo "editable por humanos" (colegios, módulos, categorías, usuarios de
demostración) vive aquí. Para modificar el catálogo del programa, edita este
archivo; el resto de la aplicación se adapta automáticamente.
"""

from __future__ import annotations

# ---------------------------------------------------------------------------
# Información general del proyecto
# ---------------------------------------------------------------------------
PROYECTO = {
    "nombre": "Tecnología y Capital Humano para el Agro Sustentable",
    "programa": "Programa de Capacitación Tecnológica para Escuelas Agrícolas",
    "financiamiento": "Gobierno Regional de Coquimbo (FNDR)",
    "duracion_meses": 18,
    "producto": "Producto 2: Repositorio digital (Componente 1)",
}

# ---------------------------------------------------------------------------
# Establecimientos participantes
# ---------------------------------------------------------------------------
COLEGIOS = [
    {
        "id": "canela",
        "nombre": "Liceo Polivalente Padre José Herde Pholer",
        "comuna": "Canela",
    },
    {
        "id": "ovalle",
        "nombre": "Liceo Agrícola Tadeo Perry Barnes",
        "comuna": "Ovalle",
    },
    {
        "id": "elqui",
        "nombre": "Escuela Familiar Agrícola del Valle del Elqui",
        "comuna": "Las Rojas",
    },
]

# Opción especial: material que aplica a todos los establecimientos.
COLEGIO_TODOS = {"id": "todos", "nombre": "Todos los establecimientos", "comuna": "—"}


# ---------------------------------------------------------------------------
# Módulos del programa
# ---------------------------------------------------------------------------
# Los módulos 1 a 6 provienen del "Resumen de Módulos" del programa.
# El módulo 7 (Manejo de Dron) aparece en la carta Gantt de capacitaciones y se
# asocia al dron DJI Mavic 3M adquirido. Si tu malla definitiva no lo incluye,
# basta con eliminarlo de esta lista.
MODULOS = [
    {
        "num": 1,
        "nombre": "Sondas de Humedad",
        "objetivo": (
            "Comprender el funcionamiento de sondas de humedad del suelo, "
            "interpretar datos y aplicar esta información para la toma de "
            "decisiones en el manejo del riego, optimizando el recurso hídrico."
        ),
        "horas": "4T + 4P",
        "tecnologia": "Sensor CropX",
        "icono": "💧",
    },
    {
        "num": 2,
        "nombre": "Imágenes Satelitales",
        "objetivo": (
            "Utilizar plataformas de imágenes satelitales para monitorear "
            "cultivos, identificar problemas fitosanitarios, evaluar el vigor "
            "de las plantas y generar reportes para la agricultura de precisión."
        ),
        "horas": "4T + 4P",
        "tecnologia": "Plataforma PLAS",
        "icono": "🛰️",
    },
    {
        "num": 3,
        "nombre": "Información Climática",
        "objetivo": (
            "Comprender el impacto del cambio climático en la producción "
            "agrícola, consultar datos de estaciones meteorológicas e "
            "interpretar variables climáticas, demanda hídrica y ciclos de plagas."
        ),
        "horas": "4T + 4P",
        "tecnologia": "Estaciones meteorológicas",
        "icono": "🌤️",
    },
    {
        "num": 4,
        "nombre": "Estadística y Visualización de Datos",
        "objetivo": (
            "Recopilar, organizar, analizar y presentar datos agrícolas mediante "
            "técnicas estadísticas básicas y herramientas de visualización para "
            "la toma de decisiones informadas en la gestión productiva."
        ),
        "horas": "4T + 4P",
        "tecnologia": "Hojas de cálculo",
        "icono": "📊",
    },
    {
        "num": 5,
        "nombre": "Software Agrícola",
        "objetivo": (
            "Utilizar software agrícola para la administración rural, el "
            "registro de procesos productivos, la trazabilidad y la generación "
            "de reportes de gestión, fortaleciendo las competencias digitales."
        ),
        "horas": "4T + 4P",
        "tecnologia": "Software de gestión predial",
        "icono": "💻",
    },
    {
        "num": 6,
        "nombre": "Manejo de Dron",
        "objetivo": (
            "Operar de forma segura un dron multiespectral, realizar "
            "levantamientos y generar índices de vegetación (NDVI, GNDVI, NDRE) "
            "para apoyar la agricultura de precisión."
        ),
        "horas": "4T + 4P",
        "tecnologia": "DJI Mavic 3 Multiespectral",
        "icono": "🚁",
    },
]

# ---------------------------------------------------------------------------
# Tipos de material (archivos, guías, videos, evaluaciones, ...)
# ---------------------------------------------------------------------------
CATEGORIAS = [
    "Guías y manuales",
    "Presentaciones",
    "Videos y cápsulas",
    "Evaluación diagnóstica",
    "Evaluación práctica",
    "Evaluación de adopción",
    "Otros recursos",
]

# Extensiones permitidas para subida de archivos.
EXTENSIONES_PERMITIDAS = [
    "pdf", "doc", "docx", "ppt", "pptx", "xls", "xlsx",
    "csv", "txt", "jpg", "jpeg", "png", "zip", "mp4",
]

# ---------------------------------------------------------------------------
# Usuarios
# ---------------------------------------------------------------------------
# IMPORTANTE (seguridad):
#   Estas credenciales son SOLO para la maqueta de demostración.
#   En producción define los usuarios en `.streamlit/secrets.toml`
#   (ver secrets.toml.example) y NUNCA subas ese archivo a GitHub.
#   Si existe la sección [users] en secrets, esta lista se ignora.
USUARIOS_DEMO = [
    {"usuario": "docente",    "password": "agro2025", "nombre": "Docente Demo",     "rol": "docente"},
    {"usuario": "estudiante", "password": "agro2025", "nombre": "Estudiante Demo",  "rol": "estudiante"},
]

# Paleta (coherente con la identidad verde "agro" de las presentaciones).
COLORES = {
    "primario": "#2e7d32",
    "primario_oscuro": "#1b5e20",
    "acento": "#7cb342",
    "fondo_suave": "#eef5ec",
}


# ---------------------------------------------------------------------------
# Utilidades de acceso
# ---------------------------------------------------------------------------
def colegios_con_todos() -> list[dict]:
    """Lista de colegios incluyendo la opción 'Todos los establecimientos'."""
    return [COLEGIO_TODOS] + COLEGIOS


def modulo_por_num(num: int) -> dict | None:
    for m in MODULOS:
        if m["num"] == num:
            return m
    return None


def colegio_por_id(cid: str) -> dict | None:
    for c in colegios_con_todos():
        if c["id"] == cid:
            return c
    return None
