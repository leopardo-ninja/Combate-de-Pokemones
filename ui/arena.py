# ----------------- MODO ARENA: formato + escenario -----------------
import pygame

from config import (
    BLANCO, NEGRO, AZUL_DS, VERDE_BOTON, FUENTE, FUENTE_CHICA, FUENTE_GRANDE
)
from escenarios import ESCENARIOS
from .utilidades import pos_virtual, dibujar_resalte
from .recursos import obtener_base, obtener_vista_previa

# Modo Arena: columnas de la cuadrícula de escenarios, tamaño y origen de cada celda, botones de formato y vista previa
COLUMNAS_ARENA = 6
CELDA_ARENA = (215, 150)
ORIGEN_ARENA = (60, 220)
RECT_FORMATOS = [pygame.Rect(60, 110, 300, 70), pygame.Rect(380, 110, 300, 70)]
FORMATOS = ["1v1", "3v3"]
ETIQUETAS_FORMATO = ["1 vs 1", "3 vs 3"]
TAM_VISTA_PREVIA = (480, 270)
POS_VISTA_PREVIA = (1380, 220)


# Rectángulo de la celda número idx de la cuadrícula.
# Con // y % se saca en qué fila y en qué columna cae (ej.: con 6 columnas, la celda 8 está en la fila 1, columna 2)
def rect_celda_arena(idx):
    fila = idx // COLUMNAS_ARENA
    col = idx % COLUMNAS_ARENA
    x = ORIGEN_ARENA[0] + col * CELDA_ARENA[0]
    y = ORIGEN_ARENA[1] + fila * CELDA_ARENA[1]
    return pygame.Rect(x, y, CELDA_ARENA[0] - 10, CELDA_ARENA[1] - 10)


# Pantalla del modo Arena: se elige el formato (1v1 / 3v3) y el escenario.
class EscenaArena:

    def __init__(self):
        self.formato = 0          # índice en FORMATOS (el elegido de verdad: solo cambia con clic)
        self.formato_foco = 0     # botón de formato resaltado (flechas / mouse), no cambia la selección
        self.modo = FORMATOS[0]   # "1v1" o "3v3": el mismo formato elegido pero como texto (cambia junto con self.formato)
        self.escenario = 0        # índice en ESCENARIOS
        self.foco = "grid"        # "formato" o "grid": dónde están las flechas

    # Flechas. Con el foco en "formato": izquierda/derecha solo mueven el resalte entre 1v1/3v3 y abajo baja a la cuadrícula.
    # En la cuadrícula: se mueve entre escenarios y, desde la primera fila, arriba sube al formato
    def mover(self, tecla):
        if self.foco == "formato":
            if tecla == pygame.K_LEFT:
                self.formato_foco = 0
            elif tecla == pygame.K_RIGHT:
                self.formato_foco = 1
            elif tecla == pygame.K_DOWN:
                self.foco = "grid"
            return

        cantidad_escenarios = len(ESCENARIOS)
        fila = self.escenario // COLUMNAS_ARENA
        col = self.escenario % COLUMNAS_ARENA
        if tecla == pygame.K_LEFT and col > 0:
            self.escenario -= 1
        elif tecla == pygame.K_RIGHT and self.escenario + 1 < cantidad_escenarios and col < COLUMNAS_ARENA - 1:
            self.escenario += 1
        elif tecla == pygame.K_DOWN:
            # Bajar una fila = sumar COLUMNAS_ARENA; min() evita pasarse del último escenario
            self.escenario = min(self.escenario + COLUMNAS_ARENA, cantidad_escenarios - 1)
        elif tecla == pygame.K_UP:
            if fila == 0:
                self.foco = "formato"
            else:
                self.escenario -= COLUMNAS_ARENA

    # ENTER: en el formato baja a los escenarios; en un escenario continúa. Devuelve 'continuar' o None.
    def elegir(self):
        if self.foco == "formato":
            self.foco = "grid"
            return None
        return "continuar"

    # Mouse encima: solo mueve el resalte (no cambia el formato elegido)
    def pasar_mouse(self, pos_real):
        pos = pos_virtual(pos_real)
        for i, rect_boton in enumerate(RECT_FORMATOS):
            if rect_boton.collidepoint(pos):
                self.foco = "formato"
                self.formato_foco = i
                return
        for i in range(len(ESCENARIOS)):
            if rect_celda_arena(i).collidepoint(pos):
                self.foco = "grid"
                self.escenario = i
                return

    # Clic sobre un formato lo elige y devuelve "formato"; sobre un escenario lo elige y devuelve "continuar"
    def clic(self, pos_real):
        pos = pos_virtual(pos_real)
        for i, rect_boton in enumerate(RECT_FORMATOS):
            if rect_boton.collidepoint(pos):
                self.foco = "formato"
                self.formato_foco = i
                self.formato = i
                self.modo = FORMATOS[i]
                return "formato"
        for i in range(len(ESCENARIOS)):
            if rect_celda_arena(i).collidepoint(pos):
                self.foco = "grid"
                self.escenario = i
                return "continuar"
        return None

    # Botones de formato: el verde marca el elegido (clic); el borde resaltado marca el foco (flechas / mouse)
    def _dibujar_formatos(self, pantalla):
        for i, rect_formato in enumerate(RECT_FORMATOS):
            if i == self.formato:
                color_fondo = VERDE_BOTON
                color_borde = BLANCO
            else:
                color_fondo = (45, 52, 75)
                color_borde = (90, 105, 140)
            pygame.draw.rect(pantalla, color_fondo, rect_formato, border_radius=12)
            pygame.draw.rect(pantalla, color_borde, rect_formato, 3, border_radius=12)
            txt = FUENTE_GRANDE.render(ETIQUETAS_FORMATO[i], True, BLANCO)
            pantalla.blit(txt, txt.get_rect(center=rect_formato.center))
            if self.foco == "formato" and i == self.formato_foco:
                dibujar_resalte(pantalla, rect_formato)

    # Cuadrícula de escenarios
    def _dibujar_cuadricula(self, pantalla):
        for i, datos_escenario in enumerate(ESCENARIOS):
            rect_celda = rect_celda_arena(i)
            if i == self.escenario:
                color_fondo = (55, 65, 100)
                color_borde = (130, 150, 200)
                grosor_borde = 4
            else:
                color_fondo = (35, 42, 60)
                color_borde = (70, 85, 120)
                grosor_borde = 2
            pygame.draw.rect(pantalla, color_fondo, rect_celda, border_radius=12)
            pygame.draw.rect(pantalla, color_borde, rect_celda, grosor_borde, border_radius=12)
            if i == self.escenario and self.foco == "grid":
                dibujar_resalte(pantalla, rect_celda)
            base = obtener_base("rival", datos_escenario["base"], 1.5)
            if base:
                pantalla.blit(base, base.get_rect(center=(rect_celda.centerx, rect_celda.y + 62)))
            txt = FUENTE_CHICA.render(datos_escenario["nombre"], True, BLANCO)
            pantalla.blit(txt, txt.get_rect(center=(rect_celda.centerx, rect_celda.bottom - 22)))

    # Vista previa del escenario elegido (panel de la derecha)
    def _dibujar_vista_previa(self, pantalla):
        vista_x, vista_y = POS_VISTA_PREVIA
        ancho_vista, alto_vista = TAM_VISTA_PREVIA
        centro_x = vista_x + ancho_vista // 2
        rect_panel = pygame.Rect(vista_x - 20, vista_y - 20, ancho_vista + 40, 460)

        pygame.draw.rect(pantalla, (40, 45, 65), rect_panel, border_radius=15)
        pygame.draw.rect(pantalla, AZUL_DS, rect_panel, 4, border_radius=15)
        pantalla.blit(obtener_vista_previa(self.escenario, TAM_VISTA_PREVIA), (vista_x, vista_y))
        pygame.draw.rect(pantalla, NEGRO, (vista_x, vista_y, ancho_vista, alto_vista), 3)

        nombre = FUENTE_GRANDE.render(ESCENARIOS[self.escenario]["nombre"], True, (255, 230, 50))
        pantalla.blit(nombre, nombre.get_rect(center=(centro_x, vista_y + alto_vista + 50)))
        modo = FUENTE.render(f"Formato: {self.modo}", True, BLANCO)
        pantalla.blit(modo, modo.get_rect(center=(centro_x, vista_y + alto_vista + 100)))

    def dibujar(self, pantalla):
        pantalla.fill((25, 28, 40))
        pantalla.blit(FUENTE_GRANDE.render("COMBATE", True, BLANCO), (60, 30))
        self._dibujar_formatos(pantalla)
        self._dibujar_cuadricula(pantalla)
        self._dibujar_vista_previa(pantalla)