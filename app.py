import io
import re
from collections import Counter

import streamlit as st
from pypdf import PdfReader

# ---------- Utilidades de texto ----------

SPANISH_STOPWORDS = {
    "de", "la", "que", "el", "en", "y", "a", "los", "del", "se", "las", "por",
    "un", "para", "con", "no", "una", "su", "al", "lo", "como", "más", "pero",
    "sus", "le", "ya", "o", "este", "sí", "porque", "esta", "entre", "cuando",
    "muy", "sin", "sobre", "también", "me", "hasta", "hay", "donde", "quien",
    "desde", "todo", "nos", "durante", "todos", "uno", "les", "ni", "contra",
    "otros", "ese", "eso", "ante", "ellos", "e", "esto", "mí", "antes", "algunos",
    "qué", "unos", "yo", "otro", "otras", "otra", "él", "tanto", "esa", "estos",
    "mucho", "quienes", "nada", "muchos", "cual", "poco", "ella", "estar",
    "estas", "algunas", "algo", "nosotros", "mi", "mis", "tú", "te", "ti",
    "tu", "tus", "ellas", "nosotras", "vosostros", "vosostras", "os", "mío",
    "mía", "míos", "mías", "tuyo", "tuya", "tuyos", "tuyas", "suyo", "suya",
    "suyos", "suyas", "nuestro", "nuestra", "nuestros", "nuestras", "vuestro",
    "vuestra", "vuestros", "vuestras", "esos", "esas", "estoy", "estás", "está",
    "estamos", "estáis", "están", "esté", "estés", "estemos", "estéis", "estén",
    "estaré", "estarás", "estará", "estaremos", "estaréis", "estarán"
}


def limpiar_texto(texto: str) -> str:
    if not texto:
        return ""
    texto = texto.lower()
    texto = texto.replace("\n", " ")
    texto = re.sub(r"[^a-záéíóúüñ0-9\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def tokenizar(texto: str):
    texto = limpiar_texto(texto)
    if not texto:
        return []
    tokens = texto.split(" ")
    tokens = [t for t in tokens if t and t not in SPANISH_STOPWORDS]
    return tokens


def extraer_keywords_oferta(oferta: str, top_n: int = 40):
    tokens = tokenizar(oferta)
    tokens = [t for t in tokens if len(t) > 3]
    if not tokens:
        return []

    freq = Counter(tokens)
    keywords = [palabra for palabra, _ in freq.most_common(top_n)]
    return keywords


def analizar_cv_vs_oferta(cv_texto: str, oferta_texto: str):
    keywords_oferta = extraer_keywords_oferta(oferta_texto)
    tokens_cv = set(tokenizar(cv_texto))

    presentes = [k for k in keywords_oferta if k in tokens_cv]
    ausentes = [k for k in keywords_oferta if k not in tokens_cv]

    total = len(keywords_oferta) if keywords_oferta else 1
    score = round(100 * len(presentes) / total, 1)

    return {
        "keywords_oferta": keywords_oferta,
        "presentes": presentes,
        "ausentes": ausentes,
        "score": score,
    }


def checklist_formato(cv_texto: str):
    longitud = len(cv_texto)

    recomendaciones = []
    avisos = []

    if longitud < 800:
        avisos.append("El CV parece muy corto. Considera desarrollar un poco más tu experiencia.")
    elif longitud > 8000:
        avisos.append("El CV parece muy largo. Intenta resumirlo a 1–2 páginas para que sea más fácil de leer.")

    secciones_recomendadas = [
        "experiencia", "formación", "educación", "idiomas",
        "habilidades", "skills", "perfil"
    ]
    texto_min = cv_texto.lower()
    secciones_presentes = [s for s in secciones_recomendadas if s in texto_min]

    if len(secciones_presentes) < 3:
        avisos.append(
            "No se detectan muchas secciones típicas (Experiencia, Formación, Idiomas...). "
            "Revisa los títulos de sección."
        )
    else:
        recomendaciones.append(
            "Se detectan secciones típicas de CV (por ejemplo: {}).".format(
                ", ".join(secciones_presentes)
            )
        )

    return {
        "avisos": avisos,
        "recomendaciones": recomendaciones,
    }


def extraer_texto_pdf(file) -> str:
    """
    Extrae texto de un PDF subido desde Streamlit (UploadedFile).
    Devuelve todo el texto concatenado.
    """
    try:
        bytes_data = file.read()
        reader = PdfReader(io.BytesIO(bytes_data))
        textos = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            textos.append(page_text)
        return "\n".join(textos)
    except Exception:
        return ""


# ---------- Interfaz Streamlit ----------

def main():
    st.set_page_config(
        page_title="ATS CV Analyzer",
        page_icon="📄",
        layout="wide",
    )

    if "cv_texto" not in st.session_state:
        st.session_state["cv_texto"] = ""

    st.title("📄 ATS CV Analyzer (MVP)")
    st.write(
        "Herramienta sencilla para comprobar cómo de bien se alinea tu CV con una oferta "
        "de trabajo y si cumple buenas prácticas básicas para filtros ATS."
    )

    st.markdown("### 1. Sube tu CV (PDF) o pégalo en texto")

    col_cv1, col_cv2 = st.columns(2)

    with col_cv1:
        cv_file = st.file_uploader(
            "Sube tu CV en formato PDF",
            type=["pdf"],
            help="Idealmente un PDF de texto (no escaneado en imagen)."
        )

        if cv_file is not None:
            if st.button("📥 Leer texto del PDF"):
                with st.spinner("Extrayendo texto del PDF..."):
                    texto_extraido = extraer_texto_pdf(cv_file)
                if texto_extraido.strip():
                    st.success(
                        "Texto extraído correctamente. "
                        "Revisa y edita si es necesario en el cuadro de la derecha."
                    )
                    st.session_state["cv_texto"] = texto_extraido
                else:
                    st.error(
                        "No se ha podido extraer texto del PDF. "
                        "Es posible que sea un PDF escaneado como imagen."
                    )

    with col_cv2:
        cv_texto = st.text_area(
            "O pega aquí el contenido de tu CV (texto plano).",
            height=260,
            value=st.session_state.get("cv_texto", ""),
            placeholder="Ejemplo: Perfil profesional, experiencia, formación, habilidades...",
        )
        # Actualizar sesión si la persona edita manualmente
        st.session_state["cv_texto"] = cv_texto

    st.markdown("### 2. Pega la oferta de trabajo")
    oferta_texto = st.text_area(
        "Pega aquí la descripción de la oferta (funciones, requisitos, etc.).",
        height=260,
        placeholder="Ejemplo: Responsabilidades del puesto, requisitos, habilidades necesarias...",
    )

    analizar = st.button("🔍 Analizar CV vs Oferta", type="primary")

    if analizar:
        if not cv_texto.strip() or not oferta_texto.strip():
            st.error("Por favor, introduce tanto el texto de tu CV como el de la oferta.")
            return

        with st.spinner("Analizando coincidencias y formato..."):
            resultado_match = analizar_cv_vs_oferta(cv_texto, oferta_texto)
            resultado_formato = checklist_formato(cv_texto)

        st.markdown("## Resultado de coincidencia con la oferta")

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Coincidencia estimada", f"{resultado_match['score']} %")
        with col2:
            st.write("Palabras clave extraídas de la oferta:", len(resultado_match["keywords_oferta"]))

        st.progress(resultado_match["score"] / 100.0)

        st.markdown("### Palabras clave de la oferta detectadas en tu CV")
        if resultado_match["presentes"]:
            st.success(", ".join(resultado_match["presentes"]))
        else:
            st.info("No se han detectado palabras clave claras de la oferta en el texto de tu CV.")

        st.markdown("### Palabras clave que faltan en tu CV")
        if resultado_match["ausentes"]:
            st.warning(
                "No se detectan estas palabras de la oferta en tu CV. "
                "Si realmente tienes esa experiencia o habilidad, intenta integrarlas de forma natural:\n\n"
                + ", ".join(resultado_match["ausentes"])
            )
        else:
            st.success("Todas las palabras clave más frecuentes de la oferta aparecen en tu CV. ¡Buen trabajo!")

        st.markdown("## Checklist básico de formato ATS-friendly")

        if resultado_formato["avisos"]:
            st.subheader("⚠️ Avisos")
            for a in resultado_formato["avisos"]:
                st.error(a)
        else:
            st.success("No se han detectado problemas de longitud o estructura evidentes en el texto.")

        if resultado_formato["recomendaciones"]:
            st.subheader("✅ Recomendaciones")
            for r in resultado_formato["recomendaciones"]:
                st.write("- " + r)

        st.markdown("### Sugerencias generales")
        st.markdown(
            """
- Usa un formato limpio: una sola columna, sin tablas ni imágenes en el CV final.
- Títulos de sección claros: **Experiencia profesional**, **Formación**, **Idiomas**, **Competencias**.
- Adapta el CV a cada oferta usando las palabras clave realmente relevantes para tu perfil.
            """
        )


if __name__ == "__main__":
    main()
