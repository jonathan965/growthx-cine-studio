# Guía del Triple Hook (GROWTHx — Experimental)

Adaptado del estudio de 19 videos virales en `ricksclips-style/docs/03_HOOK_WRITING.md`, pensado para **subir la retención en los primeros 3–30 segundos** de tus videos largos de `GROWTHx`.

La mayoría de espectadores se van en los primeros 5 segundos si sienten una intro lenta, genérica o tipo "clase de productividad". Toda apertura (las primeras **1–2 frases**) debe cumplir estos **3 golpes** *mientras se ven literalmente en pantalla*:

---

## 1. Contexto inmediato (`0:00 – 0:02`)
**Regla:** El espectador solo se queda si entiende *de inmediato* qué está en juego para él.
- Dilo en la **primera mitad de la primera frase**, nunca al final.
- Debe coincidir al mismo tiempo en **audio + visual + texto/subtítulo**.
- Evita aperturas lentas como *"Every December we all make..."* o *"Have you ever wondered..."*.

## 2. The Lean — la inclinación (`0:02 – 0:04`)
**Regla:** Haz que el espectador se incline hacia adelante por curiosidad real.
Usa una de estas 3 palancas:
- **Dolor o verdad incómoda concreta** (*"You don't have a discipline problem..."*)
- **Resultado o cifra específica** (*"I deleted every noise app for 30 days..."*)
- **Situación inesperada / prueba visual**

## 3. Contrarian Snapback — el giro contrario (`0:04 – 0:06`)
**Regla:** Justo cuando el cerebro cree que ya sabe adónde vas, **jala la línea en dirección opuesta**. Eso abre el bucle de curiosidad que obliga a quedarse.

### Ejemplos aplicados a `GROWTHx` (en inglés)
- **Malo (genérico):** *"Today we're going to talk about how to disappear for 30 days and change your life."*
- **Bueno (Triple Hook):**
  - *Contexto + Lean:* *"I cut off every distraction for 30 days expecting to feel like a machine..."*
  - *Snapback:* *"...and by Day 4, my own silence nearly broke me."*
- **Alternativa directa (estilo Cowboy / crudo):**
  - *Contexto + Lean:* *"If you keep telling yourself January 1st will fix you..."*
  - *Snapback:* *"...you're already buying the exact lie that killed your 2026."*

---

## Regla visual del Frame 0 (combinado con tu clip de video IA de 5–8 s)
En los videos estudiados, **ningún ganador abre con un plano vacío o zoom lento**:
- **Frame `0:00` ya en media acción:** muestra literalmente la frase del hook (ej. alguien cerrando el celular bajo lluvia, apagando la alarma a las 2 AM, tachando una libreta de metas).
- **Segundo golpe visual antes de los `2.5 s`:** cambio de plano, impacto de luz/sonido, o revelación de objeto.
- **Cómo usar un clip IA en la intro (`0:00 – 0:08`):**
  1. Genera un clip cinematográfico de **5–8 s** que represente físicamente el **Contexto + Snapback** (sin música ni texto pegado).
  2. Quema tus subtítulos punchy solo en los primeros 30 s con `experimental/captions_hook.py --max-sec 30`.
  3. Desde el segundo `8`, entra directo tu render actual de `render_cine.py` manteniendo la estética 2D-en-HD de `GROWTHx`.
