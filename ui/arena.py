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

# >>> CAMBIO (constantes nuevas del carrusel de escenarios y de la tira de miniaturas)
# Carrusel: la tarjeta del centro es la grande (la elegida) y las vecinas se achican y se oscurecen hacia los lados.
# Cada lista tiene un valor por "distancia al centro": 0 = la del centro, 1 = la vecina, 2 = la siguiente, 3 = la última que se ve
TAM_VISTA_CARRUSEL = (720, 405)            # tamaño de la vista previa del escenario del centro
CENTRO_CARRUSEL = (960, 440)               # centro de la tarjeta grande
DESPLAZAMIENTO_X = [0, 580, 800, 930]      # cuántos píxeles se aleja del centro cada tarjeta según su distancia
ANCHO_TARJETA = [720, 360, 220, 140]       # ancho de cada tarjeta según su distancia
BRILLO_TARJETA = [1.0, 0.6, 0.4, 0.25]     # 1 = normal; menos = más oscura
VELOCIDAD_CARRUSEL = 12                    # qué tan rápido se desliza el carrusel al cambiar de escenario
Y_MINIATURAS, ALTO_MINIATURA = 880, 84     # tira de miniaturas de todos los escenarios (abajo)
ESCALA_MINIATURA = 0.55

# Caché: las vistas previas y las miniaturas se preparan una sola vez (no en cada frame)
_CACHE_ARENA = {}
# <<< CAMBIO


# Rectángulo de la celda número idx de la cuadrícula.
# Con // y % se saca en qué fila y en qué columna cae (ej.: con 6 columnas, la celda 8 está en la fila 1, columna 2)
def rect_celda_arena(idx):
    fila = idx // COLUMNAS_ARENA
    col = idx % COLUMNAS_ARENA
    x = ORIGEN_ARENA[0] + col * CELDA_ARENA[0]
    y = ORIGEN_ARENA[1] + fila * CELDA_ARENA[1]
    return pygame.Rect(x, y, CELDA_ARENA[0] - 10, CELDA_ARENA[1] - 10)


# >>> CAMBIO (funciones nuevas: ayudas para el carrusel, las miniaturas y la pokébola)
# Valor intermedio de una lista según una distancia decimal (ej.: distancia 0.5 = a medio camino entre el valor 0 y el valor 1)
def _interpolar(valores, distancia):
    distancia = min(abs(distancia), len(valores) - 1)
    k = int(distancia)
    if k >= len(valores) - 1:
        return valores[-1]
    fraccion = distancia - k
    return valores[k] + (valores[k + 1] - valores[k]) * fraccion


# Vista previa del escenario idx a tamaño grande, guardada en la caché (puede ser None si falta la imagen)
def _vista_carrusel(idx):
    clave = ("vista", idx)
    if clave not in _CACHE_ARENA:
        _CACHE_ARENA[clave] = obtener_vista_previa(idx, TAM_VISTA_CARRUSEL)
    return _CACHE_ARENA[clave]


# Rectángulo de la miniatura idx en la tira de abajo: se reparten todas centradas (si hay muchas, se juntan más)
def rect_miniatura(idx, cantidad):
    separacion = min(96, 1800 // cantidad)
    x_inicio = (1920 - separacion * cantidad) // 2
    return pygame.Rect(x_inicio + idx * separacion + 3, Y_MINIATURAS, separacion - 6, ALTO_MINIATURA)


# Imagen de la base del escenario idx para la miniatura (se achica si no cabe en su cuadro)
def _imagen_miniatura(idx, rect):
    clave = ("mini", idx)
    if clave not in _CACHE_ARENA:
        base = obtener_base("rival", ESCENARIOS[idx]["base"], ESCALA_MINIATURA)
        if base and base.get_width() > rect.w - 10:
            ancho = rect.w - 10
            base = pygame.transform.smoothscale(base, (ancho, max(1, base.get_height() * ancho // base.get_width())))
        _CACHE_ARENA[clave] = base
    return _CACHE_ARENA[clave]


# Dibuja una pokébola: mitad roja arriba, mitad blanca abajo, franja negra y botón en el centro
def _dibujar_pokebola(pantalla, centro, radio):
    x, y = centro
    pygame.draw.circle(pantalla, (225, 60, 60), centro, radio, draw_top_left=True, draw_top_right=True)
    pygame.draw.circle(pantalla, BLANCO, centro, radio, draw_bottom_left=True, draw_bottom_right=True)
    pygame.draw.circle(pantalla, NEGRO, centro, radio, 3)
    pygame.draw.line(pantalla, NEGRO, (x - radio, y), (x + radio, y), 3)
    pygame.draw.circle(pantalla, BLANCO, centro, max(3, radio // 3))
    pygame.draw.circle(pantalla, NEGRO, centro, max(3, radio // 3), 3)
# <<< CAMBIO


# Pantalla del modo Arena: se elige el formato (1v1 / 3v3) y el escenario.
class EscenaArena:

    def __init__(self):
        self.formato = 0          # índice en FORMATOS (el elegido de verdad: solo cambia con clic)
        self.formato_foco = 0     # botón de formato resaltado (flechas / mouse), no cambia la selección
        self.modo = FORMATOS[0]   # "1v1" o "3v3": el mismo formato elegido pero como texto (cambia junto con self.formato)
        self.escenario = 0        # índice en ESCENARIOS
        self.foco = "grid"        # "formato" o "grid": dónde están las flechas
        # >>> CAMBIO (dos atributos nuevos para animar el carrusel)
        self.pos_visual = 0.0                          # posición (con decimales) del carrusel mientras se desliza hacia self.escenario
        self.t_anterior = pygame.time.get_ticks() / 1000.0
        # <<< CAMBIO

    # Flechas. Con el foco en "formato": izquierda/derecha solo mueven el resalte entre 1v1/3v3 y abajo baja a los escenarios.
    # >>> CAMBIO (con el foco en los escenarios: izquierda/derecha cambian de escenario dando la vuelta al llegar al final, y arriba sube al formato)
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
        if tecla == pygame.K_LEFT:
            # El % hace que después del primero se vuelva al último (y al revés con la derecha)
            self.escenario = (self.escenario - 1) % cantidad_escenarios
        elif tecla == pygame.K_RIGHT:
            self.escenario = (self.escenario + 1) % cantidad_escenarios
        elif tecla == pygame.K_UP:
            self.foco = "formato"
    # <<< CAMBIO

    # ENTER: en el formato baja a los escenarios; en un escenario continúa. Devuelve 'continuar' o None.
    def elegir(self):
        if self.foco == "formato":
            self.foco = "grid"
            return None
        return "continuar"

    # >>> CAMBIO (función nueva: dónde está cada tarjeta del carrusel en este momento; cambia mientras se desliza)
    # Devuelve una lista de (índice del escenario, distancia al centro, rectángulo), de la más lejana a la más cercana
    def _tarjetas(self):
        cantidad = len(ESCENARIOS)
        tarjetas = []
        for i in range(cantidad):
            # Distancia con signo al centro, por el camino más corto (el carrusel da la vuelta)
            distancia = (i - self.pos_visual + cantidad / 2) % cantidad - cantidad / 2
            if abs(distancia) > len(ANCHO_TARJETA) - 1:
                continue
            ancho = int(_interpolar(ANCHO_TARJETA, distancia))
            alto = ancho * TAM_VISTA_CARRUSEL[1] // TAM_VISTA_CARRUSEL[0]
            lado = 1 if distancia > 0 else -1
            x = CENTRO_CARRUSEL[0] + lado * _interpolar(DESPLAZAMIENTO_X, distancia)
            rect = pygame.Rect(0, 0, ancho, alto)
            rect.center = (int(x), CENTRO_CARRUSEL[1])
            tarjetas.append((i, distancia, rect))
        tarjetas.sort(key=lambda t: abs(t[1]), reverse=True)
        return tarjetas

    # Clic o ENTER sobre el escenario i: si ya era el elegido continúa; si no, el carrusel se desliza hasta él
    def _elegir_escenario(self, i):
        self.foco = "grid"
        if i == self.escenario:
            return "continuar"
        self.escenario = i
        return None
    # <<< CAMBIO

    # Mouse encima: solo mueve el resalte (no cambia el formato elegido)
    # >>> CAMBIO (ya no cambia de escenario al pasar el mouse, porque las tarjetas se mueven; solo pasa el foco a los escenarios)
    def pasar_mouse(self, pos_real):
        pos = pos_virtual(pos_real)
        for i, rect_boton in enumerate(RECT_FORMATOS):
            if rect_boton.collidepoint(pos):
                self.foco = "formato"
                self.formato_foco = i
                return
        cantidad = len(ESCENARIOS)
        for i in range(cantidad):
            if rect_miniatura(i, cantidad).collidepoint(pos):
                self.foco = "grid"
                return
        for i, distancia, rect in self._tarjetas():
            if rect.collidepoint(pos):
                self.foco = "grid"
                return
    # <<< CAMBIO

    # Clic sobre un formato lo elige y devuelve "formato"; sobre un escenario lo elige y devuelve "continuar"
    # >>> CAMBIO (los escenarios se eligen con una miniatura o una tarjeta: el primer clic lo pone al centro y el siguiente continúa)
    def clic(self, pos_real):
        pos = pos_virtual(pos_real)
        for i, rect_boton in enumerate(RECT_FORMATOS):
            if rect_boton.collidepoint(pos):
                self.foco = "formato"
                self.formato_foco = i
                self.formato = i
                self.modo = FORMATOS[i]
                return "formato"
        cantidad = len(ESCENARIOS)
        for i in range(cantidad):
            if rect_miniatura(i, cantidad).collidepoint(pos):
                return self._elegir_escenario(i)
        # Se revisan primero las tarjetas más cercanas al centro (están encima de las lejanas)
        for i, distancia, rect in reversed(self._tarjetas()):
            if rect.collidepoint(pos):
                return self._elegir_escenario(i)
        return None
    # <<< CAMBIO

    # Botones de formato: el verde marca el elegido (clic); el borde resaltado marca el foco (flechas / mouse)
    # >>> CAMBIO (cada botón lleva pokébolas dibujadas: una para 1 vs 1 y tres para 3 vs 3)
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
            # Pokébolas a la izquierda: 1 grande para 1 vs 1, 3 más chicas para 3 vs 3
            if i == 0:
                _dibujar_pokebola(pantalla, (rect_formato.x + 84, rect_formato.centery), 22)
            else:
                for k in range(3):
                    _dibujar_pokebola(pantalla, (rect_formato.x + 40 + k * 44, rect_formato.centery), 17)
            txt = FUENTE_GRANDE.render(ETIQUETAS_FORMATO[i], True, BLANCO)
            pantalla.blit(txt, txt.get_rect(center=(rect_formato.x + 225, rect_formato.centery)))
            if self.foco == "formato" and i == self.formato_foco:
                dibujar_resalte(pantalla, rect_formato)
    # <<< CAMBIO

    # >>> CAMBIO (reemplaza a _dibujar_cuadricula y _dibujar_vista_previa: ahora hay un carrusel con la vista previa grande al centro)
    # Avanza la animación: pos_visual se acerca a self.escenario un poco en cada frame (por el camino más corto)
    def _animar(self):
        ahora = pygame.time.get_ticks() / 1000.0
        dt = min(0.05, ahora - self.t_anterior)
        self.t_anterior = ahora
        cantidad = len(ESCENARIOS)
        diferencia = (self.escenario - self.pos_visual + cantidad / 2) % cantidad - cantidad / 2
        if abs(diferencia) < 0.002:
            self.pos_visual = float(self.escenario)
        else:
            self.pos_visual = (self.pos_visual + diferencia * min(1.0, dt * VELOCIDAD_CARRUSEL)) % cantidad

    # Carrusel de escenarios: cada tarjeta es la vista previa del campo; la del centro es la elegida
    def _dibujar_carrusel(self, pantalla):
        for i, distancia, rect in self._tarjetas():
            central = abs(distancia) < 0.5
            panel = rect.inflate(24, 24)
            pygame.draw.rect(pantalla, (40, 45, 65), panel, border_radius=15)
            vista = _vista_carrusel(i)
            if vista:
                imagen = pygame.transform.scale(vista, rect.size)
                brillo = _interpolar(BRILLO_TARJETA, distancia)
                if brillo < 1:
                    sombra = pygame.Surface(rect.size)
                    sombra.fill((10, 12, 25))
                    sombra.set_alpha(int(255 * (1 - brillo)))
                    imagen.blit(sombra, (0, 0))
                pantalla.blit(imagen, rect)
            pygame.draw.rect(pantalla, NEGRO, rect, 3)
            color_borde = AZUL_DS if central else (70, 85, 120)
            pygame.draw.rect(pantalla, color_borde, panel, 4 if central else 2, border_radius=15)
            if central and abs(distancia) < 0.05 and self.foco == "grid":
                dibujar_resalte(pantalla, panel, 15)

        # Nombre, formato y número del escenario elegido, debajo de la tarjeta grande
        centro_x = CENTRO_CARRUSEL[0]
        y_base = CENTRO_CARRUSEL[1] + TAM_VISTA_CARRUSEL[1] // 2 + 20
        nombre = FUENTE_GRANDE.render(ESCENARIOS[self.escenario]["nombre"], True, (255, 230, 50))
        pantalla.blit(nombre, nombre.get_rect(center=(centro_x, y_base + 45)))
        modo = FUENTE.render(f"Formato: {self.modo}", True, BLANCO)
        pantalla.blit(modo, modo.get_rect(center=(centro_x, y_base + 95)))
        numero = FUENTE_CHICA.render(f"{self.escenario + 1} / {len(ESCENARIOS)}", True, (150, 165, 200))
        pantalla.blit(numero, numero.get_rect(center=(centro_x, y_base + 135)))

    # Tira de miniaturas con todos los escenarios (abajo): sirve para saltar directo a uno
    def _dibujar_miniaturas(self, pantalla):
        cantidad = len(ESCENARIOS)
        for i in range(cantidad):
            rect = rect_miniatura(i, cantidad)
            elegida = i == self.escenario
            if elegida:
                color_fondo = (55, 65, 100)
                color_borde = (130, 150, 200)
                grosor_borde = 4
            else:
                color_fondo = (35, 42, 60)
                color_borde = (70, 85, 120)
                grosor_borde = 2
            pygame.draw.rect(pantalla, color_fondo, rect, border_radius=10)
            pygame.draw.rect(pantalla, color_borde, rect, grosor_borde, border_radius=10)
            base = _imagen_miniatura(i, rect)
            if base:
                pantalla.blit(base, base.get_rect(center=rect.center))
    # <<< CAMBIO

    def dibujar(self, pantalla):
        pantalla.fill((25, 28, 40))
        pantalla.blit(FUENTE_GRANDE.render("COMBATE", True, BLANCO), (60, 30))
        # >>> CAMBIO (en vez de la cuadrícula y el panel de la derecha: se anima y se dibuja el carrusel y la tira de miniaturas)
        self._animar()
        self._dibujar_formatos(pantalla)
        self._dibujar_carrusel(pantalla)
        self._dibujar_miniaturas(pantalla)
        # <<< CAMBIO