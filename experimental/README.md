# Herramientas Reutilizables (`experimental/`)

Esta carpeta incluye las mejoras **100% independientes de ElevenLabs** promovidas a `main` desde la rama `exp/ricks-toolkit`, **sin modificar ningún archivo existente del motor** (`scripts/`, `SKILL.md`, `episodes/ep01–ep03`, `notebooks/` ni `README.md`).

> **Nota sobre ElevenLabs:** El script opcional `tts_elevenlabs.py` **no está en `main`**. Vive únicamente en la rama local `exp/ricks-toolkit` mientras se evalúa la suscripción de 1 mes. `scripts/generate_voice_long.py` (`Qwen3-TTS`) sigue siendo el generador de voz principal en `main`.

## Qué incluye
| Archivo | Qué hace |
|---|---|
| `tighten_voice.py` | Recorta solo aire muerto debajo de `-58 dB` dejando `90 ms` de margen alrededor de cada palabra (no corta consonantes ni respiraciones). Funciona con cualquier audio (`.wav` o `.mp3`), incluido `Qwen3-TTS`. |
| `captions_hook.py` | Genera subtítulos punchy palabra-por-palabra en **1920×1080** con `LilitaOne.ttf` (`--max-sec 30` para el hook, o `0` para todo el video). Compatible con `words.json` de `growthx-cine-studio`. |
| `fonts/LilitaOne.ttf` | Fuente usada por `captions_hook.py`. |
| `TRIPLE_HOOK_GUIDE.md` | Fórmula del Triple Hook + regla del Frame 0 (combinable con un clip de video IA de `5–8 s` en el inicio). |
| `frame_library.json` / `FRAME_CATALOG.md` | Índice completo de los `64` cuadros de Ep 1–4 (`60` únicos, `55` sin texto quemado, `4` duplicados marcados) por escenario, emoción, objetos y tema. |
| `search_frames.py` | Buscador rápido en español/inglés para reutilizar imágenes antes de generar nuevas. |
| `build_frame_library.py` | Script regenerador de `frame_library.json` y `FRAME_CATALOG.md`. |

---

## Cómo usar cada herramienta

### 1. Quitar aire muerto sin cortar palabras (`tighten_voice.py`)
```bash
python3 experimental/tighten_voice.py episodes/ep04_brutal_truths/audio/voice.mp3 episodes/ep04_brutal_truths/audio/voice_tight.mp3 --speed 1.0 --keep 0.14
```
*(Si recortas el audio, vuelve a correr `faster-whisper` sobre `voice_tight.mp3` para actualizar `words.json` antes de renderizar.)*

### 2. Subtítulos punchy para el hook (`captions_hook.py`)
```bash
# Solo los primeros 30 segundos:
python3 experimental/captions_hook.py episodes/ep04_brutal_truths/audio/words.json /tmp/hook.ass --max-sec 30

# Quemar sobre cualquier MP4 ya renderizado:
ffmpeg -y -i VIDEO.mp4 -vf "ass=/tmp/hook.ass:fontsdir=experimental/fonts" -c:a copy VIDEO_HOOK_SUBS.mp4
```

### 3. Reutilizar imágenes antes de generar nuevas (`search_frames.py`)
```bash
# Buscar en español o inglés (excluye duplicados automáticamente):
python3 experimental/search_frames.py "celular cama cansado" --no-text --top 6
python3 experimental/search_frames.py "calendar habit discipline"

# Regenerar frame_library.json y FRAME_CATALOG.md tras sumar nuevos cuadros:
python3 experimental/build_frame_library.py
```
