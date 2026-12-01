# ----------------- SELECCIÓN DE POKÉMONS (cuadrícula) -----------------
import math
import pygame

from config import (
    BLANCO, AZUL_DS, COLORES_TIPO, FUENTE, FUENTE_CHICA, FUENTE_GRANDE
)
from pokemons import SECCIONES_POKEMON
from .utilidades import pos_virtual, dibujar_resalte
from .recursos import obtener_pokemon

# Misma idea que la arena: cuadrícula de celdas con foco por flechas/mouse y panel de vista previa a la derecha
COLUMNAS_SEL = 6
CELDA_SEL = (215, 150)
ORIGEN_SEL = (60, 120)
FILAS_VISIBLES_SEL = 5                     # filas que caben en pantalla; si hay más, la cuadrícula se desplaza
RECT_PANEL_SEL = pygame.Rect(1360, 120, 520, 800)          # panel alto (lo usa la Pokédex para la ficha)
RECT_PANEL_VISTA_SEL = pygame.Rect(1360, 120, 520, 560)    # panel de la selección: solo imagen, nombre y tipo
TAM_POKEMON_CELDA = (96, 96)
TAM_POKEMON_PANEL = (400, 400)
COLOR_BORDE_CELDA = (70, 85, 120)          # borde de una celda cuyo tipo no tiene color asignado


# Pantalla para elegir el equipo: cuadrícula de pokémons (cada tipo empieza en una fila nueva).
class EscenaSeleccion:

    def __init__(self, modo):
        self.modo = modo
        if modo == "1v1":
            self.meta = 1                     # cuántos pokémons hay que elegir
        else:
            self.meta = 3
        self.equipo = []                      # objetos Pokemon elegidos, en orden
        self.idx = 0                          # pokémon resaltado (índice en self.lista)
        self.scroll = 0                       # primera fila visible

        # Tres listas paralelas: el pokémon número i está en self.lista[i], su tipo en self.tipos[i]
        # y su lugar en la cuadrícula (fila, columna) en self.posiciones[i]
        self.lista = []
        self.tipos = []
        self.posiciones = []

        # Cada tipo empieza en una fila nueva. fila_inicio_seccion es la fila donde empieza el tipo actual
        fila_inicio_seccion = 0
        for tipo, pokes in SECCIONES_POKEMON.items():
            for k, pokemon in enumerate(pokes):
                fila = fila_inicio_seccion + k // COLUMNAS_SEL
                col = k % COLUMNAS_SEL
                self.lista.append(pokemon)
                self.tipos.append(tipo)
                self.posiciones.append((fila, col))
            # math.ceil redondea hacia arriba: 7 pokémons en 6 columnas ocupan 2 filas
            fila_inicio_seccion += math.ceil(len(pokes) / COLUMNAS_SEL)
        self.filas = fila_inicio_seccion

        # Diccionario para buscar al revés: dada una celda (fila, columna), qué índice de self.lista hay ahí
        self.indice_por_celda = {}
        for i, celda in enumerate(self.posiciones):
            self.indice_por_celda[celda] = i

    # Rectángulo de la celda i en pantalla (tiene en cuenta el scroll)
    def _rect(self, i):
        fila, col = self.posiciones[i]
        x = ORIGEN_SEL[0] + col * CELDA_SEL[0]
        y = ORIGEN_SEL[1] + (fila - self.scroll) * CELDA_SEL[1]
        return pygame.Rect(x, y, CELDA_SEL[0] - 10, CELDA_SEL[1] - 10)

    # True si la celda i está en una de las filas que se ven en pantalla
    def _visible(self, i):
        fila = self.posiciones[i][0]
        return self.scroll <= fila < self.scroll + FILAS_VISIBLES_SEL

    # Mueve el scroll lo justo para que la fila resaltada siempre se vea
    def _ajustar_scroll(self):
        fila = self.posiciones[self.idx][0]
        if fila < self.scroll:
            self.scroll = fila
        elif fila >= self.scroll + FILAS_VISIBLES_SEL:
            self.scroll = fila - FILAS_VISIBLES_SEL + 1

    # Flechas: se mueve por la cuadrícula; al subir/bajar a una fila más corta se queda en su última celda
    def mover(self, tecla):
        fila, col = self.posiciones[self.idx]
        nueva = None    # índice de la celda a la que vamos (None si no hay a dónde ir)

        if tecla == pygame.K_LEFT:
            nueva = self.indice_por_celda.get((fila, col - 1))
        elif tecla == pygame.K_RIGHT:
            nueva = self.indice_por_celda.get((fila, col + 1))
        elif tecla == pygame.K_UP or tecla == pygame.K_DOWN:
            if tecla == pygame.K_UP:
                nueva_fila = fila - 1
            else:
                nueva_fila = fila + 1
            if 0 <= nueva_fila < self.filas:
                # Si en esa fila no existe la columna actual (fila más corta), se retrocede de columna en columna
                nueva_col = col
                while nueva_col >= 0 and (nueva_fila, nueva_col) not in self.indice_por_celda:
                    nueva_col -= 1
                nueva = self.indice_por_celda.get((nueva_fila, nueva_col))

        if nueva is not None:
            self.idx = nueva
            self._ajustar_scroll()

    # Rueda del mouse: desplaza la cuadrícula de fila en fila
    def desplazar(self, pasos):
        maximo = max(0, self.filas - FILAS_VISIBLES_SEL)
        self.scroll = max(0, min(maximo, self.scroll - pasos))

    # Mouse encima: el resaltado pasa a la celda que esté bajo el cursor
    def pasar_mouse(self, pos_real):
        pos = pos_virtual(pos_real)
        for i in range(len(self.lista)):
            if self._visible(i) and self._rect(i).collidepoint(pos):
                self.idx = i
                return

    # Marca/desmarca el pokémon resaltado. Devuelve "completo" cuando el equipo ya tiene los que pide el modo
    def elegir(self):
        pokemon = self.lista[self.idx]
        if pokemon in self.equipo:
            self.equipo.remove(pokemon)
            return "quitado"
        # Con el equipo ya completo no se puede elegir otro (hay que quitar uno antes)
        if len(self.equipo) >= self.meta:
            return None
        self.equipo.append(pokemon)
        if len(self.equipo) == self.meta:
            return "completo"
        return "elegido"

    # Al volver desde las estadísticas se quita el último elegido, para poder cambiarlo
    def deshacer_ultimo(self):
        if self.equipo:
            self.equipo.pop()

    # Clic sobre una celda: la resalta y la elige. Devuelve lo mismo que elegir() o None si no se pulsó ninguna
    def clic(self, pos_real):
        pos = pos_virtual(pos_real)
        for i in range(len(self.lista)):
            if self._visible(i) and self._rect(i).collidepoint(pos):
                self.idx = i
                return self.elegir()
        return None

    # Dice si la celda i se dibuja resaltada. En la selección: la que tiene el foco (flechas / mouse)
    # y también las ya elegidas, que se quedan marcadas.
    # La Pokédex sobrescribe este método (ver pokedex.py) porque allí no hay equipo
    def _esta_resaltada(self, i):
        return i == self.idx or self.lista[i] in self.equipo

    # Dibuja la cuadrícula completa (la usan la selección y la Pokédex)
    def _dibujar_cuadricula(self, pantalla):
        # El recorte hace que las filas ocultas por el scroll no se vean
        pantalla.set_clip(pygame.Rect(0, ORIGEN_SEL[1] - 12, 1350, FILAS_VISIBLES_SEL * CELDA_SEL[1] + 12))
        for i, pokemon in enumerate(self.lista):
            if not self._visible(i):
                continue
            rect = self._rect(i)
            resaltado = self._esta_resaltada(i)
            if resaltado:
                color_fondo = (55, 65, 100)
                grosor_borde = 4
            else:
                color_fondo = (35, 42, 60)
                grosor_borde = 2
            color_borde = COLORES_TIPO.get(self.tipos[i], COLOR_BORDE_CELDA)
            pygame.draw.rect(pantalla, color_fondo, rect, border_radius=12)
            pygame.draw.rect(pantalla, color_borde, rect, grosor_borde, border_radius=12)
            if resaltado:
                dibujar_resalte(pantalla, rect)
            imagen = obtener_pokemon(pokemon.nombre, "frente", TAM_POKEMON_CELDA)
            if imagen:
                pantalla.blit(imagen, imagen.get_rect(midtop=(rect.centerx, rect.y + 8)))
            txt = FUENTE_CHICA.render(pokemon.nombre.capitalize(), True, BLANCO)
            pantalla.blit(txt, txt.get_rect(center=(rect.centerx, rect.bottom - 22)))
        pantalla.set_clip(None)

    def dibujar(self, pantalla):
        pantalla.fill((25, 28, 40))
        titulo = FUENTE_GRANDE.render(f"SELECCIONA TUS POKÉMON ({len(self.equipo)}/{self.meta}) - Modo {self.modo}", True, BLANCO)
        pantalla.blit(titulo, (60, 30))

        self._dibujar_cuadricula(pantalla)

        # Panel de vista previa del pokémon con el foco
        pokemon = self.lista[self.idx]
        color_tipo = COLORES_TIPO.get(pokemon.tipo.upper(), AZUL_DS)
        panel = RECT_PANEL_VISTA_SEL
        pygame.draw.rect(pantalla, (40, 45, 65), panel, border_radius=15)
        pygame.draw.rect(pantalla, color_tipo, panel, 4, border_radius=15)
        imagen = obtener_pokemon(pokemon.nombre, "frente", TAM_POKEMON_PANEL)
        if imagen:
            pantalla.blit(imagen, imagen.get_rect(midtop=(panel.centerx, panel.y + 20)))
        txt = FUENTE_GRANDE.render(pokemon.nombre.upper(), True, color_tipo)
        pantalla.blit(txt, txt.get_rect(center=(panel.centerx, panel.y + 450)))
        txt = FUENTE.render(f"Tipo: {pokemon.tipo}", True, color_tipo)
        pantalla.blit(txt, txt.get_rect(center=(panel.centerx, panel.y + 500)))