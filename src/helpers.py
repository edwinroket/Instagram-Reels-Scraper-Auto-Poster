# helpers.py
from src import config


def load_all_config():
    """Crea las carpetas necesarias si no existen."""
    for directory in [config.DOWNLOAD_DIR, config.DATABASE_DIR]:
        directory.mkdir(exist_ok=True)
        print(f"[OK] Carpeta lista: {directory}")
