import builtins
import random
import time
from datetime import datetime, timedelta

import pytz

from src import auth, config, poster, reels, remover

chile_tz = pytz.timezone(config.TIMEZONE)


def print_chile(*args, **kwargs):
    now = datetime.now(chile_tz).strftime("[%H:%M:%S]")
    builtins.print(now, *args, **kwargs, flush=True)


print = print_chile


def segundos_a_horas_minutos(segundos):
    """Convierte segundos a formato horas:minutos."""
    horas = segundos // 3600
    minutos = (segundos % 3600) // 60
    return f"{horas}h {minutos}m"


def main():
    next_reels_scraper_run_at = datetime.now()
    next_poster_run_at = datetime.now()
    api = auth.login() if config.IS_ENABLED_REELS_SCRAPER or config.IS_ENABLED_AUTO_POSTER else None

    while True:
        now = datetime.now()

        if config.IS_ENABLED_REELS_SCRAPER and next_reels_scraper_run_at <= now:
            print("Scrapeando Reels...")
            try:
                reels.main(api)
            except Exception as e:
                print("[ERROR] Scraper fallo:", str(e))

            interval_hours = random.randint(config.SCRAPER_INTERVAL_MIN_HOURS, config.SCRAPER_INTERVAL_MAX_HOURS)
            interval_sec = interval_hours * 3600
            next_reels_scraper_run_at = now + timedelta(seconds=interval_sec)

            intervalo_legible = segundos_a_horas_minutos(interval_sec)
            print("Intervalo scraper:", intervalo_legible)
            print("Proximo Scraper:", next_reels_scraper_run_at.strftime("%Y-%m-%d %H:%M:%S"))

        if config.IS_ENABLED_AUTO_POSTER and next_poster_run_at <= now:
            print("Publicando Reel...")
            try:
                poster.main()
                print("Ejecutando limpieza de archivos publicados...")
                remover.main()
            except Exception as e:
                print("[ERROR] Poster o remover fallo:", str(e))

            interval_hours = random.randint(config.POSTING_INTERVAL_MIN_HOURS, config.POSTING_INTERVAL_MAX_HOURS)
            interval_sec = interval_hours * 3600
            next_poster_run_at = datetime.now() + timedelta(seconds=interval_sec)

            intervalo_legible = segundos_a_horas_minutos(interval_sec)
            print("Intervalo publicaciones:", intervalo_legible)
            print("Proxima publicacion:", next_poster_run_at.strftime("%Y-%m-%d %H:%M:%S"))

        time.sleep(1)


if __name__ == "__main__":
    main()
