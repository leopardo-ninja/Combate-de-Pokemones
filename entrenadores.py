# ----------------- ENTRENADORES, NPCs Y OVERWORLD DE POKÉMON -----------------
# Gestiona:
#   1. Entrenadores jugables (assets/entrenadores/<nombre>/busto.png y caminar.png)
#   2. NPCs del mapa (assets/npc/<rol>.png o generación pixel-art limpia por arquetipo)
#   3. Pokémon acompañantes / Following Pokémon (assets/pokemons/overworld/<especie>.png
#      en formato HGSS 2 cols × 4 filas, con respaldo automático desde frente/<especie>.png)

import os
import pygame

import datos_personajes as dp

RAIZ = os.path.dirname(os.path.abspath(__file__))
CARPETA = os.path.join(RAIZ, "assets", "entrenadores")
CARPETA_NPC = os.path.join(RAIZ, "assets", "npc")
CARPETA_OVERWORLD = os.path.join(RAIZ, "assets", "pokemons", "overworld")
CARPETA_FRENTE = os.path.join(RAIZ, "assets", "pokemons", "frente")

FILAS_HOJA = ["abajo", "izquierda", "derecha", "arriba"]

ENTRENADORES = {
    "tortuga": {"nombre": "Tortuga", "frase": "Lento pero seguro. Nunca se rinde."},
    "leopardo": {"nombre": "Leopardo", "frase": "Rápido y curioso. Siempre va primero."},
    "tullio": {"nombre": "Tullio", "frase": "Tranquilo y calculador. Viste de negro."},
}
ORDEN_ENTRENADORES = ["tortuga", "leopardo", "tullio"]

# Paletas de arquetipos NPC estilo Pokémon HGSS (si existe assets/npc/<id>.png, se prioriza el PNG)
ESTILOS_NPC = {
    "profesor_uma": {"pelo": (165, 168, 178), "piel": (238, 194, 162), "ropa": (244, 246, 250), "detalle": (36, 86, 168), "pantalon": (56, 64, 84)},
    "rival_uma": {"pelo": (42, 34, 52), "piel": (242, 198, 166), "ropa": (205, 52, 58), "detalle": (245, 225, 70), "pantalon": (44, 48, 66)},
    "excursionista": {"pelo": (92, 62, 40), "piel": (228, 178, 144), "ropa": (64, 134, 72), "detalle": (212, 168, 86), "pantalon": (96, 74, 52)},
    "banista": {"pelo": (218, 168, 68), "piel": (236, 186, 148), "ropa": (38, 152, 212), "detalle": (248, 248, 252), "pantalon": (242, 196, 76)},
    "estudiante_a": {"pelo": (86, 48, 36), "piel": (242, 198, 166), "ropa": (232, 118, 148), "detalle": (250, 250, 252), "pantalon": (52, 68, 118)},
    "estudiante_b": {"pelo": (122, 82, 54), "piel": (236, 188, 156), "ropa": (72, 166, 148), "detalle": (248, 232, 162), "pantalon": (64, 68, 82)},
    "guardia_uma": {"pelo": (44, 42, 48), "piel": (232, 186, 154), "ropa": (36, 68, 138), "detalle": (238, 196, 64), "pantalon": (34, 44, 74)},
    "lider_anil": {"pelo": (48, 72, 168), "piel": (242, 200, 168), "ropa": (42, 52, 118), "detalle": (248, 212, 68), "pantalon": (30, 34, 58)},
}

_CACHE = {}


def _png(carpeta, *partes):
    ruta = os.path.join(carpeta, *partes)
    if os.path.exists(ruta):
        return pygame.image.load(ruta).convert_alpha()
    return None


def _escalar(sup, alto):
    ancho = max(1, round(sup.get_width() * alto / sup.get_height()))
    return pygame.transform.scale(sup, (ancho, alto))


# ----------------- Entrenadores jugables -----------------
def _cuadros_originales(nombre):
    hoja = _png(CARPETA, nombre, "caminar.png")
    if hoja is not None:
        w, h = hoja.get_width() // 3, hoja.get_height() // 4
        return {d: [hoja.subsurface((c * w, f * h, w, h)).copy() for c in range(3)]
                for f, d in enumerate(FILAS_HOJA)}
    datos = dp.cargar(nombre)
    if "SPRITES" in datos:
        cuadros = {d: [dp.filas_a_superficie(fr, datos["PALETA_SPRITE"]) for fr in datos["SPRITES"][d]]
                   for d in dp.DIRECCIONES}
        cuadros["izquierda"] = [pygame.transform.flip(s, True, False) for s in cuadros["derecha"]]
        return cuadros
    vacio = pygame.Surface((dp.ANCHO_SPRITE, dp.ALTO_SPRITE), pygame.SRCALPHA)
    pygame.draw.rect(vacio, (255, 0, 255), vacio.get_rect(), 2)
    return {d: [vacio] * 3 for d in FILAS_HOJA}


def _busto_original(nombre):
    busto = _png(CARPETA, nombre, "busto.png")
    if busto is not None:
        return busto
    datos = dp.cargar(nombre)
    if "BUSTO" in datos:
        return dp.filas_a_superficie(datos["BUSTO"], datos["PALETA_BUSTO"])
    return crear_sprites(nombre, 96)["abajo"][0]


def crear_sprites(nombre, alto=96):
    clave = ("sprites", nombre, alto)
    if clave not in _CACHE:
        _CACHE[clave] = {d: [_escalar(s, alto) for s in cuadros]
                         for d, cuadros in _cuadros_originales(nombre).items()}
    return _CACHE[clave]


def crear_busto(nombre, lado):
    clave = ("busto", nombre, lado)
    if clave not in _CACHE:
        original = _busto_original(nombre)
        factor = lado / max(original.get_width(), original.get_height())
        if factor >= 1:
            factor = int(factor)
        grande = pygame.transform.scale(original, (round(original.get_width() * factor),
                                                   round(original.get_height() * factor)))
        sup = pygame.Surface((lado, lado), pygame.SRCALPHA)
        sup.blit(grande, grande.get_rect(midbottom=(lado // 2, lado)))
        _CACHE[clave] = sup
    return _CACHE[clave]


# ----------------- NPCs estilo HGSS (16×24 pixel-art escalado o PNG) -----------------
def _dibujar_npc_chibi(estilo, direccion, paso):
    """Genera un cuadro pixel-art limpio 16×24 estilo DS/HGSS para un NPC."""
    s = pygame.Surface((16, 24), pygame.SRCALPHA)
    K = (26, 24, 34)
    pelo = estilo["pelo"]
    pelo_osc = tuple(max(0, int(c * 0.72)) for c in pelo)
    piel = estilo["piel"]
    ropa = estilo["ropa"]
    ropa_osc = tuple(max(0, int(c * 0.78)) for c in ropa)
    det = estilo["detalle"]
    pant = estilo["pantalon"]
    bob = 1 if paso != 0 else 0

    # Cabeza redondeada chibi
    pygame.draw.rect(s, K, (3, 1 + bob, 10, 10), border_radius=3)
    pygame.draw.rect(s, pelo, (4, 2 + bob, 8, 5))
    pygame.draw.rect(s, pelo_osc, (4, 2 + bob, 8, 2))
    if direccion == "arriba":
        pygame.draw.rect(s, pelo, (4, 4 + bob, 8, 6))
    elif direccion == "abajo":
        pygame.draw.rect(s, piel, (4, 5 + bob, 8, 5))
        pygame.draw.rect(s, K, (5, 6 + bob, 2, 2))
        pygame.draw.rect(s, K, (9, 6 + bob, 2, 2))
    elif direccion == "izquierda":
        pygame.draw.rect(s, piel, (4, 5 + bob, 6, 5))
        pygame.draw.rect(s, pelo, (8, 5 + bob, 4, 5))
        pygame.draw.rect(s, K, (5, 6 + bob, 2, 2))
    else:  # derecha
        pygame.draw.rect(s, piel, (6, 5 + bob, 6, 5))
        pygame.draw.rect(s, pelo, (4, 5 + bob, 4, 5))
        pygame.draw.rect(s, K, (9, 6 + bob, 2, 2))

    # Torso y detalle (corbata/chaleco/insignia)
    pygame.draw.rect(s, K, (3, 11 + bob, 10, 7))
    pygame.draw.rect(s, ropa, (4, 12 + bob, 8, 5))
    pygame.draw.rect(s, ropa_osc, (4, 15 + bob, 8, 2))
    if direccion == "abajo":
        pygame.draw.rect(s, det, (7, 12 + bob, 2, 4))
    else:
        pygame.draw.rect(s, det, (6, 13 + bob, 4, 2))

    # Brazos
    brazo_izq = 1 if paso == 1 else (-1 if paso == 2 else 0)
    brazo_der = -brazo_izq
    pygame.draw.rect(s, K, (2, 12 + bob + brazo_izq, 2, 5))
    pygame.draw.rect(s, piel, (2, 15 + bob + brazo_izq, 1, 1))
    pygame.draw.rect(s, K, (12, 12 + bob + brazo_der, 2, 5))
    pygame.draw.rect(s, piel, (13, 15 + bob + brazo_der, 1, 1))

    # Piernas y zapatos con zancada alterna
    pie_izq = 0 if paso == 0 else (-1 if paso == 1 else 1)
    pie_der = -pie_izq
    pygame.draw.rect(s, K, (4, 18 + pie_izq, 4, 5))
    pygame.draw.rect(s, pant, (5, 18 + pie_izq, 2, 3))
    pygame.draw.rect(s, K, (8, 18 + pie_der, 4, 5))
    pygame.draw.rect(s, pant, (9, 18 + pie_der, 2, 3))
    return s


def crear_sprites_npc(rol, alto=86):
    """Devuelve {direccion: [quieto, paso_a, paso_b]} para un NPC (sprite oficial Pokémon si existe)."""
    clave = ("npc", rol, alto)
    if clave not in _CACHE:
        hoja = _png(CARPETA_NPC, f"{rol}.png")
        if hoja is not None:
            w, h = hoja.get_width() // 3, hoja.get_height() // 4
            # Recortar margen superior vacío común (los sprites GBA 16x32 tienen ~8px vacíos arriba)
            top_min = h
            for f in range(4):
                for c in range(3):
                    bb = hoja.subsurface((c * w, f * h, w, h)).get_bounding_rect()
                    if bb.height > 0:
                        top_min = min(top_min, bb.top)
            alto_util = max(1, h - top_min)
            cuadros = {
                d: [_escalar(hoja.subsurface((c * w, f * h + top_min, w, alto_util)).copy(), alto) for c in range(3)]
                for f, d in enumerate(FILAS_HOJA)
            }
        else:
            estilo = ESTILOS_NPC.get(rol, ESTILOS_NPC["estudiante_a"])
            cuadros = {d: [_escalar(_dibujar_npc_chibi(estilo, d, p), alto) for p in range(3)]
                       for d in FILAS_HOJA}
        _CACHE[clave] = cuadros
    return _CACHE[clave]


# ----------------- Following Pokémon (Overworld HGSS 2 cols × 4 filas) -----------------
def crear_sprites_overworld_pokemon(especie, alto=68):
    """Devuelve {direccion: [frame0, frame1]} para el Pokémon acompañante en el mapa."""
    nombre = especie.lower()
    clave = ("poke_ow", nombre, alto)
    if clave not in _CACHE:
        hoja = _png(CARPETA_OVERWORLD, f"{nombre}.png")
        if hoja is not None:
            w, h = hoja.get_width() // 2, hoja.get_height() // 4
            cuadros = {}
            for f, d in enumerate(FILAS_HOJA):
                lista = []
                for c in range(2):
                    rec = hoja.subsurface((c * w, f * h, w, h)).copy()
                    lista.append(_escalar(rec, alto))
                cuadros[d] = lista
            _CACHE[clave] = cuadros
        else:
            # Respaldo seguro: sprite de frente reducido con ligero rebote vertical
            frente = _png(CARPETA_FRENTE, f"{nombre}.png")
            if frente is None:
                frente = pygame.Surface((32, 32), pygame.SRCALPHA)
                pygame.draw.circle(frente, (220, 70, 70), (16, 16), 12)
            base = _escalar(frente, alto)
            rebote = pygame.Surface((base.get_width(), base.get_height()), pygame.SRCALPHA)
            rebote.blit(base, (0, -3))
            volteado = pygame.transform.flip(base, True, False)
            volteado_reb = pygame.transform.flip(rebote, True, False)
            _CACHE[clave] = {
                "abajo": [base, rebote],
                "arriba": [base, rebote],
                "izquierda": [base, rebote],
                "derecha": [volteado, volteado_reb],
            }
    return _CACHE[clave]


def recargar():
    _CACHE.clear()
