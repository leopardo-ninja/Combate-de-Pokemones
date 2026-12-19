# ----------------- FONDO ANIMADO DEL MENÚ (estilo Geometry Dash) -----------------
# Capas, de atrás hacia adelante:
#   degradado que cambia de color y "late" -> mosaico UMA -> montañas -> edificios -> pokémon lejanos
#   -> suelo con rayitas -> pokémon cercanos -> poderes -> partículas
# Los pokémon corren por el suelo o vuelan, y algunos se detienen a lanzar un poder.
# Lo usa menu.py: dibujar_fondo_animado(...) se llama cada frame en lugar del fondo liso.
# Los sprites salen de preparar_sprites.py (assets/menu_pokemon/NNN_der_0.png, etc.)

# ===== TEMA: Modularidad (Clase 10) =====
import math
import os
import random

import pygame

from config import ANCHO_VIRTUAL, ALTO_VIRTUAL

# Carpetas de imágenes (las de entrenadores son opcionales: PNG con fondo transparente mirando a la derecha)
RUTA_SPRITES = "assets/menu_pokemon"
RUTA_ENTRENADORES = "assets/menu_entrenadores"
# >>> CAMBIO (hoja original con todos los sprites; solo se usa la primera vez para crear los PNG sueltos)
RUTA_HOJA = "assets/pokemons/hoja.png"
# <<< CAMBIO

# Altura del suelo, escala (los sprites son de 32 px) y velocidad de cada capa
Y_SUELO = ALTO_VIRTUAL - 180
ESCALA_CERCA, ESCALA_LEJOS = 6, 4
ALTO_ENTRENADOR = 210
VEL_MONTANAS, VEL_EDIFICIOS, VEL_SUELO = 18, 45, 240
MAX_POKEMON = 9
LATIDOS_POR_MINUTO = 100

# ===== TEMA: Diccionarios (Clase 11) =====
# Qué poder lanza cada pokémon (número de Pokédex -> tipo de poder)
PODERES = {
    1: "planta", 2: "planta", 3: "planta",
    4: "fuego", 5: "fuego", 6: "fuego", 37: "fuego", 58: "fuego", 59: "fuego", 77: "fuego", 78: "fuego",
    136: "fuego", 146: "fuego",
    7: "agua", 8: "agua", 9: "agua", 134: "agua",
    25: "electrico", 26: "electrico", 135: "electrico", 145: "electrico",
    63: "psiquico", 64: "psiquico", 65: "psiquico", 92: "psiquico", 93: "psiquico", 150: "psiquico", 151: "psiquico",
    144: "hielo",
    148: "dragon", 149: "dragon",
}
# Color principal de cada poder
COLOR_PODER = {
    "fuego": (255, 120, 25), "agua": (90, 170, 255), "electrico": (255, 225, 40), "planta": (90, 200, 90),
    "psiquico": (255, 120, 220), "hielo": (170, 230, 255), "dragon": (120, 100, 255),
}
# Pokémon que corren por el suelo y pokémon que vuelan (los demás de la lista de poderes también corren)
CORREDORES = [19, 20, 23, 25, 26, 27, 37, 52, 53, 56, 57, 58, 59, 66, 77, 78, 84, 85, 111, 115, 128, 133, 134, 135, 136]
# >>> CAMBIO (se quitó el 150, Mewtwo, para que corra por el suelo; Mew, el 151, sigue volando)
VOLADORES = [6, 12, 15, 16, 17, 18, 21, 22, 41, 42, 49, 83, 92, 93, 142, 144, 145, 146, 148, 149, 151]
# <<< CAMBIO

# Paletas del degradado (color de arriba, color de abajo); el fondo pasa de una a otra
PALETAS = [
    ((45, 25, 100), (10, 10, 40)),
    ((10, 55, 120), (8, 12, 45)),
    ((10, 95, 105), (5, 25, 45)),
    ((100, 28, 115), (25, 8, 50)),
]
SEG_PALETA = 7.0

# Cachés y estado del fondo (un diccionario, igual que _CACHE_MENU en menu.py)
_ESTADO = {}
_SPRITES = {}


# ===== TEMA: Funciones (Clase 7) + Expresiones y operadores (Clase 3) =====
# Mezcla dos colores: f = 0 da el primero y f = 1 el segundo
def _mezclar(c1, c2, f):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * f) for i in range(3))


# Degradado vertical: una columna de 1 px de ancho que se estira a toda la pantalla (barato de dibujar cada frame)
def _dibujar_degradado(pantalla, t):
    if "tira" not in _ESTADO:
        _ESTADO["tira"] = pygame.Surface((1, ALTO_VIRTUAL // 4)).convert(pantalla)
        _ESTADO["buffer"] = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL)).convert(pantalla)
    tira = _ESTADO["tira"]

    # Paleta actual y siguiente, con transición suave (smoothstep)
    pos = t / SEG_PALETA
    i = int(pos) % len(PALETAS)
    f = pos - int(pos)
    f = f * f * (3 - 2 * f)
    arriba = _mezclar(PALETAS[i][0], PALETAS[(i + 1) % len(PALETAS)][0], f)
    abajo = _mezclar(PALETAS[i][1], PALETAS[(i + 1) % len(PALETAS)][1], f)

    # Latido: un destello corto de brillo en cada pulso de la música imaginaria
    latido = max(0.0, math.sin(2 * math.pi * t * LATIDOS_POR_MINUTO / 60)) ** 6
    brillo = 1 + 0.35 * latido

    alto = tira.get_height()
    for y in range(alto):
        color = _mezclar(arriba, abajo, y / alto)
        tira.set_at((0, y), tuple(min(255, int(c * brillo)) for c in color))
    # Se estira directo sobre la pantalla; si el formato no coincide, se usa un respaldo y se copia
    try:
        pygame.transform.scale(tira, (ANCHO_VIRTUAL, ALTO_VIRTUAL), pantalla)
    except (ValueError, pygame.error):
        pygame.transform.scale(tira, (ANCHO_VIRTUAL, ALTO_VIRTUAL), _ESTADO["buffer"])
        pantalla.blit(_ESTADO["buffer"], (0, 0))


# ===== TEMA: Bucles (Clase 4) + Expresiones y operadores (Clase 3) =====
# Siluetas que se repiten sin costura: se dibujan una vez y luego solo se desplazan.
# Montañas: suma de ondas seno con ciclos enteros (así el final encaja con el inicio)
def _crear_montanas():
    alto = 380
    capa = pygame.Surface((ANCHO_VIRTUAL, alto), pygame.SRCALPHA)
    puntos = [(0, alto)]
    for x in range(0, ANCHO_VIRTUAL + 1, 10):
        a = 2 * math.pi * x / ANCHO_VIRTUAL
        y = alto - (150 + 70 * math.sin(2 * a + 1) + 40 * math.sin(5 * a + 2) + 20 * math.sin(11 * a))
        puntos.append((x, y))
    puntos.append((ANCHO_VIRTUAL, alto))
    pygame.draw.polygon(capa, (22, 24, 70, 150), puntos)
    return capa


# Edificios de distinto alto con ventanitas encendidas
def _crear_edificios():
    alto = 330
    capa = pygame.Surface((ANCHO_VIRTUAL, alto), pygame.SRCALPHA)
    azar = random.Random(7)
    x = 0
    while x < ANCHO_VIRTUAL:
        ancho = azar.randint(70, 150)
        altura = azar.randint(80, 300)
        pygame.draw.rect(capa, (12, 12, 36, 225), (x, alto - altura, ancho - 4, altura))
        for vx in range(x + 12, x + ancho - 22, 26):
            for vy in range(alto - altura + 14, alto - 10, 34):
                if azar.random() < 0.28:
                    pygame.draw.rect(capa, (255, 225, 140, 120), (vx, vy, 10, 14))
        x += ancho
    return capa


# Dibuja una capa que se desplaza hacia la izquierda y se repite: va dos veces, una al lado de la otra
def _dibujar_capa(pantalla, capa, t, velocidad, y_base):
    desplazamiento = int(t * velocidad) % ANCHO_VIRTUAL
    y = y_base - capa.get_height()
    pantalla.blit(capa, (-desplazamiento, y))
    pantalla.blit(capa, (ANCHO_VIRTUAL - desplazamiento, y))


# Suelo oscuro con línea brillante y marcas que pasan rápido, como en Geometry Dash
def _dibujar_suelo(pantalla, t):
    pygame.draw.rect(pantalla, (10, 12, 30), (0, Y_SUELO, ANCHO_VIRTUAL, ALTO_VIRTUAL - Y_SUELO))
    pygame.draw.rect(pantalla, (120, 200, 255), (0, Y_SUELO, ANCHO_VIRTUAL, 4))
    paso = 120
    desplazamiento = int(t * VEL_SUELO) % paso
    for x in range(-paso, ANCHO_VIRTUAL + paso, paso):
        pygame.draw.line(pantalla, (40, 60, 110), (x - desplazamiento, Y_SUELO + 4), (x - desplazamiento - 30, ALTO_VIRTUAL), 3)
    pygame.draw.rect(pantalla, (25, 40, 85), (0, Y_SUELO + 4, ANCHO_VIRTUAL, 10))


# ===== TEMA: Funciones (Clase 7) + Diccionarios (Clase 11) =====
# Sprite de un pokémon ya escalado (pixel art, sin suavizar). Se guarda en caché por (número, dirección, cuadro, escala, oscuro)
# lado: "izq" o "der"; cuadro: 0 o 1; oscuro: True para los pokémon lejanos (más apagados)
def _sprite(dex, lado, cuadro, escala, oscuro):
    clave = (dex, lado, cuadro, escala, oscuro)
    if clave not in _SPRITES:
        ruta = os.path.join(RUTA_SPRITES, f"{dex:03d}_{lado}_{cuadro}.png")
        imagen = pygame.image.load(ruta).convert_alpha()
        imagen = pygame.transform.scale(imagen, (32 * escala, 32 * escala))
        if oscuro:
            imagen.fill((170, 170, 200, 255), special_flags=pygame.BLEND_RGBA_MULT)
        _SPRITES[clave] = imagen
    return _SPRITES[clave]


# Fila de píxeles (de 0 a 31) donde terminan los "pies" del sprite; sirve para apoyarlo bien en el suelo
def _pies(dex):
    clave = ("pies", dex)
    if clave not in _SPRITES:
        imagen = pygame.image.load(os.path.join(RUTA_SPRITES, f"{dex:03d}_der_0.png")).convert_alpha()
        _SPRITES[clave] = imagen.get_bounding_rect().bottom
    return _SPRITES[clave]


# >>> CAMBIO (bloque nuevo: reemplaza la función _preparar_sprites_si_faltan; ahora corta la hoja aquí mismo y ya no necesita preparar_sprites.py)
# ===== TEMA: Funciones (Clase 7) + Bucles (Clase 4) + Condicionales (Clase 4) =====
# Color de las líneas azules que separan las celdas de la hoja de sprites
COLOR_LINEA_HOJA = (0, 64, 128)
CELDAS_HOJA = 153  # 151 pokémon + 2 celdas repetidas (Venusaur y Pikachu macho/hembra)


# Número de Pokédex de una celda de la hoja (las celdas 3 y 26 son la versión hembra de Venusaur y Pikachu)
def _celda_a_dex(i):
    if i <= 2:
        return i + 1
    if i == 3:
        return 3
    if i <= 25:
        return i
    if i == 26:
        return 25
    return i - 1


# Posiciones y donde empieza cada fila de celdas (las celdas no miden todas lo mismo, por eso se buscan las líneas azules)
def _inicio_filas_hoja(hoja):
    ancho = hoja.get_width()
    inicios = [0]
    for y in range(0, 1290):
        marcados = sum(1 for x in range(0, ancho, 3) if tuple(hoja.get_at((x, y)))[:3] == COLOR_LINEA_HOJA)
        if marcados >= 0.6 * (ancho // 3):
            inicios.append(y + 1)
    return inicios


# Posiciones x donde empieza cada celda de una fila (la línea azul de cada celda marca el final de la anterior)
def _inicio_columnas_hoja(hoja, y0):
    inicios = [0]
    for x in range(hoja.get_width()):
        marcados = sum(1 for y in range(y0, y0 + 128, 2) if tuple(hoja.get_at((x, y)))[:3] == COLOR_LINEA_HOJA)
        if marcados >= 0.6 * 64:
            inicios.append(x + 1)
    return inicios


# Corta la hoja y guarda, por cada pokémon, 4 PNG con fondo transparente: NNN_izq_0, NNN_izq_1, NNN_der_0 y NNN_der_1
def _cortar_hoja(ruta_hoja, carpeta_salida):
    hoja = pygame.image.load(ruta_hoja)
    os.makedirs(carpeta_salida, exist_ok=True)
    filas = _inicio_filas_hoja(hoja)
    columnas = {}
    # (columna, fila) de cada cuadro dentro de la celda: izquierda = filas 0 y 1, derecha = filas 2 y 3
    cuadros = {"izq_0": (32, 0), "izq_1": (32, 32), "der_0": (32, 64), "der_1": (32, 96)}
    for i in range(CELDAS_HOJA):
        if i == 3 or i == 26:
            continue  # las versiones hembra repetidas se saltan
        fila, col = divmod(i, 15)
        y0 = filas[fila]
        if fila not in columnas:
            columnas[fila] = _inicio_columnas_hoja(hoja, y0)
        x0 = columnas[fila][col]
        fondo = tuple(hoja.get_at((x0 + 1, y0 + 1)))[:3]  # el color de fondo de cada celda es el de su esquina
        dex = _celda_a_dex(i)
        for nombre, (dx, dy) in cuadros.items():
            sprite = pygame.Surface((32, 32), pygame.SRCALPHA)
            sprite.blit(hoja, (0, 0), (x0 + dx, y0 + dy, 32, 32))
            for px in range(32):
                for py in range(32):
                    color = tuple(sprite.get_at((px, py)))[:3]
                    # Se borra el fondo y el puntito azul que marca al macho (Venusaur y Pikachu)
                    if color == fondo or (i in (2, 25) and color == (0, 128, 255)):
                        sprite.set_at((px, py), (0, 0, 0, 0))
            # Si el recorte agarró un pedazo de la línea azul (columna casi completa de ese color), se borra esa columna y lo de su derecha
            for px in range(32):
                if sum(1 for py in range(32) if tuple(sprite.get_at((px, py)))[:3] == COLOR_LINEA_HOJA) >= 16:
                    for bx in range(px, 32):
                        for by in range(32):
                            sprite.set_at((bx, by), (0, 0, 0, 0))
                    break
            pygame.image.save(sprite, os.path.join(carpeta_salida, f"{dex:03d}_{nombre}.png"))


# Si todavía no existen los sprites del menú, los crea cortando la hoja (solo la primera vez, tarda unos segundos)
def _preparar_sprites_si_faltan():
    if os.path.exists(os.path.join(RUTA_SPRITES, "001_der_0.png")):
        return
    if not os.path.exists(RUTA_HOJA):
        print(f"[menú] No se encontró {RUTA_HOJA}: no se pueden preparar los sprites")
        return
    try:
        print("[menú] Preparando los sprites del menú (solo la primera vez, tarda unos segundos)...")
        _cortar_hoja(RUTA_HOJA, RUTA_SPRITES)
        print("[menú] Listo: sprites creados en", RUTA_SPRITES)
    except Exception as error:
        print("[menú] No se pudieron preparar los sprites:", error)
# <<< CAMBIO


# Lista de pokémon disponibles (solo los que tienen sus PNG en la carpeta)
def _disponibles():
    if "disponibles" not in _ESTADO:
        # >>> CAMBIO (antes de listar, se asegura de que existan los sprites)
        _preparar_sprites_si_faltan()
        # <<< CAMBIO
        todos = sorted(set(CORREDORES) | set(VOLADORES) | set(PODERES))
        _ESTADO["disponibles"] = [d for d in todos if os.path.exists(os.path.join(RUTA_SPRITES, f"{d:03d}_der_0.png"))]
    return _ESTADO["disponibles"]


# Entrenadores opcionales: cada PNG de assets/menu_entrenadores se escala al alto fijo y se prepara mirando a ambos lados
def _entrenadores():
    if "entrenadores" not in _ESTADO:
        lista = []
        if os.path.isdir(RUTA_ENTRENADORES):
            for nombre in sorted(os.listdir(RUTA_ENTRENADORES)):
                if nombre.lower().endswith(".png"):
                    imagen = pygame.image.load(os.path.join(RUTA_ENTRENADORES, nombre)).convert_alpha()
                    ancho = int(imagen.get_width() * ALTO_ENTRENADOR / imagen.get_height())
                    der = pygame.transform.smoothscale(imagen, (ancho, ALTO_ENTRENADOR))
                    lista.append({"der": der, "izq": pygame.transform.flip(der, True, False)})
        _ESTADO["entrenadores"] = lista
    return _ESTADO["entrenadores"]


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Diccionarios (Clase 11) =====
# Crea un personaje que cruza la pantalla (diccionario con todo lo que necesita). En x_inicial = None entra por un borde
def _crear_personaje(x_inicial=None):
    azar = random
    entrenadores = _entrenadores()
    direccion = azar.choice((1, -1))  # 1 = va hacia la derecha, -1 = hacia la izquierda
    lejos = azar.random() < 0.4
    p = {"dir": direccion, "lejos": lejos, "fase": azar.uniform(0, 6.28), "pausa": 0.0, "lanzado": True, "poder": None}

    if entrenadores and azar.random() < 0.18:
        # Entrenador: corre por el suelo
        p["tipo"] = "entrenador"
        p["imagen"] = azar.choice(entrenadores)
        p["lejos"] = False
        p["vel"] = azar.uniform(230, 300)
    else:
        dex = azar.choice(_disponibles())
        # >>> CAMBIO (antes algunos voladores con poder a veces corrían; ahora los de la lista VOLADORES siempre vuelan)
        p["tipo"] = "vuela" if dex in VOLADORES else "corre"
        # <<< CAMBIO
        p["dex"] = dex
        escala = ESCALA_LEJOS if p["lejos"] else ESCALA_CERCA
        p["escala"] = escala
        p["vel"] = azar.uniform(150, 230) if p["tipo"] == "vuela" else azar.uniform(200, 330)
        if p["lejos"]:
            p["vel"] *= 0.6
        if dex in PODERES and azar.random() < 0.8:
            p["poder"] = PODERES[dex]
    # Altura: los que corren van al suelo (los lejanos un poco más arriba) y los que vuelan en una franja alta
    if p["tipo"] == "vuela":
        p["y"] = azar.uniform(90, 470)
    else:
        # >>> CAMBIO (todos los que corren, lejanos o cercanos, pisan exactamente la línea del suelo)
        p["y"] = Y_SUELO
        # <<< CAMBIO
    # Posición inicial y punto donde se detendrá a lanzar su poder (entre el 25% y el 70% del ancho)
    p["x"] = x_inicial if x_inicial is not None else (-150 if direccion == 1 else ANCHO_VIRTUAL + 150)
    p["disparos"] = []
    if p["poder"]:
        for _ in range(azar.choice((1, 1, 2))):
            p["disparos"].append(azar.uniform(0.25, 0.7) * ANCHO_VIRTUAL)
        p["disparos"].sort(reverse=(direccion == -1))
    return p


# Crea un poder en la boca del pokémon, que sale en la dirección en que mira
def _lanzar_poder(p):
    escala = p["escala"] / ESCALA_CERCA
    altura = 32 * p["escala"] * 0.55
    t = pygame.time.get_ticks() / 1000.0
    y = p["y"] - altura if p["tipo"] == "corre" else p["y"] + math.sin(t * 2.2 + p["fase"]) * 38
    _ESTADO["poderes"].append({"x": p["x"] + p["dir"] * 32 * p["escala"] * 0.4, "y": y, "dir": p["dir"],
                               "tipo": p["poder"], "escala": escala, "t": 0.0})


# Mueve a todos los personajes: avanzan, se detienen a lanzar poderes y se eliminan al salir de la pantalla
def _actualizar(dt):
    personajes = _ESTADO["personajes"]
    for p in personajes:
        velocidad = p["vel"]
        if p["pausa"] > 0:
            p["pausa"] -= dt
            velocidad *= 0.0 if p["tipo"] == "corre" else 0.3
            if not p["lanzado"] and p["pausa"] < 0.45:
                _lanzar_poder(p)
                p["lanzado"] = True
        elif p["disparos"] and (p["x"] - p["disparos"][0]) * p["dir"] >= 0:
            p["disparos"].pop(0)
            p["pausa"], p["lanzado"] = 0.7, False
        p["x"] += p["dir"] * velocidad * dt
    _ESTADO["personajes"] = [p for p in personajes if -300 < p["x"] < ANCHO_VIRTUAL + 300]

    # Poderes: avanzan rápido y se eliminan al salir
    for poder in _ESTADO["poderes"]:
        poder["t"] += dt
        poder["x"] += poder["dir"] * 650 * dt
    _ESTADO["poderes"] = [w for w in _ESTADO["poderes"] if -200 < w["x"] < ANCHO_VIRTUAL + 200]

    # Aparece uno nuevo cada cierto tiempo (si hay lugar)
    _ESTADO["siguiente"] -= dt
    if _ESTADO["siguiente"] <= 0 and len(_ESTADO["personajes"]) < MAX_POKEMON and _disponibles():
        _ESTADO["personajes"].append(_crear_personaje())
        _ESTADO["siguiente"] = random.uniform(0.7, 2.0)


# Dibuja un personaje: cuadro de animación según el tiempo, rebote al correr y ondas al volar
def _dibujar_personaje(pantalla, p, t):
    lado = "der" if p["dir"] == 1 else "izq"
    quieto = p["pausa"] > 0 and p["tipo"] == "corre"
    if p["tipo"] == "entrenador":
        imagen = p["imagen"][lado]
        rebote = abs(math.sin(t * 11 + p["fase"])) * 14
        pantalla.blit(imagen, imagen.get_rect(midbottom=(int(p["x"]), int(p["y"] - rebote))))
        return
    cuadro = 0 if quieto else int(t * (7 if p["tipo"] == "corre" else 5) + p["fase"]) % 2
    imagen = _sprite(p["dex"], lado, cuadro, p["escala"], p["lejos"])
    pies = _pies(p["dex"]) * p["escala"]
    if p["tipo"] == "corre":
        rebote = 0 if quieto else abs(math.sin(t * 14 + p["fase"])) * 8
        # Sombra bajo los pies
        ancho = 22 * p["escala"]
        pygame.draw.ellipse(pantalla, (8, 10, 26), (p["x"] - ancho / 2, p["y"] - 5, ancho, 12))
        pantalla.blit(imagen, (int(p["x"] - imagen.get_width() / 2), int(p["y"] - pies - rebote)))
    else:
        onda = math.sin(t * 2.2 + p["fase"]) * 38
        pantalla.blit(imagen, imagen.get_rect(center=(int(p["x"]), int(p["y"] + onda))))


# Dibuja un poder según su tipo: una bola con estela, rayos, aros, etc.
def _dibujar_poder(pantalla, w, t):
    color = COLOR_PODER[w["tipo"]]
    claro = _mezclar(color, (255, 255, 255), 0.6)
    e = w["escala"]
    x, y, d = w["x"], w["y"], w["dir"]
    if w["tipo"] == "electrico":
        azar = random.Random(int(t * 18) + int(x) // 40)
        puntos = [(x - d * 90 * e, y)]
        for k in range(1, 7):
            puntos.append((x - d * 90 * e + d * k * 15 * e, y + azar.uniform(-16, 16) * e))
        pygame.draw.lines(pantalla, (255, 255, 255), False, puntos, max(2, int(7 * e)))
        pygame.draw.lines(pantalla, color, False, puntos, max(1, int(4 * e)))
        return
    # Estela: círculos cada vez más chicos y oscuros detrás del poder
    for k in range(5, 0, -1):
        pygame.draw.circle(pantalla, _mezclar(color, (20, 20, 50), k / 6), (int(x - d * k * 22 * e), int(y)), max(2, int((16 - k * 2) * e)))
    if w["tipo"] == "psiquico":
        for k in range(3):
            radio = (10 + 9 * ((w["t"] * 3 + k / 3) % 1.0) * 3) * e
            pygame.draw.circle(pantalla, color, (int(x), int(y)), int(radio), 3)
        pygame.draw.circle(pantalla, claro, (int(x), int(y)), max(2, int(8 * e)))
    elif w["tipo"] == "hielo":
        r = 20 * e
        pygame.draw.polygon(pantalla, color, [(x - r * 1.4, y), (x, y - r), (x + r * 1.4, y), (x, y + r)])
        pygame.draw.polygon(pantalla, (255, 255, 255), [(x - r * 1.4, y), (x, y - r), (x + r * 1.4, y), (x, y + r)], 2)
    elif w["tipo"] == "planta":
        r = 22 * e
        pygame.draw.ellipse(pantalla, color, (x - r, y - r / 2.2, r * 2, r / 1.1))
        pygame.draw.line(pantalla, claro, (x - r, y), (x + r, y), 2)
    else:
        # Fuego, agua y dragón: bola con centro brillante
        pygame.draw.circle(pantalla, color, (int(x), int(y)), max(3, int(18 * e)))
        pygame.draw.circle(pantalla, claro, (int(x - d * 3 * e), int(y - 3 * e)), max(2, int(9 * e)))


# Partículas que flotan hacia arriba y parpadean
def _dibujar_particulas(pantalla, t):
    if "particulas" not in _ESTADO:
        azar = random.Random(3)
        _ESTADO["particulas"] = [(azar.uniform(0, ANCHO_VIRTUAL), azar.uniform(0, Y_SUELO), azar.uniform(2, 5), azar.uniform(10, 35), azar.uniform(0, 6.28))
                                 for _ in range(45)]
    for px, py, tam, vel, fase in _ESTADO["particulas"]:
        y = (py - t * vel) % Y_SUELO
        brillo = 0.5 + 0.5 * math.sin(t * 2 + fase)
        color = _mezclar((60, 70, 130), (210, 225, 255), brillo)
        pygame.draw.circle(pantalla, color, (int(px + math.sin(t + fase) * 12), int(y)), int(tam))


# ===== TEMA: Modularidad (Clase 10) + Funciones (Clase 7) =====
# Función principal: dibuja todo el fondo y avanza la animación. mosaico = fondo con el logo UMA (con transparencia) o None
def dibujar_fondo_animado(pantalla, mosaico=None):
    ahora = pygame.time.get_ticks() / 1000.0
    if "capas" not in _ESTADO:
        _ESTADO["capas"] = (_crear_montanas(), _crear_edificios())
        _ESTADO["poderes"] = []
        _ESTADO["siguiente"] = 0.5
        _ESTADO["ultimo"] = ahora
        # Al abrir el menú ya hay algunos pokémon repartidos por la pantalla
        _ESTADO["personajes"] = [_crear_personaje(random.uniform(0, ANCHO_VIRTUAL)) for _ in range(5)] if _disponibles() else []
    # dt = segundos desde el frame anterior (con tope, para que al volver de otra pantalla no pegue un salto)
    dt = min(0.05, ahora - _ESTADO["ultimo"])
    _ESTADO["ultimo"] = ahora
    _actualizar(dt)

    montanas, edificios = _ESTADO["capas"]
    _dibujar_degradado(pantalla, ahora)
    if mosaico is not None:
        pantalla.blit(mosaico, (0, 0))
    _dibujar_capa(pantalla, montanas, ahora, VEL_MONTANAS, Y_SUELO + 40)
    _dibujar_capa(pantalla, edificios, ahora, VEL_EDIFICIOS, Y_SUELO)
    # >>> CAMBIO (el suelo se dibuja primero; luego los lejanos y por último los cercanos, así ninguno queda detrás de la línea)
    _dibujar_suelo(pantalla, ahora)
    for p in _ESTADO["personajes"]:
        if p["lejos"]:
            _dibujar_personaje(pantalla, p, ahora)
    for p in _ESTADO["personajes"]:
        if not p["lejos"]:
            _dibujar_personaje(pantalla, p, ahora)
    # <<< CAMBIO
    for w in _ESTADO["poderes"]:
        _dibujar_poder(pantalla, w, ahora)
    _dibujar_particulas(pantalla, ahora)


# Devuelve el logo con un "latido" suave (crece y se achica un poquito); logo = imagen ya escalada
def logo_con_latido(logo):
    t = pygame.time.get_ticks() / 1000.0
    factor = 1 + 0.018 * math.sin(t * 2 * math.pi * LATIDOS_POR_MINUTO / 120)
    # El ancho se redondea a múltiplos de 4 px: así hay pocos tamaños distintos y cada uno se escala una sola vez
    ancho = int(logo.get_width() * factor) // 4 * 4
    clave = ("logo", id(logo), ancho)
    if clave not in _SPRITES:
        alto = int(logo.get_height() * ancho / logo.get_width())
        _SPRITES[clave] = pygame.transform.smoothscale(logo, (ancho, alto))
    return _SPRITES[clave]