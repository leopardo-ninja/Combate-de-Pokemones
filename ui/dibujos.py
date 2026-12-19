# ----------------- DIBUJOS COMPARTIDOS: hexágono de estadísticas, etiqueta de tipo y pokébola -----------------
# Los usan la selección de pokémon (seleccion.py) y la ficha de estadísticas (ficha.py)
import math
import pygame

from config import BLANCO, NEGRO, COLORES_TIPO, FUENTE, FUENTE_CHICA

COLOR_TEXTO_CLARO = (200, 220, 250)
COLOR_BORDE_NEUTRO = (70, 85, 120)       # borde de un tipo que no tiene color asignado


# ===== TEMA: Funciones (Clase 7) + Expresiones y operadores (Clase 3) =====
# Mezcla dos colores: f = 0 da el primero y f = 1 el segundo
def mezclar(c1, c2, f):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * f) for i in range(3))


# Pokébola: mitad roja arriba, mitad blanca abajo, franja negra y botón en el centro (apagada = en grises, para una ranura vacía)
def dibujar_pokebola(pantalla, centro, radio, apagada=False):
    x, y = centro
    rojo, blanco, linea = ((70, 78, 100), (95, 104, 128), (45, 50, 70)) if apagada else ((225, 60, 60), BLANCO, NEGRO)
    pygame.draw.circle(pantalla, rojo, centro, radio, draw_top_left=True, draw_top_right=True)
    pygame.draw.circle(pantalla, blanco, centro, radio, draw_bottom_left=True, draw_bottom_right=True)
    pygame.draw.circle(pantalla, linea, centro, radio, 3)
    pygame.draw.line(pantalla, linea, (x - radio, y), (x + radio, y), 3)
    pygame.draw.circle(pantalla, blanco, centro, max(3, radio // 3))
    pygame.draw.circle(pantalla, linea, centro, max(3, radio // 3), 3)


# Etiqueta de tipo: rectángulo redondeado con el color del tipo y su nombre
def dibujar_chip_tipo(pantalla, tipo, rect):
    color = COLORES_TIPO.get(tipo.upper(), COLOR_BORDE_NEUTRO)
    pygame.draw.rect(pantalla, color, rect, border_radius=10)
    pygame.draw.rect(pantalla, BLANCO, rect, 2, border_radius=10)
    txt = FUENTE_CHICA.render(tipo.upper(), True, BLANCO)
    pantalla.blit(txt, txt.get_rect(center=rect.center))


# Altura total que ocupa el hexágono con sus etiquetas (sirve para MEDIR cuánto espacio necesita sin dibujar nada)
# compacto = True: cada etiqueta en una sola línea ("Ataque 70"); False: nombre y número en dos líneas
def alto_hexagono_stats(radio, compacto):
    alto_etiqueta = FUENTE_CHICA.get_height() if compacto else FUENTE_CHICA.get_height() + FUENTE.get_height()
    return 2 * (radio + 10 + alto_etiqueta)


# ===== TEMA: Bucles (Clase 4) + Funciones (Clase 7) =====
# Hexágono de estadísticas: anillos de fondo, ejes, la forma rellena con los valores y un punto en cada vértice.
# datos: lista de 6 pares (etiqueta, valor) en orden horario desde arriba. centro: centro del hexágono (sin contar las etiquetas)
def dibujar_hexagono_stats(pantalla, centro, radio, datos, color, compacto=False, stat_max=130):
    cx, cy = centro
    extremos = []
    for k in range(6):
        angulo = math.radians(-90 + 60 * k)
        extremos.append((cx + radio * math.cos(angulo), cy + radio * math.sin(angulo)))

    # Fondo, anillos al 100 %, 75 %, 50 % y 25 % y ejes desde el centro
    pygame.draw.polygon(pantalla, (25, 28, 40), extremos)
    for fraccion in (1.0, 0.75, 0.5, 0.25):
        anillo = [(cx + (x - cx) * fraccion, cy + (y - cy) * fraccion) for x, y in extremos]
        pygame.draw.polygon(pantalla, COLOR_BORDE_NEUTRO, anillo, 2)
    for x, y in extremos:
        pygame.draw.line(pantalla, COLOR_BORDE_NEUTRO, (cx, cy), (x, y), 1)

    # Forma de los valores: relleno con transparencia en una capa pequeña y contorno encima
    puntos = []
    for k in range(6):
        fraccion = max(0.04, min(datos[k][1], stat_max) / stat_max)
        puntos.append((cx + (extremos[k][0] - cx) * fraccion, cy + (extremos[k][1] - cy) * fraccion))
    lado = radio * 2 + 8
    capa = pygame.Surface((lado, lado), pygame.SRCALPHA)
    desplazados = [(x - cx + lado / 2, y - cy + lado / 2) for x, y in puntos]
    pygame.draw.polygon(capa, (color[0], color[1], color[2], 150), desplazados)
    pantalla.blit(capa, (cx - lado / 2, cy - lado / 2))
    pygame.draw.polygon(pantalla, color, puntos, 4)
    for x, y in puntos:
        pygame.draw.circle(pantalla, BLANCO, (int(x), int(y)), 6)
        pygame.draw.circle(pantalla, color, (int(x), int(y)), 6, 2)

    # Etiquetas junto a cada vértice: arriba, derecha, derecha, abajo, izquierda, izquierda
    lados = ["arriba", "der", "der", "abajo", "izq", "izq"]
    for k, (etiqueta, valor) in enumerate(datos):
        txt_nombre = FUENTE_CHICA.render(etiqueta, True, COLOR_TEXTO_CLARO)
        if compacto:
            txt_valor = FUENTE_CHICA.render(str(valor), True, BLANCO)
            ancho = txt_nombre.get_width() + 8 + txt_valor.get_width()
            alto = txt_nombre.get_height()
        else:
            txt_valor = FUENTE.render(str(valor), True, BLANCO)
            ancho = max(txt_nombre.get_width(), txt_valor.get_width())
            alto = txt_nombre.get_height() + txt_valor.get_height()
        x, y = extremos[k]
        bloque = pygame.Rect(0, 0, ancho, alto)
        if lados[k] == "arriba":
            bloque.midbottom = (x, y - 10)
        elif lados[k] == "abajo":
            bloque.midtop = (x, y + 10)
        elif lados[k] == "izq":
            bloque.midright = (x - 14, y)
        else:
            bloque.midleft = (x + 14, y)
        if compacto:
            pantalla.blit(txt_nombre, (bloque.x, bloque.y))
            pantalla.blit(txt_valor, (bloque.x + txt_nombre.get_width() + 8, bloque.y))
        else:
            pantalla.blit(txt_nombre, txt_nombre.get_rect(midtop=(bloque.centerx, bloque.y)))
            pantalla.blit(txt_valor, txt_valor.get_rect(midtop=(bloque.centerx, bloque.y + txt_nombre.get_height())))