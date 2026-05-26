# 🌱 Repositorio Digital — Programa de Capacitación Tecnológica para Escuelas Agrícolas

Maqueta de aplicación web (Streamlit) que funciona como **repositorio del material
de estudio** del proyecto **«Tecnología y Capital Humano para el Agro Sustentable»**
(Gobierno Regional de Coquimbo).

La app cubre el **Producto 2: Repositorio digital** comprometido en la matriz de
marco lógico, incluyendo sus medios de verificación: un **historial de actividad**
y una **planilla con el listado de recursos** exportable a Excel.

## Perfiles

| Perfil | Puede |
|--------|-------|
| 👩‍🏫 **Docente** | Subir guías, presentaciones, videos y evaluaciones; explorar y eliminar material; ver el seguimiento y exportar la planilla. |
| 🎓 **Estudiante** | Consultar los módulos y buscar/descargar el material disponible. |

## Módulos incluidos

El catálogo se basa en el "Resumen de Módulos" del programa:

1. 💧 Sondas de Humedad — *Sensor CropX*
2. 🛰️ Imágenes Satelitales — *Plataforma PLAS*
3. 🌤️ Información Climática — *Estaciones meteorológicas*
4. 📊 Estadística y Visualización de Datos — *Hojas de cálculo*
5. 💻 Software Agrícola — *Software de gestión predial*
6. 🚁 Manejo de Dron — *DJI Mavic 3 Multiespectral*

> **Nota:** los módulos 1–6 vienen del resumen oficial. El módulo 7 (Manejo de Dron)
> aparece en la carta Gantt de capacitaciones y se asocia al dron adquirido. Para
> ajustar la malla, edita la lista `MODULOS` en `config.py`.

## Estructura del proyecto

```
repositorio_agro/
├── app.py                  # Aplicación principal (login + vistas por rol)
├── config.py               # Colegios, módulos, categorías, usuarios demo
├── storage.py              # Capa de almacenamiento (única que toca el disco)
├── auth.py                 # Autenticación (secrets o usuarios demo)
├── requirements.txt
├── README.md
├── .gitignore
├── .streamlit/
│   ├── config.toml         # Tema visual + límite de subida
│   └── secrets.toml.example
└── data/                   # Generado en ejecución (contenido NO versionado)
    ├── uploads/            # Archivos subidos
    ├── repositorio.json    # Metadatos / planilla de recursos
    └── historial.jsonl     # Bitácora de acciones
```

## Ejecutar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

Se abre en `http://localhost:8501`. Credenciales de demostración:

```
Docente     → usuario: docente     contraseña: agro2025
Estudiante  → usuario: estudiante  contraseña: agro2025
```

## Subir a GitHub

```bash
git init
git add .
git commit -m "Maqueta repositorio digital agro sustentable"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/repositorio-agro.git
git push -u origin main
```

El `.gitignore` evita versionar el material subido y los secretos.

## Desplegar en Streamlit Community Cloud

1. Entra a [share.streamlit.io](https://share.streamlit.io) e inicia sesión con GitHub.
2. **New app** → elige el repositorio, rama `main` y archivo `app.py`.
3. **Deploy**. En 1–2 minutos tendrás una URL pública.
4. (Recomendado) En **Settings → Secrets**, pega los usuarios reales con el formato
   de `.streamlit/secrets.toml.example`.

## Usuarios reales (producción)

Copia `secrets.toml.example` a `.streamlit/secrets.toml` y define los usuarios.
Mientras exista la sección `[users]`, reemplaza a los usuarios demo.

```toml
[users.docente1]
password = "clave-segura"
nombre = "María Pérez"
rol = "docente"
```

## ⚠️ Importante: persistencia de archivos

Streamlit Community Cloud usa un sistema de archivos **efímero**: el material subido
se pierde cuando la app se reinicia. **Para la maqueta y demostraciones está bien**,
pero **no uses Streamlit Cloud como almacenamiento definitivo**.

## Llevar a producción (servidor definitivo)

Toda la persistencia está aislada en `storage.py`. Para migrar, reescribe sus
funciones manteniendo la misma interfaz. Opciones recomendadas:

- **Supabase** (PostgreSQL + Storage): persistente y con plan gratuito.
- **Amazon S3 / Cloudflare R2**: para los archivos, con metadatos en una base de datos.
- **Servidor propio**: volumen persistente para `data/` + respaldo periódico.

Otras mejoras sugeridas para el servidor final: autenticación robusta (OAuth o
proveedor institucional), control de versiones de archivos y registro de descargas.
