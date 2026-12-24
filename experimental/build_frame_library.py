#!/usr/bin/env python3
"""Build experimental/frame_library.json and experimental/FRAME_CATALOG.md for all 64 frames."""
import json
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

FRAMES = [
    # --- cine_test (3 duplicates of ep01) ---
    {
        "id": "cine_test_01", "episode": "cine_test", "path": "episodes/cine_test/frames/cut1_desk_2am.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "determined",
        "props": ["laptop", "notebook", "lamp", "coffee", "window"], "themes": ["2am_motivation", "planning", "goals"],
        "description": "Duplicado exacto de ep01/01_desk_2am.png — escribiendo motivado en escritorio de noche.",
        "is_duplicate": True, "duplicate_of": "episodes/ep01_day3_trap/frames/01_desk_2am.png",
    },
    {
        "id": "cine_test_02", "episode": "cine_test", "path": "episodes/cine_test/frames/cut2_bed_hd.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_morning", "emotion": "exhausted",
        "props": ["bed", "phone", "blinds", "alarm_clock"], "themes": ["morning_struggle", "scrolling", "fatigue"],
        "description": "Duplicado exacto de ep01/02_bed_hd.png — sentado en cama mirando celular al despertar.",
        "is_duplicate": True, "duplicate_of": "episodes/ep01_day3_trap/frames/02_bed_hd.png",
    },
    {
        "id": "cine_test_03", "episode": "cine_test", "path": "episodes/cine_test/frames/cut3_alarm_6am.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "urgent",
        "props": ["alarm_clock", "wood_table"], "themes": ["6am", "discipline", "wake_up", "morning"],
        "description": "Duplicado exacto de ep01/03_alarm_6am.png — reloj despertador vintage sonando a las 6:00.",
        "is_duplicate": True, "duplicate_of": "episodes/ep01_day3_trap/frames/03_alarm_6am.png",
    },

    # --- ep01_day3_trap (12 unique frames) ---
    {
        "id": "ep01_01", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/01_desk_2am.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "determined",
        "props": ["laptop", "notebook", "pen", "orange_lamp", "coffee", "window"], "themes": ["2am_motivation", "planning", "late_night", "focus"],
        "description": "Personaje escribiendo motivado en su libreta de noche bajo lámpara naranja cálida.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_02", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/02_bed_hd.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_morning", "emotion": "exhausted",
        "props": ["bed", "phone", "window_blinds"], "themes": ["morning_struggle", "scrolling", "fatigue", "relapse"],
        "description": "Sentado al borde de la cama deshecha en luz fría de mañana, mirando el celular agotado.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_03", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/03_alarm_6am.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "urgent",
        "props": ["alarm_clock", "wooden_table"], "themes": ["6am", "wake_up", "morning", "discipline", "time"],
        "description": "Despertador clásico dorado vibrando y sonando a las 6:00 sobre mesa de madera, fondo oscuro.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_04", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/04_fake_dopamine.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "analytical",
        "props": ["brain", "sparks", "glow"], "themes": ["dopamine", "psychology", "neuroscience", "reward"],
        "description": "Cerebro humano ilustrado brillando con chispas doradas sobre fondo negro mate texturizado.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_05", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/05_cold_tuesday.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_day", "emotion": "bored",
        "props": ["laptop", "coffee", "window_winter", "blank_screen"], "themes": ["tuesday", "burnout", "procrastination", "boredom", "resistance"],
        "description": "Apoyando la barbilla aburrido/desmotivado frente a laptop en blanco en una tarde fría gris.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_06", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/06_cliff_road.png",
        "style": "narrative", "has_text_baked": False, "setting": "road_fog", "emotion": "gritty",
        "props": ["foggy_road", "overalls", "boots"], "themes": ["cliff_young", "persistence", "endurance", "running", "story"],
        "description": "Corredor mayor en overol y botas trotando bajo la niebla en carretera rural (referencia Cliff Young).",
        "is_duplicate": False,
    },
    {
        "id": "ep01_07", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/07_goggins_gym.png",
        "style": "narrative", "has_text_baked": False, "setting": "gym_dark", "emotion": "fierce",
        "props": ["dumbbells", "barbell", "squat_rack"], "themes": ["discipline", "workout", "gym", "toughness", "no_excuses"],
        "description": "Personaje de pie con puños cerrados y mirada decidida en medio de un gimnasio oscuro.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_08", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/08_shoes_door.png",
        "style": "narrative", "has_text_baked": False, "setting": "entryway_morning", "emotion": "determined",
        "props": ["sneakers", "door", "bench", "boots"], "themes": ["starting", "small_steps", "action", "morning", "habit"],
        "description": "Personaje amarrándose los tenis en una banca junto a la puerta abierta hacia la luz de la mañana.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_09", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/09_calendar_x.png",
        "style": "narrative", "has_text_baked": False, "setting": "room_day", "emotion": "proud",
        "props": ["calendar", "marker", "orange_lamp"], "themes": ["consistency", "streak", "habit_tracking", "discipline", "calendar"],
        "description": "Sonriendo tranquilo mientras marca con una X naranja el calendario en la pared.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_10", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/10_phone_dresser.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_night", "emotion": "calm_focus",
        "props": ["phone", "dresser", "bed", "night_window"], "themes": ["environment", "friction", "phone_away", "sleep_hygiene", "discipline"],
        "description": "Dejando el celular lejos en la cómoda al otro lado de la habitación antes de dormir.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_11", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/11_sunrise_window.png",
        "style": "narrative", "has_text_baked": False, "setting": "cabin_sunrise", "emotion": "hopeful",
        "props": ["coffee", "window", "mountains", "sunrise"], "themes": ["morning", "peace", "recovery", "hope", "new_day"],
        "description": "Sonriendo con una taza de café junto a gran ventanal viendo amanecer dorado sobre montañas.",
        "is_duplicate": False,
    },
    {
        "id": "ep01_12", "episode": "ep01_day3_trap", "path": "episodes/ep01_day3_trap/frames/12_mountain_obj.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "inspiring",
        "props": ["mountain", "glowing_path"], "themes": ["climb", "progress", "journey", "goal", "outro"],
        "description": "Montaña ilustrada con un sendero dorado serpenteando hasta la cima sobre fondo negro.",
        "is_duplicate": False,
    },

    # --- ep02_rewire_brain (12 unique + 1 duplicate) ---
    {
        "id": "ep02_01", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/01_bed_hook.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_night", "emotion": "exhausted",
        "props": ["bed", "phone", "window", "pillow"], "themes": ["2am", "scrolling", "addiction", "fatigue", "night"],
        "description": "Sentado en la cama a oscuras con ojeras mirando el celular iluminado en azul.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_02", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/02_desk_resistance.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "bored",
        "props": ["laptop", "phone", "book", "orange_lamp"], "themes": ["resistance", "distraction", "procrastination", "focus"],
        "description": "Aburrido mirando de reojo el celular en el escritorio mientras el laptop espera abierto.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_03", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/03_cheap_high_obj.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "hypnotic",
        "props": ["phone", "glow", "sparks"], "themes": ["dopamine", "phone_addiction", "cheap_reward", "scrolling"],
        "description": "Smartphone flotando sobre fondo negro emitiendo luz azul y chispas de recompensa rápida.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_04", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/04_barrier_choice.png",
        "style": "narrative", "has_text_baked": False, "setting": "hallway_split", "emotion": "contemplative",
        "props": ["corridor", "stairs", "vending_machine", "sunlight"], "themes": ["choice", "comfort_vs_effort", "path", "decision"],
        "description": "Personaje de espalda eligiendo entre un pasillo frío oscuro o unas escaleras iluminadas por sol.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_05", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/05_couch_drained.png",
        "style": "narrative", "has_text_baked": False, "setting": "living_room_night", "emotion": "exhausted",
        "props": ["couch", "phone", "remote", "snacks", "tv_glow"], "themes": ["fake_rest", "junk_food", "scrolling", "numbing", "burnout"],
        "description": "Tirado en el sofá con snacks, control y celular en luz fría, agotado y anestesiado.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_06", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/06_seesaw_obj.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "tense",
        "props": ["seesaw", "phone", "spiked_ball"], "themes": ["pleasure_pain", "balance", "dopamine", "psychology"],
        "description": "Balanza oscura con un celular brillante en un lado y una bola pesada con púas en el otro.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_07", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/07_monk_mode_room.png",
        "style": "narrative", "has_text_baked": False, "setting": "empty_room", "emotion": "lonely",
        "props": ["chair", "calendar", "bare_walls"], "themes": ["monk_mode", "boredom", "isolation", "reset", "discipline"],
        "description": "Sentado solo en una silla dentro de un cuarto vacío gris con un calendario en la pared.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_08", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/08_relapse_midnight.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_night", "emotion": "guilty",
        "props": ["bed", "phone", "pillow"], "themes": ["relapse", "late_night", "scrolling", "regret", "insomnia"],
        "description": "Acostado boca abajo a medianoche mirando con culpa el brillo azul del celular en la cama.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_09", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/09_rewire_battery_obj.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "inspiring",
        "props": ["battery", "glow", "energy"], "themes": ["energy", "recovery", "recharge", "mental_clarity", "reset"],
        "description": "Batería de cristal brillante recargándose en naranja dorado sobre fondo negro.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_10", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/10_morning_window.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_morning", "emotion": "hopeful",
        "props": ["curtains", "sunlight", "window", "bed"], "themes": ["morning", "sunlight", "fresh_start", "routine", "hope"],
        "description": "Abriendo las cortinas de su cuarto dejando entrar sol cálido de mañana con sonrisa calma.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_11", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/11_deep_focus_desk.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "calm_focus",
        "props": ["notebook", "pen", "laptop", "orange_lamp", "water_glass"], "themes": ["deep_work", "focus", "study", "discipline", "consistency"],
        "description": "Escribiendo concentrado en su escritorio de noche sin celular a la vista, luz cálida.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_12", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/12_notebook_check.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_day", "emotion": "calm_focus",
        "props": ["notebook", "pen", "coffee", "laptop", "plant"], "themes": ["routine", "journaling", "morning_habit", "peace", "progress"],
        "description": "Marcando una pequeña meta en su cuaderno abierto en escritorio iluminado por luz diurna.",
        "is_duplicate": False,
    },
    {
        "id": "ep02_14", "episode": "ep02_rewire_brain", "path": "episodes/ep02_rewire_brain/frames/14_reset_mountain_obj.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "inspiring",
        "props": ["mountain", "glowing_path"], "themes": ["climb", "progress", "journey", "outro"],
        "description": "Duplicado exacto de ep01/12_mountain_obj.png — montaña con sendero dorado iluminado.",
        "is_duplicate": True, "duplicate_of": "episodes/ep01_day3_trap/frames/12_mountain_obj.png",
    },

    # --- ep03_quit_goals_2027 (18 unique frames) ---
    {
        "id": "ep03_01", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/01_december_notebook.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "determined",
        "props": ["notebook", "pen", "laptop", "orange_lamp"], "themes": ["planning", "new_year", "goals", "late_night"],
        "description": "Escribiendo entusiasta una lista de metas en un cuaderno de noche bajo lámpara naranja.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_02", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/02_february_forgotten.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_day", "emotion": "disappointed",
        "props": ["notebook", "coffee", "lamp_off", "winter_window"], "themes": ["quitting", "burnout", "forgotten_goals", "winter"],
        "description": "Sentado desanimado mirando su libreta cerrada en tarde fría gris con lámpara apagada.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_03", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/03_quit_goals_punchline.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "rebellious",
        "props": ["checklist_paper", "red_x", "fire_edges"], "themes": ["quit_goals", "burn_excuses", "stop_planning", "reset"],
        "description": "Hoja de lista arrugada tachada con una gran X roja y bordes quemándose sobre fondo negro.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_04", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/04_fresh_start_calendar.png",
        "style": "narrative", "has_text_baked": True, "setting": "bedroom_night", "emotion": "hopeful",
        "props": ["calendar_jan1", "bed", "window"], "themes": ["new_year", "january", "fresh_start", "calendar"],
        "description": "Mirando un calendario de pared que dice 'JAN 1' junto a su cama al anochecer (con texto JAN 1).",
        "is_duplicate": False,
    },
    {
        "id": "ep03_05", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/05_fake_dopamine_brain.png",
        "style": "punchline", "has_text_baked": False, "setting": "dark_spotlight", "emotion": "analytical",
        "props": ["brain", "notebook", "pen", "glow"], "themes": ["dopamine", "fake_progress", "planning_trap", "psychology"],
        "description": "Cerebro brillando en naranja flotando sobre un cuaderno cerrado y pluma en fondo oscuro.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_06", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/06_canyon_gap.png",
        "style": "narrative", "has_text_baked": False, "setting": "cliff_fog", "emotion": "overwhelmed",
        "props": ["canyon", "mountains", "mist"], "themes": ["overwhelm", "big_goals", "gap", "behind_in_life", "perspective"],
        "description": "Personaje diminuto al borde de un cañón enorme viendo picos lejanos entre la niebla.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_07", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/07_bed_scrolling_escape.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_morning", "emotion": "guilty",
        "props": ["bed", "phone", "blanket", "window"], "themes": ["escape", "scrolling", "procrastination", "avoidance", "bed"],
        "description": "Metido bajo las cobijas scrolleando el celular en modo escape durante una mañana gris.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_08", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/08_two_people_gear.png",
        "style": "narrative", "has_text_baked": False, "setting": "room_day", "emotion": "smug",
        "props": ["whiteboard", "dumbbells", "sneakers", "boxes"], "themes": ["overplanning", "fake_progress", "buying_gear", "excuses"],
        "description": "Abriendo brazos orgulloso rodeado de pizarra repleta de diagramas y cajas nuevas de equipo sin usar.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_09", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/09_british_cycling_road.png",
        "style": "narrative", "has_text_baked": False, "setting": "mountain_road_rain", "emotion": "calm_focus",
        "props": ["bicycle", "wet_road", "stone_wall", "fog"], "themes": ["marginal_gains", "small_improvements", "cycling", "story", "consistency"],
        "description": "Ajustando con cuidado el engranaje de una bicicleta negra en carretera húmeda de montaña.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_10", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/10_one_percent_gears.png",
        "style": "punchline", "has_text_baked": True, "setting": "dark_spotlight", "emotion": "analytical",
        "props": ["gear", "glow"], "themes": ["one_percent", "compound", "systems", "habits"],
        "description": "Engranaje metálico iluminado en naranja con '+1%' en el centro (con texto +1%).",
        "is_duplicate": False,
    },
    {
        "id": "ep03_11", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/11_throw_list_midnight.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "determined",
        "props": ["crumpled_paper", "trash_bin", "fireworks", "window"], "themes": ["letting_go", "new_year", "fresh_start", "action"],
        "description": "Tirando a la basura una lista arrugada en medianoche mientras hay fuegos artificiales afuera.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_12", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/12_two_pages_bedside.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_night", "emotion": "calm_focus",
        "props": ["book", "bed", "night_lamp", "window"], "themes": ["reading", "tiny_habits", "two_pages", "sleep_routine"],
        "description": "Sentado tranquilamente en la cama leyendo un libro físico bajo luz cálida nocturna.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_13", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/13_ten_min_walk.png",
        "style": "narrative", "has_text_baked": False, "setting": "street_day", "emotion": "calm_focus",
        "props": ["sidewalk", "trees", "rain_puddles", "cars"], "themes": ["walking", "ten_minutes", "movement", "clarity", "mental_health"],
        "description": "Caminando tranquilo con manos en el bolsillo por una calle húmeda de otoño/invierno.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_14", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/14_messy_tuesday_rain.png",
        "style": "narrative", "has_text_baked": False, "setting": "kitchen_rain", "emotion": "exhausted",
        "props": ["coffee", "table", "rain_window", "city_dusk"], "themes": ["tuesday", "fatigue", "bad_day", "burnout", "rain"],
        "description": "Frotándose un ojo agotado frente a su taza de café en cocina oscura mientras llueve afuera.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_15", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/15_friction_setup_night.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_night", "emotion": "calm_focus",
        "props": ["lamp", "bed", "desk", "night_window"], "themes": ["environment", "friction", "setup", "night_routine", "discipline"],
        "description": "Preparando su escritorio y apagando la lámpara antes de acostarse, ambiente sereno.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_16", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/16_calendar_chain_x.png",
        "style": "narrative", "has_text_baked": False, "setting": "room_day", "emotion": "proud",
        "props": ["calendar", "marker", "orange_x"], "themes": ["consistency", "streak", "habit_tracking", "calendar", "discipline"],
        "description": "Primer plano del personaje marcando una larga cadena de X naranjas en su calendario.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_17", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/17_calm_monday_coffee.png",
        "style": "narrative", "has_text_baked": False, "setting": "kitchen_morning", "emotion": "hopeful",
        "props": ["coffee", "french_press", "window_sunlight"], "themes": ["monday", "peace", "consistency", "morning", "routine"],
        "description": "Sosteniendo un café humeante en la cocina llena de sol de mañana, tranquilo y listo.",
        "is_duplicate": False,
    },
    {
        "id": "ep03_18", "episode": "ep03_quit_goals_2027", "path": "episodes/ep03_quit_goals_2027/frames/18_midnight_horizon_2027.png",
        "style": "narrative", "has_text_baked": False, "setting": "balcony_night", "emotion": "hopeful",
        "props": ["railing", "city_lights", "skyline"], "themes": ["future", "reflection", "horizon", "new_year", "outro"],
        "description": "Apoyado en un balcón nocturno mirando el horizonte iluminado de la ciudad con calma.",
        "is_duplicate": False,
    },

    # --- ep04_brutal_truths (18 unique frames) ---
    {
        "id": "ep04_01", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/01_hook_clock.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_2am", "emotion": "shocked",
        "props": ["alarm_clock_2am", "flying_calendars", "rain_window", "bed"], "themes": ["wasted_time", "2am", "urgency", "wake_up", "hook"],
        "description": "En shock mirando páginas de calendario volando por su cuarto a las 2:00 AM bajo lluvia.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_02", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/02_truth01_nobody_coming.png",
        "style": "punchline", "has_text_baked": True, "setting": "dark_spotlight", "emotion": "harsh_truth",
        "props": ["frayed_rope"], "themes": ["ownership", "nobody_coming", "self_reliance", "brutal_truth"],
        "description": "Cuerda deshilachada colgando en la oscuridad con texto 'NO RESCUE.' (con texto quemado).",
        "is_duplicate": False,
    },
    {
        "id": "ep04_03", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/03_truth02_fake_fatigue.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "exhausted",
        "props": ["laptop", "coffee", "lamp", "crumpled_paper", "rain_window"], "themes": ["fake_fatigue", "mental_drain", "overthinking", "burnout", "procrastination"],
        "description": "Hundido en la silla del escritorio frotándose las sienes con ojeras frente a pantalla en blanco.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_04", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/04_truth03_comfort_invoice.png",
        "style": "narrative", "has_text_baked": False, "setting": "living_room_night", "emotion": "anxious",
        "props": ["couch", "tv", "blanket", "long_receipt"], "themes": ["comfort_trap", "price_of_laziness", "debt", "consequences"],
        "description": "En el sofá bajo cobija sosteniendo nervioso una factura/recibo interminable hasta el piso.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_05", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/05_truth04_kept_small.png",
        "style": "narrative", "has_text_baked": False, "setting": "cafe_rain", "emotion": "lonely",
        "props": ["cafe_table", "notebook", "silhouette_friends", "rain_window"], "themes": ["circle", "friends", "outgrowing", "isolation", "ambition"],
        "description": "Mostrando su libreta en un café lluvioso mientras tres amigos en silueta lo miran dudosos.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_06", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/06_truth05_fake_progress.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "smug",
        "props": ["laptop", "dumbbells", "closed_books", "window"], "themes": ["fake_progress", "consuming", "youtube_trap", "procrastination"],
        "description": "Sonriendo satisfecho viendo videos en laptop mientras libros y pesas acumulan polvo atrás.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_07", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/07_truth06_phone_reach.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_night", "emotion": "tempted",
        "props": ["phone", "notebook", "pen"], "themes": ["environment", "friction", "distraction", "discipline", "phone"],
        "description": "Mano tocando el celular brillante justo al frente mientras el cuaderno queda lejos al fondo.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_08", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/08_truth07_midnight_replay.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_night", "emotion": "anxious",
        "props": ["bed", "window", "memory_smoke"], "themes": ["overthinking", "embarrassment", "insomnia", "social_anxiety", "midnight"],
        "description": "Despierto en cama a medianoche mirando al techo mientras recuerdos borrosos flotan en humo.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_09", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/09_truth08_motivation_partner.png",
        "style": "punchline", "has_text_baked": True, "setting": "dark_spotlight", "emotion": "harsh_truth",
        "props": ["empty_chair", "smiley_mask"], "themes": ["motivation_trap", "unreliable", "discipline"],
        "description": "Silla de oficina vacía con máscara sonriente abandonada y texto 'FAIR-WEATHER FUEL.' (con texto quemado).",
        "is_duplicate": False,
    },
    {
        "id": "ep04_10", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/10_truth09_edge_jump.png",
        "style": "narrative", "has_text_baked": False, "setting": "cliff_sunrise", "emotion": "determined",
        "props": ["cliff_edge", "gap", "mist", "sunrise"], "themes": ["courage", "action", "leap_of_faith", "confidence", "fear"],
        "description": "De pie con puños cerrados al borde de un acantilado listo para dar el salto hacia el sol.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_11", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/11_truth10_slot_machine.png",
        "style": "punchline", "has_text_baked": True, "setting": "dark_spotlight", "emotion": "harsh_truth",
        "props": ["phone", "slot_machine", "notifications"], "themes": ["phone_addiction", "dopamine", "attention_economy", "scrolling"],
        "description": "Smartphone convertido en máquina tragamonedas con notificaciones y texto 'POCKET CASINO.' (con texto quemado).",
        "is_duplicate": False,
    },
    {
        "id": "ep04_12", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/12_truth11_ordinary_tuesday.png",
        "style": "narrative", "has_text_baked": False, "setting": "kitchen_day", "emotion": "calm_focus",
        "props": ["notebook", "pen", "coffee", "window"], "themes": ["tuesday", "boring_consistency", "discipline", "daily_action"],
        "description": "Sentado en mesa de cocina gris anotando calmado en su libreta un martes cualquiera.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_13", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/13_truth12_defend_excuses.png",
        "style": "narrative", "has_text_baked": False, "setting": "hallway_dark", "emotion": "stubborn",
        "props": ["boxes", "chains", "glowing_door"], "themes": ["excuses", "self_sabotage", "mental_prison", "comfort_zone"],
        "description": "Brazos cruzados cuidando cajas encadenadas que bloquean una puerta llena de luz dorada.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_14", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/14_truth13_new_path.png",
        "style": "narrative", "has_text_baked": False, "setting": "forest_trail", "emotion": "relieved",
        "props": ["fork_in_road", "fence", "trees", "fog"], "themes": ["starting_over", "new_path", "clarity", "pivot"],
        "description": "Caminando de espalda tomando un sendero limpio cuesta arriba, dejando atrás el callejón cerrado.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_15", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/15_truth14_ten_minutes.png",
        "style": "narrative", "has_text_baked": False, "setting": "desk_morning", "emotion": "calm_focus",
        "props": ["timer", "notebook", "pen", "orange_lamp"], "themes": ["ten_minutes", "deep_work", "micro_habit", "focus", "consistency"],
        "description": "Escribiendo enfocado bajo luz cálida junto a un temporizador mecánico de cocina.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_16", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/16_truth15_fake_rest.png",
        "style": "narrative", "has_text_baked": False, "setting": "bedroom_night", "emotion": "exhausted",
        "props": ["bed", "phone", "low_battery_icon"], "themes": ["fake_rest", "scrolling", "exhaustion", "insomnia", "numbing"],
        "description": "De lado en la cama con ojos rojos iluminados por el celular y batería casi agotada flotando.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_17", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/17_truth16_fake_timeline.png",
        "style": "narrative", "has_text_baked": False, "setting": "running_track_dusk", "emotion": "contemplative",
        "props": ["running_track", "fog", "distant_runners"], "themes": ["comparison", "behind_in_life", "timeline", "patience"],
        "description": "Detenido recuperando el aliento en una pista de atletismo neblinosa mirando su propio carril.",
        "is_duplicate": False,
    },
    {
        "id": "ep04_18", "episode": "ep04_brutal_truths", "path": "episodes/ep04_brutal_truths/frames/18_outro_sunrise.png",
        "style": "narrative", "has_text_baked": False, "setting": "mountain_sunrise", "emotion": "hopeful",
        "props": ["mountain_view", "sunrise", "pine_forest", "mist"], "themes": ["new_chapter", "one_year", "hope", "growth", "outro"],
        "description": "De espalda sobre un mirador rocoso contemplando un amanecer dorado épico entre montañas.",
        "is_duplicate": False,
    },
]


def main():
    missing = []
    for item in FRAMES:
        if not (REPO / item["path"]).exists():
            missing.append(item["path"])
    if missing:
        raise FileNotFoundError(f"Missing files on disk: {missing}")

    json_path = REPO / "experimental/frame_library.json"
    json_path.write_text(json.dumps({"total": len(FRAMES), "frames": FRAMES}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Verify disk count matches
    disk_files = sorted(
        str(p.relative_to(REPO))
        for p in (REPO / "episodes").glob("*/frames/*")
        if p.suffix.lower() in (".png", ".jpg", ".jpeg")
    )
    indexed_files = sorted(item["path"] for item in FRAMES)
    assert disk_files == indexed_files, f"Mismatch!\nOnly disk: {set(disk_files)-set(indexed_files)}\nOnly idx: {set(indexed_files)-set(disk_files)}"

    unique_frames = [f for f in FRAMES if not f["is_duplicate"]]
    no_text = [f for f in unique_frames if not f["has_text_baked"]]
    dups = [f for f in FRAMES if f["is_duplicate"]]

    by_setting = defaultdict(list)
    for f in unique_frames:
        cat = f["setting"].split("_")[0]
        if f["style"] == "punchline":
            cat = "punchline_dark_spotlight"
        by_setting[cat].append(f)

    lines = [
        "# Catálogo de Imágenes Reutilizables (`GROWTHx Cine Studio`)",
        "",
        f"*Generado automáticamente desde `experimental/frame_library.json` · **{len(FRAMES)} archivos totales** (**{len(unique_frames)} únicos**, **{len(no_text)} sin texto quemado**, **{len(dups)} duplicados marcados**).*",
        "",
        "> **Antes de generar imágenes nuevas**, busca con:",
        "> ```bash",
        "> python3 experimental/search_frames.py \"celular cama cansado\" --no-text",
        "> ```",
        "",
    ]

    for cat in sorted(by_setting.keys()):
        lines.append(f"## `{cat}` ({len(by_setting[cat])} cuadros)")
        lines.append("| ID | Ruta | Estilo | Emoción | Texto | Descripción |")
        lines.append("|---|---|---|---|---|---|")
        for f in by_setting[cat]:
            txt = "Sí" if f["has_text_baked"] else "No"
            lines.append(f"| `{f['id']}` | `{f['path']}` | {f['style']} | {f['emotion']} | {txt} | {f['description']} |")
        lines.append("")

    lines.append("## Duplicados exactos (omitidos por defecto en búsquedas)")
    for d in dups:
        lines.append(f"- `{d['path']}` == `{d['duplicate_of']}`")
    lines.append("")

    md_path = REPO / "experimental/FRAME_CATALOG.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Indexed {len(FRAMES)} files ({len(unique_frames)} unique, {len(no_text)} text-free, {len(dups)} duplicates).")
    print(f"Wrote {json_path.relative_to(REPO)} and {md_path.relative_to(REPO)}")


if __name__ == "__main__":
    main()
