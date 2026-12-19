# GROWTHx Cine Studio (`v1.0`)

Motor cinematográfico narrativo 2D-en-HD (`1920×1080`, `24 fps`) y **skill reutilizable** para los videos largos de **GROWTHx** (`@GROWTH-y4s`), respaldado desde el Episodio 1 (*"The 2 AM Motivation Trap (And How to Break It)"*).

## Qué incluye
- **`SKILL.md`** — Instrucciones completas para usar este repositorio como skill en cualquier chat nuevo (incluyendo las 5 reglas obligatorias aprendidas de las métricas reales del Episodio 1).
- **`scripts/render_cine.py`** — Renderizador cinematográfico `1920×1080 @ 24 fps` (`85 %` narrativa 2D-en-foto HD estilo *Wojak Wisdom* + `10–15 %` remates *PsychToons*, cámara suave, grano fílmico `1.8 %`, viñeta y cortes anclados a `"start": "say:..."`).
- **`scripts/generate_voice_long.py`** — `Qwen3-TTS` + `faster-whisper` compatible con Python 3.13.
- **`scripts/gen_sfx.py`** — Generador ligero de SFX base (se ampliará con `earshot` en CPU para Episodio 2+).
- **`notebooks/GROWTHx_Cine_Colab.ipynb`** — Notebook 1-clic para Google Colab (Tesla T4).
- **`episodes/ep01_day3_trap/`** — Episodio 1 completo de referencia (`episode.json`, `audio/script.txt` y los 12 cuadros PNG en `frames/`).
- **`episodes/cine_test/`** — Escena de prueba rápida de 14 s (3 cortes).

## Uso rápido
```bash
# Vista previa rápida de todos los cortes (hoja de contacto)
python3 scripts/render_cine.py episodes/ep01_day3_trap/episode.json out/ep01.mp4 --stills

# Render completo 1920x1080 @ 24 fps
python3 scripts/render_cine.py episodes/ep01_day3_trap/episode.json out/ep01.mp4
```
