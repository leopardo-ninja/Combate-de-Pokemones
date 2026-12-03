# ----------------- MAPA DEL MODO AVENTURA (POKÉMON UMA EDITION — 96×72) -----------------
# Mundo de 96×72 casillas (6144×4608 px) con ambientación venezolana / Campus UMA:
#   .  suelo de la zona      T  árbol / pino / palmera     H  hierba alta (encuentros)
#   ~  agua (mar / oasis)    #  camino / avenida           a  acera urbana / plaza
#   =  muelle de madera      c  cactus o roca              f  flores
#   b  arbusto / seto        S  cartel leíble              P  punto de inicio
#
# Zonas:
#   campus  -> Campus UMA & Plaza Central (Farmatodo, Excelsior Gama, Rectorado, Gimnasio)
#   bosque  -> Parque Nacional El Ávila (norte)
#   playa   -> Costa de La Guaira (este)
#   dunas   -> Médanos del Sur (suroeste/sur)
#   colinas -> Colinas Industriales del Oeste (oeste)

import os
import random
import pygame

from config import FUENTE_CHICA, BLANCO

CARPETA_MAPA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "mapa")

TILE = 64
COLUMNAS, FILAS = 96, 72

# ---------- Regiones de cada zona (x, y, ancho, alto en casillas) ----------
REGIONES = [
    ("bosque", pygame.Rect(0, 0, COLUMNAS, 24)),
    ("playa", pygame.Rect(66, 24, COLUMNAS - 66, FILAS - 24)),
    ("dunas", pygame.Rect(0, 48, 66, FILAS - 48)),
    ("colinas", pygame.Rect(0, 24, 28, 24)),
    ("campus", pygame.Rect(28, 24, 38, 24)),
]

NOMBRES_ZONA = {
    "campus": "Campus UMA — Plaza Central",
    "bosque": "Parque Nacional El Ávila",
    "playa": "Costa de La Guaira",
    "dunas": "Médanos del Sur",
    "colinas": "Colinas del Oeste",
    "gimnasio": "Gimnasio UMA",
}

# Escenario de combate de `escenarios.py` asociado a cada zona
ESCENARIO_POR_ZONA = {
    "campus": 0,     # Pradera
    "bosque": 20,    # Esmeralda
    "playa": 1,      # Lago / Costa
    "dunas": 7,      # Desierto
    "colinas": 8,    # Tierra ondulada
    "gimnasio": 12,  # Estadio turquesa
}

# Rango de niveles (min, max) para encuentros salvajes en cada zona
NIVEL_POR_ZONA = {
    "campus": (4, 6),
    "bosque": (6, 9),
    "playa": (8, 11),
    "colinas": (9, 12),
    "dunas": (11, 14),
}

# Pokémon salvajes por zona (aprovechando el catálogo ampliado de 81 Pokémon de origin/main)
ENCUENTROS_POR_ZONA = {
    "campus": ["pidgey", "rattata", "pikachu", "oddish", "eevee", "jigglypuff", "mareep"],
    "bosque": ["bulbasaur", "oddish", "bellsprout", "tangela", "exeggcute", "caterpie", "weedle", "paras", "venonat", "scyther", "pidgey", "spearow", "pikachu"],
    "playa": ["squirtle", "psyduck", "poliwag", "horsea", "staryu", "tentacool", "slowpoke", "seel", "shellder", "krabby", "goldeen", "magikarp", "lapras"],
    "dunas": ["charmander", "vulpix", "growlithe", "ponyta", "magmar", "sandshrew", "geodude", "cubone", "phanpy", "diglett", "rhyhorn", "onix", "mankey", "machop", "dratini"],
    "colinas": ["magnemite", "voltorb", "electabuzz", "mareep", "ekans", "nidoran_f", "nidoran_m", "zubat", "grimer", "koffing", "abra", "drowzee", "gastly", "meowth"],
}

PROBABILIDAD_ENCUENTRO = 0.09

# Edificios principales del Campus UMA: casillas sólidas + casilla de puerta pisable
EDIFICIOS = [
    {"tipo": "uma", "rect": pygame.Rect(43, 25, 8, 5), "puerta": (47, 29)},
    {"tipo": "farmatodo", "rect": pygame.Rect(31, 31, 7, 5), "puerta": (34, 35)},
    {"tipo": "gama", "rect": pygame.Rect(56, 31, 7, 5), "puerta": (59, 35)},
    {"tipo": "gimnasio", "rect": pygame.Rect(43, 39, 8, 5), "puerta": (47, 43)},
]

# Carteles interactivos en el mapa: (x, y) -> texto
CARTELES = {
    (45, 34): "CAMPUS UMA — Plaza Central. Oeste: FARMATODO | Este: EXCELSIOR GAMA | Sur: GIMNASIO UMA.",
    (36, 36): "FARMATODO — Autoservicio de Poké Balls, Pociones, Vitaminas XP y Repelentes.",
    (57, 36): "EXCELSIOR GAMA — Centro de Curación y Recuperación Pokémon (Servicio Gratuito).",
    (49, 23): "NORTE: Parque Nacional El Ávila (Nv. 6–9). ¡Cuidado con los Pokémon de tipo Planta y Bicho!",
    (65, 36): "ESTE: Costa de La Guaira (Nv. 8–11). Malecón, muelle y Pokémon de tipo Agua.",
    (28, 36): "OESTE: Colinas Industriales (Nv. 9–12). Generadores y Pokémon Eléctrico, Veneno y Psíquico.",
    (49, 47): "SUR: Médanos del Sur (Nv. 11–14). Zona de Pokémon de Fuego, Tierra y Lucha.",
}

# NPCs del mundo: posición, sprite, dirección, diálogo y combate opcional
NPCS_INICIALES = [
    {
        "id": "profesor_uma",
        "nombre": "Prof. Ávila",
        "sprite": "profesor_uma",
        "x": 47, "y": 31,
        "direccion": "abajo",
        "rol": "profesor",
        "dialogo": "Prof. Ávila: ¡Explora las rutas y cuida a tu equipo!",
    },
    {
        "id": "rival_uma",
        "nombre": "Rival Alex",
        "sprite": "rival_uma",
        "x": 47, "y": 20,
        "direccion": "abajo",
        "rol": "entrenador",
        "alcance_vista": 3,
        "equipo": ["pidgey", "eevee"],
        "nivel": 6,
        "premio": 350,
        "dialogo_antes": "Rival Alex: ¡Ey! Antes de subir a El Ávila, probemos quién entrena mejor su equipo.",
        "dialogo_despues": "Rival Alex: ¡Nada mal! Sigue entrenando, pronto nos volveremos a cruzar.",
    },
    {
        "id": "estudiante_plaza",
        "nombre": "Camila (UMA)",
        "sprite": "estudiante_plaza",
        "x": 40, "y": 36,
        "direccion": "derecha",
        "rol": "dialogo",
        "dialogo": "Camila: ¿Sabías que puedes voltearte y pulsar E para hablar con el Pokémon que te sigue?",
    },
    {
        "id": "vecina_gama",
        "nombre": "Sra. Elena",
        "sprite": "vecina_gama",
        "x": 54, "y": 36,
        "direccion": "izquierda",
        "rol": "dialogo",
        "dialogo": "Sra. Elena: En el Excelsior Gama te curan el equipo gratis y al instante. ¡Y en Farmatodo venden Vitaminas XP!",
    },
    {
        "id": "guardia_gimnasio",
        "nombre": "Coordinador",
        "sprite": "guardia_uma",
        "x": 46, "y": 44,
        "direccion": "abajo",
        "rol": "guardia_gym",
        "dialogo": "Coordinador: El Gimnasio UMA reabrirá apenas entregues los reportes de El Ávila y La Guaira.",
    },
    {
        "id": "encargado_avila",
        "nombre": "Guía del Ávila",
        "sprite": "guia_avila",
        "x": 47, "y": 11,
        "direccion": "abajo",
        "rol": "entrenador",
        "alcance_vista": 3,
        "equipo": ["bulbasaur", "oddish", "scyther"],
        "nivel": 9,
        "premio": 520,
        "dialogo_antes": "Guía del Ávila: ¡El generador de la montaña alteró la zona! Demuéstrame tu temple en combate.",
        "dialogo_despues": "Guía del Ávila: ¡Gracias! El sendero de El Ávila ya está tranquilo otra vez.",
    },
    {
        "id": "excursionista_avila",
        "nombre": "Mateo (Senderista)",
        "sprite": "senderista_avila",
        "x": 24, "y": 14,
        "direccion": "derecha",
        "rol": "entrenador",
        "alcance_vista": 2,
        "equipo": ["geodude", "mankey"],
        "nivel": 8,
        "premio": 380,
        "dialogo_antes": "Mateo: ¡Subir El Ávila entrena piernas y Pokémon! ¿Aceptas un reto rápido?",
        "dialogo_despues": "Mateo: ¡Qué energía! En la hierba de arriba salen Pikachu y Scyther.",
    },
    {
        "id": "encargada_guaira",
        "nombre": "Capitana Marisol",
        "sprite": "capitana_guaira",
        "x": 74, "y": 36,
        "direccion": "izquierda",
        "rol": "entrenador",
        "alcance_vista": 3,
        "equipo": ["squirtle", "psyduck", "staryu"],
        "nivel": 10,
        "premio": 560,
        "dialogo_antes": "Capitana Marisol: ¡Las olas de La Guaira están agitadas! Veamos si resistes mi equipo marino.",
        "dialogo_despues": "Capitana Marisol: ¡Excelente combate! Ya envié el reporte al Campus UMA.",
    },
    {
        "id": "banista_guaira",
        "nombre": "Luis (Malecón)",
        "sprite": "banista_guaira",
        "x": 76, "y": 52,
        "direccion": "izquierda",
        "rol": "dialogo",
        "dialogo": "Luis: Caminar por el muelle da buena suerte. Dicen que en esta playa a veces aparece Lapras.",
    },
    {
        "id": "tecnico_colinas",
        "nombre": "Ing. Marcos",
        "sprite": "tecnico_colinas",
        "x": 14, "y": 36,
        "direccion": "derecha",
        "rol": "entrenador",
        "alcance_vista": 3,
        "equipo": ["magnemite", "gastly", "abra"],
        "nivel": 11,
        "premio": 600,
        "dialogo_antes": "Ing. Marcos: Estoy calibrando la subestación oeste. ¡Un combate descargará el exceso de voltaje!",
        "dialogo_despues": "Ing. Marcos: ¡Voltaje estable! En estas colinas abundan Pokémon Psíquicos y Eléctricos.",
    },
    {
        "id": "explorador_medanos",
        "nombre": "Nómada Sofía",
        "sprite": "nomada_medanos",
        "x": 34, "y": 58,
        "direccion": "arriba",
        "rol": "entrenador",
        "alcance_vista": 3,
        "equipo": ["growlithe", "cubone", "onix"],
        "nivel": 13,
        "premio": 720,
        "dialogo_antes": "Nómada Sofía: Pocos llegan hasta el oasis de los Médanos. ¡Probemos tu equipo evolucionado!",
        "dialogo_despues": "Nómada Sofía: ¡Asombroso! Ya tienes fuerza de sobra para el Líder Añil.",
    },
]

SOLIDOS = {"T", "~", "c", "b", "S"}


def zona_en(x, y):
    for nombre, rect in REGIONES:
        if rect.collidepoint(x, y):
            return nombre
    return "campus"


# ----------------- Generación estructurada del mundo 96×72 -----------------
def _generar_mapa():
    """Construye el mapa 96×72 con rutas claras, plazas urbanas y biomas orgánicos."""
    rnd = random.Random(42)
    g = [["." for _ in range(COLUMNAS)] for _ in range(FILAS)]

    def poner(x, y, letra):
        if 0 <= x < COLUMNAS and 0 <= y < FILAS:
            g[y][x] = letra

    def parche(x0, y0, w, h, letra):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                poner(x, y, letra)

    def arboleda(cx, cy, rx, ry, letra="T", densidad=0.82):
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if rx > 0 and ry > 0 and ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    if rnd.random() < densidad:
                        poner(x, y, letra)

    # --- 1. Parque Nacional El Ávila (norte: y 0..23) ---
    # Arboledas densas en los bordes y colinas, dejando claros amplios para hierba alta
    for cx, cy, rx, ry in [
        (10, 6, 7, 4), (26, 5, 6, 3), (38, 6, 5, 4), (58, 6, 6, 4),
        (74, 5, 7, 4), (88, 8, 5, 5), (12, 18, 6, 3), (35, 18, 5, 3),
        (60, 17, 6, 3), (82, 18, 6, 3),
    ]:
        arboleda(cx, cy, rx, ry, "T", 0.85)
    for x0, y0, w, h in [
        (14, 10, 8, 5), (30, 9, 8, 5), (52, 10, 9, 5), (68, 11, 8, 5),
        (20, 17, 7, 4), (42, 4, 10, 4),
    ]:
        parche(x0, y0, w, h, "H")
    for _ in range(45):
        fx, fy = rnd.randrange(3, COLUMNAS - 3), rnd.randrange(3, 23)
        if g[fy][fx] == ".":
            g[fy][fx] = "f"

    # --- 2. Costa de La Guaira (este: x 66..95, y 24..71) ---
    for y in range(24, FILAS):
        costa = 84 + int(2 * (1 if (y // 4) % 2 else -1))
        for x in range(costa, COLUMNAS):
            g[y][x] = "~"
    # Palmeras agrupadas en la arena
    for cx, cy in [(70, 28), (79, 29), (71, 45), (80, 46), (72, 61), (80, 62)]:
        arboleda(cx, cy, 2, 2, "T", 0.65)
    for x0, y0, w, h in [(69, 31, 5, 4), (69, 41, 6, 4), (70, 52, 5, 5), (69, 63, 6, 4)]:
        parche(x0, y0, w, h, "H")
    # Muelle de madera sobre el mar Caribe
    parche(82, 40, 9, 2, "=")
    parche(82, 54, 8, 2, "=")

    # --- 3. Médanos del Sur (suroeste/sur: x 0..65, y 48..71) ---
    for cx, cy, rx, ry in [(10, 56, 4, 3), (22, 65, 5, 2), (55, 55, 4, 3), (58, 65, 5, 2)]:
        arboleda(cx, cy, rx, ry, "c", 0.72)
    # Oasis central en los Médanos
    parche(28, 60, 8, 5, "~")
    for px, py in [(27, 59), (36, 59), (27, 65), (36, 65)]:
        poner(px, py, "T")
    for x0, y0, w, h in [(8, 50, 8, 4), (18, 54, 7, 5), (40, 52, 8, 5), (42, 62, 9, 4), (10, 62, 8, 4)]:
        parche(x0, y0, w, h, "H")

    # --- 4. Colinas Industriales del Oeste (x 0..27, y 24..47) ---
    for cx, cy, rx, ry in [(7, 29, 4, 3), (20, 29, 3, 2), (8, 42, 4, 3), (21, 43, 3, 2)]:
        arboleda(cx, cy, rx, ry, "c", 0.68)
    for x0, y0, w, h in [(5, 34, 7, 5), (16, 39, 7, 4), (12, 26, 6, 4)]:
        parche(x0, y0, w, h, "H")

    # --- 5. Campus UMA & Plaza Central (x 28..65, y 24..47) ---
    parche(29, 25, 36, 22, ".")
    # Plaza adoquinada central y jardines simétricos
    parche(38, 30, 18, 8, "a")
    parche(30, 35, 34, 3, "a")
    parche(45, 29, 5, 16, "a")
    # Parterres con flores y arbustos ordenados en el campus
    for fx, fy in [(41, 32), (42, 32), (52, 32), (53, 32), (41, 37), (53, 37), (39, 28), (55, 28)]:
        poner(fx, fy, "f")
    for bx in range(30, 64):
        if bx not in range(44, 51) and bx not in (34, 59):
            poner(bx, 24, "b")
            poner(bx, 47, "b")
    for by in range(25, 47):
        if by not in (35, 36, 37):
            poner(28, by, "b")
            poner(65, by, "b")
    # Dos pequeños parches de hierba de práctica en las esquinas del campus
    parche(30, 41, 7, 4, "H")
    parche(57, 41, 6, 4, "H")

    # --- 6. Red principal de avenidas y senderos (garantiza 100% conectividad BFS) ---
    # Eje Norte-Sur central (El Ávila <-> Campus UMA <-> Médanos)
    for y in range(6, 67):
        poner(47, y, "#")
        poner(48, y, "#")
    # Eje Este-Oeste central (Colinas <-> Campus UMA <-> La Guaira)
    for x in range(4, 83):
        poner(x, 36, "#")
        poner(x, 37, "#")
    # Sendero de montaña de El Ávila (este-oeste)
    for x in range(10, 82):
        poner(x, 14, "#")
        poner(x, 15, "#")
    # Conexiones verticales en El Ávila y Colinas
    for y in range(14, 58):
        poner(14, y, "#")
        poner(15, y, "#")
    # Malecón de La Guaira (norte-sur a lo largo de la costa)
    for y in range(14, 67):
        poner(76, y, "#")
        poner(77, y, "#")
    # Sendero de los Médanos (este-oeste rodeando el oasis por arriba)
    for x in range(14, 78):
        poner(x, 57, "#")
        poner(x, 58, "#")
    # Reafirmar muelle conectado al malecón
    parche(77, 40, 14, 2, "=")
    parche(77, 54, 13, 2, "=")

    # --- 7. Despejar huellas de edificios y asegurar accesos limpios a sus puertas ---
    for e in EDIFICIOS:
        r = e["rect"]
        parche(r.x - 1, r.y - 1, r.w + 2, r.h + 2, "a")
        parche(r.x, r.y, r.w, r.h, ".")
        px, py = e["puerta"]
        poner(px, py, "a")
        poner(px, py + 1, "a")
        poner(px, py + 2, "a")

    # --- 8. Carteles ---
    for (sx, sy) in CARTELES:
        poner(sx, sy, "S")

    # --- 9. Despejar casillas de NPCs para que nunca nazcan sobre árboles o agua ---
    for npc in NPCS_INICIALES:
        nx, ny = npc["x"], npc["y"]
        if g[ny][nx] in SOLIDOS:
            g[ny][nx] = "#"

    # --- 10. Borde perimetral impenetrable del mundo ---
    for x in range(COLUMNAS):
        poner(x, 0, "T")
        poner(x, 1, "T")
        poner(x, FILAS - 1, "~" if x >= 66 else "T")
        poner(x, FILAS - 2, "~" if x >= 66 else "T")
    for y in range(FILAS):
        poner(0, y, "T")
        poner(1, y, "T")
        poner(COLUMNAS - 1, y, "~" if y >= 24 else "T")
        poner(COLUMNAS - 2, y, "~" if y >= 24 else "T")

    inicio = (47, 34)
    poner(*inicio, "P")
    return ["".join(f) for f in g], inicio


MAPA, INICIO = _generar_mapa()


def letra_en(x, y):
    if 0 <= x < COLUMNAS and 0 <= y < FILAS:
        return MAPA[y][x]
    return "T"


def edificio_en(x, y):
    for e in EDIFICIOS:
        if e["rect"].collidepoint(x, y):
            return e
    return None


def puerta_en(x, y):
    """Devuelve el edificio cuya puerta está en (x, y), o None."""
    for e in EDIFICIOS:
        if e["puerta"] == (x, y):
            return e
    return None


def cartel_en(x, y):
    return CARTELES.get((x, y))


def es_solido(x, y):
    if puerta_en(x, y):
        return False
    if edificio_en(x, y):
        return True
    return letra_en(x, y) in SOLIDOS


# ----------------- Dibujo de casillas (pixel art 16×16 ampliado ×4) -----------------
PX = 16
ESCALA = TILE // PX

COLORES_SUELO = {
    "pasto": ((120, 200, 104), (88, 168, 80), (160, 224, 128)),
    "pasto_osc": ((76, 156, 78), (52, 122, 60), (108, 182, 94)),
    "colina": ((138, 178, 114), (104, 142, 84), (170, 206, 144)),
    "arena": ((248, 232, 168), (224, 200, 136), (255, 246, 206)),
    "arena_d": ((234, 188, 114), (202, 154, 88), (248, 214, 148)),
    "camino": ((216, 186, 134), (176, 142, 96), (236, 208, 162)),
    "acera": ((204, 210, 220), (162, 170, 184), (230, 234, 242)),
    "muelle": ((172, 120, 72), (124, 82, 44), (204, 152, 98)),
    "agua": ((64, 146, 228), (44, 114, 198), (144, 204, 250)),
}
ESPUMA = (240, 248, 255)

SUELO_POR_ZONA = {
    "campus": "pasto",
    "bosque": "pasto_osc",
    "playa": "arena",
    "dunas": "arena_d",
    "colinas": "colina",
}

PRIORIDAD = {
    "agua": 0, "muelle": 0.5, "camino": 1, "acera": 1.5,
    "arena": 2, "arena_d": 2.5, "colina": 2.8, "pasto": 3, "pasto_osc": 4,
}

# ---------- Objetos pixel-art 16×16 ----------
ARBOL_REDONDO = [
    "....KKKKKKKK....",
    "..KKLLLMMMMMKK..",
    ".KLLLLMMMMMMDDK.",
    ".KLLMMMMMMMMMDK.",
    "KLLMMMLMMMMMMDDK",
    "KLMMMLLMMMMMDDDK",
    "KMMMMMMMMMMDDMDK",
    "KMMMMMMMMMDDDDDK",
    "KDMMMMMMMDDMDDDK",
    ".KDMDMMMDDDDDDK.",
    ".KDDDDDDDDDDDDK.",
    "..KKDDKTTKDDKK..",
    "....KKtTTtKK....",
    "......KTTtK.....",
    "......KTTtK.....",
    ".....KKKKKKK....",
]
PINO = [
    ".......KK.......",
    "......KLMK......",
    ".....KLMMDK.....",
    "....KLMMMDDK....",
    ".....KMMDDK.....",
    "....KLMMMDDK....",
    "...KLMMMMMDDK...",
    "....KMMMDDDK....",
    "...KLMMMMMDDK...",
    "..KLMMMMMMMDDK..",
    ".KLMMMMMMMMMDDK.",
    ".KKDMMDMMDDDDKK.",
    "...KKDDDDDDKK...",
    "......KTtK......",
    "......KTtK......",
    ".....KKKKKK.....",
]
PALMERA = [
    "....KK....KK....",
    "..KKLLK..KLLKK..",
    ".KLLMMMKKMMMLLK.",
    "KLMMKKMMMMKKMMLK",
    "KMK..KMMMMK..KMK",
    "KK..KMKTTKMK..KK",
    "...KMK.KtK.KMK..",
    "...KK..KTK..KK..",
    ".......KTtK.....",
    ".......KtTK.....",
    "......KTtK......",
    "......KtTK......",
    "......KTtK......",
    ".....KTtTK......",
    ".....KtTtK......",
    "....KKKKKKK.....",
]
CACTUS = [
    "......KKK.......",
    ".....KLMMK......",
    ".....KLMDK......",
    "..KK.KLMDK......",
    ".KLMKKLMDK.KK...",
    ".KLMKKLMDKKMDK..",
    ".KLMKKLMDKKMDK..",
    ".KLMMMLMDMMMDK..",
    "..KKMMLMDDDDK...",
    "....KKLMDKKK....",
    ".....KLMDK......",
    ".....KLMDK......",
    ".....KLMDK......",
    ".....KLMDK......",
    "....KKKKKKK.....",
    "................",
]
ROCA = [
    "................",
    "................",
    "................",
    ".....KKKKKK.....",
    "....KLLLMMMK....",
    "...KLLMMMMMDK...",
    "..KLLMMMMMMDDK..",
    "..KLMMMMMMDDDK..",
    ".KLMMMMMMMMDDDK.",
    ".KMMMMMMMMDDDDK.",
    ".KDMMMMMDDDDDDK.",
    "..KDDDDDDDDDDK..",
    "...KKKKKKKKKK...",
    "................",
    "................",
    "................",
]
ARBUSTO = [
    "................",
    "................",
    ".....KKKKKK.....",
    "...KKLLMMMMKK...",
    "..KLLLMMMMMMDK..",
    ".KLLMMMLMMMMDDK.",
    ".KLMMMLLMMMDDDK.",
    "KLMMMMMMMMMMDMDK",
    "KMMMLMMMMMDDDDDK",
    "KMMLLMMMMDDMDDDK",
    "KDMMMMMMDDDDDDDK",
    ".KDDMMDDDDDDDDK.",
    "..KKDDDDDDDDKK..",
    "....KKKKKKKK....",
    "................",
    "................",
]
CARTEL = [
    "................",
    "................",
    "..KKKKKKKKKKKK..",
    ".KLLLLLLLLLLLLK.",
    ".KLMMKMMMMKMMMK.",
    ".KLMMMMMMMMMMMK.",
    ".KLMMKKKKKKMMMK.",
    ".KLMDDDDDDDDDMK.",
    ".KDDDDDDDDDDDDK.",
    "..KKKKKKKKKKKK..",
    "......KTTK......",
    "......KTtK......",
    "......KTtK......",
    "......KTtK......",
    ".....KKKKKK.....",
    "................",
]
MATA = [
    "...D....",
    "..DLD.D.",
    ".DLLDDLD",
    ".DLGLLLD",
    "DLGGLGLD",
    "DGGGGGGD",
    "DGGgGGgD",
    ".DDDDDD.",
]

PALETAS = {
    "arbol": {"K": (24, 64, 32), "D": (40, 112, 48), "M": (64, 160, 64), "L": (120, 208, 96),
              "T": (136, 88, 48), "t": (96, 60, 32)},
    "pino": {"K": (16, 48, 32), "D": (24, 96, 48), "M": (40, 136, 64), "L": (88, 184, 96),
             "T": (128, 84, 48), "t": (88, 56, 32)},
    "palmera": {"K": (32, 60, 24), "D": (40, 112, 48), "M": (64, 160, 64), "L": (128, 208, 96),
                "T": (176, 128, 72), "t": (136, 96, 48)},
    "cactus": {"K": (24, 72, 40), "L": (120, 200, 104), "M": (72, 160, 72), "D": (48, 120, 56)},
    "roca": {"K": (64, 64, 72), "L": (208, 208, 216), "M": (168, 168, 180), "D": (120, 120, 132)},
    "arbusto": {"K": (24, 72, 32), "D": (48, 120, 56), "M": (72, 168, 72), "L": (136, 216, 112)},
    "cartel": {"K": (48, 34, 24), "L": (222, 182, 124), "M": (190, 144, 88), "D": (146, 104, 60),
               "T": (128, 84, 48), "t": (92, 58, 32)},
}
PALETA_HIERBA = {
    "campus": {"D": (40, 120, 56), "G": (72, 168, 72), "L": (120, 208, 96), "g": (56, 144, 64)},
    "bosque": {"D": (24, 88, 40), "G": (48, 136, 56), "L": (88, 176, 80), "g": (36, 112, 48)},
    "playa": {"D": (96, 128, 48), "G": (144, 176, 72), "L": (192, 216, 112), "g": (120, 152, 56)},
    "dunas": {"D": (128, 96, 40), "G": (176, 140, 64), "L": (216, 184, 104), "g": (152, 116, 52)},
    "colinas": {"D": (56, 108, 58), "G": (92, 150, 82), "L": (140, 194, 118), "g": (74, 130, 68)},
}
COLORES_FLOR = [(240, 80, 96), (248, 216, 72), (250, 250, 250), (200, 120, 232), (248, 144, 64)]


def _ruido(x, y, extra=0):
    return random.Random(x * 7919 + y * 104729 + extra * 31337)


def _pixel(sup, x, y, color):
    if 0 <= x < sup.get_width() and 0 <= y < sup.get_height():
        sup.set_at((x, y), color)


def _pintar(sup, filas, paleta, ox=0, oy=0):
    for y, fila in enumerate(filas):
        for x, letra in enumerate(fila):
            if letra != "." and letra in paleta:
                _pixel(sup, ox + x, oy + y, paleta[letra])


def _oscurecer(color, factor=0.72):
    return tuple(int(c * factor) for c in color[:3])


def _sombra(sup, x0, x1, y0, y1):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    rx, ry = (x1 - x0) / 2, (y1 - y0) / 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                _pixel(sup, x, y, _oscurecer(sup.get_at((x, y))))


def tipo_suelo(x, y):
    if not (0 <= x < COLUMNAS and 0 <= y < FILAS):
        return None
    letra = MAPA[y][x]
    if letra == "~":
        return "agua"
    if letra == "=":
        return "muelle"
    if letra == "a" or letra == "P":
        return "acera"
    if letra == "#":
        return "camino"
    return SUELO_POR_ZONA[zona_en(x, y)]


def _textura_suelo(sup, tipo, x, y):
    base, oscuro, claro = COLORES_SUELO[tipo]
    # Alternancia sutil de tono en césped/plaza para dar textura viva estilo Pokémon DS
    if tipo in ("pasto", "pasto_osc", "colina") and (x + y) % 2 == 1:
        sup.fill(tuple(max(0, c - 6) for c in base))
    else:
        sup.fill(base)
    r = _ruido(x, y)
    if tipo in ("pasto", "pasto_osc", "colina"):
        # Grupos de briznas de césped suaves estilo FireRed/Emerald
        for _ in range(r.randint(2, 4)):
            tx, ty = r.randrange(1, 13), r.randrange(2, 14)
            _pixel(sup, tx, ty, claro)
            _pixel(sup, tx + 1, ty - 1, claro)
            _pixel(sup, tx + 2, ty, oscuro)
            _pixel(sup, tx + 1, ty + 1, oscuro)
    elif tipo in ("arena", "arena_d"):
        for _ in range(r.randint(2, 4)):
            ax, ay = r.randrange(1, 13), r.randrange(1, 14)
            _pixel(sup, ax, ay, oscuro)
            _pixel(sup, ax + 1, ay, claro)
        if tipo == "arena_d":
            for i in range(4, 12):
                _pixel(sup, i, 6 + (1 if i in (4, 11) else 0), claro)
                _pixel(sup, i, 7 + (1 if i in (4, 11) else 0), oscuro)
    elif tipo == "camino":
        # Camino de tierra apisonada con piedritas redondeadas
        for _ in range(r.randint(2, 4)):
            px, py = r.randrange(2, 14), r.randrange(2, 14)
            _pixel(sup, px, py, oscuro)
            _pixel(sup, px + 1, py, oscuro)
            _pixel(sup, px, py - 1, claro)
    elif tipo == "acera":
        # Adoquín urbano biselado con variación cálida (estilo plaza de ciudad Pokémon DS)
        tono_tile = base if (x + y) % 2 == 0 else tuple(min(255, c + 6) for c in base)
        sup.fill(tono_tile)
        # Patrón de adoquines trabados (2 filas de 8px)
        for yy in (0, 8):
            for xx in range(PX):
                _pixel(sup, xx, yy, oscuro)
                _pixel(sup, xx, yy + 1, claro)
        for xx in (0, 8):
            for yy in range(0, 8):
                _pixel(sup, xx, yy, oscuro)
        for xx in (4, 12):
            for yy in range(8, 16):
                _pixel(sup, xx, yy, oscuro)
    elif tipo == "muelle":
        for yy in (0, 4, 8, 12):
            for xx in range(PX):
                _pixel(sup, xx, yy, oscuro)
                _pixel(sup, xx, yy + 1, claro)
        for yy in (2, 6, 10, 14):
            _pixel(sup, 2, yy, oscuro)
            _pixel(sup, 13, yy, oscuro)
    elif tipo == "agua":
        for _ in range(r.randint(2, 3)):
            wx, wy = r.randrange(0, 12), r.randrange(2, 14)
            for i in range(4):
                _pixel(sup, wx + i, wy, claro)
            _pixel(sup, wx + 1, wy + 1, oscuro)
            _pixel(sup, wx + 2, wy + 1, oscuro)


_LADOS = {"arriba": (0, -1), "abajo": (0, 1), "izq": (-1, 0), "der": (1, 0)}


def _pixel_borde(lado, d, i):
    if lado == "arriba":
        return i, d
    if lado == "abajo":
        return i, PX - 1 - d
    if lado == "izq":
        return d, i
    return PX - 1 - d, i


def _mezclar_bordes(sup, tipo, x, y):
    base, oscuro, claro = COLORES_SUELO[tipo]
    for n, (lado, (dx, dy)) in enumerate(_LADOS.items()):
        vecino = tipo_suelo(x + dx, y + dy)
        if vecino is None or vecino == tipo:
            continue
        r = _ruido(x, y, n + 1)
        if tipo == "agua" and vecino != "muelle":
            color_vecino = COLORES_SUELO[vecino][0]
            for i in range(PX):
                _pixel(sup, *_pixel_borde(lado, 0, i), color_vecino if r.random() < 0.7 else ESPUMA)
                _pixel(sup, *_pixel_borde(lado, 1, i), ESPUMA if r.random() < 0.8 else color_vecino)
        elif vecino == "agua" and tipo != "muelle":
            for i in range(PX):
                _pixel(sup, *_pixel_borde(lado, 0, i), oscuro)
        elif tipo == "acera":
            for i in range(PX):
                _pixel(sup, *_pixel_borde(lado, 0, i), oscuro)
        elif PRIORIDAD[vecino] > PRIORIDAD[tipo] and tipo != "muelle":
            color_vecino = COLORES_SUELO[vecino][0]
            for i in range(PX):
                prof = 1 + (1 if r.random() < 0.45 else 0)
                for d in range(prof):
                    _pixel(sup, *_pixel_borde(lado, d, i), color_vecino)
                if tipo == "camino":
                    _pixel(sup, *_pixel_borde(lado, prof, i), oscuro)


def _hierba_alta(sup, zona):
    paleta = PALETA_HIERBA[zona]
    for ox, oy in [(0, 0), (8, 0), (-4, 8), (4, 8), (12, 8)]:
        _pintar(sup, MATA, paleta, ox, oy)


def _flores(sup, x, y):
    r = _ruido(x, y, 9)
    for _ in range(r.randint(2, 3)):
        cx, cy = r.randrange(2, 14), r.randrange(2, 14)
        color = r.choice(COLORES_FLOR)
        _pixel(sup, cx, cy + 2, (56, 136, 64))
        for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            _pixel(sup, cx + ddx, cy + ddy, color)
        _pixel(sup, cx, cy, (248, 200, 48))


def _objeto(sup, letra, zona):
    if letra == "T":
        if zona == "playa":
            _sombra(sup, 3, 12, 13, 15)
            _pintar(sup, PALMERA, PALETAS["palmera"])
        elif zona == "bosque":
            _sombra(sup, 2, 13, 12, 15)
            _pintar(sup, PINO, PALETAS["pino"])
        elif zona == "dunas":
            _sombra(sup, 3, 12, 13, 15)
            _pintar(sup, PALMERA, PALETAS["palmera"])
        else:
            _sombra(sup, 1, 14, 12, 15)
            _pintar(sup, ARBOL_REDONDO, PALETAS["arbol"])
    elif letra == "c":
        _sombra(sup, 2, 13, 11, 15)
        if zona == "dunas":
            _pintar(sup, CACTUS, PALETAS["cactus"])
        else:
            _pintar(sup, ROCA, PALETAS["roca"])
    elif letra == "b":
        _sombra(sup, 1, 14, 10, 14)
        _pintar(sup, ARBUSTO, PALETAS["arbusto"])
    elif letra == "S":
        _sombra(sup, 4, 11, 13, 15)
        _pintar(sup, CARTEL, PALETAS["cartel"])


def crear_tile(letra, zona, x, y):
    sup = pygame.Surface((PX, PX))
    tipo = tipo_suelo(x, y) or SUELO_POR_ZONA[zona]
    _textura_suelo(sup, tipo, x, y)
    _mezclar_bordes(sup, tipo, x, y)
    if letra == "H":
        _hierba_alta(sup, zona)
    elif letra == "f":
        _flores(sup, x, y)
    else:
        _objeto(sup, letra, zona)
    return pygame.transform.scale(sup, (TILE, TILE))


def crear_hierba_delante(zona):
    sup = pygame.Surface((PX, PX), pygame.SRCALPHA)
    _hierba_alta(sup, zona)
    grande = pygame.transform.scale(sup, (TILE, TILE))
    recorte = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
    corte = 9 * ESCALA
    recorte.blit(grande, (0, corte), pygame.Rect(0, corte, TILE, TILE - corte))
    return recorte


# ----------------- Edificios (Farmatodo, Excelsior Gama, Campus UMA y Gimnasio) -----------------
def _techo(s, rect, base, oscuro, claro, contorno):
    pygame.draw.rect(s, base, rect)
    for yy in range(rect.y + 3, rect.bottom, 4):
        pygame.draw.line(s, oscuro, (rect.x, yy), (rect.right - 1, yy))
        desfase = 0 if ((yy - rect.y) // 4) % 2 else 4
        for xx in range(rect.x + desfase, rect.right, 8):
            pygame.draw.line(s, oscuro, (xx, yy - 3), (xx, yy - 1))
    pygame.draw.line(s, claro, (rect.x + 1, rect.y + 1), (rect.right - 2, rect.y + 1))
    pygame.draw.rect(s, contorno, rect, 1)


def _ventana(s, rect, contorno):
    pygame.draw.rect(s, (168, 216, 248), rect)
    pygame.draw.line(s, (232, 248, 255), (rect.x + 1, rect.bottom - 3), (rect.x + 4, rect.y + 1))
    pygame.draw.line(s, (232, 248, 255), (rect.x + 3, rect.bottom - 2), (rect.x + 6, rect.y + 2))
    pygame.draw.line(s, (104, 152, 200), (rect.centerx, rect.y), (rect.centerx, rect.bottom - 1))
    pygame.draw.rect(s, contorno, rect, 1)
    pygame.draw.line(s, (200, 200, 208), (rect.x - 1, rect.bottom), (rect.right, rect.bottom))


def _edificio_farmatodo(w, h, puerta_x):
    """Fachada moderna azul y blanca estilo Farmatodo (tienda de suministros)."""
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    K = (32, 42, 62)
    azul_ft = (0, 88, 172)
    azul_osc = (0, 58, 122)
    celeste = (42, 168, 216)
    pared = (246, 248, 252)
    # Cuerpo blanco moderno
    pared_r = pygame.Rect(3, 28, w - 6, h - 28)
    pygame.draw.rect(s, pared, pared_r)
    pygame.draw.rect(s, azul_ft, (3, h - 8, w - 6, 5))
    pygame.draw.rect(s, celeste, (3, 28, w - 6, 4))
    pygame.draw.rect(s, K, pared_r, 1)
    # Techo y marquesina corporativa azul Farmatodo
    _techo(s, pygame.Rect(0, 2, w, 26), azul_ft, azul_osc, (86, 162, 232), K)
    # Cartel frontal ancho para "FARMATODO"
    pygame.draw.rect(s, (0, 62, 132), (8, 16, w - 16, 12))
    pygame.draw.rect(s, celeste, (9, 17, w - 18, 1))
    pygame.draw.rect(s, K, (8, 16, w - 16, 12), 1)
    # Cruz/emblema verde-celeste en esquina superior
    pygame.draw.rect(s, (42, 196, 152), (w - 19, 6, 6, 2))
    pygame.draw.rect(s, (42, 196, 152), (w - 17, 4, 2, 6))
    # Vitrinas iluminadas
    _ventana(s, pygame.Rect(9, 40, 26, 18), K)
    _ventana(s, pygame.Rect(w - 35, 40, 26, 18), K)
    # Puertas automáticas de vidrio
    puerta = pygame.Rect(puerta_x + 1, h - 24, 14, 24)
    pygame.draw.rect(s, azul_osc, puerta.inflate(2, 2))
    pygame.draw.rect(s, (164, 220, 250), puerta)
    pygame.draw.line(s, azul_osc, (puerta.centerx, puerta.y), (puerta.centerx, puerta.bottom))
    pygame.draw.line(s, (232, 248, 255), (puerta.x + 2, puerta.y + 3), (puerta.x + 2, puerta.bottom - 3))
    pygame.draw.rect(s, K, puerta.inflate(2, 2), 1)
    return s


def _edificio_gama(w, h, puerta_x):
    """Fachada estilo Excelsior Gama (centro de curación Pokémon)."""
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    K = (48, 38, 36)
    rojo_g = (212, 48, 48)
    rojo_osc = (158, 30, 30)
    verde_g = (46, 164, 78)
    naranja_g = (242, 148, 36)
    pared = (250, 244, 232)
    pared_r = pygame.Rect(3, 28, w - 6, h - 28)
    pygame.draw.rect(s, pared, pared_r)
    # Franjas tricolor Gama (verde + naranja)
    pygame.draw.rect(s, verde_g, (3, 28, w - 6, 4))
    pygame.draw.rect(s, naranja_g, (3, 32, w - 6, 2))
    pygame.draw.rect(s, rojo_g, (3, h - 7, w - 6, 4))
    pygame.draw.rect(s, K, pared_r, 1)
    # Techo rojo Gama
    _techo(s, pygame.Rect(0, 2, w, 26), rojo_g, rojo_osc, (244, 114, 102), K)
    # Cartel frontal para "GAMA"
    pygame.draw.rect(s, (164, 28, 32), (18, 16, w - 36, 12))
    pygame.draw.rect(s, naranja_g, (19, 17, w - 38, 1))
    pygame.draw.rect(s, K, (18, 16, w - 36, 12), 1)
    # Emblema de curación (cruz blanca en círculo verde)
    pygame.draw.circle(s, verde_g, (14, 12), 6)
    pygame.draw.circle(s, K, (14, 12), 6, 1)
    pygame.draw.rect(s, BLANCO, (13, 9, 2, 6))
    pygame.draw.rect(s, BLANCO, (11, 11, 6, 2))
    # Ventanales amplios
    _ventana(s, pygame.Rect(9, 40, 26, 18), K)
    _ventana(s, pygame.Rect(w - 35, 40, 26, 18), K)
    # Puertas automáticas cálidas
    puerta = pygame.Rect(puerta_x + 1, h - 24, 14, 24)
    pygame.draw.rect(s, rojo_osc, puerta.inflate(2, 2))
    pygame.draw.rect(s, (200, 236, 250), puerta)
    pygame.draw.line(s, rojo_osc, (puerta.centerx, puerta.y), (puerta.centerx, puerta.bottom))
    pygame.draw.rect(s, K, puerta.inflate(2, 2), 1)
    return s


def _edificio_uma(w, h, puerta_x):
    """Edificio institucional del Campus UMA (Rectorado / Aula Magna)."""
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    K = (34, 40, 56)
    azul_uma = (28, 62, 128)
    azul_osc = (18, 42, 90)
    dorado = (232, 188, 62)
    pared = (238, 236, 228)
    pared_r = pygame.Rect(4, 28, w - 8, h - 28)
    pygame.draw.rect(s, pared, pared_r)
    pygame.draw.rect(s, dorado, (4, 28, w - 8, 3))
    pygame.draw.rect(s, K, pared_r, 1)
    # Columnas académicas
    for cx in (7, 22, w - 28, w - 13):
        col = pygame.Rect(cx, 31, 6, h - 35)
        pygame.draw.rect(s, (248, 246, 240), col)
        pygame.draw.rect(s, K, col, 1)
    _techo(s, pygame.Rect(0, 2, w, 26), azul_uma, azul_osc, (92, 134, 206), K)
    pygame.draw.rect(s, azul_osc, (w // 2 - 34, 16, 68, 12))
    pygame.draw.rect(s, dorado, (w // 2 - 34, 16, 68, 12), 1)
    for vx in (32, w - 48):
        _ventana(s, pygame.Rect(vx, 38, 16, 16), K)
    puerta = pygame.Rect(puerta_x + 1, h - 22, 14, 22)
    pygame.draw.rect(s, (124, 82, 46), puerta)
    pygame.draw.line(s, K, (puerta.centerx, puerta.y), (puerta.centerx, puerta.bottom))
    pygame.draw.rect(s, K, puerta, 1)
    return s


def _edificio_gimnasio(w, h, puerta_x):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    K = (56, 40, 40)
    pared, pared_osc = (224, 212, 192), (188, 174, 152)
    pared_r = pygame.Rect(4, 34, w - 8, h - 34)
    pygame.draw.rect(s, pared, pared_r)
    pygame.draw.rect(s, (168, 160, 152), (4, h - 6, w - 8, 6))
    pygame.draw.rect(s, K, pared_r, 1)
    for cx in (6, 20, w - 26, w - 12):
        col = pygame.Rect(cx, 34, 6, h - 40)
        pygame.draw.rect(s, (244, 236, 222), col)
        pygame.draw.line(s, pared_osc, (col.right - 1, col.y), (col.right - 1, col.bottom - 1))
        pygame.draw.rect(s, K, col, 1)
    _techo(s, pygame.Rect(0, 3, w, 33), (208, 64, 56), (160, 40, 40), (240, 120, 104), K)
    # Emblema Poké Ball
    c = (w // 2, 14)
    pygame.draw.circle(s, K, c, 9)
    pygame.draw.circle(s, (248, 248, 248), c, 8)
    pygame.draw.rect(s, (232, 72, 64), (c[0] - 8, c[1] - 8, 17, 8))
    pygame.draw.line(s, K, (c[0] - 8, c[1]), (c[0] + 8, c[1]))
    pygame.draw.circle(s, K, c, 3)
    pygame.draw.circle(s, (248, 248, 248), c, 2)
    pygame.draw.rect(s, (136, 32, 32), (w // 2 - 28, 26, 56, 10))
    pygame.draw.rect(s, K, (w // 2 - 28, 26, 56, 10), 1)
    for vx in (30, 44, w - 54, w - 40):
        _ventana(s, pygame.Rect(vx, 44, 10, 12), K)
    puerta = pygame.Rect(puerta_x + 1, h - 22, 14, 22)
    pygame.draw.rect(s, (144, 96, 56), puerta)
    pygame.draw.line(s, (104, 64, 32), (puerta.centerx, puerta.y), (puerta.centerx, puerta.bottom))
    pygame.draw.rect(s, K, puerta, 1)
    return s


def _dibujar_edificio(sup, e):
    r = e["rect"]
    ox, oy = r.x * TILE, r.y * TILE
    tipo = e["tipo"]
    ruta_png = os.path.join(CARPETA_MAPA, f"{tipo}.png")
    if os.path.exists(ruta_png):
        img = pygame.image.load(ruta_png).convert_alpha()
        grande = pygame.transform.scale(img, (r.w * TILE, r.h * TILE))
        sup.blit(grande, (ox, oy))
        return
    w, h = r.w * PX, r.h * PX
    puerta_x = (e["puerta"][0] - r.x) * PX
    if tipo == "farmatodo":
        pequeño, texto, centro_cartel = _edificio_farmatodo(w, h, puerta_x), "FARMATODO", (w // 2, 22)
    elif tipo == "gama":
        pequeño, texto, centro_cartel = _edificio_gama(w, h, puerta_x), "GAMA", (w // 2, 22)
    elif tipo == "uma":
        pequeño, texto, centro_cartel = _edificio_uma(w, h, puerta_x), "CAMPUS UMA", (w // 2, 22)
    else:
        pequeño, texto, centro_cartel = _edificio_gimnasio(w, h, puerta_x), "GIMNASIO", (w // 2, 31)
    grande = pygame.transform.scale(pequeño, (w * ESCALA, h * ESCALA))
    sup.blit(grande, (ox, oy))
    etiqueta = FUENTE_CHICA.render(texto, True, BLANCO)
    centro = (ox + int(centro_cartel[0] * ESCALA), oy + int(centro_cartel[1] * ESCALA))
    sup.blit(etiqueta, etiqueta.get_rect(center=centro))


_SUPERFICIE_MAPA = None
_CACHE_ANIM_TILES = None
_CACHE_PUERTAS = {}


def _cargar_tiles_oficiales():
    """Carga tiles animados oficiales de Pokémon Esmeralda (flores, agua y hierba alta)."""
    global _CACHE_ANIM_TILES
    if _CACHE_ANIM_TILES is not None:
        return _CACHE_ANIM_TILES
    carpeta_tiles = os.path.join(CARPETA_MAPA, "tiles")
    flores, aguas, hierba_frames = [], [], []
    for i in range(3):
        p = os.path.join(carpeta_tiles, f"flower_{i}.png")
        if os.path.exists(p):
            img = pygame.image.load(p).convert_alpha()
            flores.append(pygame.transform.scale(img, (TILE, TILE)))
    for i in range(4):
        p = os.path.join(carpeta_tiles, f"water_{i}.png")
        if os.path.exists(p):
            img = pygame.image.load(p).convert()
            # Primer cuadrado 16x16 de la tira de agua oficial de Esmeralda
            rec = img.subsurface((0, 0, min(16, img.get_width()), min(16, img.get_height()))).copy()
            aguas.append(pygame.transform.scale(rec, (TILE, TILE)))
    p_h = os.path.join(carpeta_tiles, "tall_grass.png")
    if os.path.exists(p_h):
        strip = pygame.image.load(p_h).convert_alpha()
        bg = strip.get_at((0, 0))
        fw = 16
        for i in range(strip.get_width() // fw):
            cel = strip.subsurface((i * fw, 0, fw, strip.get_height())).copy()
            for yy in range(cel.get_height()):
                for xx in range(cel.get_width()):
                    if cel.get_at((xx, yy))[:3] == bg[:3]:
                        cel.set_at((xx, yy), (0, 0, 0, 0))
            hierba_frames.append(pygame.transform.scale(cel, (TILE, TILE)))
    _CACHE_ANIM_TILES = {"flores": flores, "aguas": aguas, "hierba": hierba_frames}
    return _CACHE_ANIM_TILES


def frames_puerta(tipo_edificio):
    """Devuelve los 3 cuadros de la animación oficial de puerta de Pokémon Esmeralda."""
    archivo = "deslizante.png" if tipo_edificio in ("farmatodo", "gama") else ("uma.png" if tipo_edificio == "uma" else "gimnasio.png")
    if archivo not in _CACHE_PUERTAS:
        ruta = os.path.join(CARPETA_MAPA, "puertas", archivo)
        lista = []
        if os.path.exists(ruta):
            hoja = pygame.image.load(ruta).convert_alpha()
            fh = hoja.get_height() // 3
            fw = hoja.get_width()
            for i in range(3):
                rec = hoja.subsurface((0, i * fh, fw, fh)).copy()
                lista.append(pygame.transform.scale(rec, (TILE, int(TILE * fh / max(1, fw)))))
        _CACHE_PUERTAS[archivo] = lista
    return _CACHE_PUERTAS[archivo]


def frames_hojas_hierba():
    """Frames de hojas saltando al pisar hierba alta (oficial Pokémon Esmeralda)."""
    return _cargar_tiles_oficiales()["hierba"]


def superficie_mapa():
    """Dibuja el mapa completo 96×72 una sola vez y lo guarda en caché."""
    global _SUPERFICIE_MAPA
    if _SUPERFICIE_MAPA is None:
        sup = pygame.Surface((COLUMNAS * TILE, FILAS * TILE))
        for y in range(FILAS):
            for x in range(COLUMNAS):
                sup.blit(crear_tile(letra_en(x, y), zona_en(x, y), x, y), (x * TILE, y * TILE))
        for e in EDIFICIOS:
            _dibujar_edificio(sup, e)
        _SUPERFICIE_MAPA = sup
    return _SUPERFICIE_MAPA


def dibujar_agua_animada(pantalla, cx, cy, ancho, alto, ticks):
    """Anima agua y flores oficiales de Pokémon Esmeralda solo dentro de la cámara visible."""
    tiles_of = _cargar_tiles_oficiales()
    aguas = tiles_of["aguas"]
    flores = tiles_of["flores"]
    fase_agua = (ticks // 380) % len(aguas) if aguas else 0
    fase_flor = (ticks // 320) % len(flores) if flores else 0
    x0 = max(0, cx // TILE)
    x1 = min(COLUMNAS, (cx + ancho) // TILE + 1)
    y0 = max(0, cy // TILE)
    y1 = min(FILAS, (cy + alto) // TILE + 1)
    for y in range(y0, y1):
        fila = MAPA[y]
        for x in range(x0, x1):
            ch = fila[x]
            if ch == "~" and aguas:
                # Si no toca tierra firme, usa el tile de agua animada oficial completo
                if (0 < x < COLUMNAS - 1 and 0 < y < FILAS - 1 and
                        MAPA[y][x - 1] == "~" and MAPA[y][x + 1] == "~" and
                        MAPA[y - 1][x] == "~" and MAPA[y + 1][x] == "~"):
                    pantalla.blit(aguas[fase_agua], (x * TILE - cx, y * TILE - cy))
                else:
                    desp = 10 if (fase_agua + x + y) % 2 == 0 else 28
                    pygame.draw.rect(pantalla, (196, 232, 255), (x * TILE - cx + desp, y * TILE - cy + 24, 20, 4))
            elif ch == "f" and flores:
                pantalla.blit(flores[fase_flor], (x * TILE - cx, y * TILE - cy))
