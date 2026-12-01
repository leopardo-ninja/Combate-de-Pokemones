# ----------------- RECURSOS: carga, escalado y caché de imágenes -----------------
import os
import pygame

from config import (
    ANCHO_VIRTUAL, ALTO_VIRTUAL
)
from escenarios import ESCENARIOS

# Bases del escenario (posición y escala en coordenadas virtuales 1920x1080)
BASE_IA_CENTRO = (1300, 500)        # Posicion Arena IA
BASE_JUG_ARRIBA = (640, 700)        # Posicion Arena Jugador
ESCALA_BASE_IA = 5
ESCALA_BASE_JUG = 5

# Fondos: la imagen original se estira a este tamaño y se sube SUBIDA_FONDO píxeles
ANCHO_FONDO_ESTIRADO = 1920
ALTO_FONDO_ESTIRADO = 888
SUBIDA_FONDO = 72

# Cajas de vida
ESCALA_CAJA = 1.5                   # Dimension

# Barra de mensajes
RUTA_BARRA_MSJ = "assets/ui/barra_mensaje.png"
BARRA_MSJ_RECT = pygame.Rect(100, 850, 1500, 210)   # x, y, ancho, alto
BARRA_MSJ_CAP_IZQ = 14      # px de la imagen original que forman el extremo izquierdo
BARRA_MSJ_CAP_DER = 26      # px del extremo derecho (incluye la pestana gris)
COLOR_BORDE_BARRA_MSJ = (74, 66, 66)   # color oscuro del borde de la imagen de la barra

# Cajas de los ataques
ESCALA_ATAQUE = 1.8                  # Tamaño de las cajas de ataque
TAM_ATAQUE = (int(124 * ESCALA_ATAQUE), int(55 * ESCALA_ATAQUE))

# Cajas del equipo (cambiar de pokemon)
ESCALA_EQUIPO = 2.4                    # Tamaño de las cajas
TAM_EQUIPO = (int(78 * ESCALA_EQUIPO), int(49 * ESCALA_EQUIPO))

# Bolas del equipo en el HUD (3 por lado): cuánto se agrandan los sprites (pixel art)
ESCALA_BOLAS_EQUIPO = {"jugador": 1.3, "rival": 1}

# Tipo del ataque -> archivo de la caja
CAJA_POR_TIPO = {"Normal": "normal", "Fuego": "fire", "Agua": "water", "Planta": "grass",
                 "Eléctrico": "electric", "Tierra": "ground", "Psíquico": "psychic", "Estado": "unknown"}

# Cachés: diccionarios donde se guarda cada imagen ya preparada, así no se lee el disco ni se reescala en cada frame.
# Todas siguen la misma idea: se arma una "clave" que identifica la imagen (nombre, tamaño...),
# si la clave no está en el diccionario se prepara la imagen y se guarda, y siempre se devuelve la guardada.
_CACHE_POKEMONS = {}
_CACHE_FONDOS = {}
_CACHE_BASES = {}
_CACHE_CAJAS = {}
_CACHE_ESCENARIOS = {}
_CACHE_VISTA_PREVIA = {}
_CACHE_BARRA_MSJ = {}
_CACHE_ATAQUES = {}
_CACHE_EQUIPO = {}
_CACHE_BOLAS_EQUIPO = {}


# Carga la imagen de un Pokémon. "vista" es "frente" o "espalda".
# Si falta el PNG: devuelve un cuadro de color_respaldo (si se dio uno) o None
def obtener_pokemon(nombre, vista, tamano, color_respaldo=None):
    clave = (nombre, vista, tamano)
    if clave not in _CACHE_POKEMONS:
        ruta = f"assets/pokemons/{vista}/{nombre}.png"
        if os.path.exists(ruta):
            img = pygame.image.load(ruta).convert_alpha()
            _CACHE_POKEMONS[clave] = pygame.transform.scale(img, tamano)
        elif color_respaldo is not None:
            superficie = pygame.Surface(tamano)
            superficie.fill(color_respaldo)
            _CACHE_POKEMONS[clave] = superficie
        else:
            _CACHE_POKEMONS[clave] = None
    return _CACHE_POKEMONS[clave]


# Carga assets/fondos/fondo_XX.png, lo estira y lo sube SUBIDA_FONDO píxeles. Devuelve None si no existe el archivo
def obtener_fondo(indice):
    if indice not in _CACHE_FONDOS:
        ruta = f"assets/fondos/fondo_{indice:02d}.png"
        if not os.path.exists(ruta):
            _CACHE_FONDOS[indice] = None
        else:
            imagen_original = pygame.image.load(ruta).convert_alpha()
            imagen_grande = pygame.transform.scale(imagen_original, (ANCHO_FONDO_ESTIRADO, ALTO_FONDO_ESTIRADO))

            # Color del píxel de la esquina inferior derecha (get_at devuelve R, G, B, A; nos quedamos con R, G, B)
            ancho_original, alto_original = imagen_original.get_size()
            pixel_esquina = imagen_original.get_at((ancho_original - 1, alto_original - 1))
            color_esquina = tuple(pixel_esquina)[:3]

            # Lienzo del tamaño de la pantalla: se rellena con ese color y se pega encima la imagen estirada,
            # así no quedan bordes vacíos
            fondo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL))
            fondo.fill(color_esquina)
            fondo.blit(imagen_grande, (0, -SUBIDA_FONDO))
            _CACHE_FONDOS[indice] = fondo
    return _CACHE_FONDOS[indice]


# Carga una base (lado = "rival" o "jugador") y la agranda sin suavizar (pixel art)
def obtener_base(lado, indice, escala):
    clave = (lado, indice, escala)
    if clave not in _CACHE_BASES:
        ruta = f"assets/bases/{lado}_{indice:02d}.png"
        if os.path.exists(ruta):
            img = pygame.image.load(ruta).convert_alpha()
            nuevo_ancho = int(img.get_width() * escala)
            nuevo_alto = int(img.get_height() * escala)
            _CACHE_BASES[clave] = pygame.transform.scale(img, (nuevo_ancho, nuevo_alto))
        else:
            _CACHE_BASES[clave] = None
    return _CACHE_BASES[clave]


# Carga la caja de vida ("rival" o "jugador") ya escalada.
# Si existe caja_<lado>_hd.png se usa esa (más nítida); si no, la imagen normal.
# Ambas se escalan al mismo tamaño en pantalla, así las coordenadas de las barras no cambian.
def obtener_caja(lado):
    if lado not in _CACHE_CAJAS:
        ruta = f"assets/ui/caja_{lado}.png"
        ruta_hd = f"assets/ui/caja_{lado}_hd.png"
        if os.path.exists(ruta_hd) and os.path.exists(ruta):
            ancho_logico, alto_logico = pygame.image.load(ruta).get_size()     # tamaño de la imagen normal
            img = pygame.image.load(ruta_hd).convert_alpha()
            tam = (int(ancho_logico * ESCALA_CAJA), int(alto_logico * ESCALA_CAJA))
            _CACHE_CAJAS[lado] = pygame.transform.smoothscale(img, tam)
        elif os.path.exists(ruta):
            img = pygame.image.load(ruta).convert_alpha()
            tam = (int(img.get_width() * ESCALA_CAJA), int(img.get_height() * ESCALA_CAJA))
            _CACHE_CAJAS[lado] = pygame.transform.smoothscale(img, tam)
        else:
            _CACHE_CAJAS[lado] = None
    return _CACHE_CAJAS[lado]


# Fondo del escenario: usa la imagen de fondo si el escenario tiene una asignada; si no, un degradado
def obtener_fondo_escenario(indice):
    if indice not in _CACHE_ESCENARIOS:
        datos_escenario = ESCENARIOS[indice]
        fondo = None
        # Si el escenario tiene imagen de fondo se usa esa
        if datos_escenario["fondo"] is not None:
            fondo = obtener_fondo(datos_escenario["fondo"])
        # Si no hay imagen, se dibuja un degradado de cielo y un rectángulo de suelo bajo el horizonte
        if fondo is None:
            fondo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL))
            color_arriba, color_abajo = datos_escenario["cielo"]
            horizonte = 640
            # Cada línea horizontal mezcla color_arriba y color_abajo según su altura (fraccion va de 0 a 1)
            for y in range(horizonte):
                fraccion = y / horizonte
                color = []
                for canal in range(3):      # los 3 canales del color: rojo, verde y azul
                    mezcla = color_arriba[canal] + (color_abajo[canal] - color_arriba[canal]) * fraccion
                    color.append(int(mezcla))
                pygame.draw.line(fondo, tuple(color), (0, y), (ANCHO_VIRTUAL, y))
            pygame.draw.rect(fondo, datos_escenario["suelo"], (0, horizonte, ANCHO_VIRTUAL, ALTO_VIRTUAL - horizonte))
        _CACHE_ESCENARIOS[indice] = fondo
    return _CACHE_ESCENARIOS[indice]


# Dibuja las dos bases (rival y jugador) del escenario sobre la superficie dada.
# El número de base sale del campo "base" del escenario (no depende de su posición en la lista)
def dibujar_bases(pantalla, indice):
    num_base = ESCENARIOS[indice]["base"]
    base_ia = obtener_base("rival", num_base, ESCALA_BASE_IA)
    if base_ia:
        pantalla.blit(base_ia, base_ia.get_rect(center=BASE_IA_CENTRO))
    base_jug = obtener_base("jugador", num_base, ESCALA_BASE_JUG)
    if base_jug:
        pantalla.blit(base_jug, base_jug.get_rect(midtop=BASE_JUG_ARRIBA))


# Miniatura del escenario (fondo + bases) para la pantalla de la arena
def obtener_vista_previa(indice, tamano):
    clave = (indice, tamano)
    if clave not in _CACHE_VISTA_PREVIA:
        escena = obtener_fondo_escenario(indice).copy()
        dibujar_bases(escena, indice)
        _CACHE_VISTA_PREVIA[clave] = pygame.transform.smoothscale(escena, tamano)
    return _CACHE_VISTA_PREVIA[clave]


# Coordenadas (x, y) de las esquinas de 1 px que sobran en la imagen de la barra de mensajes.
# Son 3 píxeles por cada una de las 4 esquinas de la imagen
def _esquinas_barra(ancho, alto):
    ultimo_x = ancho - 1
    ultimo_y = alto - 1
    return [
        (0, 0), (1, 0), (0, 1),                              # arriba a la izquierda
        (ultimo_x, 0), (ultimo_x - 1, 0), (ultimo_x, 1),     # arriba a la derecha
        (0, ultimo_y), (1, ultimo_y), (0, ultimo_y - 1),     # abajo a la izquierda
        (ultimo_x, ultimo_y), (ultimo_x - 1, ultimo_y), (ultimo_x, ultimo_y - 1),   # abajo a la derecha
    ]


# Escala la barra por tramos con 'nearest' (pixel art nítido): los extremos conservan su
# proporción y solo se estira el centro blanco, así los bordes no se deforman ni se difuminan.
def obtener_barra_mensaje(ancho, alto):
    clave = (ancho, alto)
    if clave not in _CACHE_BARRA_MSJ:
        # Sin la imagen devuelve None (entonces se dibuja una barra de respaldo)
        if not os.path.exists(RUTA_BARRA_MSJ):
            _CACHE_BARRA_MSJ[clave] = None
            return None
        img = pygame.image.load(RUTA_BARRA_MSJ).convert_alpha()
        ancho_original, alto_original = img.get_size()

        # Esquinas claras de 1 px que sobran en la imagen: se hacen transparentes
        for esquina in _esquinas_barra(ancho_original, alto_original):
            color_pixel = img.get_at(esquina)[:3]
            if color_pixel != COLOR_BORDE_BARRA_MSJ:
                img.set_at(esquina, (0, 0, 0, 0))

        # Cuánto se agranda la altura; los extremos usan el mismo factor para no deformarse
        factor_escala = alto / alto_original
        borde_izq = round(BARRA_MSJ_CAP_IZQ * factor_escala)
        borde_der = round(BARRA_MSJ_CAP_DER * factor_escala)
        ancho_centro_original = ancho_original - BARRA_MSJ_CAP_IZQ - BARRA_MSJ_CAP_DER
        ancho_centro_final = ancho - borde_izq - borde_der

        # Se recorta (subsurface) y escala por separado el extremo izquierdo, el derecho y el centro
        # (solo el centro se estira a lo ancho)
        recorte_izq = img.subsurface((0, 0, BARRA_MSJ_CAP_IZQ, alto_original))
        recorte_der = img.subsurface((ancho_original - BARRA_MSJ_CAP_DER, 0, BARRA_MSJ_CAP_DER, alto_original))
        recorte_centro = img.subsurface((BARRA_MSJ_CAP_IZQ, 0, ancho_centro_original, alto_original))
        parte_izq = pygame.transform.scale(recorte_izq, (borde_izq, alto))
        parte_der = pygame.transform.scale(recorte_der, (borde_der, alto))
        parte_centro = pygame.transform.scale(recorte_centro, (ancho_centro_final, alto))

        # Se pegan las tres partes en una superficie transparente
        barra = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        barra.blit(parte_izq, (0, 0))
        barra.blit(parte_centro, (borde_izq, 0))
        barra.blit(parte_der, (ancho - borde_der, 0))
        _CACHE_BARRA_MSJ[clave] = barra
    return _CACHE_BARRA_MSJ[clave]


# Imagen de la caja de ataque según el tipo de la habilidad (usa la de Normal si el tipo no está en la tabla)
def obtener_caja_ataque(tipo):
    clave = CAJA_POR_TIPO.get(tipo, "normal")
    if clave not in _CACHE_ATAQUES:
        ruta = f"assets/ui/ataque_{clave}.png"
        if os.path.exists(ruta):
            img = pygame.image.load(ruta).convert_alpha()
            _CACHE_ATAQUES[clave] = pygame.transform.smoothscale(img, TAM_ATAQUE)
        else:
            _CACHE_ATAQUES[clave] = None
    return _CACHE_ATAQUES[clave]


# Bolas del indicador de equipo ("jugador" o "rival"). Se lee una tira con 3 cuadros cuadrados iguales
# (vivo, caído en grises, vacío) y se devuelve un diccionario {"vivo": imagen, "caido": imagen, "vacio": imagen}
# con cada cuadro ya agrandado. Ambos lados usan la misma tira (bolas_jugador.png); solo cambia la escala
def obtener_bolas_equipo(lado):
    if lado not in _CACHE_BOLAS_EQUIPO:
        ruta = "assets/ui/bolas_jugador.png"
        if os.path.exists(ruta):
            tira = pygame.image.load(ruta).convert_alpha()
            lado_cuadro = tira.get_height()         # cada cuadro mide alto x alto
            lado_final = int(lado_cuadro * ESCALA_BOLAS_EQUIPO[lado])
            bolas = {}
            for i, estado in enumerate(("vivo", "caido", "vacio")):
                cuadro = tira.subsurface((i * lado_cuadro, 0, lado_cuadro, lado_cuadro))
                bolas[estado] = pygame.transform.scale(cuadro, (lado_final, lado_final))
            _CACHE_BOLAS_EQUIPO[lado] = bolas
        else:
            _CACHE_BOLAS_EQUIPO[lado] = None
    return _CACHE_BOLAS_EQUIPO[lado]


# Caja del equipo ya escalada. "apagada" la oscurece (Pokémon debilitado o que ya está combatiendo)
def obtener_caja_equipo(seleccionada, apagada=False):
    clave = (seleccionada, apagada)
    if clave not in _CACHE_EQUIPO:
        if seleccionada:
            nombre_archivo = "equipo_seleccionado"
        else:
            nombre_archivo = "equipo_normal"
        ruta = f"assets/ui/{nombre_archivo}.png"
        if os.path.exists(ruta):
            img = pygame.transform.scale(pygame.image.load(ruta).convert_alpha(), TAM_EQUIPO)
            if apagada:
                img.fill((120, 120, 120, 255), special_flags=pygame.BLEND_RGBA_MULT)
            _CACHE_EQUIPO[clave] = img
        else:
            _CACHE_EQUIPO[clave] = None
    return _CACHE_EQUIPO[clave]