# ATS CV Analyzer (MVP)

Pequeña aplicación web en Streamlit para analizar cómo de bien se alinea un CV con una oferta de trabajo y dar recomendaciones básicas para superar filtros ATS.

## Funcionalidades

- Introducir el CV en texto plano.
- Introducir la descripción de una oferta de trabajo.
- Extraer palabras clave frecuentes de la oferta.
- Calcular una puntuación de coincidencia (0–100 %) entre CV y oferta.
- Listar palabras clave presentes y ausentes en el CV.
- Checklist básico de longitud y estructura del CV.

## Tecnologías

- Python
- Streamlit

## Cómo ejecutar en local

1. Clona el repositorio:

```bash
git clone https://github.com/TU_USUARIO/ats-cv-analyzer.git
cd ats-cv-analyzer
```

2. (Opcional, recomendado) Crea un entorno virtual:

```bash
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\\Scripts\\activate
```

3. Instala dependencias:

```bash
pip install -r requirements.txt
```

4. Ejecuta la app:

```bash
streamlit run app.py
```

5. Abre el navegador en `http://localhost:8501`.

## Despliegue

La app está pensada para desplegarse fácilmente en:

- [Streamlit Community Cloud](https://streamlit.io/cloud)
- Railway, Render u otras plataformas compatibles con Python + `requirements.txt`.

Solo tienes que conectar este repositorio de GitHub y seleccionar `app.py` como archivo principal.
