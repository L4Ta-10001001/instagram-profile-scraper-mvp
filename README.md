# Instagram Hashtag Engagement Analyzer

A CLI tool that scrapes public Instagram posts by hashtag and generates an interactive engagement dashboard — without Selenium or BeautifulSoup.

**Stack**: Python 3.11+ · instagrapi · pandas · plotly · typer · rich

> ⚠️ **Proyecto académico/aprendizaje.** Usalo responsablemente. Requiere una cuenta de Instagram dedicada ("fantasma").

---

## Features

- Scrape hasta 200 posts públicos por hashtag vía `instagrapi`
- Calcula el **Relative Engagement Score (RES)** — sin necesidad de follower count
- Analiza por tipo de contenido, hora de publicación, top autores, hashtags co-ocurrentes
- Exporta un dashboard HTML interactivo completamente offline (sin servidor)

---

## Arquitectura

```
web_scrapper/
├── scraper/         → Integración con instagrapi (efectos secundarios aquí)
├── analysis/        → Funciones puras de pandas (100% testeable sin Instagram)
└── visualization/   → Builders de charts plotly + ensamblador HTML
```

El pipeline sigue el flujo:
```
scrape → .jsonl → analyze → .csv → report → .html
```

---

## Setup

### 1. Instalar Poetry

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. Instalar dependencias del proyecto

```bash
cd web-scrapper
poetry install
```

### 3. Crear una cuenta "fantasma" de Instagram

> ⚠️ **No uses tu cuenta personal.** Creá una cuenta nueva y dedicada para este proyecto.

1. Creá una nueva cuenta en [instagram.com](https://instagram.com)
2. Verificá el email
3. Iniciá sesión manualmente al menos una vez desde un navegador

### 4. Configurar credenciales

Creá un archivo `.env` en la raíz del proyecto.

### Opción A (recomendada cuando Instagram bloquea login por password): `sessionid`

```bash
IG_SESSIONID=<PEGÁ_ACÁ_TU_SESSIONID>
```

### Opción B: usuario + password

```bash
IG_USERNAME=<TU_USUARIO_INSTAGRAM>
IG_PASSWORD=<TU_PASSWORD_INSTAGRAM>
```

> `.env` está en `.gitignore` — nunca se commitea.
>
> Si el login por password falla con `BadPassword` pero tu password es correcta,
> usá la **Opción A** con `IG_SESSIONID`.

---

## Uso

### Scrape de un hashtag

```bash
poetry run python -m web_scrapper scrape --hashtag python --amount 100
# Guarda: data/raw/python_20240115_143022.jsonl
```

### MVP para entrega docente (perfil público)

Si tu requisito mínimo es "5 posts + likes + 5 primeros comentarios", usá:

```bash
poetry run python -m web_scrapper scrape-profile --username instagram --amount 5 --comments 5
# Guarda: data/raw/profile_instagram_YYYYMMDD_HHMMSS.json
```

Salida: JSON con lista de posts y campo `first_comments` por cada post.

### Exportar MVP a CSV (entrega)

```bash
poetry run python -m web_scrapper export-mvp --input data/raw/profile_instagram_YYYYMMDD_HHMMSS.json
# Guarda: data/raw/profile_instagram_YYYYMMDD_HHMMSS.csv
```

El CSV queda en formato 1 fila por post, con columna `first_5_comments` (comentarios concatenados).

### Exportar CSV limpio para informe docente

```bash
poetry run python -m web_scrapper export-mvp-clean \
  --input data/raw/profile_instagram_YYYYMMDD_HHMMSS.json \
  --max-len 140 \
  --ascii-only
```

Genera `*_clean.csv` con:
- caption y comentarios en una sola línea
- texto recortado a largo configurable
- opción ASCII-only (sin emojis/símbolos raros)

### One-shot para entrega (JSON + CSV limpio)

```bash
poetry run python -m web_scrapper deliver-mvp \
  --username instagram \
  --amount 5 \
  --comments 5 \
  --max-len 140 \
  --ascii-only \
  --output-dir deliverables
```

Salida:
- `deliverables/profile_<username>_<timestamp>.json`
- `deliverables/profile_<username>_<timestamp>_clean.csv`

### Análisis de comentarios con LLM (Gemini)

Configurar en `.env`:

```bash
GEMINI_API_KEY=<TU_API_KEY_GEMINI>
OPENAI_API_KEY=<TU_API_KEY_OPENAI>
```

Selección de proveedor:
- Si `--provider auto` (default): usa OpenAI si hay `OPENAI_API_KEY`; si no, usa Gemini.
- También podés forzar `--provider openai` o `--provider gemini`.

Ejecutar análisis:

```bash
poetry run python -m web_scrapper analyze-llm \
  --input deliverables/profile_instagram_YYYYMMDD_HHMMSS_clean.csv \
  --profile instagram \
  --provider auto
```

Salida:
- `deliverables/profile_instagram_YYYYMMDD_HHMMSS_clean_llm_report.md`

Si Gemini falla o no hay `GEMINI_API_KEY`, se genera automáticamente un reporte local de fallback.

### One-shot completo: scraping (10x10) + CSV limpio + análisis LLM

```bash
poetry run python -m web_scrapper deliver-mvp-llm \
  --username elmune \
  --amount 10 \
  --comments 10 \
  --max-len 180 \
  --provider auto \
  --output-dir deliverables
```

Salida final:
- `deliverables/profile_<username>_<timestamp>.json`
- `deliverables/profile_<username>_<timestamp>_clean.csv`
- `deliverables/profile_<username>_<timestamp>_clean_llm_report.md`

> Si Gemini no responde o no hay API key, el reporte `.md` igual se genera usando fallback local.

### Analizar datos scrapeados

```bash
poetry run python -m web_scrapper analyze --input data/raw/python_20240115_143022.jsonl
# Guarda: data/processed/python_20240115_143025.csv
```

### Generar reporte HTML

```bash
poetry run python -m web_scrapper report --input data/processed/python_20240115_143025.csv
# Guarda: data/report.html
```

### Pipeline completo en un solo comando

```bash
poetry run python -m web_scrapper run --hashtag python --amount 100
# Ejecuta scrape → analyze → report automáticamente
# Resultado final: data/report.html
```

---

## Métricas calculadas

| Métrica | Descripción |
|---------|-------------|
| **RES** | Relative Engagement Score: `(likes + comments) / mean(likes + comments)` |
| **Engagement por tipo** | Media de RES por tipo de contenido (Photo / Video / Carousel) |
| **Frecuencia temporal** | Posts por día y por hora del día |
| **Top autores** | Top 10 por engagement total |
| **Co-ocurrencia de hashtags** | Top 20 hashtags que aparecen junto al hashtag buscado |
| **Likes vs Comments** | Scatter plot de correlación |

---

## Tests

```bash
# Correr todos los tests
poetry run pytest

# Con reporte de cobertura
poetry run pytest --cov=web_scrapper --cov-report=term-missing
```

Los tests de la capa de análisis no requieren conexión a Instagram — usan fixtures locales.

---

## Configuración avanzada

Editá `config.yaml` para cambiar los defaults:

```yaml
scraper:
  max_posts: 200      # máximo de posts por corrida
  delay_min: 1.5      # delay mínimo entre requests (segundos)
  delay_max: 4.0      # delay máximo entre requests (segundos)
  session_file: .session.json

output:
  raw_dir: data/raw
  processed_dir: data/processed
  charts_dir: data/charts
  report_path: data/report.html
```

Los flags de CLI siempre tienen prioridad sobre `config.yaml`.

---

## Rate Limits & Seguridad

- Máximo 200 posts por corrida (configurable)
- Delay aleatorio de 1.5–4s entre requests
- Sesión cacheada en `.session.json` para evitar logins repetidos
- Solo scrapea cuentas públicas
- Los datos crudos (`.jsonl`) y procesados (`.csv`) están en `.gitignore`
