# ----------------- POKÉDEX (misma cuadrícula que la selección) -----------------
import pygame

from config import BLANCO, FUENTE_GRANDE
from .utilidades import pos_virtual
from .ficha import dibujar_ficha
from .seleccion import EscenaSeleccion, RECT_PANEL_SEL


# Pokédex: hereda de EscenaSeleccion, así reutiliza la cuadrícula (flechas, mouse y rueda) pero sin elegir equipo.
# El panel de la derecha muestra la ficha completa del pokémon resaltado.
class EscenaPokedex(EscenaSeleccion):

    def __init__(self):
        super().__init__("pokedex")

    # En la Pokédex no se elige nada: ENTER y el clic solo resaltan (la ficha ya está a la vista)
    def elegir(self):
        if self.formas_evo is not None:
            return None
        if len(self.cadenas[self.idx]) <= 1:
            return None
        if not self.fijado:
            self.fijado = True
            return "fijado"
        self.abrir_evoluciones()
        return "evoluciones"

    # En la Pokédex ENTER no pasa por main: llega aquí como una tecla más
    def mover(self, tecla):
        if tecla == pygame.K_RETURN:
            self.elegir()
            return
        super().mover(tecla)

    def clic(self, pos_real):
        pos = pos_virtual(pos_real)
        resultado = self._clic_boton(pos)
        if resultado is not None:
            return resultado
        if self.formas_evo is not None:
            k = self._forma_en(pos)
            if k is not None:
                self.idx_evo = k
                return "ver"
            return None
        for i in range(len(self.lista)):
            if self._visible(i) and self._rect(i).collidepoint(pos):
                if i != self.idx:
                    self.fijado = False
                self.idx = i
                resultado = self.elegir()
                if resultado is not None:
                    return resultado
                return "ver"
        return None

    # Aquí no hay equipo, así que solo se resalta la celda con el foco
    # (sobrescribe el método de EscenaSeleccion, que también resalta los elegidos)
    def _esta_resaltada(self, i):
        return i == self.idx

    def dibujar(self, pantalla):
        pantalla.fill((25, 28, 40))
        pantalla.blit(FUENTE_GRANDE.render("POKÉDEX", True, BLANCO), (60, 30))

        # La cuadrícula se dibuja con el método heredado de EscenaSeleccion
        self._dibujar_cuadricula(pantalla)

        # Panel con la ficha del pokémon resaltado (la misma que se ve en las estadísticas del equipo)
        dibujar_ficha(pantalla, RECT_PANEL_SEL, self._pokemon_foco())