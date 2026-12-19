# ----------------- MENÚ PRINCIPAL -----------------
import os
import pygame

from config import (
    ANCHO_VIRTUAL, ALTO_VIRTUAL, BLANCO, FUENTE_GRANDE
)
from .utilidades import Boton, dibujar_boton_menu
# >>> CAMBIO (línea 9 nueva: importa el fondo animado y el latido del logo)
from .fondo_menu import dibujar_fondo_animado, logo_con_latido
# <<< CAMBIO

# Textos de los botones del menú, de arriba abajo
TEXTOS_MENU = ["Combate", "Pokédex", "Salir"]

# Logo "Pokémon UMA Edition" (PNG con transparencia), su ancho en pantalla y su posición vertical (coordenadas virtuales)
RUTA_LOGO = "assets/ui/logo_menu.png"
ANCHO_LOGO = 1000
Y_LOGO = 130

# Mosaico del fondo: el logo de la UMA (PNG blanco con transparencia), su ancho, su opacidad (0-255) y la separación
RUTA_LOGO_FONDO = "assets/ui/logo_uma.png"
ANCHO_LOGO_FONDO, ALPHA_LOGO_FONDO = 110, 18
SEP_LOGO_X, SEP_LOGO_Y = 220, 170

# Color liso del fondo (el mismo que usa la Pokédex)
COLOR_FONDO = (25, 28, 40)

# Botones: x, y del primero, ancho, alto y separación entre ellos
BOTON_X, BOTON_Y0, BOTON_ANCHO, BOTON_ALTO, BOTON_SEP = 835, 540, 250, 70, 90

# Caché: el fondo y el logo se preparan una sola vez (no en cada frame).
# Es un diccionario donde se guarda la imagen ya lista bajo el nombre "fondo" o "logo"
_CACHE_MENU = {}


# Crea los botones del menú principal, uno debajo del otro
def crear_botones_menu():
    botones = []
    for i, texto in enumerate(TEXTOS_MENU):
        y = BOTON_Y0 + i * BOTON_SEP
        botones.append(Boton(BOTON_X, y, BOTON_ANCHO, BOTON_ALTO, texto))
    return botones


# Crea el fondo: color liso con el logo de la UMA repetido en diagonal y muy tenue
# (si falta la imagen, el fondo queda liso)
def _crear_fondo():
    # >>> CAMBIO (el mosaico ahora es transparente para que se vea el degradado animado detrás)
    fondo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL), pygame.SRCALPHA)
    fondo.fill((0, 0, 0, 0))
    # <<< CAMBIO

    if not os.path.exists(RUTA_LOGO_FONDO):
        return fondo

    imagen = pygame.image.load(RUTA_LOGO_FONDO).convert_alpha()
    alto_logo = int(imagen.get_height() * ANCHO_LOGO_FONDO / imagen.get_width())
    logo_uma = pygame.transform.smoothscale(imagen, (ANCHO_LOGO_FONDO, alto_logo))
    logo_uma.set_alpha(ALPHA_LOGO_FONDO)

    # Los rangos empiezan en -1 para que el mosaico también cubra los bordes de la pantalla
    for fila in range(-1, 8):
        for col in range(-1, 12):
            x = col * SEP_LOGO_X
            # Las filas impares se corren media separación hacia la derecha (así queda "en diagonal")
            if fila % 2 == 1:
                x = x + SEP_LOGO_X // 2
            y = fila * SEP_LOGO_Y
            fondo.blit(logo_uma, logo_uma.get_rect(center=(x, y)))
    return fondo


# Logo ya escalado (None si falta la imagen: entonces se dibuja el título con texto)
def _obtener_logo():
    if "logo" not in _CACHE_MENU:
        if os.path.exists(RUTA_LOGO):
            imagen = pygame.image.load(RUTA_LOGO).convert_alpha()
            alto_logo = int(imagen.get_height() * ANCHO_LOGO / imagen.get_width())
            _CACHE_MENU["logo"] = pygame.transform.smoothscale(imagen, (ANCHO_LOGO, alto_logo))
        else:
            _CACHE_MENU["logo"] = None
    return _CACHE_MENU["logo"]


# Dibuja el menú principal: fondo, logo y botones (el seleccionado lleva resalte)
def dibujar_menu_principal(pantalla, botones, seleccion_idx):
    if "fondo" not in _CACHE_MENU:
        _CACHE_MENU["fondo"] = _crear_fondo()
    # >>> CAMBIO (en vez de pegar el fondo liso, dibuja el fondo animado y le pasa el mosaico)
    dibujar_fondo_animado(pantalla, _CACHE_MENU["fondo"])
    # <<< CAMBIO

    logo = _obtener_logo()
    if logo:
        # >>> CAMBIO (el logo late suavemente, manteniendo su centro en el mismo lugar)
        logo_l = logo_con_latido(logo)
        pantalla.blit(logo_l, logo_l.get_rect(center=(ANCHO_VIRTUAL // 2, Y_LOGO + logo.get_height() // 2)))
        # <<< CAMBIO
    else:
        # Respaldo si falta assets/ui/logo_menu.png
        titulo = FUENTE_GRANDE.render("POKÉMON UMA EDITION", True, BLANCO)
        pantalla.blit(titulo, titulo.get_rect(midtop=(ANCHO_VIRTUAL // 2, Y_LOGO + 120)))

    for idx, boton in enumerate(botones):
        dibujar_boton_menu(pantalla, boton, idx == seleccion_idx)
        