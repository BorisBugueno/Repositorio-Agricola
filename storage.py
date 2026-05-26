"""
storage.py
==========
Capa de almacenamiento del repositorio.

Esta es la ÚNICA parte de la app que toca el disco. Está aislada a propósito:
para pasar de la maqueta (almacenamiento local) a un servidor real con S3,
Supabase, una base de datos, etc., basta con reescribir estas funciones sin
tocar el resto de la aplicación.

Estructura de datos en disco:
    data/
      repositorio.json   -> metadatos de cada recurso (la "planilla")
      historial.jsonl    -> bitácora de acciones (el "historial del repositorio")
      uploads/           -> archivos físicos subidos

NOTA SOBRE STREAMLIT CLOUD:
    El sistema de archivos de Streamlit Community Cloud es EFÍMERO: los archivos
    subidos se pierden cuando la app se reinicia. Para la maqueta es suficiente,
    pero para el servidor definitivo se debe migrar a almacenamiento persistente
    (ver README.md, sección "Llevar a producción").
"""

from __future__ import annotations

import json
import os
import uuid
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
METADATA_FILE = DATA_DIR / "repositorio.json"
LOG_FILE = DATA_DIR / "historial.jsonl"


# ---------------------------------------------------------------------------
# Inicialización
# ---------------------------------------------------------------------------
def init_storage() -> None:
    """Crea las carpetas y archivos base si no existen."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if not METADATA_FILE.exists():
        _write_json(METADATA_FILE, [])
    if not LOG_FILE.exists():
        LOG_FILE.touch()


def _write_json(path: Path, data) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _read_json(path: Path):
    if not path.exists():
        return []
    with open(path, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


# ---------------------------------------------------------------------------
# Recursos
# ---------------------------------------------------------------------------
def listar_recursos() -> list[dict]:
    """Devuelve todos los recursos ordenados por fecha (más reciente primero)."""
    recursos = _read_json(METADATA_FILE)
    return sorted(recursos, key=lambda r: r.get("fecha", ""), reverse=True)


def guardar_archivo(file_bytes: bytes, nombre_original: str) -> tuple[str, int]:
    """
    Guarda físicamente un archivo subido y devuelve (nombre_almacenado, tamano).
    El nombre almacenado incluye un id único para evitar colisiones.
    """
    init_storage()
    ext = Path(nombre_original).suffix
    nombre_almacenado = f"{uuid.uuid4().hex}{ext}"
    destino = UPLOAD_DIR / nombre_almacenado
    with open(destino, "wb") as f:
        f.write(file_bytes)
    return nombre_almacenado, len(file_bytes)


def agregar_recurso(meta: dict) -> dict:
    """
    Registra un recurso nuevo en la planilla de metadatos.
    `meta` debe traer: titulo, descripcion, modulo, colegio, categoria, tipo,
    y según el tipo: archivo+nombre_original+tamano_bytes  ó  url.
    """
    init_storage()
    recursos = _read_json(METADATA_FILE)
    registro = {
        "id": uuid.uuid4().hex[:12],
        "titulo": meta.get("titulo", "").strip(),
        "descripcion": meta.get("descripcion", "").strip(),
        "modulo": int(meta["modulo"]),
        "colegio": meta.get("colegio", "todos"),
        "categoria": meta.get("categoria", "Otros recursos"),
        "tipo": meta.get("tipo", "archivo"),       # "archivo" | "enlace"
        "archivo": meta.get("archivo"),            # nombre almacenado o None
        "nombre_original": meta.get("nombre_original"),
        "url": meta.get("url"),
        "tamano_bytes": int(meta.get("tamano_bytes", 0) or 0),
        "subido_por": meta.get("subido_por", "—"),
        "fecha": datetime.now().isoformat(timespec="seconds"),
    }
    recursos.append(registro)
    _write_json(METADATA_FILE, recursos)
    registrar_evento(meta.get("subido_por", "—"), "carga",
                      f'Recurso "{registro["titulo"]}" (módulo {registro["modulo"]})')
    return registro


def eliminar_recurso(recurso_id: str, usuario: str = "—") -> bool:
    """Elimina un recurso (metadatos + archivo físico si corresponde)."""
    recursos = _read_json(METADATA_FILE)
    objetivo = next((r for r in recursos if r["id"] == recurso_id), None)
    if objetivo is None:
        return False
    if objetivo.get("tipo") == "archivo" and objetivo.get("archivo"):
        ruta = UPLOAD_DIR / objetivo["archivo"]
        if ruta.exists():
            try:
                ruta.unlink()
            except OSError:
                pass
    recursos = [r for r in recursos if r["id"] != recurso_id]
    _write_json(METADATA_FILE, recursos)
    registrar_evento(usuario, "eliminación", f'Recurso "{objetivo.get("titulo")}"')
    return True


def ruta_archivo(nombre_almacenado: str) -> Path:
    return UPLOAD_DIR / nombre_almacenado


def leer_archivo(nombre_almacenado: str) -> bytes | None:
    ruta = ruta_archivo(nombre_almacenado)
    if not ruta.exists():
        return None
    with open(ruta, "rb") as f:
        return f.read()


# ---------------------------------------------------------------------------
# Bitácora / historial (medio de verificación del proyecto)
# ---------------------------------------------------------------------------
def registrar_evento(usuario: str, accion: str, detalle: str) -> None:
    init_storage()
    evento = {
        "fecha": datetime.now().isoformat(timespec="seconds"),
        "usuario": usuario,
        "accion": accion,
        "detalle": detalle,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(evento, ensure_ascii=False) + "\n")


def listar_eventos() -> list[dict]:
    if not LOG_FILE.exists():
        return []
    eventos = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for linea in f:
            linea = linea.strip()
            if linea:
                try:
                    eventos.append(json.loads(linea))
                except json.JSONDecodeError:
                    continue
    return sorted(eventos, key=lambda e: e.get("fecha", ""), reverse=True)


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def formato_tamano(num_bytes: int) -> str:
    if not num_bytes:
        return "—"
    unidades = ["B", "KB", "MB", "GB"]
    valor = float(num_bytes)
    for u in unidades:
        if valor < 1024 or u == unidades[-1]:
            return f"{valor:.0f} {u}" if u == "B" else f"{valor:.1f} {u}"
        valor /= 1024
    return f"{valor:.1f} GB"


def conteo_por_modulo() -> dict[int, int]:
    conteo: dict[int, int] = {}
    for r in listar_recursos():
        conteo[r["modulo"]] = conteo.get(r["modulo"], 0) + 1
    return conteo
