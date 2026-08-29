# Instagram Reels & YouTube Shorts Auto Scraper y Poster

Bot para:

- Scrappear Reels de Instagram y Shorts de YouTube.
- Evitar duplicados usando Excel como base de datos local.
- Publicar automáticamente en Instagram.
- Limpiar archivos descargados después de publicar.

## Instalación

```bash
git clone <repo_url>
cd Instagram-Reels-Scraper-Auto-Poster
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

## Configuración

Edita `.env`:

```env
INSTAGRAM_USERNAME=tu_usuario_instagram
INSTAGRAM_PASSWORD=tu_password_instagram
INSTAGRAM_ACCOUNTS=perfil1,perfil2,perfil3
POST_HASHTAGS=#ejemplo #reels
```

Variables útiles:

- `INSTAGRAM_ACCOUNTS`: lista separada por comas.
- `YOUTUBE_API_KEY`: obligatoria si activas scraping de YouTube.
- `YOUTUBE_CHANNEL_LINKS`: IDs de canal separados por comas.
- `SCRAPER_INTERVAL_MIN_HOURS` y `SCRAPER_INTERVAL_MAX_HOURS`: rango aleatorio para scraping.
- `POSTING_INTERVAL_MIN_HOURS` y `POSTING_INTERVAL_MAX_HOURS`: rango aleatorio para publicación.

## Ejecución

```bash
python app.py
```

Para generar una nueva sesión:

```bash
python generar_sesion.py
```

Para levantar el dashboard manual:

```bash
streamlit run dashboard.py
```

## Estructura

```text
.
├── app.py
├── dashboard.py
├── generar_sesion.py
├── src/
│   ├── auth.py
│   ├── config.py
│   ├── dashboard.py
│   ├── generar_sesion.py
│   ├── helpers.py
│   ├── main.py
│   ├── poster.py
│   ├── reels.py
│   ├── remover.py
│   ├── shorts.py
│   └── utils_excel.py
├── database/
├── downloads/
├── templates/
├── .env.example
└── requirements.txt
```

## GitHub

El repo ahora ignora:

- `.env`
- `session.json`
- `downloads/`
- Excels generados en `database/`
