"""
auth.py
=======
Autenticación simple basada en usuario/contraseña con dos roles:
  - docente     -> puede subir, descargar y administrar material
  - estudiante  -> solo puede consultar y descargar material

Origen de los usuarios (en orden de prioridad):
  1. `st.secrets["users"]`  (recomendado para producción; archivo gitignored)
  2. `config.USUARIOS_DEMO`  (credenciales de demostración)

Formato esperado en .streamlit/secrets.toml:

    [users.docente1]
    password = "..."
    nombre = "María Pérez"
    rol = "docente"

    [users.alumno1]
    password = "..."
    nombre = "Juan Soto"
    rol = "estudiante"
"""

from __future__ import annotations

import config


def _usuarios_desde_secrets() -> list[dict] | None:
    """Lee usuarios desde st.secrets si están definidos. None si no hay."""
    try:
        import streamlit as st
    except Exception:
        return None
    try:
        users = st.secrets.get("users", None)
    except Exception:
        return None
    if not users:
        return None
    lista = []
    for usuario, datos in users.items():
        lista.append({
            "usuario": usuario,
            "password": datos.get("password", ""),
            "nombre": datos.get("nombre", usuario),
            "rol": datos.get("rol", "estudiante"),
        })
    return lista or None


def obtener_usuarios() -> list[dict]:
    return _usuarios_desde_secrets() or config.USUARIOS_DEMO


def autenticar(usuario: str, password: str) -> dict | None:
    """Devuelve el dict del usuario (sin password) si las credenciales son válidas."""
    usuario = (usuario or "").strip()
    for u in obtener_usuarios():
        if u["usuario"].lower() == usuario.lower() and u["password"] == password:
            return {"usuario": u["usuario"], "nombre": u["nombre"], "rol": u["rol"]}
    return None
