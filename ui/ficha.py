# ----------------- FICHA DE POKÉMON (la misma en la Pokédex y en las estadísticas del equipo) -----------------
import pygame

from config import (
    BLANCO, AZUL_DS, COLORES_TIPO, FUENTE, FUENTE_CHICA, FUENTE_GRANDE
)
from pokemons import LISTA_POKEMONS
from motor_combate import calcular_pp
from .utilidades import separar_texto_en_lineas
from .recursos import obtener_pokemon
# >>> CAMBIO (el hexágono de estadísticas vive en dibujos.py, un archivo nuevo)
from .dibujos import dibujar_hexagono_stats, alto_hexagono_stats
# <<< CAMBIO

STAT_MAX = 130                      # valor que llena la barra de estadística (y que llega a la punta del hexágono)
# >>> CAMBIO (tamaño del hexágono de estadísticas)
RADIO_HEXAGONO = 100
# <<< CAMBIO
MARGEN_SUP = 12                     # espacio sobre la imagen
SEP_IMAGEN = 6                      # espacio entre la imagen y el nombre
MARGEN_INF = 14                     # espacio libre al final de la ficha
TAM_IMAGEN_MIN = 80
TAM_IMAGEN_MAX = 200
FACTOR_MAXIMO = 2.5                 # cuánto se puede ampliar el lienzo como máximo (ver _plan)
PASO_FACTOR = 0.05                  # de cuánto en cuánto sube el factor al probar

# Cachés (diccionarios para no repetir cálculos en cada frame):
# - _CACHE_PLAN: para cada tamaño de ficha (ancho, alto) guarda su plan (factor, lado de la imagen)
# - _CACHE_FICHAS: fichas que hubo que reducir para que cupieran: (nombre, ancho, alto) -> imagen ya reducida
_CACHE_PLAN = {}
_CACHE_FICHAS = {}


# Estadística con su barra (el relleno es proporcional al valor). x_derecho es donde termina el número
def _dibujar_barra(pantalla, x, y, x_derecho, etiqueta, valor, color):
    pantalla.blit(FUENTE_CHICA.render(etiqueta, True, (200, 220, 250)), (x, y))
    barra = pygame.Rect(x + 170, y + 4, 220, 18)
    pygame.draw.rect(pantalla, (25, 28, 40), barra, border_radius=9)
    # Si el valor pasa de STAT_MAX la barra queda llena, no se sale
    ancho_relleno = int(barra.width * min(valor, STAT_MAX) / STAT_MAX)
    if ancho_relleno > 0:
        pygame.draw.rect(pantalla, color, (barra.x, barra.y, ancho_relleno, barra.height), border_radius=9)
    pygame.draw.rect(pantalla, (90, 105, 140), barra, 2, border_radius=9)
    num = FUENTE_CHICA.render(str(valor), True, BLANCO)
    pantalla.blit(num, num.get_rect(midright=(x_derecho, y + 13)))


# Todo lo que va debajo de la imagen: nombre, tipo, estadísticas, descripción y habilidades.
# Esta función tiene dos usos según el parámetro "dibujar":
# - dibujar=True: dibuja el texto sobre "superficie".
# - dibujar=False: no dibuja nada, solo va sumando altura (superficie puede ser None). Sirve para MEDIR cuánto
#   espacio ocupa el texto y así saber cuánto queda libre para la imagen.
# Devuelve la posición y donde termina el contenido.
def _texto_de_la_ficha(superficie, rect, pokemon, y, color_tipo, dibujar):
    centro = rect.centerx
    x = rect.x + 30
    x_derecho = rect.right - 30

    # Nombre
    if dibujar:
        txt = FUENTE_GRANDE.render(pokemon.nombre.upper(), True, color_tipo)
        superficie.blit(txt, txt.get_rect(midtop=(centro, y)))
    y += FUENTE_GRANDE.get_height() + 2

    # Tipo y vida
    if dibujar:
        txt = FUENTE.render(f"Tipo: {pokemon.tipo} | HP: {pokemon.hp}", True, color_tipo)
        superficie.blit(txt, txt.get_rect(midtop=(centro, y)))
    y += FUENTE.get_height() + 10

    # >>> CAMBIO (en vez de las 5 barras, un hexágono con las 6 estadísticas; en orden horario desde arriba)
    estadisticas = [("HP", pokemon.hp), ("Ataque", pokemon.ataque), ("Defensa", pokemon.defensa),
                    ("Velocidad", pokemon.velocidad), ("Def. Esp.", pokemon.def_esp), ("At. Esp.", pokemon.atk_esp)]
    alto_hexagono = alto_hexagono_stats(RADIO_HEXAGONO, True)
    if dibujar:
        dibujar_hexagono_stats(superficie, (centro, y + alto_hexagono // 2), RADIO_HEXAGONO, estadisticas, color_tipo, True, STAT_MAX)
    y += alto_hexagono + 6
    # <<< CAMBIO

    # Descripción (partida en varias líneas para que quepa en el ancho de la ficha)
    for linea in separar_texto_en_lineas(pokemon.desc, FUENTE_CHICA, rect.width - 60):
        if dibujar:
            superficie.blit(FUENTE_CHICA.render(linea.strip(), True, BLANCO), (x, y))
        y += FUENTE_CHICA.get_linesize()
    y += 8

    # Habilidades: cada una es una tupla (nombre, potencia, tipo)
    if dibujar:
        superficie.blit(FUENTE.render("Habilidades:", True, (200, 220, 250)), (x, y))
    y += FUENTE.get_linesize()
    for habilidad in pokemon.habilidades:
        if dibujar:
            nombre_habilidad, potencia, tipo_habilidad = habilidad
            if potencia == 0:
                detalle = "Estado"
            else:
                detalle = f"{tipo_habilidad} - Pot. {potencia}"
            usos = calcular_pp(habilidad)
            superficie.blit(FUENTE_CHICA.render(f"• {nombre_habilidad} ({detalle}) - {usos} PP", True, BLANCO), (x, y))
        y += FUENTE_CHICA.get_linesize()
    return y


# Calcula cómo dibujar la ficha para que quepa en rect. Devuelve (factor, lado de la imagen).
# Idea: el texto tiene un tamaño fijo, así que lo que sobra de la ficha es para la imagen.
# - Se mide el texto del pokémon que más espacio necesita, así la imagen mide lo mismo para todos.
# - Si ni con la imagen al mínimo cabe el texto (fuentes grandes o tarjeta pequeña), "factor" sube por encima de 1:
#   la ficha se dibuja en un lienzo "factor" veces mayor y luego se reduce al tamaño de rect.
def _plan(rect):
    tamano_ficha = (rect.width, rect.height)
    if tamano_ficha in _CACHE_PLAN:
        return _CACHE_PLAN[tamano_ficha]

    factor = 1.0
    while True:
        # Rectángulo ampliado "factor" veces (con factor 1.0 es igual a rect)
        rect_ampliado = pygame.Rect(0, 0, round(rect.width * factor), round(rect.height * factor))

        # Altura del texto más largo entre todos los pokémons
        alto_texto_maximo = 0
        for pokemon in LISTA_POKEMONS:
            alto_texto = _texto_de_la_ficha(None, rect_ampliado, pokemon, 0, None, False)
            if alto_texto > alto_texto_maximo:
                alto_texto_maximo = alto_texto

        espacio_libre = rect_ampliado.height - MARGEN_SUP - SEP_IMAGEN - alto_texto_maximo - MARGEN_INF
        cabe = espacio_libre >= TAM_IMAGEN_MIN * factor
        if cabe or factor >= FACTOR_MAXIMO:
            break
        factor = round(factor + PASO_FACTOR, 2)

    # Lado de la imagen: lo que sobra, sin pasar del máximo, del ancho de la ficha ni quedar menor que el mínimo
    lado = min(TAM_IMAGEN_MAX * factor, espacio_libre, rect_ampliado.width - 60)
    lado = int(max(TAM_IMAGEN_MIN * factor, lado))
    _CACHE_PLAN[tamano_ficha] = (factor, lado)
    return _CACHE_PLAN[tamano_ficha]


# Imagen del pokémon más todo su texto, dibujados sobre "superficie" dentro de rect
def _dibujar_contenido(superficie, rect, pokemon, color_tipo, lado):
    imagen = obtener_pokemon(pokemon.nombre, "frente", (lado, lado))
    if imagen:
        superficie.blit(imagen, imagen.get_rect(midtop=(rect.centerx, rect.y + MARGEN_SUP)))
    y_texto = rect.y + MARGEN_SUP + lado + SEP_IMAGEN
    _texto_de_la_ficha(superficie, rect, pokemon, y_texto, color_tipo, True)


# Dibuja la ficha completa del pokémon dentro de rect: fondo, borde del color de su tipo,
# imagen, nombre, tipo, HP, estadísticas con barra, descripción y habilidades
def dibujar_ficha(pantalla, rect, pokemon):
    color_tipo = COLORES_TIPO.get(pokemon.tipo.upper(), AZUL_DS)
    pygame.draw.rect(pantalla, (40, 45, 65), rect, border_radius=15)
    pygame.draw.rect(pantalla, color_tipo, rect, 4, border_radius=15)

    factor, lado = _plan(rect)

    # Caso normal: la ficha cabe a tamaño real y se dibuja directamente en la pantalla
    if factor == 1.0:
        _dibujar_contenido(pantalla, rect, pokemon, color_tipo, lado)
        return

    # No cabe a tamaño normal: se dibuja en un lienzo mayor y se reduce.
    # Esto solo se hace la primera vez; después la imagen reducida sale de la caché
    clave = (pokemon.nombre, rect.width, rect.height)
    if clave not in _CACHE_FICHAS:
        ancho_lienzo = round(rect.width * factor)
        alto_lienzo = round(rect.height * factor)
        lienzo = pygame.Surface((ancho_lienzo, alto_lienzo), pygame.SRCALPHA)
        _dibujar_contenido(lienzo, pygame.Rect(0, 0, ancho_lienzo, alto_lienzo), pokemon, color_tipo, lado)
        _CACHE_FICHAS[clave] = pygame.transform.smoothscale(lienzo, (rect.width, rect.height))
    pantalla.blit(_CACHE_FICHAS[clave], (rect.x, rect.y))