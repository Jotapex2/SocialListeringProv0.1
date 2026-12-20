# SocialListeningPro - X + Instagram + Facebook + TikTok
- X (Twitter) por tema o usuario con búsqueda avanzada
- Instagram/Facebook con selector de proveedor: `Apify`, `ScrapeCreators` o `Bright Data`
- TikTok via Apify Store actors (usa `APIFY_TOKEN`)
- Visualizaciones, sentimiento en espanol, export CSV/Excel con fix de timezone
- Modo dev con live-reload (docker-compose.dev.yml)
- Apify con retry/backoff y metricas de runs (Debug Tools)
- Facebook por tematica: limite efectivo 100 por ejecucion (con aviso en UI)
- Filtro temporal configurable: opcion `Incluir posts sin fecha`

## Pasos local
```powershell
Copy-Item .env.example .env
notepad .env   # completa BLIPBIRD_API_KEY para X y los providers que vayas a usar
docker compose up --build -d
# modo dev:
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d
```
Abre: http://localhost:8501

## Streamlit Cloud (produccion)
Configura estos secrets en la app:
- `BLIPBIRD_API_KEY` para activar búsquedas de pago en X. Se cobran los resultados devueltos antes de eliminar duplicados y aplicar el límite local, con un mínimo por página. La consulta puede recorrer varias páginas.
- `TWITTERAPI_IO_KEY` solo se usa si no hay clave de Blipbird. TwitterAPI.io dejó de operar. Para desactivar X, quita ambas claves. Las demás plataformas conservan sus proveedores.
- `APIFY_TOKEN`
- `SCRAPECREATORS_API_KEY`
- `BRIGHTDATA_API_TOKEN`
- `DEEPSEEK_API_KEY`
- `ADMIN_USER`
- `ADMIN_PASS`
- `REQUIRE_LOGIN=true`
- `ENABLE_DEBUG_TOOLS=false`
- `AI_FAST_MODE=true`
- `AI_MAX_TEXTS=300`

Nota:
- Si `ENABLE_DEBUG_TOOLS=true`, aparece un switch de Debug/Admin para alternar en UI entre:
  - `IA modo rapido` (muestra priorizada por engagement)
  - modo precision (analiza todos los posts)
- En Facebook `Por tematica`, si el slider supera 100, la app ajusta automaticamente a 100 (restriccion del actor).
- En Instagram/Facebook `Por usuario`, `Auto` intenta usar proveedor alternativo si esta configurado y hace fallback a Apify.
- En Instagram `Por tematica (busqueda IG)`, Bright Data no tiene mapeo estable en esta app y hace fallback a otro proveedor si existe.
