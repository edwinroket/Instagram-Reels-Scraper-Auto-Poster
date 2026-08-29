import os

import streamlit as st
from instagrapi import Client

from src import config
from src.utils_excel import guardar_reel, leer_excel


def obtener_client_autenticado():
    """Inicializa instagrapi usando la sesion activa del bot."""
    cl = Client()
    if config.SESSION_FILE.exists():
        cl.load_settings(str(config.SESSION_FILE))
        return cl
    return None


def agregar_reel_manual(url_reel, cuenta_origen):
    url_reel = url_reel.strip()
    cuenta_origen = cuenta_origen.strip() or "manual_mix"

    if not url_reel:
        return False, "El enlace no puede estar vacio."

    try:
        cl = obtener_client_autenticado()
        if not cl:
            return False, "No se pudo cargar la sesion del bot."

        print(f"[DASHBOARD] Extrayendo ID del Reel manual: {url_reel}")
        media_pk = cl.media_pk_from_url(url_reel)
        media_id = str(media_pk)

        df = leer_excel(config.REELS_EXCEL)
        if not df.empty and "media_id" in df.columns:
            if media_id in df["media_id"].astype(str).values:
                return False, "Este Reel ya ha sido registrado previamente."

        print(f"[DASHBOARD] Descargando Reel {media_id} de forma directa...")
        video_path = cl.video_download(media_pk, folder=str(config.DOWNLOAD_DIR))

        nuevo_path = config.DOWNLOAD_DIR / f"{media_id}.mp4"
        if os.path.exists(video_path) and video_path != str(nuevo_path):
            os.rename(video_path, nuevo_path)

        info = cl.media_info(media_pk)
        caption = info.caption_text or "Manual mix video"
        likes = info.like_count or 0

        guardar_reel(config.REELS_EXCEL, cuenta_origen, media_id, url_reel, caption, likes=likes)

        print(f"[OK] Reel manual {media_id} inyectado exitosamente en la cola de subidas.")
        return True, f"Reel {media_id} agregado correctamente a la cola de pendientes."
    except Exception as e:
        print(f"[DASHBOARD ERROR] Fallo la inyeccion del Reel: {e}")
        return False, f"Error al procesar el Reel: {str(e)}"


def _load_dashboard_data():
    df = leer_excel(config.REELS_EXCEL)
    if df.empty:
        return df
    df = df.copy()
    df["media_id"] = df["media_id"].astype(str)
    return df


def render_dashboard():
    st.set_page_config(
        page_title="Instagram Reels Dashboard",
        page_icon="🎬",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(circle at top left, rgba(255, 132, 0, 0.18), transparent 28%),
                radial-gradient(circle at top right, rgba(227, 28, 121, 0.16), transparent 30%),
                linear-gradient(180deg, #fff7ef 0%, #fffdf8 100%);
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        .panel {
            background: rgba(255, 255, 255, 0.84);
            border: 1px solid rgba(31, 41, 55, 0.08);
            border-radius: 18px;
            padding: 1.2rem 1.4rem;
            box-shadow: 0 18px 40px rgba(15, 23, 42, 0.06);
        }
        .hero {
            padding: 1.4rem 1.6rem;
            border-radius: 24px;
            background: linear-gradient(135deg, #111827 0%, #1f2937 45%, #7c2d12 100%);
            color: white;
            margin-bottom: 1rem;
        }
        .hero h1 {
            margin: 0;
            font-size: 2.2rem;
        }
        .hero p {
            margin: 0.4rem 0 0 0;
            color: rgba(255,255,255,0.82);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="hero">
            <h1>Instagram Reel Queue</h1>
            <p>Administra pendientes, revisa el estado de la cola e inyecta reels manualmente.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    df = _load_dashboard_data()
    total = len(df)
    publicados = int((df["publicado"] == 1).sum()) if not df.empty else 0
    pendientes = int((df["publicado"] == 0).sum()) if not df.empty else 0
    likes_promedio = round(df["likes"].fillna(0).mean(), 1) if not df.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total", total)
    c2.metric("Pendientes", pendientes)
    c3.metric("Publicados", publicados)
    c4.metric("Likes promedio", likes_promedio)

    left, right = st.columns([1.05, 1.35], gap="large")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Agregar Reel Manual")
        with st.form("agregar_reel_form", clear_on_submit=False):
            url_reel = st.text_input("URL del Reel", placeholder="https://www.instagram.com/reel/...")
            cuenta_origen = st.text_input("Cuenta origen", value="manual_mix")
            submitted = st.form_submit_button("Agregar a la cola", use_container_width=True)

        if submitted:
            ok, message = agregar_reel_manual(url_reel, cuenta_origen)
            if ok:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

        st.caption(f"Sesion activa: {'si' if config.SESSION_FILE.exists() else 'no'}")
        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.subheader("Cola actual")
        if df.empty:
            st.info("Aun no hay reels registrados en el Excel.")
        else:
            vista = df.sort_values(["publicado", "likes"], ascending=[True, False]).copy()
            vista["estado"] = vista["publicado"].map({0: "Pendiente", 1: "Publicado"})
            columnas = ["estado", "perfil", "media_id", "likes", "fecha_descarga", "url"]
            st.dataframe(vista[columnas], use_container_width=True, hide_index=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("")
    st.subheader("Resumen por cuenta")
    if df.empty:
        st.info("No hay datos para resumir todavia.")
    else:
        resumen = (
            df.groupby("perfil", as_index=False)
            .agg(
                reels=("media_id", "count"),
                likes_promedio=("likes", "mean"),
                pendientes=("publicado", lambda s: int((s == 0).sum())),
                publicados=("publicado", lambda s: int((s == 1).sum())),
            )
            .sort_values(["pendientes", "reels"], ascending=[False, False])
        )
        resumen["likes_promedio"] = resumen["likes_promedio"].round(1)
        st.dataframe(resumen, use_container_width=True, hide_index=True)


if __name__ == "__main__":
    render_dashboard()
