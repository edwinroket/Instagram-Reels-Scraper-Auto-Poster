import os
import sys
import subprocess
from types import ModuleType

class DummyClip:
    def __init__(self, *args, **kwargs):
        self.duration = 10
    
    def save_frame(self, *args, **kwargs):
        # Absorbe cualquier parametro dinamico (*args, **kwargs) sin importar el orden,
        # evitando el error de multiples valores para un argumento.
        pass
        
    def close(self, *args, **kwargs):
        pass

# Inyectamos el arbol de modulos ficticio en el sistema de Python
moviepy_mock = ModuleType("moviepy")
moviepy_editor_mock = ModuleType("moviepy.editor")
moviepy_mock.VideoFileClip = DummyClip
moviepy_editor_mock.VideoFileClip = DummyClip

sys.modules["moviepy"] = moviepy_mock
sys.modules["moviepy.editor"] = moviepy_editor_mock
# -------------------------------------------------

from instagrapi import Client

from src import config
from src.utils_excel import leer_excel, marcar_publicado

# --- Funciones de ayuda ---
def ensure_compatible_video(input_path):
    output_path = input_path.replace(".mp4", "_safe.mp4")
    if os.path.exists(output_path):
        return output_path
    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-c:v", "libx264", "-crf", "23", "-preset", "fast",
        "-c:a", "aac", "-b:a", "128k",
        output_path
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_path

def generar_miniatura_ffmpeg(video_path):
    """
    Extrae el primer fotograma del video usando FFmpeg de forma ultra-flexible.
    Asegura la creacion del .jpg para que la subida tenga portada real.
    """
    thumb_path = video_path + ".jpg"
    if os.path.exists(thumb_path):
        return thumb_path
        
    cmd1 = [
        "ffmpeg", "-y", "-ss", "00:00:00.100", "-i", video_path,
        "-vframes", "1", "-q:v", "2", thumb_path
    ]
    cmd2 = [
        "ffmpeg", "-y", "-i", video_path,
        "-vframes", "1", "-q:v", "2", thumb_path
    ]
    try:
        subprocess.run(cmd1, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[OK] Miniatura pre-generada con FFmpeg (Intento 1): {thumb_path}")
        return thumb_path
    except Exception:
        try:
            subprocess.run(cmd2, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print(f"[OK] Miniatura pre-generada con FFmpeg (Intento 2 de respaldo): {thumb_path}")
            return thumb_path
        except Exception as e:
            print(f"[ERROR CRITICO] FFmpeg no pudo procesar este video: {e}")
            return None

def remove_file(file_path):
    """Elimina un archivo si existe"""
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
            print(f"[OK] Archivo eliminado: {file_path}")
    except Exception as e:
        print(f"[WARN] No se pudo eliminar {file_path}: {e}")

def remove_instagram_thumbnails(video_path):
    """Elimina miniaturas .jpg que Instagram genera al subir (_safe.mp4.jpg)"""
    for suffix in [".jpg", ".mp4.jpg"]:
        thumb = video_path + ".jpg" if not video_path.endswith(".jpg") else video_path
        thumb2 = video_path.replace(".mp4", "_safe.mp4") + ".jpg"
        for t in [thumb, thumb2]:
            if os.path.exists(t):
                try:
                    os.remove(t)
                    print(f"[OK] Miniatura eliminada: {t}")
                except Exception:
                    pass

# --- Clase manager ---
class InstagramManagerWrapper:
    def __init__(self):
        self.client = Client()
        self.session_file = str(config.SESSION_FILE)

    def load_session(self):
        if os.path.exists(self.session_file):
            try:
                self.client.load_settings(self.session_file)
                print("[OK] Sesion cargada desde archivo")
                return True
            except Exception as e:
                print("[ERROR] Error cargando sesion:", e)
        return False

    def save_session(self):
        try:
            self.client.dump_settings(self.session_file)
            print("[OK] Sesion guardada")
        except Exception as e:
            print("[ERROR] Error guardando sesion:", e)

    def validate_session(self):
        try:
            result = self.client.private_request(f"users/{config.USERNAME}/usernameinfo/")
            return "user" in result
        except Exception as e:
            print("[WARN] Validacion de sesion fallo, intentando login completo:", e)
            return False

    def login(self):
        if self.load_session() and self.validate_session():
            print("[OK] Sesion valida")
            return True
        print("[INFO] Iniciando login completo...")
        self.client.login(config.USERNAME, config.PASSWORD)
        self.save_session()
        print("[OK] Login completo")
        return True

# --- Main ---
def main():
    df = leer_excel(config.REELS_EXCEL)
    pendientes = df[df["publicado"] == 0]

    if pendientes.empty:
        print("[INFO] No hay reels pendientes")
        return

    manager = InstagramManagerWrapper()
    if not manager.login():
        print("[ERROR] No se pudo iniciar sesion")
        return

    for fila in pendientes.itertuples():
        media_id = str(fila.media_id)
        media_path = os.path.join(config.DOWNLOAD_DIR, f"{media_id}.mp4")

        if not os.path.exists(media_path):
            print("[WARN] Archivo no encontrado:", media_path)
            marcar_publicado(config.REELS_EXCEL, media_id)
            continue

        safe_video = None
        thumb_video = None
        try:
            print(f"[INFO] Preparando reel {media_id} para subir...")
            safe_video = ensure_compatible_video(media_path)
            
            # Generamos la miniatura real con FFmpeg para la portada de Instagram
            thumb_video = generar_miniatura_ffmpeg(safe_video)

            print(f"[INFO] Subiendo reel {media_id} a Reels...")
            # instagrapi llamara a nuestro Mock falso, pasara de largo sin errores y subira el video
            media_obj = manager.client.clip_upload(safe_video, caption=config.HASHTAGS)
            print(f"[OK] Publicacion en Reels exitosa: {media_obj.code}")

            marcar_publicado(config.REELS_EXCEL, media_id)
            return

        except Exception as e:
            err = str(e).lower()
            if "login_required" in err:
                print(f"[ERROR] Sesion perdida durante subida: {e}")
                if config.SESSION_FILE.exists():
                    os.remove(config.SESSION_FILE)
                return
            elif "feedback_required" in err:
                print(f"[WARN] Reel {media_id} bloqueado temporalmente por Instagram.")
                marcar_publicado(config.REELS_EXCEL, media_id)
            else:
                print("[ERROR] Al publicar reel:", media_id, e)
                marcar_publicado(config.REELS_EXCEL, media_id)
        finally:
            remove_file(safe_video)
            remove_file(thumb_video)
            if safe_video:
                remove_instagram_thumbnails(safe_video)

    print("[INFO] No se pudo publicar ningun reel valido.")

if __name__ == "__main__":
    main()
