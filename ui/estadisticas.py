# ----------------- ESTADÍSTICAS DEL EQUIPO (antes del combate) -----------------
import pygame

from config import BLANCO, FUENTE
from .utilidades import pos_virtual, dibujar_resalte
from .ficha import dibujar_ficha

# Botón COMENZAR (coordenadas virtuales); se confirma con ENTER, ESPACIO o clic
RECT_COMENZAR = pygame.Rect(710, 900, 500, 70)

# Tamaño y posición de las tarjetas del equipo (coordenadas virtuales)
TAM_TARJETA = (560, 820)
Y_TARJETA = 50
SEP_TARJETAS = 40
CENTRO_X_PANTALLA = 960      # la pantalla virtual mide 1920 de ancho, su centro está en x=960


# True si la posición del mouse (pantalla real) cae sobre el botón COMENZAR.
def clic_comenzar(pos_real):
    return RECT_COMENZAR.collidepoint(pos_virtual(pos_real))


# Muestra la ficha de cada Pokémon del equipo (la misma de la Pokédex) antes de empezar el combate.
# Las tarjetas van centradas: con 1 pokémon (1v1) queda una sola en el medio
def dibujar_estadisticas(pantalla, equipo_seleccionado):
    # Mismo fondo que la Pokédex; solo se ven las fichas y el botón
    pantalla.fill((25, 28, 40))

    # Ancho que ocupan todas las tarjetas juntas (con los espacios entre ellas) para poder centrarlas
    cantidad = len(equipo_seleccionado)
    ancho_total = cantidad * TAM_TARJETA[0] + (cantidad - 1) * SEP_TARJETAS
    x_inicial = CENTRO_X_PANTALLA - ancho_total // 2
    for i, pokemon_elegido in enumerate(equipo_seleccionado):
        x_tarjeta = x_inicial + i * (TAM_TARJETA[0] + SEP_TARJETAS)
        rect_tarjeta = pygame.Rect(x_tarjeta, Y_TARJETA, TAM_TARJETA[0], TAM_TARJETA[1])
        dibujar_ficha(pantalla, rect_tarjeta, pokemon_elegido)

    # Botón COMENZAR: se resalta cuando el mouse está encima
    pygame.draw.rect(pantalla, (40, 180, 90), RECT_COMENZAR, border_radius=12)
    if clic_comenzar(pygame.mouse.get_pos()):
        dibujar_resalte(pantalla, RECT_COMENZAR)
    texto_comenzar = FUENTE.render("¡COMENZAR COMBATE!", True, BLANCO)
    pantalla.blit(texto_comenzar, texto_comenzar.get_rect(center=RECT_COMENZAR.center))