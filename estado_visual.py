# ----------------- ESTADOS EN PANTALLA: cómo se ve un Pokémon con veneno, quemadura, hielo... -----------------
# No usa imágenes: todo se dibuja con formas de pygame sobre la silueta del Pokémon.
#   envenenado -> morado con burbujas que suben      quemado   -> naranja con llamas pequeñas
#   paralizado -> amarillo con chispas               congelado -> azul con picos de hielo
#   dormido    -> azul apagado con "Z z z"           confuso   -> estrellitas girando sobre la cabeza
#   drenado    -> semillas verdes alrededor          atrapado  -> remolino azul alrededor
#   subida o bajada de estadística -> flechas verdes hacia arriba o rojas hacia abajo
# La usa combate.py: dibujar(...) se llama cada frame justo después de dibujar al Pokémon.

# ===== TEMA: Modularidad (Clase 10) =====
# Se importan math, random y pygame
import math
import random

import pygame

# Color y opacidad de la capa que tiñe al Pokémon según su estado principal
COLOR_ESTADO = {
    "envenenado": (170, 70, 215),
    "quemado": (255, 110, 30),
    "paralizado": (255, 225, 60),
    "congelado": (120, 200, 255),
    "dormido": (90, 110, 200),
}
ALFA_ESTADO = {"envenenado": 95, "quemado": 80, "paralizado": 70, "congelado": 135, "dormido": 70}

# Cachés para no recalcular cada frame: datos de cada sprite (silueta y zona visible), capas de dibujo y fuentes
_datos_sprite = {}
_capas = {}
_fuentes = {}


# ===== TEMA: Funciones (Clase 7) + Diccionarios (Clase 11) =====
# Entrada: el sprite (Surface) del Pokémon. Salida: (sprite, silueta, rectángulo visible, caché de siluetas teñidas)
# La silueta (mask) sirve para teñir solo el cuerpo y el rectángulo visible para saber dónde poner burbujas, llamas, etc.
def _datos(sprite):
    datos = _datos_sprite.get(id(sprite))
    if datos is None or datos[0] is not sprite:
        datos = (sprite, pygame.mask.from_surface(sprite), sprite.get_bounding_rect(), {})
        _datos_sprite[id(sprite)] = datos
    return datos


# Capa transparente del tamaño del sprite donde se dibujan las partículas (se reutiliza y se limpia en cada frame)
def _capa(tamano):
    if tamano not in _capas:
        _capas[tamano] = pygame.Surface(tamano, pygame.SRCALPHA)
    capa = _capas[tamano]
    capa.fill((0, 0, 0, 0))
    return capa


def _fuente(tam):
    if tam not in _fuentes:
        _fuentes[tam] = pygame.font.Font(None, tam)
    return _fuentes[tam]


# Dibuja un círculo con transparencia (alfa de 0 a 255) sobre la capa
def _circulo(capa, color, centro, radio, alfa, grosor=0):
    if alfa <= 0 or radio < 1:
        return
    pygame.draw.circle(capa, (color[0], color[1], color[2], int(alfa)), (int(centro[0]), int(centro[1])), int(radio), grosor)


# ===== TEMA: Bucles (Clase 4) + Expresiones y operadores (Clase 3) =====
# for/range con math.sin y operador % para que cada partícula suba y se repita; la fase (0 a 1) dice en qué punto del recorrido va
# Burbujas moradas que suben por el cuerpo
def _burbujas(capa, rect, t):
    for i in range(10):
        fase = (t * 0.55 + i / 10.0) % 1.0
        x = rect.left + rect.w * (0.12 + 0.76 * ((i * 0.37) % 1.0)) + math.sin(t * 3 + i) * 8
        y = rect.bottom - fase * rect.h * 1.05
        radio = 6 + 9 * ((i * 7) % 5) / 4
        alfa = 230 * (1 - fase)
        _circulo(capa, (195, 110, 240), (x, y), radio, alfa * 0.8)
        _circulo(capa, (240, 205, 255), (x, y), radio, alfa, 2)
        _circulo(capa, (255, 255, 255), (x - radio / 3, y - radio / 3), max(1, radio / 4), alfa)


# Llamitas que suben y se achican
def _llamas(capa, rect, t):
    for i in range(9):
        fase = (t * 0.9 + i / 9.0) % 1.0
        x = rect.left + rect.w * (0.1 + 0.8 * ((i * 0.41) % 1.0)) + math.sin(t * 5 + i) * 5
        y = rect.bottom - rect.h * 0.15 - fase * rect.h * 0.8
        ancho = (16 + 8 * ((i * 3) % 3)) * (1 - fase * 0.7)
        alto = ancho * 1.7
        alfa = 230 * (1 - fase)
        pygame.draw.ellipse(capa, (255, 120, 25, int(alfa)), (x - ancho / 2, y - alto / 2, ancho, alto))
        pygame.draw.ellipse(capa, (255, 220, 80, int(alfa)), (x - ancho / 4, y - alto / 4, ancho / 2, alto / 2))


# Rayitos amarillos que saltan alrededor del cuerpo (cambian unas 10 veces por segundo)
def _chispas(capa, rect, t):
    azar = random.Random(int(t * 10))
    for _ in range(3):
        x = azar.uniform(rect.left, rect.right)
        y = azar.uniform(rect.top, rect.bottom)
        puntos = [(x, y)]
        for _ in range(4):
            x += azar.uniform(-28, 28)
            y += azar.uniform(10, 34)
            puntos.append((x, y))
        pygame.draw.lines(capa, (255, 255, 255, 240), False, puntos, 5)
        pygame.draw.lines(capa, (255, 225, 40, 255), False, puntos, 3)


# Picos de hielo que salen del suelo y de los costados
def _picos_hielo(capa, rect, t):
    azul = (165, 225, 255, 215)
    borde = (255, 255, 255, 240)
    # Fila en la base
    cantidad = 8
    for k in range(cantidad):
        centro_x = rect.left + (k + 0.5) * rect.w / cantidad
        alto = rect.h * (0.16 + 0.10 * ((k * 5) % 3))
        mitad = rect.w / cantidad * 0.55
        puntos = [(centro_x - mitad, rect.bottom), (centro_x + (k % 2 - 0.5) * 6, rect.bottom - alto), (centro_x + mitad, rect.bottom)]
        pygame.draw.polygon(capa, azul, puntos)
        pygame.draw.polygon(capa, borde, puntos, 2)
    # Picos inclinados hacia afuera en los costados
    for lado in (-1, 1):
        x_base = rect.left + 6 if lado == -1 else rect.right - 6
        for k, altura in enumerate((0.35, 0.6)):
            y = rect.top + rect.h * altura
            punta = (x_base + lado * (34 + 10 * k), y - 16)
            puntos = [(x_base, y - 14), punta, (x_base, y + 12)]
            pygame.draw.polygon(capa, azul, puntos)
            pygame.draw.polygon(capa, borde, puntos, 2)
    # Brillitos que parpadean
    for i in range(5):
        if int(t * 4 + i) % 2 == 0:
            x = rect.left + rect.w * ((i * 0.29 + 0.1) % 1.0)
            y = rect.top + rect.h * ((i * 0.43 + 0.15) % 1.0)
            pygame.draw.line(capa, (255, 255, 255, 230), (x - 7, y), (x + 7, y), 2)
            pygame.draw.line(capa, (255, 255, 255, 230), (x, y - 7), (x, y + 7), 2)


# "Z z z" que suben desde la cabeza
def _zzz(capa, rect, t):
    for i in range(3):
        fase = (t * 0.45 + i / 3.0) % 1.0
        tam = int(26 + 26 * fase)
        texto = _fuente(tam).render("Z", True, (225, 235, 255))
        texto.set_alpha(int(240 * min(1.0, (1 - fase) * 2)))
        capa.blit(texto, (rect.centerx + 10 + fase * 50, rect.top - 10 - fase * 70))


# Estrellitas que giran sobre la cabeza (confusión)
def _estrellas(capa, rect, t):
    for i in range(3):
        angulo = t * 3.2 + i * 2.094
        x = rect.centerx + math.cos(angulo) * rect.w * 0.28
        y = rect.top - 6 + math.sin(angulo) * 12
        r = 11
        puntos = [(x, y - r), (x + r * 0.3, y - r * 0.3), (x + r, y), (x + r * 0.3, y + r * 0.3),
                  (x, y + r), (x - r * 0.3, y + r * 0.3), (x - r, y), (x - r * 0.3, y - r * 0.3)]
        pygame.draw.polygon(capa, (255, 235, 90, 255), puntos)
        pygame.draw.polygon(capa, (255, 255, 255, 255), puntos, 1)


# Semillas verdes que giran alrededor del cuerpo (Drenadoras)
def _semillas(capa, rect, t):
    for i in range(6):
        angulo = t * 2.0 + i * (2 * math.pi / 6)
        x = rect.centerx + math.cos(angulo) * rect.w * 0.55
        y = rect.centery + rect.h * 0.1 + math.sin(angulo) * rect.h * 0.18
        _circulo(capa, (60, 150, 60), (x, y), 9, 255)
        _circulo(capa, (150, 235, 110), (x - 2, y - 2), 4, 255)


# Remolino azul alrededor del cuerpo (torbellino)
def _remolino(capa, rect, t):
    for k in range(2):
        for desfase in (0, math.pi):
            inicio = t * 4 + desfase + k
            marco = pygame.Rect(rect.inflate(30 + 40 * k, 20 + 30 * k))
            pygame.draw.arc(capa, (110, 195, 255, 215), marco, inicio, inicio + 2.0, 5)
            pygame.draw.arc(capa, (230, 245, 255, 235), marco, inicio + 0.3, inicio + 1.6, 2)


# Tres flechas que suben (verdes) o bajan (rojas) por el cuerpo al cambiar una estadística. frames_restantes va de 70 a 0
def _flechas(capa, rect, sube, frames_restantes):
    progreso = 1 - frames_restantes / 70.0
    opacidad = min(1.0, frames_restantes / 20.0)
    color = (90, 235, 120) if sube else (245, 85, 85)
    for k in range(3):
        fase = (progreso * 1.6 + k / 3.0) % 1.0
        x = rect.left + rect.w * (0.22 + 0.28 * k)
        if sube:
            y = rect.bottom - fase * rect.h
            puntas = [(x, y - 16), (x - 15, y + 6), (x + 15, y + 6)]
        else:
            y = rect.top + fase * rect.h
            puntas = [(x, y + 16), (x - 15, y - 6), (x + 15, y - 6)]
        alfa = int(235 * opacidad * min(1.0, (1 - fase) * 3, fase * 6 + 0.2))
        pygame.draw.polygon(capa, (color[0], color[1], color[2], max(alfa, 0)), puntas)
        pygame.draw.rect(capa, (color[0], color[1], color[2], max(alfa, 0)), (x - 5, y - 4 if sube else y - 20, 10, 24))


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
# Dibuja todos los efectos de estado de un Pokémon. estado: estado principal (o None); confuso, drenado y atrapado: True/False;
# flecha: (1 o -1, frames restantes) tras subir o bajar una estadística, o (0, 0) si no hay
def dibujar(pantalla, sprite, pos, estado, confuso, drenado, atrapado, flecha):
    if estado is None and not confuso and not drenado and not atrapado and flecha[1] <= 0:
        return
    t = pygame.time.get_ticks() / 1000.0
    sprite_, mascara, rect, siluetas = _datos(sprite)

    # Tinte del cuerpo con el color del estado (pulsa suavemente); la silueta teñida se guarda en caché por color y opacidad
    if estado in COLOR_ESTADO:
        alfa = ALFA_ESTADO[estado] + int(22 * math.sin(t * 4))
        if estado == "paralizado":
            alfa = 40 + (60 if int(t * 12) % 2 == 0 else 0)
        alfa = max(0, min(255, alfa // 8 * 8))
        clave = (estado, alfa)
        if clave not in siluetas:
            color = COLOR_ESTADO[estado]
            siluetas[clave] = mascara.to_surface(setcolor=(color[0], color[1], color[2], alfa), unsetcolor=(0, 0, 0, 0))
        pantalla.blit(siluetas[clave], pos)

    # Partículas encima del Pokémon
    capa = _capa(sprite.get_size())
    if estado == "envenenado":
        _burbujas(capa, rect, t)
    elif estado == "quemado":
        _llamas(capa, rect, t)
    elif estado == "paralizado":
        _chispas(capa, rect, t)
    elif estado == "congelado":
        _picos_hielo(capa, rect, t)
    elif estado == "dormido":
        _zzz(capa, rect, t)
    if atrapado:
        _remolino(capa, rect, t)
    if drenado:
        _semillas(capa, rect, t)
    if confuso:
        _estrellas(capa, rect, t)
    if flecha[1] > 0:
        _flechas(capa, rect, flecha[0] > 0, flecha[1])
    pantalla.blit(capa, pos)