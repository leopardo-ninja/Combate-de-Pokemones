# ----------------- SELECCIÓN DE POKÉMONS (cuadrícula) -----------------
import math
import pygame

from config import (
    # >>> CAMBIO (se agregó VERDE_BOTON)
    BLANCO, AZUL_DS, VERDE_BOTON, COLORES_TIPO, FUENTE, FUENTE_CHICA, FUENTE_GRANDE
    # <<< CAMBIO
)
from pokemons import SECCIONES_POKEMON, LISTA_POKEMONS, EVOLUCIONES
from .utilidades import pos_virtual, dibujar_resalte
from .recursos import obtener_pokemon
# >>> CAMBIO (dibujos compartidos: hexágono, etiqueta de tipo y pokébola)
from .dibujos import mezclar, dibujar_hexagono_stats, dibujar_chip_tipo, dibujar_pokebola
# <<< CAMBIO

# Misma idea que la arena: cuadrícula de celdas con foco por flechas/mouse y panel de vista previa a la derecha
COLUMNAS_SEL = 6
CELDA_SEL = (215, 150)
ORIGEN_SEL = (60, 120)
FILAS_VISIBLES_SEL = 5                     # filas que caben en pantalla; si hay más, la cuadrícula se desplaza
RECT_PANEL_SEL = pygame.Rect(1360, 120, 520, 800)          # panel alto (lo usa la Pokédex para la ficha)
# >>> CAMBIO (el panel de la selección ahora es alto, con imagen, nombre, tipo y hexágono; la imagen es más chica para que quepa todo)
RECT_PANEL_VISTA_SEL = pygame.Rect(1360, 120, 520, 800)
TAM_POKEMON_CELDA = (96, 96)
TAM_POKEMON_PANEL = (300, 300)
# <<< CAMBIO
COLOR_BORDE_CELDA = (70, 85, 120)          # borde de una celda cuyo tipo no tiene color asignado

# >>> CAMBIO (constantes nuevas: la bandeja del equipo, el hexágono del panel y el botón de evoluciones de la selección)
X_BANDEJA, Y_BANDEJA = 60, 885             # la bandeja con las ranuras del equipo va debajo de la cuadrícula
ANCHO_RANURA, ALTO_RANURA, SEP_RANURA = 400, 110, 20
RADIO_HEXAGONO_PANEL = 112
STAT_MAX = 130                             # valor que llega a la punta del hexágono (igual que en ficha.py)
COLOR_PANEL = (40, 45, 65)
RECT_BOTON_EVO_SEL = pygame.Rect(1360, 940, 520, 70)   # en la selección el botón de evoluciones va debajo del panel de la derecha
# <<< CAMBIO


# Botón "VER EVOLUCIONES" / "VOLVER" (debajo de la cuadrícula) y medidas de la vista de evoluciones
RECT_BOTON_EVO = pygame.Rect(800, 930, 550, 70)
ANCHO_ZONA_IZQ = 1290                      # ancho de la zona izquierda (donde está la cuadrícula) para centrar las formas
ANCHO_FORMA = 280                          # cada forma de la cadena evolutiva se dibuja en una caja de este tamaño
ALTO_FORMA = 360
SEP_FORMA = 50                             # espacio entre cajas
Y_FORMAS = ORIGEN_SEL[1] + 90              # altura donde empiezan las cajas de las formas
TAM_POKEMON_FORMA = (220, 220)

# Nombres de todos los pokémon que son evolución de otro (así se sabe cuáles NO van en la cuadrícula) y buscador nombre -> objeto Pokemon
NOMBRES_EVOLUCION = []
for nombres in EVOLUCIONES.values():
    for nombre in nombres:
        NOMBRES_EVOLUCION.append(nombre)
POKEMON_POR_NOMBRE = {}
for poke in LISTA_POKEMONS:
    POKEMON_POR_NOMBRE[poke.nombre] = poke


# Entrada: un pokémon base. Salida: lista con él y todas sus evoluciones, en orden (base primero).
# Ej: charmander -> [charmander, charmeleon, charizard]; eevee -> [eevee, flareon, vaporeon, jolteon]; uno sin evoluciones -> [él solo]
def cadena_evolutiva(base):
    formas = [base]
    pendientes = [base]
    while pendientes:
        actual = pendientes.pop(0)
        for nombre in EVOLUCIONES.get(actual.nombre, []):
            if nombre in POKEMON_POR_NOMBRE:
                evolucion = POKEMON_POR_NOMBRE[nombre]
                formas.append(evolucion)
                pendientes.append(evolucion)
    return formas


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
        self.formas_evo = None                # lista de formas (base + evoluciones) que se están viendo
        self.idx_evo = 0                      # forma resaltada dentro de formas_evo
        self.fijado = False

        # Tres listas paralelas: el pokémon número i está en self.lista[i], su tipo en self.tipos[i]
        # y su lugar en la cuadrícula (fila, columna) en self.posiciones[i]
        self.lista = []
        self.tipos = []
        self.posiciones = []
        self.cadenas = []

        # Cada tipo empieza en una fila nueva. fila_inicio_seccion es la fila donde empieza el tipo actual
        fila_inicio_seccion = 0
        for tipo, pokes in SECCIONES_POKEMON.items():
            pokes = [pokemon for pokemon in pokes if pokemon.nombre not in NOMBRES_EVOLUCION]
            for k, pokemon in enumerate(pokes):
                fila = fila_inicio_seccion + k // COLUMNAS_SEL
                col = k % COLUMNAS_SEL
                self.lista.append(pokemon)
                self.tipos.append(tipo)
                self.posiciones.append((fila, col))
                self.cadenas.append(cadena_evolutiva(pokemon))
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

    # >>> CAMBIO (función nueva: la Pokédex usa el botón de siempre; la selección lo pone debajo del panel de la derecha, porque abajo a la izquierda está la bandeja)
    def _rect_boton_evo(self):
        if self.modo == "pokedex":
            return RECT_BOTON_EVO
        return RECT_BOTON_EVO_SEL
    # <<< CAMBIO

    def _boton_evo_visible(self):
        return self.formas_evo is not None or (self.fijado and len(self.cadenas[self.idx]) > 1)

    # Abre la vista de evoluciones del pokémon resaltado (si no tiene evoluciones no hace nada)
    def abrir_evoluciones(self):
        cadena = self.cadenas[self.idx]
        if len(cadena) > 1:
            self.formas_evo = cadena
            self.idx_evo = 0

    # Cierra la vista de evoluciones. Devuelve True si estaba abierta (así ESC y el clic derecho saben si solo vuelven a la cuadrícula o salen de la pantalla)
    def cerrar_evoluciones(self):
        if self.formas_evo is not None:
            self.formas_evo = None
            return True
        if self.fijado:
            self.fijado = False
            return True
        return False

    # Pokémon que se muestra en el panel de la derecha: la forma resaltada en la vista de evoluciones o, si no, la celda resaltada de la cuadrícula
    def _pokemon_foco(self):
        if self.formas_evo is not None:
            return self.formas_evo[self.idx_evo]
        return self.lista[self.idx]

    # Rectángulo de la forma número k en la vista de evoluciones (las formas van en fila, centradas en la zona de la cuadrícula)
    def _rect_forma(self, k):
        cantidad = len(self.formas_evo)
        ancho_total = cantidad * ANCHO_FORMA + (cantidad - 1) * SEP_FORMA
        x_inicio = ORIGEN_SEL[0] + (ANCHO_ZONA_IZQ - ancho_total) // 2
        return pygame.Rect(x_inicio + k * (ANCHO_FORMA + SEP_FORMA), Y_FORMAS, ANCHO_FORMA, ALTO_FORMA)

    # Índice de la forma que está bajo la posición pos (ya en coordenadas virtuales), o None
    def _forma_en(self, pos):
        for k in range(len(self.formas_evo)):
            if self._rect_forma(k).collidepoint(pos):
                return k
        return None

    # Clic sobre el botón de evoluciones: lo abre o, si ya estaba abierta la vista, vuelve a la cuadrícula.
    # Devuelve "evoluciones", "volver" o None si el clic no fue sobre el botón (o el botón no está visible)
    def _clic_boton(self, pos):
        # >>> CAMBIO (usa el rectángulo según el modo)
        if not self._rect_boton_evo().collidepoint(pos):
        # <<< CAMBIO
            return None
        if self.formas_evo is not None:
            self.cerrar_evoluciones()
            return "volver"
        if self._boton_evo_visible():
            self.abrir_evoluciones()
            return "evoluciones"
        return None

    # Dibuja el botón (solo si el pokémon tiene evoluciones). En la vista de evoluciones el mismo botón sirve para volver
    def _dibujar_boton_evo(self, pantalla):
        if not self._boton_evo_visible():
            return
        if self.formas_evo is not None:
            texto = "VOLVER (ESC)"
        else:
            texto = f"VER EVOLUCIONES ({self.lista[self.idx].nombre.capitalize()})"
        # >>> CAMBIO (usa el rectángulo según el modo)
        rect_boton = self._rect_boton_evo()
        pygame.draw.rect(pantalla, (55, 65, 100), rect_boton, border_radius=12)
        pygame.draw.rect(pantalla, AZUL_DS, rect_boton, 3, border_radius=12)
        txt = FUENTE.render(texto, True, BLANCO)
        ancho_max = rect_boton.w - 20
        # <<< CAMBIO
        if txt.get_width() > ancho_max:
            nuevo_alto = int(txt.get_height() * ancho_max / txt.get_width())
            txt = pygame.transform.smoothscale(txt, (ancho_max, nuevo_alto))
        # >>> CAMBIO
        pantalla.blit(txt, txt.get_rect(center=rect_boton.center))
        # <<< CAMBIO

    # Dibuja la vista de evoluciones (ocupa el lugar de la cuadrícula): la base y sus evoluciones en fila
    def _dibujar_evoluciones(self, pantalla):
        titulo = FUENTE_GRANDE.render(f"Evoluciones de {self.formas_evo[0].nombre.capitalize()}", True, BLANCO)
        pantalla.blit(titulo, (ORIGEN_SEL[0], ORIGEN_SEL[1] + 10))
        for k, forma in enumerate(self.formas_evo):
            rect = self._rect_forma(k)
            resaltado = k == self.idx_evo or forma in self.equipo
            if resaltado:
                color_fondo = (55, 65, 100)
                grosor_borde = 4
            else:
                color_fondo = (35, 42, 60)
                grosor_borde = 2
            color_tipo = COLORES_TIPO.get(forma.tipo.upper(), COLOR_BORDE_CELDA)
            pygame.draw.rect(pantalla, color_fondo, rect, border_radius=12)
            pygame.draw.rect(pantalla, color_tipo, rect, grosor_borde, border_radius=12)
            if resaltado:
                dibujar_resalte(pantalla, rect)
            imagen = obtener_pokemon(forma.nombre, "frente", TAM_POKEMON_FORMA)
            if imagen:
                pantalla.blit(imagen, imagen.get_rect(midtop=(rect.centerx, rect.y + 20)))
            txt = FUENTE.render(forma.nombre.capitalize(), True, BLANCO)
            pantalla.blit(txt, txt.get_rect(center=(rect.centerx, rect.y + 270)))
            if k == 0:
                etiqueta = "BASE"
            else:
                etiqueta = "EVOLUCIÓN"
            txt = FUENTE_CHICA.render(etiqueta, True, color_tipo)
            pantalla.blit(txt, txt.get_rect(center=(rect.centerx, rect.y + 320)))
        # Flechas entre las formas cuando la cadena es una línea (Eevee se ramifica en tres, por eso no lleva)
        if len(self.formas_evo) <= 3:
            for k in range(len(self.formas_evo) - 1):
                izq = self._rect_forma(k)
                der = self._rect_forma(k + 1)
                x = (izq.right + der.left) // 2
                y = izq.centery
                pygame.draw.polygon(pantalla, BLANCO, [(x - 10, y - 16), (x + 10, y), (x - 10, y + 16)])
        self._dibujar_boton_evo(pantalla)

    # Flechas: se mueve por la cuadrícula; al subir/bajar a una fila más corta se queda en su última celda
    def mover(self, tecla):
        if tecla == pygame.K_e:
            if self.formas_evo is None:
                self.abrir_evoluciones()
            else:
                self.cerrar_evoluciones()
            return
        if self.formas_evo is not None:
            if tecla == pygame.K_LEFT:
                self.idx_evo = max(0, self.idx_evo - 1)
            elif tecla == pygame.K_RIGHT:
                self.idx_evo = min(len(self.formas_evo) - 1, self.idx_evo + 1)
            return
        self.fijado = False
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
        if self.formas_evo is not None:
            return
        maximo = max(0, self.filas - FILAS_VISIBLES_SEL)
        self.scroll = max(0, min(maximo, self.scroll - pasos))

    # Mouse encima: el resaltado pasa a la celda que esté bajo el cursor
    def pasar_mouse(self, pos_real):
        pos = pos_virtual(pos_real)
        if self.formas_evo is not None:
            k = self._forma_en(pos)
            if k is not None:
                self.idx_evo = k
            return
        if self.fijado:
            return
        for i in range(len(self.lista)):
            if self._visible(i) and self._rect(i).collidepoint(pos):
                self.idx = i
                return

    # Marca/desmarca el pokémon resaltado. Devuelve "completo" cuando el equipo ya tiene los que pide el modo
    def elegir(self):
        if self.formas_evo is not None:
            pokemon = self.formas_evo[self.idx_evo]
            self.cerrar_evoluciones()
            self.fijado = False
        else:
            # Con otro ENTER o clic sobre el mismo pokémon se elige. Los que no tienen evoluciones se eligen directo
            if len(self.cadenas[self.idx]) > 1 and not self.fijado:
                self.fijado = True
                return "fijado"
            self.fijado = False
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
        resultado = self._clic_boton(pos)
        if resultado is not None:
            return resultado
        if self.formas_evo is not None:
            k = self._forma_en(pos)
            if k is not None:
                self.idx_evo = k
                return self.elegir()
            return None
        # >>> CAMBIO (un clic sobre una ranura de la bandeja quita ese pokémon del equipo)
        for k in range(len(self.equipo)):
            if self._rect_ranura(k).collidepoint(pos):
                self.equipo.pop(k)
                return "quitado"
        # <<< CAMBIO
        for i in range(len(self.lista)):
            if self._visible(i) and self._rect(i).collidepoint(pos):
                if i != self.idx:
                    self.fijado = False
                self.idx = i
                return self.elegir()
        return None

    # Dice si la celda i se dibuja resaltada. En la selección: la que tiene el foco (flechas / mouse)
    # y también las ya elegidas, que se quedan marcadas.
    # La Pokédex sobrescribe este método (ver pokedex.py) porque allí no hay equipo
    def _esta_resaltada(self, i):
        if i == self.idx:
            return True
        for forma in self.cadenas[i]:
            if forma in self.equipo:
                return True
        return False

    # Dibuja la cuadrícula completa (la usan la selección y la Pokédex)
    def _dibujar_cuadricula(self, pantalla):
        if self.formas_evo is not None:
            self._dibujar_evoluciones(pantalla)
            return
        # El recorte hace que las filas ocultas por el scroll no se vean
        pantalla.set_clip(pygame.Rect(0, ORIGEN_SEL[1] - 12, 1350, FILAS_VISIBLES_SEL * CELDA_SEL[1] + 12))
        for i, pokemon in enumerate(self.lista):
            if not self._visible(i):
                continue
            rect = self._rect(i)
            # >>> CAMBIO (la celda con el foco lleva el resalte plateado; las ya elegidas, borde verde y su número de orden)
            foco = i == self.idx
            elegido = self._esta_elegida(i)
            if foco:
                color_fondo = (55, 65, 100)
                grosor_borde = 4
            elif elegido:
                color_fondo = (35, 62, 58)
                grosor_borde = 4
            else:
                color_fondo = (35, 42, 60)
                grosor_borde = 2
            if elegido:
                color_borde = VERDE_BOTON
            else:
                color_borde = COLORES_TIPO.get(self.tipos[i], COLOR_BORDE_CELDA)
            pygame.draw.rect(pantalla, color_fondo, rect, border_radius=12)
            pygame.draw.rect(pantalla, color_borde, rect, grosor_borde, border_radius=12)
            if foco:
                dibujar_resalte(pantalla, rect)
            # <<< CAMBIO
            imagen = obtener_pokemon(pokemon.nombre, "frente", TAM_POKEMON_CELDA)
            if imagen:
                pantalla.blit(imagen, imagen.get_rect(midtop=(rect.centerx, rect.y + 8)))
            txt = FUENTE_CHICA.render(pokemon.nombre.capitalize(), True, BLANCO)
            pantalla.blit(txt, txt.get_rect(center=(rect.centerx, rect.bottom - 22)))
            # >>> CAMBIO (círculo verde con el número de orden en que se eligió, en la esquina de la celda)
            if elegido:
                for forma in self.cadenas[i]:
                    if forma in self.equipo:
                        orden = self.equipo.index(forma) + 1
                pygame.draw.circle(pantalla, VERDE_BOTON, (rect.right - 22, rect.y + 22), 15)
                pygame.draw.circle(pantalla, BLANCO, (rect.right - 22, rect.y + 22), 15, 2)
                numero = FUENTE_CHICA.render(str(orden), True, BLANCO)
                pantalla.blit(numero, numero.get_rect(center=(rect.right - 22, rect.y + 22)))
            # <<< CAMBIO
        pantalla.set_clip(None)
        self._dibujar_boton_evo(pantalla)

    # >>> CAMBIO (funciones nuevas: la bandeja del equipo y el panel de vista previa con hexágono)
    # True si la celda i (o alguna de sus evoluciones) ya está en el equipo
    def _esta_elegida(self, i):
        for forma in self.cadenas[i]:
            if forma in self.equipo:
                return True
        return False

    # Rectángulo de la ranura k de la bandeja del equipo
    def _rect_ranura(self, k):
        return pygame.Rect(X_BANDEJA + k * (ANCHO_RANURA + SEP_RANURA), Y_BANDEJA, ANCHO_RANURA, ALTO_RANURA)

    # Bandeja con una ranura por cada pokémon que hay que elegir: las llenas muestran imagen, nombre y tipo; la siguiente vacía se resalta
    def _dibujar_bandeja(self, pantalla):
        for k in range(self.meta):
            rect = self._rect_ranura(k)
            if k < len(self.equipo):
                pokemon = self.equipo[k]
                color_tipo = COLORES_TIPO.get(pokemon.tipo.upper(), COLOR_BORDE_CELDA)
                pygame.draw.rect(pantalla, COLOR_PANEL, rect, border_radius=12)
                pygame.draw.rect(pantalla, color_tipo, rect, 3, border_radius=12)
                imagen = obtener_pokemon(pokemon.nombre, "frente", TAM_POKEMON_CELDA)
                if imagen:
                    pantalla.blit(imagen, imagen.get_rect(center=(rect.x + 70, rect.centery)))
                pantalla.blit(FUENTE.render(pokemon.nombre.capitalize(), True, BLANCO), (rect.x + 136, rect.y + 20))
                dibujar_chip_tipo(pantalla, pokemon.tipo, pygame.Rect(rect.x + 136, rect.y + 62, 130, 30))
            else:
                es_siguiente = k == len(self.equipo)
                pygame.draw.rect(pantalla, (30, 35, 52), rect, border_radius=12)
                if es_siguiente:
                    pygame.draw.rect(pantalla, (130, 150, 200), rect, 3, border_radius=12)
                else:
                    pygame.draw.rect(pantalla, COLOR_BORDE_CELDA, rect, 2, border_radius=12)
                dibujar_pokebola(pantalla, (rect.x + 70, rect.centery), 28, True)
                texto = "Elige un pokémon" if es_siguiente else "Vacío"
                pantalla.blit(FUENTE_CHICA.render(texto, True, (150, 165, 200)), (rect.x + 136, rect.centery - 12))
            # Número de la ranura en la esquina
            pygame.draw.circle(pantalla, (55, 65, 100), (rect.x + 16, rect.y + 16), 14)
            pygame.draw.circle(pantalla, (130, 150, 200), (rect.x + 16, rect.y + 16), 14, 2)
            numero = FUENTE_CHICA.render(str(k + 1), True, BLANCO)
            pantalla.blit(numero, numero.get_rect(center=(rect.x + 16, rect.y + 16)))
        ayuda = FUENTE_CHICA.render("Flechas o mouse: moverte  ·  ENTER o clic: elegir  ·  clic en una ranura: quitar  ·  E: evoluciones  ·  ESC: volver",
                                    True, (150, 165, 200))
        pantalla.blit(ayuda, (X_BANDEJA, Y_BANDEJA + ALTO_RANURA + 22))

    # Panel de la derecha: imagen sobre un círculo del color del tipo, nombre, tipo y el hexágono con las 6 estadísticas
    def _dibujar_panel_vista(self, pantalla):
        pokemon = self._pokemon_foco()
        color_tipo = COLORES_TIPO.get(pokemon.tipo.upper(), AZUL_DS)
        panel = RECT_PANEL_VISTA_SEL
        pygame.draw.rect(pantalla, COLOR_PANEL, panel, border_radius=15)
        pygame.draw.rect(pantalla, color_tipo, panel, 4, border_radius=15)
        pygame.draw.circle(pantalla, mezclar(COLOR_PANEL, color_tipo, 0.28), (panel.centerx, panel.y + 166), 150)
        imagen = obtener_pokemon(pokemon.nombre, "frente", TAM_POKEMON_PANEL)
        if imagen:
            pantalla.blit(imagen, imagen.get_rect(midtop=(panel.centerx, panel.y + 16)))
        txt = FUENTE_GRANDE.render(pokemon.nombre.upper(), True, color_tipo)
        pantalla.blit(txt, txt.get_rect(center=(panel.centerx, panel.y + 342)))

        # Etiqueta de tipo; si ya está en el equipo se agrega una etiqueta verde al lado
        if pokemon in self.equipo:
            dibujar_chip_tipo(pantalla, pokemon.tipo, pygame.Rect(panel.centerx - 170, panel.y + 370, 160, 34))
            etiqueta = pygame.Rect(panel.centerx + 10, panel.y + 370, 160, 34)
            pygame.draw.rect(pantalla, VERDE_BOTON, etiqueta, border_radius=10)
            pygame.draw.rect(pantalla, BLANCO, etiqueta, 2, border_radius=10)
            txt = FUENTE_CHICA.render("EN TU EQUIPO", True, BLANCO)
            pantalla.blit(txt, txt.get_rect(center=etiqueta.center))
        else:
            dibujar_chip_tipo(pantalla, pokemon.tipo, pygame.Rect(panel.centerx - 80, panel.y + 370, 160, 34))

        # Hexágono en orden horario desde arriba: HP, Ataque, Defensa, Velocidad, Def. Esp., At. Esp.
        datos = [("HP", pokemon.hp), ("Ataque", pokemon.ataque), ("Defensa", pokemon.defensa),
                 ("Velocidad", pokemon.velocidad), ("Def. Esp.", pokemon.def_esp), ("At. Esp.", pokemon.atk_esp)]
        dibujar_hexagono_stats(pantalla, (panel.centerx, panel.y + 600), RADIO_HEXAGONO_PANEL, datos, color_tipo, False, STAT_MAX)
    # <<< CAMBIO

    def dibujar(self, pantalla):
        pantalla.fill((25, 28, 40))
        titulo = FUENTE_GRANDE.render(f"SELECCIONA TUS POKÉMON ({len(self.equipo)}/{self.meta}) - Modo {self.modo}", True, BLANCO)
        pantalla.blit(titulo, (60, 30))

        self._dibujar_cuadricula(pantalla)

        # >>> CAMBIO (el panel de la derecha y la bandeja del equipo se dibujan con las funciones nuevas)
        self._dibujar_panel_vista(pantalla)
        self._dibujar_bandeja(pantalla)
        # <<< CAMBIO