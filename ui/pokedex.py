# ----------------- POKÉDEX (lista a la izquierda, ficha en el centro y estadísticas a la derecha) -----------------
import math
import pygame

from config import BLANCO, AZUL_DS, COLORES_TIPO, FUENTE, FUENTE_CHICA, FUENTE_GRANDE
# >>> CAMBIO (imports: ya no se usa dibujar_ficha; ahora se necesitan calcular_pp, obtener_pokemon, dibujar_resalte y separar_texto_en_lineas)
from motor_combate import calcular_pp
from .utilidades import pos_virtual, dibujar_resalte, separar_texto_en_lineas
from .recursos import obtener_pokemon
from .seleccion import EscenaSeleccion, RECT_PANEL_SEL, COLOR_BORDE_CELDA
# <<< CAMBIO

# >>> CAMBIO (constantes nuevas: dónde va cada parte de la pantalla)
RECT_LISTA = pygame.Rect(60, 120, 580, 800)       # lista de pokémon (izquierda)
RECT_CENTRO = pygame.Rect(660, 120, 670, 800)     # ficha grande: imagen, nombre, tipo y descripción (centro)
RECT_STATS = RECT_PANEL_SEL                       # hexágono y habilidades (derecha, el mismo panel que usaba la ficha)
ALTO_FILA = 72
FILAS_LISTA = 11                                  # filas que caben en la lista; si hay más, se desplaza
STAT_MAX = 130                                    # valor que llega a la punta del hexágono (igual que la barra de la ficha)
RADIO_HEXAGONO = 118
COLOR_PANEL = (40, 45, 65)
COLOR_TEXTO_CLARO = (200, 220, 250)
# <<< CAMBIO


# >>> CAMBIO (funciones nuevas de ayuda)
# Mezcla dos colores: f = 0 da el primero y f = 1 el segundo
def _mezclar(c1, c2, f):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * f) for i in range(3))


# Hexágono de estadísticas: anillos de fondo, ejes, la forma rellena con los valores y un punto en cada vértice.
# valores: 6 números en orden horario desde arriba. centro: (x, y). Devuelve la lista de los 6 vértices exteriores (para poner las etiquetas)
def _dibujar_hexagono(pantalla, centro, radio, valores, color):
    cx, cy = centro
    extremos = []
    for k in range(6):
        angulo = math.radians(-90 + 60 * k)
        extremos.append((cx + radio * math.cos(angulo), cy + radio * math.sin(angulo)))

    # Anillos al 25 %, 50 %, 75 % y 100 % y los ejes desde el centro
    pygame.draw.polygon(pantalla, (25, 28, 40), extremos)
    for fraccion in (1.0, 0.75, 0.5, 0.25):
        anillo = [(cx + (x - cx) * fraccion, cy + (y - cy) * fraccion) for x, y in extremos]
        pygame.draw.polygon(pantalla, (70, 85, 120), anillo, 2)
    for x, y in extremos:
        pygame.draw.line(pantalla, (70, 85, 120), (cx, cy), (x, y), 1)

    # Forma de los valores: relleno con transparencia en una capa pequeña y contorno encima
    puntos = []
    for k in range(6):
        fraccion = max(0.04, min(valores[k], STAT_MAX) / STAT_MAX)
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
    return extremos


# Etiqueta de una estadística: el nombre pequeño y el número debajo. lado: "arriba", "abajo", "izq" o "der" según dónde está el vértice
def _dibujar_etiqueta_stat(pantalla, etiqueta, valor, punto, lado):
    txt_nombre = FUENTE_CHICA.render(etiqueta, True, COLOR_TEXTO_CLARO)
    txt_valor = FUENTE.render(str(valor), True, BLANCO)
    ancho = max(txt_nombre.get_width(), txt_valor.get_width())
    alto = txt_nombre.get_height() + txt_valor.get_height()
    x, y = punto
    if lado == "arriba":
        rect = pygame.Rect(0, 0, ancho, alto)
        rect.midbottom = (x, y - 12)
    elif lado == "abajo":
        rect = pygame.Rect(0, 0, ancho, alto)
        rect.midtop = (x, y + 12)
    elif lado == "izq":
        rect = pygame.Rect(0, 0, ancho, alto)
        rect.midright = (x - 14, y)
    else:
        rect = pygame.Rect(0, 0, ancho, alto)
        rect.midleft = (x + 14, y)
    pantalla.blit(txt_nombre, txt_nombre.get_rect(midtop=(rect.centerx, rect.y)))
    pantalla.blit(txt_valor, txt_valor.get_rect(midtop=(rect.centerx, rect.y + txt_nombre.get_height())))


# Etiqueta de tipo: rectángulo redondeado con el color del tipo y su nombre
def _dibujar_chip_tipo(pantalla, tipo, rect):
    color = COLORES_TIPO.get(tipo.upper(), COLOR_BORDE_CELDA)
    pygame.draw.rect(pantalla, color, rect, border_radius=10)
    pygame.draw.rect(pantalla, BLANCO, rect, 2, border_radius=10)
    txt = FUENTE_CHICA.render(tipo.upper(), True, BLANCO)
    pantalla.blit(txt, txt.get_rect(center=rect.center))
# <<< CAMBIO


# Pokédex: hereda de EscenaSeleccion, así reutiliza la lista de pokémon, las evoluciones y el movimiento por la vista de evoluciones,
# pero sin elegir equipo. Cada pokémon se ve en tres partes: lista (izquierda), ficha grande (centro) y hexágono con habilidades (derecha).
class EscenaPokedex(EscenaSeleccion):

    # >>> CAMBIO (se agregó __init__: prepara el desplazamiento de la lista y el primer pokémon de cada tipo, para las pestañas)
    def __init__(self):
        super().__init__("pokedex")
        self.scroll_lista = 0               # primera fila visible de la lista
        self.tipos_orden = []               # tipos en el orden en que aparecen (una pestaña por tipo)
        self.primero_de_tipo = {}           # tipo -> índice del primer pokémon de ese tipo en self.lista
        for i, tipo in enumerate(self.tipos):
            if tipo not in self.primero_de_tipo:
                self.primero_de_tipo[tipo] = i
                self.tipos_orden.append(tipo)
    # <<< CAMBIO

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

    # >>> CAMBIO (funciones nuevas: la lista, el desplazamiento y las pestañas)
    # Rectángulo de la fila i de la lista (tiene en cuenta el desplazamiento)
    def _rect_fila(self, i):
        return pygame.Rect(RECT_LISTA.x + 10, RECT_LISTA.y + 4 + (i - self.scroll_lista) * ALTO_FILA, RECT_LISTA.w - 40, ALTO_FILA - 6)

    def _fila_visible(self, i):
        return self.scroll_lista <= i < self.scroll_lista + FILAS_LISTA

    # Mueve el desplazamiento lo justo para que el pokémon resaltado siempre se vea en la lista
    def _ajustar_scroll_lista(self):
        if self.idx < self.scroll_lista:
            self.scroll_lista = self.idx
        elif self.idx >= self.scroll_lista + FILAS_LISTA:
            self.scroll_lista = self.idx - FILAS_LISTA + 1

    # Rectángulo de la pestaña k (van en fila, a la derecha del título; si hay muchos tipos se hacen más angostas)
    def _rect_pestana(self, k):
        cantidad = len(self.tipos_orden)
        ancho = min(150, (970 - (cantidad - 1) * 10) // cantidad)
        return pygame.Rect(360 + k * (ancho + 10), 36, ancho, 40)

    # Salta al primer pokémon de un tipo y lo deja arriba de la lista
    def _ir_al_tipo(self, tipo):
        self.fijado = False
        self.idx = self.primero_de_tipo[tipo]
        self.scroll_lista = min(self.idx, max(0, len(self.lista) - FILAS_LISTA))
    # <<< CAMBIO

    # En la Pokédex ENTER no pasa por main: llega aquí como una tecla más
    # >>> CAMBIO (arriba/abajo recorren la lista y izquierda/derecha saltan de un tipo al siguiente; la vista de evoluciones sigue igual)
    def mover(self, tecla):
        if tecla == pygame.K_RETURN:
            self.elegir()
            return
        # Con la vista de evoluciones abierta (o con la tecla E) se usa el movimiento heredado
        if self.formas_evo is not None or tecla == pygame.K_e:
            super().mover(tecla)
            return
        self.fijado = False
        if tecla == pygame.K_UP:
            self.idx = max(0, self.idx - 1)
        elif tecla == pygame.K_DOWN:
            self.idx = min(len(self.lista) - 1, self.idx + 1)
        elif tecla == pygame.K_LEFT or tecla == pygame.K_RIGHT:
            k = self.tipos_orden.index(self.tipos[self.idx])
            if tecla == pygame.K_LEFT:
                k = max(0, k - 1)
            else:
                k = min(len(self.tipos_orden) - 1, k + 1)
            self.idx = self.primero_de_tipo[self.tipos_orden[k]]
        self._ajustar_scroll_lista()

    # Rueda del mouse: desplaza la lista de dos en dos filas
    def desplazar(self, pasos):
        if self.formas_evo is not None:
            return
        maximo = max(0, len(self.lista) - FILAS_LISTA)
        self.scroll_lista = max(0, min(maximo, self.scroll_lista - pasos * 2))

    # Mouse encima: el resaltado pasa a la fila que esté bajo el cursor (en la vista de evoluciones o con un pokémon fijado se usa el comportamiento heredado)
    def pasar_mouse(self, pos_real):
        if self.formas_evo is not None or self.fijado:
            super().pasar_mouse(pos_real)
            return
        pos = pos_virtual(pos_real)
        for i in range(len(self.lista)):
            if self._fila_visible(i) and self._rect_fila(i).collidepoint(pos):
                self.idx = i
                return
    # <<< CAMBIO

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
        # >>> CAMBIO (un clic en una pestaña salta a ese tipo; las filas de la lista reemplazan a las celdas de la cuadrícula)
        for k, tipo in enumerate(self.tipos_orden):
            if self._rect_pestana(k).collidepoint(pos):
                self._ir_al_tipo(tipo)
                return "ver"
        for i in range(len(self.lista)):
            if self._fila_visible(i) and self._rect_fila(i).collidepoint(pos):
                if i != self.idx:
                    self.fijado = False
                self.idx = i
                resultado = self.elegir()
                if resultado is not None:
                    return resultado
                return "ver"
        return None
        # <<< CAMBIO

    # Aquí no hay equipo, así que solo se resalta la celda con el foco
    # (sobrescribe el método de EscenaSeleccion, que también resalta los elegidos)
    def _esta_resaltada(self, i):
        return i == self.idx

    # >>> CAMBIO (funciones nuevas de dibujo: pestañas, lista, ficha del centro y estadísticas)
    # Una pestaña por tipo; la del tipo del pokémon resaltado se ve llena
    def _dibujar_pestanas(self, pantalla):
        actual = self.tipos[self.idx]
        for k, tipo in enumerate(self.tipos_orden):
            rect = self._rect_pestana(k)
            color = COLORES_TIPO.get(tipo, COLOR_BORDE_CELDA)
            if tipo == actual:
                pygame.draw.rect(pantalla, color, rect, border_radius=10)
                color_texto = BLANCO
            else:
                pygame.draw.rect(pantalla, (35, 42, 60), rect, border_radius=10)
                pygame.draw.rect(pantalla, color, rect, 2, border_radius=10)
                color_texto = color
            nombre = tipo.capitalize() if rect.w >= 100 else tipo[:3].capitalize()
            txt = FUENTE_CHICA.render(nombre, True, color_texto)
            pantalla.blit(txt, txt.get_rect(center=rect.center))

    # Lista de pokémon: número, imagen pequeña, nombre y tipo; con barra de desplazamiento
    def _dibujar_lista(self, pantalla):
        pygame.draw.rect(pantalla, COLOR_PANEL, RECT_LISTA, border_radius=15)
        pygame.draw.rect(pantalla, (70, 85, 120), RECT_LISTA, 3, border_radius=15)
        pantalla.set_clip(RECT_LISTA.inflate(-6, -6))
        for i, pokemon in enumerate(self.lista):
            if not self._fila_visible(i):
                continue
            rect = self._rect_fila(i)
            color_tipo = COLORES_TIPO.get(self.tipos[i], COLOR_BORDE_CELDA)
            resaltado = i == self.idx
            pygame.draw.rect(pantalla, (55, 65, 100) if resaltado else (35, 42, 60), rect, border_radius=12)
            pygame.draw.rect(pantalla, color_tipo, rect, 4 if resaltado else 2, border_radius=12)
            if resaltado:
                dibujar_resalte(pantalla, rect)
            imagen = obtener_pokemon(pokemon.nombre, "frente", (56, 56))
            if imagen:
                pantalla.blit(imagen, imagen.get_rect(center=(rect.x + 50, rect.centery)))
            numero = FUENTE_CHICA.render(f"Nº {i + 1:03d}", True, COLOR_TEXTO_CLARO)
            pantalla.blit(numero, (rect.x + 96, rect.y + 6))
            nombre = FUENTE.render(pokemon.nombre.capitalize(), True, BLANCO)
            pantalla.blit(nombre, (rect.x + 96, rect.y + 28))
            tipo = FUENTE_CHICA.render(self.tipos[i].capitalize(), True, color_tipo)
            pantalla.blit(tipo, tipo.get_rect(midright=(rect.right - 18, rect.centery)))
        pantalla.set_clip(None)

        # Barra de desplazamiento (solo si hay más pokémon de los que caben)
        if len(self.lista) > FILAS_LISTA:
            pista = pygame.Rect(RECT_LISTA.right - 22, RECT_LISTA.y + 12, 8, RECT_LISTA.h - 24)
            pygame.draw.rect(pantalla, (25, 28, 40), pista, border_radius=4)
            alto_marca = max(30, pista.h * FILAS_LISTA // len(self.lista))
            recorrido = pista.h - alto_marca
            y_marca = pista.y + recorrido * self.scroll_lista // (len(self.lista) - FILAS_LISTA)
            pygame.draw.rect(pantalla, (130, 150, 200), (pista.x, y_marca, pista.w, alto_marca), border_radius=4)

    # Ficha del centro: imagen grande sobre un círculo del color del tipo, nombre, tipo, evoluciones y descripción en una caja de texto
    def _dibujar_entrada(self, pantalla):
        pokemon = self._pokemon_foco()
        color_tipo = COLORES_TIPO.get(pokemon.tipo.upper(), AZUL_DS)
        panel = RECT_CENTRO
        pygame.draw.rect(pantalla, COLOR_PANEL, panel, border_radius=15)
        pygame.draw.rect(pantalla, color_tipo, panel, 4, border_radius=15)

        # Círculo de fondo, sombra y imagen
        pygame.draw.circle(pantalla, _mezclar(COLOR_PANEL, color_tipo, 0.28), (panel.centerx, panel.y + 220), 200)
        pygame.draw.ellipse(pantalla, (28, 32, 48), (panel.centerx - 130, panel.y + 380, 260, 36))
        imagen = obtener_pokemon(pokemon.nombre, "frente", (380, 380))
        if imagen:
            pantalla.blit(imagen, imagen.get_rect(midtop=(panel.centerx, panel.y + 30)))

        # Número, nombre y tipo
        numero = FUENTE_CHICA.render(f"Nº {self.idx + 1:03d}", True, COLOR_TEXTO_CLARO)
        pantalla.blit(numero, numero.get_rect(center=(panel.centerx, panel.y + 434)))
        nombre = FUENTE_GRANDE.render(pokemon.nombre.upper(), True, color_tipo)
        pantalla.blit(nombre, nombre.get_rect(center=(panel.centerx, panel.y + 470)))
        _dibujar_chip_tipo(pantalla, pokemon.tipo, pygame.Rect(panel.centerx - 80, panel.y + 498, 160, 36))

        # Evoluciones en miniatura (solo si tiene): imágenes pequeñas con flechas entre ellas
        cadena = self.cadenas[self.idx]
        if len(cadena) > 1:
            paso = 96
            x_inicio = panel.centerx - (len(cadena) - 1) * paso // 2
            for k, forma in enumerate(cadena):
                miniatura = obtener_pokemon(forma.nombre, "frente", (64, 64))
                if miniatura:
                    pantalla.blit(miniatura, miniatura.get_rect(center=(x_inicio + k * paso, panel.y + 582)))
                if k < len(cadena) - 1 and len(cadena) <= 3:
                    x = x_inicio + k * paso + paso // 2
                    pygame.draw.polygon(pantalla, COLOR_TEXTO_CLARO, [(x - 6, panel.y + 573), (x + 6, panel.y + 582), (x - 6, panel.y + 591)])

        # Descripción en una caja de texto clara, como las de los juegos
        caja = pygame.Rect(panel.x + 30, panel.bottom - 170, panel.w - 60, 150)
        pygame.draw.rect(pantalla, (238, 242, 250), caja, border_radius=12)
        pygame.draw.rect(pantalla, (60, 80, 140), caja, 4, border_radius=12)
        fuente = FUENTE
        lineas = separar_texto_en_lineas(pokemon.desc, fuente, caja.w - 44)
        if len(lineas) > 4:
            fuente = FUENTE_CHICA
            lineas = separar_texto_en_lineas(pokemon.desc, fuente, caja.w - 44)
        y = caja.y + 16
        for linea in lineas:
            pantalla.blit(fuente.render(linea.strip(), True, (30, 30, 50)), (caja.x + 22, y))
            y += fuente.get_linesize() + 2

    # Panel de la derecha: hexágono con las 6 estadísticas y la lista de habilidades con su tipo y PP
    def _dibujar_estadisticas(self, pantalla):
        pokemon = self._pokemon_foco()
        color_tipo = COLORES_TIPO.get(pokemon.tipo.upper(), AZUL_DS)
        panel = RECT_STATS
        pygame.draw.rect(pantalla, COLOR_PANEL, panel, border_radius=15)
        pygame.draw.rect(pantalla, color_tipo, panel, 4, border_radius=15)

        pantalla.blit(FUENTE.render("ESTADÍSTICAS", True, COLOR_TEXTO_CLARO), (panel.x + 28, panel.y + 18))
        # Orden horario desde arriba: HP, Ataque, Defensa, Velocidad, Def. Esp., At. Esp.
        datos = [("HP", pokemon.hp), ("Ataque", pokemon.ataque), ("Defensa", pokemon.defensa),
                 ("Velocidad", pokemon.velocidad), ("Def. Esp.", pokemon.def_esp), ("At. Esp.", pokemon.atk_esp)]
        centro = (panel.centerx, panel.y + 240)
        extremos = _dibujar_hexagono(pantalla, centro, RADIO_HEXAGONO, [valor for _, valor in datos], color_tipo)
        lados = ["arriba", "der", "der", "abajo", "izq", "izq"]
        for k, (etiqueta, valor) in enumerate(datos):
            _dibujar_etiqueta_stat(pantalla, etiqueta, valor, extremos[k], lados[k])

        # Habilidades: cada una es una tupla (nombre, potencia, tipo)
        y_titulo = panel.y + 440
        pantalla.blit(FUENTE.render("HABILIDADES", True, COLOR_TEXTO_CLARO), (panel.x + 28, y_titulo))
        habilidades = pokemon.habilidades
        alto_fila = min(62, (panel.bottom - 14 - (y_titulo + 44)) // max(1, len(habilidades)))
        for k, habilidad in enumerate(habilidades):
            nombre_habilidad, potencia, tipo_habilidad = habilidad
            y = y_titulo + 44 + k * alto_fila
            _dibujar_chip_tipo(pantalla, tipo_habilidad, pygame.Rect(panel.x + 24, y + 6, 118, 34))
            pantalla.blit(FUENTE.render(nombre_habilidad, True, BLANCO), (panel.x + 156, y))
            if potencia == 0:
                detalle = f"Estado · {calcular_pp(habilidad)} PP"
            else:
                detalle = f"Pot. {potencia} · {calcular_pp(habilidad)} PP"
            pantalla.blit(FUENTE_CHICA.render(detalle, True, COLOR_TEXTO_CLARO), (panel.x + 156, y + 28))
    # <<< CAMBIO

    # >>> CAMBIO (reemplaza la cuadrícula y la ficha: ahora se dibujan las pestañas, la lista, la ficha del centro y las estadísticas)
    def dibujar(self, pantalla):
        pantalla.fill((25, 28, 40))
        pantalla.blit(FUENTE_GRANDE.render("POKÉDEX", True, BLANCO), (60, 30))

        if self.formas_evo is not None:
            # Vista de evoluciones (heredada de EscenaSeleccion): ocupa el lugar de la lista y la ficha del centro
            self._dibujar_cuadricula(pantalla)
        else:
            self._dibujar_pestanas(pantalla)
            self._dibujar_lista(pantalla)
            self._dibujar_entrada(pantalla)
            self._dibujar_boton_evo(pantalla)
        self._dibujar_estadisticas(pantalla)
    # <<< CAMBIO