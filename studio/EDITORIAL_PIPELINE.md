# Boost F1 — Pipeline Editorial y Visual 100% Autónomo

Guía maestra que debe seguir cualquier agente o automatización programada al publicar un nuevo artículo en **Boost F1** (`boostf1.com`).

## 1. Investigación y selección de tema (sin duplicados)
1. Revisa los últimos 20 archivos de `content/articles/` para no repetir noticias ya publicadas.
2. Busca con `search_web` la noticia de Fórmula 1 más relevante de las últimas 24 horas (GP actual, resultados, mejoras técnicas, mercado de pilotos, decisiones de la FIA o declaraciones clave).
3. Contrasta al menos 2 fuentes confiables (Motorsport.com, Autosport, PlanetF1, RacingNews365, Formula1.com, FIA, ESPN). **Nunca inventes citas, resultados ni tiempos.**

## 2. Redacción del artículo (`content/articles/<slug>.json`)
- Idioma: español claro, periodístico, analítico y cercano al fan hispano (como los artículos existentes).
- `category`: `noticias` | `analisis` | `resultados` | `opinion`.
- `slug`: kebab-case descriptivo en español sin tildes.
- `date`: `YYYY-MM-DD` (fecha real del día de publicación).
- `featured`: pon `true` en el nuevo artículo más importante y cambia a `false` el artículo que tenía `"featured": true` previamente (solo 1 destacado a la vez).
- `coverImage`: `/articles/<slug>/cover.webp`.
- Cierra el último párrafo con las fuentes consultadas en cursiva (`*Fuentes: ...*`).
- Opcional: añade `embeds` verificados de X/Instagram si enriquecen la nota.

## 3. Dirección de Arte (100% cinematográfico, sin rostros ni logos)
Consulta siempre `studio/style-bible.json` para elegir:
- La **paleta de escudería** (ej. McLaren = papaya + carbono, Ferrari = rojo carmesí + amarillo, Mercedes = plata + turquesa).
- La **atmósfera del circuito** correspondiente.
- El **estilo de categoría** (`noticias`, `analisis`, `resultados`, `opinion`) para variar visualmente cada día.

### Pieza A — Portada Web (`16:9`, para `boostf1.com` y Google Discover)
- Genera con `image-generator` en aspecto `16:9`.
- **CERO texto, CERO títulos, CERO pastillas, CERO marcas de agua, CERO logos, CERO rostros reales.**
- Composición cinematográfica centrada horizontalmente (para que luzca limpia en `16:9`, `16:10` y `21:9`).

### Pieza B — Póster Facebook (`3:4`, estilo Pinterest/Behance)
- Genera con `image-generator` en aspecto `3:4` vertical.
- Composición editorial por capas: piloto con casco cerrado y visor opaco reflectante + titular gigante en español (máx. 2–4 palabras de impacto) **detrás/integrado** con los sujetos + monoplaza sin marcas en primer plano con chispas/humo + trazado minimalista del circuito + 1–2 datos clave (`-17 PTS`, `POLE`, `50 VUELTAS`) + firma **BOOST F1** (`BOOST` blanco itálico, `F1` rojo `#E10600`).
- **Inspección obligatoria:** revisa ambas imágenes con `read_file` antes de continuar para confirmar 0 faltas de ortografía y 0 logos de terceros. Si hay algún fallo, regenera.

## 4. Optimización y empaquetado de medios
Ejecuta el optimizador local (Python + Pillow):
```powershell
python studio/optimize-media.py --slug "<slug>" --cover "<ruta_16x9>" --poster "<ruta_3x4>" --update-json
```
Esto genera automáticamente:
- `public/articles/<slug>/cover.webp` (`1280x720`, ~80–120 KB, óptimo para Cloudflare Workers y Google Discover).
- `social-assets/<slug>/facebook-3x4.jpg` (`1080x1440`, listo para subir a Facebook — fuera de `public/` para no inflar el deploy web).

## 5. Reel vertical `9:16` (100% automatizado, cero créditos de video)
Para el artículo principal del día, crea `social-assets/<slug>/reel-spec.json` (usando la portada `16:9` + póster `3:4` + narración en español + tabla de datos/estadística) y ejecuta:
```powershell
python studio/make-reel.py --spec "social-assets/<slug>/reel-spec.json"
```
(Si necesitas separar la síntesis de voz neural del render local: primero `--tts-only --audio-dir social-assets/<slug>/audio` y luego el render con `--audio-dir social-assets/<slug>/audio`).

Esto genera automáticamente:
- `social-assets/<slug>/reel-9x16.mp4` (`1080x1920`, voz neural en español `es-MX-JorgeNeural`, subtítulos cinéticos sincronizados palabra por palabra, animaciones Ken Burns, tarjeta de datos animada y cierre con pregunta para comentarios).
- `social-assets/<slug>/facebook-copy.txt` (copy optimizado para publicar en Facebook/Reels).

## 6. Publicación automática en Facebook (Meta Graph API + primer comentario con enlace)
Si existe `.env.facebook` en la raíz del proyecto, publica automáticamente sin duplicados (el script valida `social-assets/fb-published.json`):
- **Publicación de Póster `3:4` + primer comentario con enlace a `boostf1.com`:**
  ```powershell
  python studio/fb_publish.py --photo --slug "<slug>" --image "social-assets/<slug>/facebook-3x4.jpg" --caption-file "social-assets/<slug>/facebook-copy.txt"
  ```
- **Publicación de Reel `9:16` + primer comentario con enlace a `boostf1.com`:**
  ```powershell
  python studio/fb_publish.py --reel --slug "<slug>" --video "social-assets/<slug>/reel-9x16.mp4" --caption-file "social-assets/<slug>/reel-copy.txt"
  ```

## 7. Verificación y publicación en `main`
1. Verifica que el sitio compile sin errores:
   ```powershell
   npm.cmd run build:next
   ```
2. Haz commit únicamente de los archivos del sitio (`content/articles/...`, `public/articles/...`) y haz `git push origin main`.
3. Cloudflare Workers desplegará automáticamente en `https://boostf1.com/`.
