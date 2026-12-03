# ----------------- INTERIORES CAMINABLES (POKÉMON UMA EDITION) -----------------
# Cuatro mapas interiores completos con colisiones, mostradores interactivos,
# tapetes de salida (warps), NPCs atendiendo detrás de mostradores y mesa de iniciales:
#   - "lab_uma"   -> Laboratorio del Prof. Ávila (mesa con 3 Poké Balls iniciales + Rival)
#   - "farmatodo" -> Autoservicio Farmatodo (pasillos, estanterías y Farmacéutica en caja)
#   - "gama"      -> Excelsior Gama (mostrador de curación, máquina y Enfermera Gama)
#   - "gimnasio"  -> Gimnasio UMA (pista de combate, 2 entrenadores y podio del Líder Añil)
#
# Letras de casillas interiores:
#   W  pared / muro          .  suelo caminable         E  tapete de salida (warp al exterior)
#   M  mostrador (interactúa con el NPC detrás)         S  estantería / anaquel / librero
#   C  computadora / PC      T  mesa (iniciales)        P  pilar / estatua / planta
#   H  máquina curadora      A  alfombra / pista central

import os
import pygame

from config import BLANCO, NEGRO, FUENTE_CHICA
from mapa import TILE

RAIZ = os.path.dirname(os.path.abspath(__file__))
RUTA_POKEBALL = os.path.join(RAIZ, "assets", "objetos", "pokeball.png")

SOLIDOS_INTERIOR = {"W", "M", "S", "C", "T", "P", "H"}

# Definición declarativa de cada interior
INTERIORES = {
    "lab_uma": {
        "nombre": "Laboratorio UMA — Prof. Ávila",
        "tema": "uma",
        "entrada": (6, 9),            # casilla donde aparece el jugador al entrar
        "salida_exterior": (47, 30),  # casilla en el mapa exterior al pisar tapete E
        "dir_salida": "abajo",
        "grilla": [
            "WWWWWWWWWWWWWW",
            "WSSCCWWWWCCSSW",
            "W............W",
            "W...AAAAAA...W",
            "W...A....A...W",
            "W...A.TTTA...W",
            "W...A....A...W",
            "W.P.AAAAAA.P.W",
            "W............W",
            "W.....AA.....W",
            "WWWWWWEEWWWWWW",
        ],
        # Poké Balls iniciales sobre la mesa T (x, y) -> especie
        "iniciales_mesa": {
            (6, 5): "charmander",
            (7, 5): "squirtle",
            (8, 5): "bulbasaur",
        },
        "npcs": [
            {
                "id": "profesor_lab",
                "nombre": "Prof. Ávila",
                "sprite": "profesor_uma",
                "x": 6, "y": 3,
                "direccion": "abajo",
                "rol": "profesor_lab",
                "dialogo": "Prof. Ávila: ¡Acércate a la mesa y elige tu primer Pokémon!",
            },
            {
                "id": "rival_lab",
                "nombre": "Rival Alex",
                "sprite": "rival_uma",
                "x": 10, "y": 6,
                "direccion": "izquierda",
                "rol": "rival_lab",
                "dialogo": "Rival Alex: ¡Elige rápido tu Pokémon para probar quién es mejor!",
            },
        ],
    },
    "farmatodo": {
        "nombre": "FARMATODO — Interior",
        "tema": "farmatodo",
        "entrada": (6, 8),
        "salida_exterior": (34, 36),
        "dir_salida": "abajo",
        "grilla": [
            "WWWWWWWWWWWWWW",
            "W..WWWWWWSSSWW",
            "W.....M......W",
            "W..MMMM......W",
            "W............W",
            "W..SS..SS.P..W",
            "W..SS..SS....W",
            "W............W",
            "W.....AA.....W",
            "WWWWWWEEWWWWWW",
        ],
        "npcs": [
            {
                "id": "cajera_farmatodo",
                "nombre": "Farmacéutica",
                "sprite": "cajera_farmatodo",
                "x": 4, "y": 2,
                "direccion": "abajo",
                "rol": "atencion_farmatodo",
                "dialogo": "¡Bienvenida a Farmatodo! ¿Qué productos necesitas para tu viaje?",
            },
            {
                "id": "cliente_farmatodo",
                "nombre": "Comprador",
                "sprite": "cliente_farmatodo",
                "x": 10, "y": 6,
                "direccion": "arriba",
                "rol": "dialogo",
                "dialogo": "Comprador: Siempre llevo Poké Balls y Vitaminas XP de Farmatodo antes de subir El Ávila.",
            },
        ],
    },
    "gama": {
        "nombre": "EXCELSIOR GAMA — Centro de Curación",
        "tema": "gama",
        "entrada": (6, 8),
        "salida_exterior": (59, 36),
        "dir_salida": "abajo",
        "grilla": [
            "WWWWWWWWWWWWWW",
            "WSSWWH..WWCCWW",
            "W....M..M....W",
            "W....MMMM....W",
            "W............W",
            "W.P..AAAA..P.W",
            "W....AAAA....W",
            "W............W",
            "W.....AA.....W",
            "WWWWWWEEWWWWWW",
        ],
        "npcs": [
            {
                "id": "enfermera_gama",
                "nombre": "Enfermera Gama",
                "sprite": "enfermera_gama",
                "x": 6, "y": 2,
                "direccion": "abajo",
                "rol": "atencion_gama",
                "dialogo": "¡Bienvenido a Excelsior Gama! Restauraremos la salud de tu equipo gratis.",
            },
            {
                "id": "visitante_gama",
                "nombre": "Sra. Carmen",
                "sprite": "visitante_gama",
                "x": 10, "y": 6,
                "direccion": "izquierda",
                "rol": "dialogo",
                "dialogo": "Sra. Carmen: Acércate al mostrador y habla con la Enfermera Gama (tecla E) para curar gratis.",
            },
        ],
    },
    "gimnasio": {
        "nombre": "GIMNASIO UMA — Estadio Añil",
        "tema": "gimnasio",
        "entrada": (7, 12),
        "salida_exterior": (47, 44),
        "dir_salida": "abajo",
        "grilla": [
            "WWWWWWWWWWWWWWW",
            "W..P..AAA..P..W",
            "W.....AAA.....W",
            "W.....AAA.....W",
            "W..P...A...P..W",
            "W......A......W",
            "W..P...A...P..W",
            "W......A......W",
            "W..P...A...P..W",
            "W......A......W",
            "W..P...A...P..W",
            "W.....AAA.....W",
            "W.....AAA.....W",
            "WWWWWWWWEWWWWWW",
        ],
        "npcs": [
            {
                "id": "gym_trainer_1",
                "nombre": "Discípulo Diego",
                "sprite": "gym_diego",
                "x": 5, "y": 9,
                "direccion": "derecha",
                "rol": "entrenador",
                "alcance_vista": 3,
                "equipo": ["voltorb", "magnemite"],
                "nivel": 12,
                "premio": 480,
                "dialogo_antes": "Discípulo Diego: ¡Antes de llegar al Líder Añil tendrás que pasar por mí!",
                "dialogo_despues": "Discípulo Diego: ¡Buen combate! Sigue adelante hacia el podio.",
            },
            {
                "id": "gym_trainer_2",
                "nombre": "Discípula Valeria",
                "sprite": "gym_valeria",
                "x": 9, "y": 6,
                "direccion": "izquierda",
                "rol": "entrenador",
                "alcance_vista": 3,
                "equipo": ["ponyta", "staryu"],
                "nivel": 13,
                "premio": 540,
                "dialogo_antes": "Discípula Valeria: ¡El Líder Añil solo enfrenta a los mejores del campus!",
                "dialogo_despues": "Discípula Valeria: ¡Estás listo! Sube al podio y reta al Líder Añil.",
            },
            {
                "id": "lider_anil_npc",
                "nombre": "Líder Añil",
                "sprite": "lider_anil",
                "x": 7, "y": 2,
                "direccion": "abajo",
                "rol": "lider_gimnasio",
                "dialogo": "Líder Añil: ¡Bienvenido al podio del Gimnasio UMA!",
            },
        ],
    },
}

TEMAS = {
    "uma": {
        "pared": (46, 72, 124), "pared_franja": (232, 188, 62),
        "suelo": (228, 232, 240), "suelo_borde": (196, 204, 218),
        "alfombra": (62, 108, 186), "mostrador": (152, 108, 68),
    },
    "farmatodo": {
        "pared": (0, 88, 172), "pared_franja": (42, 178, 224),
        "suelo": (244, 248, 254), "suelo_borde": (208, 222, 238),
        "alfombra": (42, 148, 224), "mostrador": (0, 106, 194),
    },
    "gama": {
        "pared": (204, 52, 52), "pared_franja": (48, 168, 82),
        "suelo": (252, 244, 232), "suelo_borde": (224, 208, 188),
        "alfombra": (236, 134, 54), "mostrador": (214, 72, 64),
    },
    "gimnasio": {
        "pared": (54, 62, 92), "pared_franja": (224, 72, 64),
        "suelo": (216, 224, 238), "suelo_borde": (172, 184, 208),
        "alfombra": (208, 74, 66), "mostrador": (110, 118, 142),
    },
}

_CACHE_INTERIORES = {}
_ICONO_POKEBALL = None


def obtener_icono_pokeball():
    global _ICONO_POKEBALL
    if _ICONO_POKEBALL is None:
        if os.path.exists(RUTA_POKEBALL):
            img = pygame.image.load(RUTA_POKEBALL).convert_alpha()
            _ICONO_POKEBALL = pygame.transform.scale(img, (40, 40))
        else:
            s = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(s, (220, 48, 48), (16, 16), 12)
            _ICONO_POKEBALL = s
    return _ICONO_POKEBALL


def letra_interior(interior_id, x, y):
    grilla = INTERIORES[interior_id]["grilla"]
    if 0 <= y < len(grilla) and 0 <= x < len(grilla[0]):
        return grilla[y][x]
    return "W"


def es_solido_interior(interior_id, x, y):
    return letra_interior(interior_id, x, y) in SOLIDOS_INTERIOR


def es_salida_interior(interior_id, x, y):
    return letra_interior(interior_id, x, y) == "E"


def _dibujar_tile_interior(letra, tema, x, y, arriba_es_pared=False):
    t = TEMAS[tema]
    sup = pygame.Surface((TILE, TILE))
    base = t["suelo"]
    borde = t["suelo_borde"]
    alt = tuple(max(0, c - 7) for c in base)
    claro = tuple(min(255, c + 10) for c in base)

    # Suelo detallado según el tipo de edificio (parquet, cerámica con brillo o losa de estadio)
    if tema == "uma":
        # Parquet de madera clara / losas de laboratorio alternadas
        sup.fill(base if (x + y) % 2 == 0 else alt)
        pygame.draw.line(sup, claro, (0, 1), (TILE, 1), 2)
        pygame.draw.rect(sup, borde, (0, 0, TILE, TILE), 1)
    elif tema == "farmatodo":
        # Cerámica brillante limpia de farmacia moderna
        sup.fill(base if (x + y) % 2 == 0 else alt)
        pygame.draw.rect(sup, borde, (0, 0, TILE, TILE), 1)
        pygame.draw.line(sup, (255, 255, 255), (4, 4), (18, 4), 2)
        pygame.draw.line(sup, (255, 255, 255), (4, 4), (4, 14), 2)
    elif tema == "gama":
        # Piso cálido de supermercado/clínica con rombos suaves
        sup.fill(base if (x + y) % 2 == 0 else alt)
        pygame.draw.rect(sup, borde, (0, 0, TILE, TILE), 1)
        pygame.draw.polygon(sup, claro, [(32, 10), (54, 32), (32, 54), (10, 32)], 1)
    else:  # gimnasio
        # Losa deportiva azul-gris con textura sutil
        sup.fill(base if (x + y) % 2 == 0 else alt)
        pygame.draw.rect(sup, borde, (0, 0, TILE, TILE), 1)
        pygame.draw.line(sup, claro, (2, 2), (TILE - 3, 2), 1)

    if letra == "W":
        # Pared con textura, moldura superior, franja de color y zócalo
        sup.fill(t["pared"])
        pared_clara = tuple(min(255, c + 22) for c in t["pared"])
        pared_osc = tuple(max(0, c - 24) for c in t["pared"])
        pygame.draw.rect(sup, pared_clara, (0, 0, TILE, 10))
        pygame.draw.line(sup, pared_osc, (0, 10), (TILE, 10), 2)
        # Panel vertical sutil
        pygame.draw.line(sup, pared_osc, (TILE - 2, 10), (TILE - 2, TILE - 18), 1)
        # Ventana o cuadro decorativo en paredes superiores
        if y == 0 and x in (3, 5, 8, 10):
            win = pygame.Rect(10, 12, TILE - 20, 28)
            pygame.draw.rect(sup, (162, 218, 250), win, border_radius=3)
            pygame.draw.line(sup, (236, 250, 255), (win.x + 4, win.bottom - 4), (win.x + 14, win.y + 4), 3)
            pygame.draw.line(sup, (100, 152, 200), (win.centerx, win.y), (win.centerx, win.bottom), 2)
            pygame.draw.rect(sup, (36, 40, 54), win, 2, border_radius=3)
        pygame.draw.rect(sup, t["pared_franja"], (0, TILE - 18, TILE, 9))
        pygame.draw.rect(sup, (46, 48, 60), (0, TILE - 9, TILE, 9))
        pygame.draw.line(sup, (24, 26, 34), (0, TILE - 1), (TILE, TILE - 1), 2)
    elif letra == "A":
        # Alfombra tejida con borde interior dorado/crema
        alf = t["alfombra"]
        alf_osc = tuple(max(0, c - 26) for c in alf)
        alf_cla = tuple(min(255, c + 28) for c in alf)
        sup.fill(alf)
        pygame.draw.rect(sup, alf_osc, (0, 0, TILE, TILE), 3)
        pygame.draw.rect(sup, alf_cla, (5, 5, TILE - 10, TILE - 10), 2)
        for yy in range(12, TILE - 10, 8):
            pygame.draw.line(sup, alf_osc, (10, yy), (TILE - 10, yy), 1)
    elif letra == "E":
        # Tapete de salida con flecha hacia abajo
        sup.fill((188, 48, 48))
        pygame.draw.rect(sup, (124, 28, 28), (0, 0, TILE, TILE), 3)
        pygame.draw.rect(sup, (248, 224, 96), (6, 8, TILE - 12, TILE - 16), 3, border_radius=6)
        pygame.draw.polygon(sup, (255, 245, 190), [(20, 22), (44, 22), (32, 42)])
    elif letra == "M":
        # Mostrador 3/4 estilo Pokémon DS con cubierta brillante, frente sombreado y sombra al suelo
        sombra = pygame.Surface((TILE, 10), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 55))
        sup.blit(sombra, (0, TILE - 10))
        m_base = t["mostrador"]
        m_osc = tuple(max(0, c - 36) for c in m_base)
        pygame.draw.rect(sup, m_base, (0, 18, TILE, TILE - 26))
        pygame.draw.rect(sup, m_osc, (0, TILE - 16, TILE, 8))
        # Cubierta superior clara con borde pulido
        pygame.draw.rect(sup, (248, 250, 254), (0, 4, TILE, 16))
        pygame.draw.line(sup, (210, 218, 232), (0, 18), (TILE, 18), 2)
        pygame.draw.line(sup, (34, 38, 52), (0, 4), (TILE, 4), 2)
        pygame.draw.line(sup, (34, 38, 52), (0, TILE - 9), (TILE, TILE - 9), 2)
        # Caja registradora en el mostrador de Farmatodo
        if tema == "farmatodo" and (x, y) == (3, 3):
            pygame.draw.rect(sup, (64, 72, 88), (12, 0, 28, 16), border_radius=3)
            pygame.draw.rect(sup, (118, 224, 162), (16, 3, 20, 7))
            pygame.draw.rect(sup, (28, 32, 42), (12, 0, 28, 16), 2, border_radius=3)
    elif letra == "S":
        # Góndola / Estantería 3/4 realista con techo, repisas con profundidad y cajas/frascos
        sombra = pygame.Surface((TILE - 4, 10), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 55))
        sup.blit(sombra, (2, TILE - 8))
        if tema == "farmatodo":
            marco, marco_osc, techo = (218, 228, 242), (146, 166, 194), (0, 96, 182)
        elif tema == "gama":
            marco, marco_osc, techo = (232, 224, 210), (168, 154, 134), (204, 56, 52)
        else:
            marco, marco_osc, techo = (156, 108, 68), (104, 68, 40), (186, 136, 88)
        # Cuerpo principal de la estantería
        pygame.draw.rect(sup, marco, (3, 2, TILE - 6, TILE - 8), border_radius=4)
        # Tope superior (efecto 3/4)
        pygame.draw.rect(sup, techo, (3, 2, TILE - 6, 11), border_top_left_radius=4, border_top_right_radius=4)
        pygame.draw.line(sup, (255, 255, 255), (6, 4), (TILE - 7, 4), 2)
        # 2 repisas bien espaciadas con productos grandes y reconocibles (frascos, cajas, libros)
        paletas_prod = [
            [(224, 66, 66), (248, 248, 252), (48, 138, 224)],
            [(56, 182, 98), (244, 194, 54), (162, 92, 214)],
        ]
        for idx_rep, ry in enumerate((16, 36)):
            # Fondo interior sombreado de la repisa
            pygame.draw.rect(sup, (52, 58, 72), (7, ry, TILE - 14, 15))
            # Productos variados (frascos y cajas con tapa/etiqueta)
            cols = paletas_prod[(x + idx_rep) % 2]
            for k in range(3):
                px_p = 10 + k * 15
                c_p = cols[(k + y) % 3]
                pygame.draw.rect(sup, c_p, (px_p, ry + 3, 11, 11), border_radius=2)
                pygame.draw.rect(sup, (250, 250, 252), (px_p + 2, ry + 5, 7, 3))
                pygame.draw.rect(sup, (28, 30, 40), (px_p, ry + 3, 11, 11), 1, border_radius=2)
            # Borde frontal de la repisa
            pygame.draw.rect(sup, marco_osc, (5, ry + 14, TILE - 10, 4))
        pygame.draw.rect(sup, (34, 38, 52), (3, 2, TILE - 6, TILE - 8), 2, border_radius=4)
    elif letra == "C":
        # PC / Estación de investigación Pokémon
        sombra = pygame.Surface((TILE - 12, 8), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 50))
        sup.blit(sombra, (6, TILE - 8))
        pygame.draw.rect(sup, (182, 192, 208), (10, 4, TILE - 20, TILE - 10), border_radius=6)
        pygame.draw.rect(sup, (224, 232, 244), (12, 6, TILE - 24, 10), border_radius=3)
        pygame.draw.rect(sup, (36, 156, 224), (14, 12, TILE - 28, 22), border_radius=3)
        pygame.draw.line(sup, (150, 232, 255), (18, 16), (34, 16), 2)
        pygame.draw.line(sup, (150, 232, 255), (18, 22), (28, 22), 2)
        pygame.draw.circle(sup, (72, 224, 118), (TILE - 18, 42), 3)
        pygame.draw.rect(sup, (36, 40, 56), (10, 4, TILE - 20, TILE - 10), 2, border_radius=6)
    elif letra == "T":
        # Mesa elegante de laboratorio para las Poké Balls iniciales
        sombra = pygame.Surface((TILE, 10), pygame.SRCALPHA)
        sombra.fill((0, 0, 0, 55))
        sup.blit(sombra, (0, TILE - 10))
        pygame.draw.rect(sup, (226, 190, 134), (0, 10, TILE, TILE - 22))
        pygame.draw.line(sup, (248, 224, 178), (0, 12), (TILE, 12), 2)
        pygame.draw.rect(sup, (164, 118, 68), (0, TILE - 14, TILE, 8))
        pygame.draw.line(sup, (52, 36, 22), (0, 10), (TILE, 10), 2)
        pygame.draw.line(sup, (52, 36, 22), (0, TILE - 7), (TILE, TILE - 7), 2)
    elif letra == "P":
        sombra = pygame.Surface((42, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 0, 58), sombra.get_rect())
        sup.blit(sombra, (11, TILE - 16))
        if tema == "gimnasio":
            pygame.draw.rect(sup, (232, 236, 244), (14, 4, 36, TILE - 12), border_radius=5)
            pygame.draw.rect(sup, (186, 196, 214), (40, 4, 10, TILE - 12), border_radius=3)
            pygame.draw.rect(sup, (242, 198, 64), (10, 4, 44, 10), border_radius=3)
            pygame.draw.rect(sup, (242, 198, 64), (10, TILE - 18, 44, 10), border_radius=3)
            pygame.draw.rect(sup, (42, 46, 62), (14, 4, 36, TILE - 12), 2, border_radius=5)
        else:
            pygame.draw.rect(sup, (168, 92, 52), (18, 36, 28, 20), border_radius=4)
            pygame.draw.rect(sup, (124, 62, 32), (16, 34, 32, 6), border_radius=2)
            pygame.draw.circle(sup, (36, 126, 54), (32, 24), 19)
            pygame.draw.circle(sup, (64, 174, 82), (28, 20), 13)
            pygame.draw.circle(sup, (116, 214, 118), (25, 16), 6)
            pygame.draw.circle(sup, (24, 64, 32), (32, 24), 19, 2)
    elif letra == "H":
        # Máquina de curación Pokémon (Excelsior Gama)
        pygame.draw.rect(sup, (236, 242, 250), (4, 4, TILE - 8, TILE - 8), border_radius=8)
        pygame.draw.rect(sup, (42, 158, 78), (10, 8, TILE - 20, 18), border_radius=4)
        pygame.draw.rect(sup, (186, 242, 198), (14, 12, TILE - 28, 6), border_radius=2)
        for bx in (18, 32, 46):
            pygame.draw.circle(sup, (232, 62, 62), (bx, 40), 6)
            pygame.draw.circle(sup, (255, 255, 255), (bx, 40), 2)
            pygame.draw.circle(sup, (34, 38, 52), (bx, 40), 6, 1)
        pygame.draw.rect(sup, (36, 42, 58), (4, 4, TILE - 8, TILE - 8), 2, border_radius=8)

    # Sombra ambiental suave proyectada por la pared superior sobre la primera fila de suelo
    if arriba_es_pared and letra not in ("W",):
        sombra_p = pygame.Surface((TILE, 10), pygame.SRCALPHA)
        sombra_p.fill((12, 18, 32, 48))
        sup.blit(sombra_p, (0, 0))
    return sup


def superficie_interior(interior_id):
    if interior_id not in _CACHE_INTERIORES:
        datos = INTERIORES[interior_id]
        grilla = datos["grilla"]
        filas, cols = len(grilla), len(grilla[0])
        sup = pygame.Surface((cols * TILE, filas * TILE))
        for y in range(filas):
            for x in range(cols):
                arriba_pared = (y > 0 and grilla[y - 1][x] == "W")
                sup.blit(_dibujar_tile_interior(grilla[y][x], datos["tema"], x, y, arriba_pared), (x * TILE, y * TILE))
        _CACHE_INTERIORES[interior_id] = sup
    return _CACHE_INTERIORES[interior_id]
