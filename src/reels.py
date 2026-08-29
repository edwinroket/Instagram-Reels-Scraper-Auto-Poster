# -*- coding: utf-8 -*-
import random
import time

import requests

from src import config
from src.utils_excel import guardar_reel

# Palabras clave que indican que es promo o publicidad
PALABRAS_BANEADAS = [
    "bitfortunecom",
    "casino",
    "bet",
    "apuestas",
    "win money",
    "link in bio",
    "promo",
    "collab"
]

def es_caption_valido(caption):
    caption_lower = caption.lower()
    for palabra in PALABRAS_BANEADAS:
        if palabra in caption_lower:
            return False
    return True

def descargar_video(video_url, filename):
    config.DOWNLOAD_DIR.mkdir(exist_ok=True)
    filepath = config.DOWNLOAD_DIR / filename
    try:
        r = requests.get(video_url, stream=True, timeout=60)
        r.raise_for_status()
        with open(filepath, "wb") as f:
            for chunk in r.iter_content(chunk_size=1024):
                if chunk:
                    f.write(chunk)
        return str(filepath)
    except Exception as e:
        print(f"[ERROR] No se pudo descargar {video_url}: {str(e)}")
        return None

def obtener_user_id_con_reintento(api, cuenta, max_intentos=3):
    """Obtiene el user_id con reintentos en caso de 429"""
    for intento in range(1, max_intentos + 1):
        try:
            user_id = api.user_id_from_username(cuenta)
            return user_id
        except Exception as e:
            err = str(e).lower()
            if "429" in err or "too many" in err or "retryerror" in err:
                espera = 60 * intento + random.randint(30, 60)
                print(f"[WARN] 429 en {cuenta} (intento {intento}/{max_intentos}). Esperando {espera}s...")
                time.sleep(espera)
            else:
                print(f"[ERROR] No se pudo obtener user_id de {cuenta}: {e}")
                return None
    print(f"[ERROR] Se agotaron los intentos para {cuenta}")
    return None

def obtener_top_reels_por_likes(api, cuenta, total_a_descargar=5, total_a_analizar=10):
    """Obtiene los X reels con mas likes de los ultimos Y reels"""
    try:
        user_id = obtener_user_id_con_reintento(api, cuenta)
        if not user_id:
            return []

        time.sleep(random.uniform(45, 75))
        medias = api.user_medias_v1(user_id, amount=total_a_analizar)

        reels_con_likes = []

        for media in medias:
            time.sleep(random.uniform(3, 7))
            if media.media_type not in [2, 8]:
                continue

            url = f"https://www.instagram.com/reel/{media.code}/"
            caption = media.caption_text if media.caption_text else ""

            if not es_caption_valido(caption):
                print(f"[SKIP] Reel filtrado (posible promo): {caption[:80]}...")
                continue

            likes = getattr(media, "like_count", 0)

            reels_con_likes.append({
                "media": media,
                "likes": likes,
                "url": url,
                "caption": caption,
                "media_id": str(media.pk),
            })

        reels_con_likes.sort(key=lambda x: x["likes"], reverse=True)
        top_reels = reels_con_likes[:total_a_descargar]

        print(f"[INFO] {cuenta}: Analizados {len(medias)} reels, seleccionados {len(top_reels)} con mas likes")

        return top_reels

    except Exception as e:
        err = str(e).lower()
        if "429" in err or "too many" in err or "retryerror" in err:
            print(f"[WARN] Limite de requests alcanzado scrapeando {cuenta}. Saltando cuenta.")
        else:
            print(f"[ERROR] Al obtener reels de {cuenta}: {str(e)}")
        return []

def main(api):
    if not config.ACCOUNTS:
        print("[WARN] No hay cuentas configuradas en INSTAGRAM_ACCOUNTS")
        return

    min_cuentas = 1 if len(config.ACCOUNTS) == 1 else 2
    num_cuentas = random.randint(min_cuentas, min(3, len(config.ACCOUNTS)))
    cuentas_seleccionadas = random.sample(config.ACCOUNTS, num_cuentas)
    print("Cuentas seleccionadas:", cuentas_seleccionadas)

    print("="*60)
    print(f"Scrapeando {num_cuentas} cuentas - Buscando los {config.TOP_REELS_TO_DOWNLOAD} con mas likes de los ultimos {config.TOTAL_REELS_TO_ANALYZE}")
    print("="*60)

    descargados = 0

    for i, cuenta in enumerate(cuentas_seleccionadas, start=1):
        if i > 1:
            espera = random.uniform(180, 240)
            print(f"[INFO] Esperando {int(espera)}s antes de siguiente cuenta...")
            time.sleep(espera)

        print(f"[{i}/{num_cuentas}] Scrapeando: {cuenta}")

        try:
            top_reels = obtener_top_reels_por_likes(
                api,
                cuenta,
                total_a_descargar=config.TOP_REELS_TO_DOWNLOAD,
                total_a_analizar=config.TOTAL_REELS_TO_ANALYZE
            )

            for reel_data in top_reels:
                media = reel_data["media"]
                media_id = reel_data["media_id"]
                url = reel_data["url"]
                caption = reel_data["caption"]
                likes = reel_data["likes"]

                print(f"[INFO] Reel con {likes} likes: {caption[:60]}...")

                guardado = guardar_reel(
                    config.REELS_EXCEL,
                    perfil=cuenta,
                    media_id=media_id,
                    url=url,
                    caption=caption,
                    likes=likes
                )

                if not guardado:
                    print(f"[SKIP] Reel ya registrado {media_id}")
                    continue

                video_url = getattr(media, "video_url", None)
                if video_url:
                    filename = f"{media_id}.mp4"
                    path = descargar_video(video_url, filename)
                    if path:
                        print(f"[OK] Reel descargado en {path} (Likes: {likes})")
                        descargados += 1

                print(f"[OK] Reel guardado en Excel {media_id}")

        except Exception as e:
            print(f"[ERROR] Al scrapear {cuenta}: {str(e)}")

    print("="*60)
    print(f"[RESUMEN] {descargados} reels descargados en total (top por likes)")
    print("="*60)
