"""
app.py
======
Repositorio Digital — Programa de Capacitación Tecnológica para Escuelas Agrícolas
Proyecto "Tecnología y Capital Humano para el Agro Sustentable"
Gobierno Regional de Coquimbo

Maqueta de aplicación con dos perfiles:
  • Docente    -> sube y administra material de estudio.
  • Estudiante -> consulta y descarga material por módulo.

Ejecución local:
    pip install -r requirements.txt
    streamlit run app.py
"""

from __future__ import annotations

from io import BytesIO

import pandas as pd
import streamlit as st

import auth
import config
import storage

# ---------------------------------------------------------------------------
# Configuración de página + estilos
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Repositorio Digital | Agro Sustentable",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"] {{ font-family: 'Inter', sans-serif; }}
h1, h2, h3, h4 {{ font-family: 'Outfit', sans-serif; letter-spacing: -0.01em; }}

.bloque-hero {{
    background: linear-gradient(135deg, {config.COLORES['primario_oscuro']} 0%, {config.COLORES['primario']} 60%, {config.COLORES['acento']} 140%);
    color: #fff; padding: 1.6rem 1.9rem; border-radius: 16px; margin-bottom: 1.2rem;
}}
.bloque-hero h1 {{ color:#fff; margin:0; font-size:1.7rem; }}
.bloque-hero p  {{ color:#e8f3e3; margin:.25rem 0 0; font-size:.95rem; }}

.tarjeta {{
    background:#fff; border:1px solid #e6ece4; border-left:5px solid {config.COLORES['primario']};
    border-radius:12px; padding:1rem 1.15rem; margin-bottom:.8rem;
    box-shadow:0 1px 3px rgba(0,0,0,.04);
}}
.tarjeta .meta {{ color:#5b6b58; font-size:.8rem; }}
.pill {{
    display:inline-block; background:{config.COLORES['fondo_suave']}; color:{config.COLORES['primario_oscuro']};
    border-radius:999px; padding:.12rem .65rem; font-size:.72rem; font-weight:600; margin-right:.35rem;
}}
.modulo-head {{
    background:{config.COLORES['fondo_suave']}; border-radius:12px; padding:.9rem 1.1rem; margin:.4rem 0 1rem;
}}
.modulo-head h3 {{ margin:0; color:{config.COLORES['primario_oscuro']}; }}
.modulo-head p  {{ margin:.3rem 0 0; color:#4a5a47; font-size:.86rem; }}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

storage.init_storage()


# ---------------------------------------------------------------------------
# Estado de sesión
# ---------------------------------------------------------------------------
if "usuario" not in st.session_state:
    st.session_state.usuario = None


def cerrar_sesion() -> None:
    st.session_state.usuario = None
    st.rerun()


# ---------------------------------------------------------------------------
# Pantalla de inicio de sesión
# ---------------------------------------------------------------------------
def pantalla_login() -> None:
    st.markdown(
        f"""
        <div class="bloque-hero">
            <h1>🌱 Repositorio Digital</h1>
            <p>{config.PROYECTO['programa']}</p>
            <p style="opacity:.8;font-size:.82rem;">Proyecto «{config.PROYECTO['nombre']}» — {config.PROYECTO['financiamiento']}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_form, col_info = st.columns([1, 1.1], gap="large")

    with col_form:
        st.subheader("Iniciar sesión")
        with st.form("login"):
            usuario = st.text_input("Usuario")
            password = st.text_input("Contraseña", type="password")
            enviar = st.form_submit_button("Ingresar", use_container_width=True, type="primary")
        if enviar:
            datos = auth.autenticar(usuario, password)
            if datos:
                st.session_state.usuario = datos
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")

        with st.expander("Credenciales de demostración"):
            st.caption("Solo para la maqueta. En producción se configuran en `secrets.toml`.")
            st.code("Docente     →  usuario: docente     contraseña: agro2025\n"
                    "Estudiante  →  usuario: estudiante  contraseña: agro2025")

    with col_info:
        st.subheader("Dos perfiles")
        st.markdown(
            "**👩‍🏫 Docentes** — suben guías, presentaciones, videos y evaluaciones, "
            "y administran el material por módulo y establecimiento.\n\n"
            "**🎓 Estudiantes** — consultan y descargan el material de cada módulo "
            "del programa de capacitación."
        )
        st.divider()
        st.caption(f"Módulos disponibles · {len(config.MODULOS)}  |  "
                   f"Establecimientos · {len(config.COLEGIOS)}")


# ---------------------------------------------------------------------------
# Componentes reutilizables
# ---------------------------------------------------------------------------
def cabecera_app() -> None:
    u = st.session_state.usuario
    rol_label = "Docente" if u["rol"] == "docente" else "Estudiante"
    st.markdown(
        f"""
        <div class="bloque-hero">
            <h1>🌱 Repositorio Digital · {config.PROYECTO['programa']}</h1>
            <p>Sesión: <b>{u['nombre']}</b> · Perfil <b>{rol_label}</b></p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def nombre_colegio(cid: str) -> str:
    c = config.colegio_por_id(cid)
    return c["nombre"] if c else cid


def etiqueta_modulo(num: int) -> str:
    m = config.modulo_por_num(num)
    return f"{m['icono']} M{num} · {m['nombre']}" if m else f"Módulo {num}"


def tarjeta_recurso(r: dict, permitir_eliminar: bool) -> None:
    """Dibuja una tarjeta de recurso con su botón de descarga / enlace."""
    with st.container():
        st.markdown('<div class="tarjeta">', unsafe_allow_html=True)
        cols = st.columns([4, 1.4])
        with cols[0]:
            st.markdown(f"**{r['titulo'] or '(sin título)'}**")
            if r.get("descripcion"):
                st.caption(r["descripcion"])
            tam = storage.formato_tamano(r.get("tamano_bytes", 0))
            st.markdown(
                f'<span class="pill">{r["categoria"]}</span>'
                f'<span class="pill">{nombre_colegio(r["colegio"])}</span>'
                f'<span class="meta">{r["fecha"][:10]} · por {r["subido_por"]}'
                + (f" · {tam}" if r.get("tipo") == "archivo" else " · enlace externo")
                + "</span>",
                unsafe_allow_html=True,
            )
        with cols[1]:
            if r.get("tipo") == "enlace" and r.get("url"):
                st.link_button("Abrir enlace ↗", r["url"], use_container_width=True)
            elif r.get("archivo"):
                contenido = storage.leer_archivo(r["archivo"])
                if contenido is not None:
                    st.download_button(
                        "Descargar ⬇",
                        data=contenido,
                        file_name=r.get("nombre_original") or r["archivo"],
                        use_container_width=True,
                        key=f"dl_{r['id']}",
                    )
                else:
                    st.caption("Archivo no disponible")
            if permitir_eliminar:
                if st.button("Eliminar 🗑", key=f"del_{r['id']}", use_container_width=True):
                    storage.eliminar_recurso(r["id"], st.session_state.usuario["nombre"])
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


def filtros_repositorio(key_prefix: str) -> tuple[str, str, str]:
    """Controles de filtro compartidos. Devuelve (modulo, categoria, texto)."""
    c1, c2, c3 = st.columns([1.2, 1.2, 1.6])
    with c1:
        opciones_mod = ["Todos"] + [etiqueta_modulo(m["num"]) for m in config.MODULOS]
        sel_mod = st.selectbox("Módulo", opciones_mod, key=f"{key_prefix}_mod")
    with c2:
        sel_cat = st.selectbox("Tipo de material", ["Todos"] + config.CATEGORIAS,
                               key=f"{key_prefix}_cat")
    with c3:
        texto = st.text_input("Buscar por título o descripción", key=f"{key_prefix}_txt")
    return sel_mod, sel_cat, texto


def aplicar_filtros(recursos, sel_mod, sel_cat, texto):
    res = recursos
    if sel_mod != "Todos":
        # La etiqueta tiene el formato "💧 M1 · Sondas...": extraemos el número.
        try:
            num = int(sel_mod.split("M")[1].split("·")[0].strip())
        except (IndexError, ValueError):
            num = None
        if num is not None:
            res = [r for r in res if r["modulo"] == num]
    if sel_cat != "Todos":
        res = [r for r in res if r["categoria"] == sel_cat]
    if texto:
        t = texto.lower()
        res = [r for r in res
               if t in (r.get("titulo", "") + " " + r.get("descripcion", "")).lower()]
    return res


def panel_metricas() -> None:
    recursos = storage.listar_recursos()
    total = len(recursos)
    conteo = storage.conteo_por_modulo()
    c1, c2, c3 = st.columns(3)
    c1.metric("Recursos cargados", total)
    c2.metric("Módulos con material", len([k for k, v in conteo.items() if v]))
    c3.metric("Establecimientos", len(config.COLEGIOS))


# ---------------------------------------------------------------------------
# Vista: catálogo de módulos (común a ambos roles)
# ---------------------------------------------------------------------------
def vista_modulos() -> None:
    st.subheader("Módulos del programa")
    conteo = storage.conteo_por_modulo()
    for m in config.MODULOS:
        n = conteo.get(m["num"], 0)
        st.markdown(
            f"""
            <div class="modulo-head">
              <h3>{m['icono']} Módulo {m['num']} · {m['nombre']}</h3>
              <p>{m['objetivo']}</p>
              <p><span class="pill">{m['horas']}</span>
                 <span class="pill">{m['tecnologia']}</span>
                 <span class="pill">{n} recurso(s)</span></p>
            </div>
            """,
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Vista: subir material (solo docentes)
# ---------------------------------------------------------------------------
def vista_subir() -> None:
    st.subheader("Subir material")
    st.caption("Comparte guías, presentaciones, videos y evaluaciones con los estudiantes.")

    with st.form("subir", clear_on_submit=True):
        c1, c2 = st.columns(2)
        with c1:
            modulo = st.selectbox(
                "Módulo", config.MODULOS,
                format_func=lambda m: f"{m['icono']} M{m['num']} · {m['nombre']}",
            )
            categoria = st.selectbox("Tipo de material", config.CATEGORIAS)
            colegio = st.selectbox(
                "Establecimiento", config.colegios_con_todos(),
                format_func=lambda c: c["nombre"],
            )
        with c2:
            titulo = st.text_input("Título del recurso")
            descripcion = st.text_area("Descripción (opcional)", height=92)

        tipo = st.radio("Origen del material", ["Archivo", "Enlace externo (video, Drive, etc.)"],
                        horizontal=True)
        archivo = None
        url = ""
        if tipo == "Archivo":
            archivo = st.file_uploader(
                "Selecciona un archivo",
                type=config.EXTENSIONES_PERMITIDAS,
            )
            st.caption("Para videos pesados conviene usar un enlace externo (YouTube, Drive).")
        else:
            url = st.text_input("Pega aquí la URL (https://...)")

        enviar = st.form_submit_button("Publicar en el repositorio", type="primary")

    if enviar:
        if not titulo.strip():
            st.error("Indica un título para el recurso.")
            return
        if tipo == "Archivo":
            if archivo is None:
                st.error("Debes seleccionar un archivo.")
                return
            nombre_alm, tam = storage.guardar_archivo(archivo.getvalue(), archivo.name)
            storage.agregar_recurso({
                "titulo": titulo, "descripcion": descripcion, "modulo": modulo["num"],
                "colegio": colegio["id"], "categoria": categoria, "tipo": "archivo",
                "archivo": nombre_alm, "nombre_original": archivo.name, "tamano_bytes": tam,
                "subido_por": st.session_state.usuario["nombre"],
            })
        else:
            if not url.strip().startswith("http"):
                st.error("Ingresa una URL válida que comience con http(s)://")
                return
            storage.agregar_recurso({
                "titulo": titulo, "descripcion": descripcion, "modulo": modulo["num"],
                "colegio": colegio["id"], "categoria": categoria, "tipo": "enlace",
                "url": url.strip(), "subido_por": st.session_state.usuario["nombre"],
            })
        st.success("✅ Material publicado correctamente.")


# ---------------------------------------------------------------------------
# Vista: explorar repositorio (ambos roles; docentes pueden eliminar)
# ---------------------------------------------------------------------------
def vista_explorar(es_docente: bool) -> None:
    st.subheader("Material disponible")
    sel_mod, sel_cat, texto = filtros_repositorio("exp")
    recursos = aplicar_filtros(storage.listar_recursos(), sel_mod, sel_cat, texto)

    if not recursos:
        st.info("Aún no hay material que coincida con el filtro.")
        return

    st.caption(f"{len(recursos)} recurso(s)")
    for r in recursos:
        tarjeta_recurso(r, permitir_eliminar=es_docente)


# ---------------------------------------------------------------------------
# Vista: historial y planilla (medios de verificación del proyecto)
# ---------------------------------------------------------------------------
def vista_seguimiento() -> None:
    st.subheader("Seguimiento del repositorio")
    st.caption("Medios de verificación del Producto 2: historial de acciones y "
               "planilla con el listado de recursos.")

    recursos = storage.listar_recursos()

    tab_plan, tab_hist = st.tabs(["📋 Planilla de recursos", "🕓 Historial de actividad"])

    with tab_plan:
        if recursos:
            df = pd.DataFrame([{
                "Título": r["titulo"],
                "Módulo": etiqueta_modulo(r["modulo"]),
                "Tipo material": r["categoria"],
                "Establecimiento": nombre_colegio(r["colegio"]),
                "Origen": r["tipo"],
                "Tamaño": storage.formato_tamano(r.get("tamano_bytes", 0)),
                "Subido por": r["subido_por"],
                "Fecha": r["fecha"][:16].replace("T", " "),
            } for r in recursos])
            st.dataframe(df, use_container_width=True, hide_index=True)

            buffer = BytesIO()
            with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                df.to_excel(writer, index=False, sheet_name="Recursos")
            st.download_button(
                "Descargar planilla (Excel) ⬇",
                data=buffer.getvalue(),
                file_name="listado_recursos_repositorio.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        else:
            st.info("Todavía no se han cargado recursos.")

    with tab_hist:
        eventos = storage.listar_eventos()
        if eventos:
            df_e = pd.DataFrame([{
                "Fecha": e["fecha"].replace("T", " "),
                "Usuario": e["usuario"],
                "Acción": e["accion"],
                "Detalle": e["detalle"],
            } for e in eventos])
            st.dataframe(df_e, use_container_width=True, hide_index=True)
        else:
            st.info("Sin actividad registrada aún.")


# ---------------------------------------------------------------------------
# Enrutamiento por rol
# ---------------------------------------------------------------------------
def app_docente() -> None:
    with st.sidebar:
        st.markdown("### 👩‍🏫 Panel docente")
        seccion = st.radio(
            "Ir a:",
            ["Inicio", "Subir material", "Explorar repositorio", "Seguimiento"],
            label_visibility="collapsed",
        )
        st.divider()
        if st.button("Cerrar sesión", use_container_width=True):
            cerrar_sesion()

    cabecera_app()
    if seccion == "Inicio":
        panel_metricas()
        st.divider()
        vista_modulos()
    elif seccion == "Subir material":
        vista_subir()
    elif seccion == "Explorar repositorio":
        vista_explorar(es_docente=True)
    elif seccion == "Seguimiento":
        vista_seguimiento()


def app_estudiante() -> None:
    with st.sidebar:
        st.markdown("### 🎓 Panel estudiante")
        seccion = st.radio(
            "Ir a:",
            ["Módulos", "Buscar material"],
            label_visibility="collapsed",
        )
        st.divider()
        if st.button("Cerrar sesión", use_container_width=True):
            cerrar_sesion()

    cabecera_app()
    if seccion == "Módulos":
        panel_metricas()
        st.divider()
        vista_modulos()
    elif seccion == "Buscar material":
        vista_explorar(es_docente=False)


# ---------------------------------------------------------------------------
# Punto de entrada
# ---------------------------------------------------------------------------
def main() -> None:
    if st.session_state.usuario is None:
        pantalla_login()
    elif st.session_state.usuario["rol"] == "docente":
        app_docente()
    else:
        app_estudiante()


if __name__ == "__main__":
    main()
