import os

from src import config
from src.utils_excel import leer_excel

def eliminar_archivo(path):
    """Elimina un archivo si existe, silencioso si no existe"""
    if os.path.exists(path):
        try:
            os.remove(path)
            print(f"[OK] Eliminado: {path}")
        except PermissionError:
            print(f"[ERROR] Permiso denegado: {path}")
        except Exception as e:
            print(f"[ERROR] Fallo al eliminar {path}: {e}")

def limpiar_archivos_de_media_id(media_id):
    """
    Elimina todos los archivos relacionados a un media_id:
    - {id}.mp4
    - {id}_safe.mp4
    - {id}_safe.mp4.jpg  (miniatura generada por Instagram al subir)
    - {id}_safe.jpg
    - {id}.jpg
    - {id}_trimmed.mp4
    - {id}_safe_trimmed.mp4
    """
    base = config.DOWNLOAD_DIR / media_id
    candidatos = [
        f"{base}.mp4",
        f"{base}_safe.mp4",
        f"{base}_safe.mp4.jpg",
        f"{base}_safe.jpg",
        f"{base}.jpg",
        f"{base}_trimmed.mp4",
        f"{base}_safe_trimmed.mp4",
    ]
    for path in candidatos:
        eliminar_archivo(path)

def main():
    print("[INFO] Iniciando limpieza de archivos publicados...")
    df = leer_excel(config.REELS_EXCEL)
    publicados = df[df["publicado"] == 1]["media_id"].astype(str).tolist()

    if not publicados:
        print("[INFO] No hay reels publicados para limpiar")
        return

    print(f"[INFO] {len(publicados)} reels publicados en Excel")

    for media_id in publicados:
        limpiar_archivos_de_media_id(media_id)

    archivos_restantes = [f for f in os.listdir(config.DOWNLOAD_DIR) if os.path.isfile(config.DOWNLOAD_DIR / f)]

    for archivo in archivos_restantes:
        for pub_id in publicados:
            if archivo.startswith(pub_id):
                path = config.DOWNLOAD_DIR / archivo
                print(f"[INFO] Huerfano encontrado, eliminando: {archivo}")
                eliminar_archivo(path)
                break

    print("[INFO] Limpieza completada.")

if __name__ == "__main__":
    main()
