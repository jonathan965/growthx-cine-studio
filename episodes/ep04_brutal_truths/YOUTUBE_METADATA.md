# Metadatos de YouTube — Ep 04 (`17 Brutal Truths`)

## 1. Opciones de Título (Alto CTR)
- **Principal (Recomendado):**
  `17 Brutal Truths Nobody Tells You Until You're Behind in Life`
- **A/B Test 1 (Más corto / directo):**
  `17 Harsh Truths I Wish I Heard 3 Years Ago`
- **A/B Test 2 (Giro emocional crudo):**
  `Nobody Tells You These 17 Truths Until It's Too Late`

## 2. Miniaturas generadas para A/B Test (`thumbnails/`)
1. `thumbnails/thumb_A_whitecard.png` — *White-Card Truth Bomb* (estilo del outlier `89.2x`: barra negra `"Nobody Is Coming"`, lienzo blanco puro, personaje llorando/sacudido, remate `"Not motivation. Not 2027. Just you."`).
2. `thumbnails/thumb_B_oneword.png` — *One-Word Silhouette Interrupt* (estilo `6.4M` vistas: fondo negro/rojo con multitud, 1 sola palabra gigante `"WAKE UP."` con subrayado rojo).
3. `thumbnails/thumb_C_story.png` — *Story Frame Literal* (cuarto oscuro con calendarios tachados en rojo, `"TOO LATE?"`).

> **Regla A/B:** Sube **A** y **B** primero (máximo contraste visual entre sí para que YouTube encuentre ganador rápido).

---

## 3. Descripción de YouTube
```text
Everyone tells you that you still have plenty of time… until three years vanish while you were "getting ready."

Here are 17 brutal truths nobody says out loud — from fake fatigue and pocket slot machines to why one honest year of quiet effort can erase five years of feeling lost.

Pick ONE truth from this video and act on it before you go to sleep tonight.

⏱️ Chapters:
0:00 The lie about having plenty of time
0:13 #1 Nobody is coming to save you
0:27 #2 Why you're always tired
0:40 #3 Comfort is expensive
0:51 #4 Outgrowing your circle
1:03 #5 Fake progress
1:19 #6 Environment vs. discipline
1:33 #7 Nobody is watching your mistakes
1:46 #8 Motivation is a bad partner
2:00 #9 Waiting to feel ready
2:15 #10 The pocket slot machine
2:30 #11 The ordinary Tuesday test
2:44 #12 Defending your excuses
2:56 #13 Starting over isn't failure
3:08 #14 Ten focused minutes
3:21 #15 Real rest vs. numbing out
3:33 #16 The fake timeline
3:45 #17 One honest year

#selfimprovement #mindset #discipline #psychology #personalgrowth #lifelessons
```
*(Ajusta los timestamps exactos usando `audio/words.json` después de generar la voz.)*

---

## 4. Comentario Fijado (Pégalo apenas publiques el video)
```text
Be honest — which number hit you the hardest? Write the number below so you actually remember it tomorrow. 👇
```

---

## 5. Tags SEO
```text
17 brutal truths, harsh truths about life, life lessons you learn the hard way, feeling behind in life, self improvement, personal growth, discipline, mindset, doomer psychology, modern life, brutal truths, bad habits, quiet discipline, mental clarity, stop procrastinating, nobody is coming to save you, life advice
```

---

## 6. Comandos de Producción (desde la raíz del repo en rama `exp/ricks-toolkit`)

### Paso A — Voz con ElevenLabs (`experimental/tts_elevenlabs.py`)
```bash
# 1) Ver costo exacto en créditos (NO gasta nada)
python3 experimental/tts_elevenlabs.py episodes/ep04_brutal_truths/audio/script.txt episodes/ep04_brutal_truths/audio/voice.mp3 --voice TU_VOICE_ID

# 2) Generar 1 sola toma + words.json alineado (requiere ELEVEN_API_KEY en env o .env)
python3 experimental/tts_elevenlabs.py episodes/ep04_brutal_truths/audio/script.txt episodes/ep04_brutal_truths/audio/voice.mp3 --voice TU_VOICE_ID --yes --align
```

### Paso B (Opcional) — Quitar aire muerto sin cortar palabras
```bash
python3 experimental/tighten_voice.py episodes/ep04_brutal_truths/audio/voice.mp3 episodes/ep04_brutal_truths/audio/voice_tight.mp3 --speed 1.0 --keep 0.12
```
*(Si reemplazas `voice.mp3`, vuelve a alinear `words.json` con `faster-whisper`.)*

### Paso C — Exportar subtítulos CC (`.srt` para YouTube Studio)
```bash
python3 scripts/words_to_srt.py episodes/ep04_brutal_truths/audio/words.json episodes/ep04_brutal_truths/subtitles_en.srt
```

### Paso D — Renderizar el video (cuando las 18 imágenes estén en `frames/`)
```bash
# Vista previa rápida de todos los cortes:
python3 scripts/render_cine.py episodes/ep04_brutal_truths/episode.json out/ep04.mp4 --stills

# Render completo 1920x1080 @ 24 fps:
python3 scripts/render_cine.py episodes/ep04_brutal_truths/episode.json out/ep04.mp4
```

### Paso E (Opcional) — Quemar subtítulos punchy en los primeros 30 s
```bash
python3 experimental/captions_hook.py episodes/ep04_brutal_truths/audio/words.json out/ep04_hook.ass --max-sec 30
ffmpeg -y -i out/ep04.mp4 -vf "ass=out/ep04_hook.ass:fontsdir=experimental/fonts" -c:a copy out/ep04_with_hook_subs.mp4
```
