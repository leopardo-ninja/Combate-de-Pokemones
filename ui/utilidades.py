# ----------------- UTILIDADES COMPARTIDAS: mouse, resalte, texto y botones -----------------
import pygame

from config import (
    ANCHO_VIRTUAL, ALTO_VIRTUAL, ANCHO_REAL, ALTO_REAL, BLANCO, AZUL_OSCURO, FUENTE
)


COLOR_RESALTE = (222, 239, 255)        # línea interior (plateado)
COLOR_RESALTE_BORDE = (30, 30, 30)     # contorno exterior oscuro
COLOR_BOTON_RESALTADO = (35, 68, 130)  # relleno del botón cuando está resaltado


# Todo el juego se dibuja en una pantalla "virtual" de 1920x1080 y después se escala a la pantalla real.
# Esta función convierte la posición del mouse (pantalla real) a la posición equivalente en la virtual.
def pos_virtual(pos):
    x_real, y_real = pos
    x_virtual = int(x_real * ANCHO_VIRTUAL / ANCHO_REAL)
    y_virtual = int(y_real * ALTO_VIRTUAL / ALTO_REAL)
    return (x_virtual, y_virtual)


# Resalte único de todo el juego: borde doble, oscuro por fuera y plateado por dentro.
def dibujar_resalte(pantalla, rect, radio=12):
    pygame.draw.rect(pantalla, COLOR_RESALTE_BORDE, rect.inflate(8, 8), 8, border_radius=radio + 2)
    pygame.draw.rect(pantalla, COLOR_RESALTE, rect.inflate(4, 4), 4, border_radius=radio)


# Dibuja un botón del menú; si está resaltado (flechas o mouse encima) se aclara y se engrosa el borde.
# Se usa en el menú principal y en la pausa del combate.
def dibujar_boton_menu(pantalla, boton, resaltado):
    if resaltado:
        color_fondo = COLOR_BOTON_RESALTADO
        grosor_borde = 4
    else:
        color_fondo = AZUL_OSCURO
        grosor_borde = 2
    pygame.draw.rect(pantalla, color_fondo, boton.rect, border_radius=12)
    pygame.draw.rect(pantalla, BLANCO, boton.rect, grosor_borde, border_radius=12)
    txt = FUENTE.render(boton.texto, True, BLANCO)
    pantalla.blit(txt, txt.get_rect(center=boton.rect.center))


# Parte un texto largo en líneas que quepan en max_ancho píxeles (para mensajes y descripciones).
# Va armando cada línea palabra por palabra: si la palabra cabe se añade, si no se cierra la línea y se empieza otra.
def separar_texto_en_lineas(texto, fuente, max_ancho):
    palabras = texto.split(" ")
    lineas = []
    linea_actual = ""
    for palabra in palabras:
        linea_de_prueba = linea_actual + palabra + " "
        ancho_de_prueba = fuente.size(linea_de_prueba)[0]
        if ancho_de_prueba < max_ancho:
            linea_actual = linea_de_prueba
        else:
            lineas.append(linea_actual)
            linea_actual = palabra + " "
    lineas.append(linea_actual)
    return lineas


# Botón rectangular con texto
class Boton:

    def __init__(self, x, y, ancho, alto, texto):
        self.rect = pygame.Rect(x, y, ancho, alto)
        self.texto = texto

    # True si la posición del mouse (pantalla real) cae sobre el botón.
    def contiene(self, pos_real):
        return self.rect.collidepoint(pos_virtual(pos_real))

    # Fondo azul con borde blanco; si el botón está resaltado se añade además el borde doble del resalte
    def dibujar(self, superficie, resaltado=False):
        pygame.draw.rect(superficie, AZUL_OSCURO, self.rect, border_radius=12)
        pygame.draw.rect(superficie, BLANCO, self.rect, 4, border_radius=12)
        if resaltado:
            dibujar_resalte(superficie, self.rect)
        txt = FUENTE.render(self.texto, True, BLANCO)
        superficie.blit(txt, txt.get_rect(center=self.rect.center))