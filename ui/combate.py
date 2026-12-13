# ----------------- ESCENA DE COMBATE: dibujo, animaciones y botones -----------------
import pygame
import math

import sonido
import efectos
import entrada_pokemon
import derrota_pokemon
from config import (
    BLANCO, NEGRO, GRIS_CLARO, GRIS_OSCURO, AZUL_BOTON, ROJO_BOTON, VERDE_BOTON, FUENTE, FUENTE_CHICA, FUENTE_GRANDE, FUENTE_HABILIDAD, RUTA_FUENTE
)
from .utilidades import pos_virtual, dibujar_resalte, separar_texto_en_lineas
from .recursos import (
    obtener_pokemon, obtener_caja, obtener_fondo_escenario, dibujar_bases, obtener_barra_mensaje,
    obtener_caja_ataque, obtener_caja_equipo, obtener_bolas_equipo, ESCALA_CAJA, ESCALA_ATAQUE, ESCALA_EQUIPO,
    TAM_ATAQUE, TAM_EQUIPO, BARRA_MSJ_RECT,
)

# Paleta de colores por tipo de Pokémon (se usa como respaldo si falta alguna imagen del combate)
TEMAS_TIPO_COMBATE = {
    "Fuego": {"fondo_top": (70, 25, 15), "fondo_bot": (35, 12, 8), "suelo_rival": (110, 45, 25), "suelo_jug": (130, 55, 30), "principal": (235, 100, 40)},
    "Agua": {"fondo_top": (15, 40, 75), "fondo_bot": (8, 20, 40), "suelo_rival": (30, 80, 130), "suelo_jug": (40, 100, 160), "principal": (40, 130, 235)},
    "Planta": {"fondo_top": (25, 60, 30), "fondo_bot": (12, 30, 15), "suelo_rival": (50, 110, 60), "suelo_jug": (65, 135, 75), "principal": (50, 180, 70)},
    "Eléctrico": {"fondo_top": (75, 70, 20), "fondo_bot": (35, 32, 8), "suelo_rival": (120, 110, 30), "suelo_jug": (145, 135, 35), "principal": (240, 205, 30)},
    "Tierra": {"fondo_top": (65, 45, 25), "fondo_bot": (30, 20, 10), "suelo_rival": (100, 75, 45), "suelo_jug": (125, 95, 55), "principal": (170, 120, 60)},
}

# Posiciones del combate (coordenadas virtuales 1920x1080)
POS_POKEMON_IA = (1030, 160)        # Posicion Pokemon IA
POS_POKEMON_JUG = (300, 350)        # Posicion Pokemon Jugador

# ===== TEMA: Diccionarios (Clase 11) + Tuplas (Clase 11) =====
# Estos diccionarios usan el bando como clave ("ia" o "jugador") y guardan una tupla. Se consultan así: PIES_POKEMON["ia"]
# ===== AJUSTE DEL TAMAÑO DE LOS POKÉMON (lo único que normalmente tendrás que tocar) =====
# Tamaño de cada bando en porcentaje: 100 = normal, 90 = 10 % más pequeño, 110 = 10 % más grande
TAMANO_POKEMON_PORCENTAJE = {"ia": 81, "jugador": 100}
# Ajuste extra para Pokémon concretos (se multiplica por el de su bando). Se escribe el nombre en minúsculas y su porcentaje
# Ejemplo: AJUSTE_POKEMON = {"moltres": 90, "caterpie": 120}
AJUSTE_POKEMON = {}

# Ajuste automático del tamaño y la posición de los sprites (así los Pokémon grandes, como los legendarios, no se salen del círculo)
TAM_LIENZO_POKEMON = {"ia": (500, 500), "jugador": (680, 680)}        # Tamaño de la caja donde se dibuja cada Pokémon (no cambia cuánto se ve)
TAM_MAX_POKEMON = {"ia": (336, 272), "jugador": (416, 376)}     # Tope de seguridad (ancho, alto): solo reduce los que se pasan, casi nunca hay que tocarlo
PIES_POKEMON = {"ia": (1310, 510), "jugador": (640, 840)}           # Punto del círculo (x, y) donde apoya los pies cada Pokémon
pokemons_ajustados = {}                                              # Memoria de sprites ya ajustados: (nombre, bando) -> imagen


# Calcula por cuánto hay que multiplicar el tamaño del sprite (1.0 = igual, 0.5 = a la mitad).
# Une dos reglas: el tope de seguridad (reduce los muy grandes, nunca agranda) y los porcentajes de bando y de Pokémon
def _calcular_escala_pokemon(nombre, bando, zona_visible):
    max_ancho, max_alto = TAM_MAX_POKEMON[bando]
    # min() elige la reducción más fuerte necesaria; el 1.0 hace que el tope nunca agrande
    escala_por_tope = min(1.0, max_ancho / zona_visible.width, max_alto / zona_visible.height)
    porcentaje_bando = TAMANO_POKEMON_PORCENTAJE[bando]
    porcentaje_pokemon = AJUSTE_POKEMON.get(nombre, 100)      # si el Pokémon no está en AJUSTE_POKEMON, 100 (sin cambio)
    return escala_por_tope * porcentaje_bando * porcentaje_pokemon / 10000


# ===== TEMA: Funciones (Clase 7) + Diccionarios (Clase 11) + Condicionales (Clase 4) =====
# Entrada: nombre del Pokémon, bando ("ia" o "jugador") y su imagen. Salida (post-condición): una imagen del mismo tamaño de caja con el Pokémon reducido si era muy grande y con los pies sobre el círculo
# Pasos: 1) recorta el espacio transparente, 2) cambia su tamaño según la escala, 3) lo apoya en PIES_POKEMON.
# El resultado se guarda en pokemons_ajustados para no repetir el cálculo en cada frame
def ajustar_tamano_pokemon(nombre, bando, imagen):
    clave = (nombre, bando)
    if clave in pokemons_ajustados:
        return pokemons_ajustados[clave]

    # 1) get_bounding_rect() devuelve el rectángulo que ocupa la parte no transparente del sprite
    zona_visible = imagen.get_bounding_rect()
    if zona_visible.width == 0 or zona_visible.height == 0:
        pokemons_ajustados[clave] = imagen
        return imagen
    recorte = imagen.subsurface(zona_visible).copy()

    # 2) Cambio de tamaño (scale sin suavizar conserva el estilo pixelado)
    escala = _calcular_escala_pokemon(nombre, bando, zona_visible)
    if escala != 1.0:
        nuevo_ancho = max(1, int(zona_visible.width * escala))
        nuevo_alto = max(1, int(zona_visible.height * escala))
        recorte = pygame.transform.scale(recorte, (nuevo_ancho, nuevo_alto))

    # 3) Se pone el recorte sobre un lienzo transparente del tamaño de la caja, con la base centrada en el punto de los pies.
    # Los pies están en coordenadas de pantalla, así que se les resta la esquina de la caja para tenerlos dentro del lienzo
    if bando == "ia":
        esquina_caja = POS_POKEMON_IA
    else:
        esquina_caja = POS_POKEMON_JUG
    pies_x = PIES_POKEMON[bando][0] - esquina_caja[0]
    pies_y = PIES_POKEMON[bando][1] - esquina_caja[1]
    lienzo = pygame.Surface(TAM_LIENZO_POKEMON[bando], pygame.SRCALPHA)
    lienzo.blit(recorte, recorte.get_rect(midbottom=(pies_x, pies_y)))
    pokemons_ajustados[clave] = lienzo
    return lienzo


# Opacidad del Pokémon en la fase transparente del parpadeo al recibir daño (0 = invisible, 255 = normal)
ALFA_PARPADEO = 0
FRAMES_POR_FASE_PARPADEO = 4        # cada cuántos frames el Pokémon alterna entre visible y transparente
DURACION_PARPADEO = 20              # frames que dura el parpadeo completo

# Las 3 bolas del equipo (vivo / caído / vacío), sin fondo. Las del jugador van bajo su caja de vida, pegadas a la derecha;
# las del rival, bajo la suya, pegadas a la izquierda. Se da una esquina de la fila de bolas (x, y):
# la esquina superior derecha para el jugador y la superior izquierda para el rival
POS_BANDEJA = {"jugador": (1555, 790), "ia": (629, 210)}
SEP_BOLAS = 6                                   # espacio entre bolas

# Cajas de vida (Jugador y Rival)
BARRA_CAJA = {"rival": (93, 40, 211, 48), "jugador": (117, 39, 233, 48)}        # Barra de vida: x inicial, y inicial, x final, y final (píxeles de la imagen original)
POS_CAJA = {"rival": (600, 100), "jugador": (1200, 650)}                        # Posicion caja de vida

# PP en las cajas de ataque: letra pequeña y borde derecho del texto (en píxeles de la imagen original, antes de ESCALA_ATAQUE)
FUENTE_PP = pygame.font.Font(RUTA_FUENTE, 16)
PP_BORDE_DER = 105

# Botones pantalla combate (x, y, ancho, alto)
RECT_LUCHAR = pygame.Rect(900, 880, 260, 60)                # LUCHAR
RECT_CAMBIAR = pygame.Rect(1200, 880, 260, 60)              # POKEMON
RECT_VOLVER = pygame.Rect(150, 925, 220, 55)                # VOLVER
RECT_MENU_FIN = pygame.Rect(1200, 925, 260, 60)             # MENU
OFFSET_NOMBRE = {"rival": (12, 11), "jugador": (36, 11)}    # Diferencia de posicion entre los nombres de los pokemons

# Cajas de los ataques
ORIGEN_ATAQUES = (545, 905)          # Esquina superior izquierda de la fila de 4 cajas
SEP_ATAQUES = (20, 10)               # Separación horizontal entre cajas (el vertical ya no se usa)

# Cajas del equipo (cambiar de pokemon)
ORIGEN_EQUIPO = (900, 895)             # Esquina superior izquierda de la primera caja (x, y)
SEP_EQUIPO = 15                        # Espacio entre cajas
BARRA_EQUIPO = (24, 33, 48, 3)         # Barra de vida dentro de la caja: x, y, ancho, alto (píxeles originales)
FUENTE_EQUIPO = pygame.font.Font(RUTA_FUENTE, 17)   # Vida en número


# Las 4 habilidades en una sola fila: rectángulo de la caja de la habilidad número idx
def rect_habilidad(idx):
    x = ORIGEN_ATAQUES[0] + idx * (TAM_ATAQUE[0] + SEP_ATAQUES[0])
    return pygame.Rect(x, ORIGEN_ATAQUES[1], TAM_ATAQUE[0], TAM_ATAQUE[1])


# Rectángulo en pantalla de la caja del Pokémon número idx del equipo (las cajas van en fila)
def rect_pokemon(idx):
    x = ORIGEN_EQUIPO[0] + idx * (TAM_EQUIPO[0] + SEP_EQUIPO)
    return pygame.Rect(x, ORIGEN_EQUIPO[1], TAM_EQUIPO[0], TAM_EQUIPO[1])


# Entrada: la proporción de vida que queda (de 0.0 a 1.0). Salida: una tupla (color, brillo) con el color de la barra y el tono más claro de su franja de brillo
# Verde si queda más del 50 % de vida, amarillo si queda más del 20 % y rojo el resto (la usan la caja de vida y la caja del equipo)
def colores_barra_vida(proporcion):
    if proporcion > 0.5:
        return (72, 200, 112), (150, 235, 170)
    if proporcion > 0.2:
        return (240, 200, 48), (255, 235, 130)
    return (232, 64, 48), (255, 140, 120)


# Entrada: una imagen de texto ya dibujada y el ancho máximo en píxeles. Salida: la misma imagen, o una versión más pequeña si era más ancha que el máximo
def reducir_a_ancho(imagen, max_ancho):
    if imagen.get_width() <= max_ancho:
        return imagen
    nuevo_alto = int(imagen.get_height() * max_ancho / imagen.get_width())
    return pygame.transform.smoothscale(imagen, (max_ancho, nuevo_alto))


# Dibuja un botón rectangular de un color con borde negro y su texto centrado (lo usan varios botones del combate)
def dibujar_boton_simple(pantalla, rect, color_fondo, texto, fuente):
    pygame.draw.rect(pantalla, color_fondo, rect, border_radius=12)
    pygame.draw.rect(pantalla, NEGRO, rect, 3, border_radius=12)
    txt = fuente.render(texto, True, BLANCO)
    pantalla.blit(txt, txt.get_rect(center=rect.center))


# Dibuja el combate y maneja las animaciones
class EscenaCombate:

    def __init__(self, combate, escenario=0):
        # Motor de combate (la lógica) que esta escena dibuja
        self.combate = combate
        self.escenario = escenario  # índice en ESCENARIOS (fondo + bases)
        self.hp_visible = {}        # quien -> (Pokémon, hp mostrado) para animar el vaciado de la barra
        # Entrada de los Pokémon con la Poké Ball: qué Pokémon había en el frame anterior y la animación en curso de cada lado
        self.pokemons_vistos = {"ia": None, "jugador": None}
        self.entradas = {"ia": None, "jugador": None}
        # Derrota de los Pokémon: animación en curso de cada lado (cae y desaparece) y los Pokémon cuya caída ya ocurrió (se guarda su id)
        self.derrotas = {"ia": None, "jugador": None}
        self.caidos = set()
        # Frames que le quedan al parpadeo blanco de cada lado cuando recibe daño
        self.flash = {"ia": 0, "jugador": 0}
        self.gestor = efectos.GestorEfectos()   # animaciones de las habilidades
        # Texto de daño que sube sobre cada Pokémon: (texto, frames restantes)
        self.texto_flotante = {"ia": ("", 0), "jugador": ("", 0)}
        self.seleccion = 0          # botón resaltado (índice en zonas_navegables)
        self._contexto = None       # (turno, sub_menu) para reiniciar la selección al cambiar de menú
        self._tiempo_derrota = None
        self._inicio_anim_derrota = None
        self._tiempo_victoria = None
        self._inicio_anim_victoria = None

    # True mientras se reproduce la animación de una habilidad.
    def ocupado(self):
        hay_entrada = self.entradas["ia"] is not None or self.entradas["jugador"] is not None
        hay_derrota = self.derrotas["ia"] is not None or self.derrotas["jugador"] is not None
        derrota_pendiente = self._derrota_pendiente("ia") or self._derrota_pendiente("jugador")
        return self.gestor.ocupado() or hay_entrada or hay_derrota or derrota_pendiente

    def _es_derrota_jugador(self):
        combate = self.combate
        if combate.turno != "fin" or self.ocupado():
            return False
        if hasattr(combate, "equipo_jugador") and combate.equipo_jugador:
            if all(p.esta_debilitado() for p in combate.equipo_jugador):
                return True
        if getattr(combate, "ganador", None) in ("ia", "rival"):
            return True
        return False

    def _menu_fin_disponible(self):
        if self.combate.turno != "fin":
            return False
        if self._es_derrota_jugador():
            if self._tiempo_derrota is None:
                self._tiempo_derrota = pygame.time.get_ticks()
            return (pygame.time.get_ticks() - self._tiempo_derrota) >= 5000
        if self._es_victoria_jugador():
            if self._tiempo_victoria is None:
                self._tiempo_victoria = pygame.time.get_ticks()
            return (pygame.time.get_ticks() - self._tiempo_victoria) >= 5000
        return True

    # Pokémon que se muestra en pantalla de cada lado. Casi siempre es el activo del motor, pero el motor cambia al siguiente en cuanto
    # uno se debilita: la escena sigue mostrando al derrotado hasta que termina de caer
    def _pokemon_mostrado(self, quien):
        mostrado = self.pokemons_vistos[quien]
        if mostrado is not None:
            return mostrado
        if quien == "ia":
            return self.combate.pokemon_ia
        return self.combate.pokemon_jugador

    # True si el Pokémon mostrado ya se debilitó pero su animación de caída todavía no ha empezado
    def _derrota_pendiente(self, quien):
        mostrado = self.pokemons_vistos[quien]
        return mostrado is not None and mostrado.esta_debilitado() and id(mostrado) not in self.caidos

    # Anima la habilidad; 'al_impactar' (aplicar el daño en el motor) se llama en el golpe.
    def lanzar_habilidad(self, quien, habilidad, al_impactar, mensaje=None):
        nombre = habilidad[0]
        tipo = habilidad[2]
        if mensaje:
            self.combate.mensaje = mensaje
        self.combate.sub_menu = "principal"
        self.gestor.lanzar(quien, nombre, tipo, al_impactar)

    # Lee los eventos que dejó el motor (daño recibido): activa parpadeo, texto flotante y sonido según la eficacia, y los borra.
    # Cada evento es una tupla de 4 datos que se "desempaqueta" en 4 variables
    def _procesar_eventos(self):
        for tipo_evento, quien, cantidad, multiplicador in self.combate.eventos:
            if tipo_evento == "daño":
                self.flash[quien] = DURACION_PARPADEO
                self.texto_flotante[quien] = (f"-{cantidad} HP", 45)
                # El multiplicador es la eficacia del tipo: 2 o más = muy eficaz, 0.5 o menos = poco eficaz, 0 = no afecta
                if multiplicador >= 2.0:
                    sonido.efecto("efectos/hit_super_effective")            # Efecto sonido golpe eficaz
                elif multiplicador > 0 and multiplicador <= 0.5:
                    sonido.efecto("efectos/hit_weak_not_very_effective")    # Efecto sonido golpe poco eficaz
                elif multiplicador > 0:
                    sonido.efecto("efectos/hit_normal_damage")              # Efecto sonido golpe normal
        self.combate.eventos.clear()

    # Dibuja un Pokémon; si acaba de recibir daño parpadea, alternando cada FRAMES_POR_FASE_PARPADEO frames entre verse normal y volverse transparente
    def _dibujar_pokemon(self, pantalla, imagen_pokemon, pos, quien):
        if self.flash[quien] > 0:
            self.flash[quien] -= 1
            # // es la división entera: va dando 0,1,2,3... y con % 2 se alterna entre par (transparente) e impar (normal)
            en_fase_transparente = (self.flash[quien] // FRAMES_POR_FASE_PARPADEO) % 2 == 0
            if en_fase_transparente:
                # ALFA_PARPADEO = 0 lo oculta del todo; con un valor mayor (ej. 80) queda semitransparente
                if ALFA_PARPADEO > 0:
                    transparente = imagen_pokemon.copy()
                    transparente.set_alpha(ALFA_PARPADEO)
                    pantalla.blit(transparente, pos)
                return
        pantalla.blit(imagen_pokemon, pos)

    # Estado de la bola número i del equipo de un bando: "vivo", "caido" (sin vida) o "vacio" (el equipo tiene menos de 3)
    def _estado_bola(self, bando, i):
        if bando == "jugador":
            equipo = self.combate.equipo_jugador
        else:
            equipo = self.combate.equipo_ia
        if i >= len(equipo):
            return "vacio"
        # Cada Pokémon sabe si está debilitado (su vida actual está guardada en el propio objeto)
        if equipo[i].esta_debilitado():
            return "caido"
        return "vivo"

    # Dibuja las 3 bolas de un bando ("jugador" o "ia"), una al lado de otra y sin fondo
    def _dibujar_bandeja_equipo(self, pantalla, bando):
        if bando == "jugador":
            bolas = obtener_bolas_equipo("jugador")
        else:
            bolas = obtener_bolas_equipo("rival")
        if bolas is None:
            return
        lado = bolas["vivo"].get_width()
        # Rectángulo que ocupan las 3 bolas, colocado según la esquina elegida
        rect = pygame.Rect(0, 0, 3 * lado + 2 * SEP_BOLAS, lado)
        # El jugador coloca la esquina superior derecha de la fila y el rival la superior izquierda
        if bando == "jugador":
            rect.topright = POS_BANDEJA[bando]
        else:
            rect.topleft = POS_BANDEJA[bando]
        for i in range(3):
            pantalla.blit(bolas[self._estado_bola(bando, i)], (rect.x + i * (lado + SEP_BOLAS), rect.y))

    # Si el Pokémon activo cambió (inicio del combate, relevo o uno debilitado), el nuevo entra lanzado desde una Poké Ball
    def _revisar_entradas(self):
        activos = {"ia": self.combate.pokemon_ia, "jugador": self.combate.pokemon_jugador}
        for quien, pokemon in activos.items():
            # Mientras el derrotado cae no ocurre nada más en este lado
            if self.derrotas[quien] is not None:
                continue
            # Si el Pokémon mostrado se debilitó, primero cae. Empieza cuando termina la animación del golpe y el parpadeo
            if self._derrota_pendiente(quien):
                if not self.gestor.ocupado() and self.flash[quien] == 0:
                    self.caidos.add(id(self.pokemons_vistos[quien]))
                    self.derrotas[quien] = derrota_pokemon.DerrotaPokemon(quien)
                continue
            if pokemon is not self.pokemons_vistos[quien]:
                primera_vez = self.pokemons_vistos[quien] is None
                self.pokemons_vistos[quien] = pokemon
                # Al empezar el combate el del jugador sale un poco después que el rival
                retraso = 0
                if primera_vez and quien == "jugador":
                    retraso = 25
                self.entradas[quien] = entrada_pokemon.EntradaPokemon(quien, retraso)

    # Dibuja la animación de entrada si la hay; si no, el Pokémon normal (con su parpadeo de daño)
    def _dibujar_pokemon_o_entrada(self, pantalla, imagen_pokemon, pos, quien):
        # Derrota: el Pokémon cae y se desvanece
        derrota = self.derrotas[quien]
        if derrota is not None:
            derrota.dibujar(pantalla, imagen_pokemon, pos)
            if derrota.terminada():
                self.derrotas[quien] = None
            return
        # Un Pokémon que ya cayó no se vuelve a dibujar
        mostrado = self.pokemons_vistos[quien]
        if mostrado is not None and id(mostrado) in self.caidos:
            return
        entrada = self.entradas[quien]
        if entrada is None:
            self._dibujar_pokemon(pantalla, imagen_pokemon, pos, quien)
            return
        entrada.dibujar(pantalla, imagen_pokemon, pos)
        if entrada.terminada():
            self.entradas[quien] = None

    # La caja de vida aparece cuando el Pokémon ya salió de la bola
    def _caja_visible(self, quien):
        # La caja del derrotado se queda mientras cae y desaparece cuando termina
        mostrado = self.pokemons_vistos[quien]
        if mostrado is not None and id(mostrado) in self.caidos and self.derrotas[quien] is None:
            return False
        entrada = self.entradas[quien]
        return entrada is None or entrada.salio()

    # Dibuja el texto de daño subiendo poco a poco mientras dura su contador
    def _dibujar_texto_flotante(self, pantalla, quien, x, y_base):
        texto, frames_restantes = self.texto_flotante[quien]
        if frames_restantes > 0:
            frames_restantes -= 1
            self.texto_flotante[quien] = (texto, frames_restantes)
            txt = FUENTE_GRANDE.render(texto, True, (255, 80, 80))
            # Mientras menos frames quedan, más sube el texto (45 es la duración total)
            pantalla.blit(txt, (x, y_base - (45 - frames_restantes)))

    # Si cambió de menú, la selección vuelve al primer botón.
    def _sincronizar(self):
        contexto = (self.combate.turno, self.combate.sub_menu)
        if contexto != self._contexto:
            self._contexto = contexto
            self.seleccion = 0

    # HP que se muestra en la barra: se acerca poco a poco al real para animar el daño.
    # self.hp_visible guarda, por bando, el último Pokémon mostrado y el HP que se mostraba
    def _hp_visible(self, quien, pokemon):
        hp_real = pokemon.hp_actual
        hp_max = pokemon.hp
        registro = self.hp_visible.get(quien)
        if registro is None or registro[0] is not pokemon:
            # Primera vez o cambió el Pokémon: se muestra el HP real directamente, sin animar
            hp_mostrado = hp_real
        else:
            hp_mostrado = registro[1]
            # Velocidad de la animación: la barra tarda unos 90 frames en vaciarse
            paso = max(0.5, hp_max / 90)
            if hp_mostrado > hp_real:
                hp_mostrado = max(hp_real, hp_mostrado - paso)
            elif hp_mostrado < hp_real:
                hp_mostrado = min(hp_real, hp_mostrado + paso)
        self.hp_visible[quien] = (pokemon, hp_mostrado)
        return hp_mostrado

    # Configuracion de la caja de vida Jugador y IA
    def _dibujar_caja_vida(self, pantalla, lado, pokemon, mostrar_numeros):
        caja = obtener_caja(lado)
        if caja is None:
            return
        if lado == "rival":
            quien = "ia"
        else:
            quien = "jugador"
        # Posición en pantalla de la caja de este lado ("rival" o "jugador")
        caja_x, caja_y = POS_CAJA[lado]
        pantalla.blit(caja, (caja_x, caja_y))

        # Nombre en la parte superior de la caja
        desfase_x, desfase_y = OFFSET_NOMBRE[lado]
        txt_nombre = FUENTE.render(pokemon.nombre.capitalize(), True, NEGRO)
        pantalla.blit(txt_nombre, (caja_x + int(desfase_x * ESCALA_CAJA), caja_y + int(desfase_y * ESCALA_CAJA)))

        # Barra de vida (se pinta sobre la pista blanca de la imagen).
        # BARRA_CAJA está en píxeles de la imagen original, por eso se multiplica por ESCALA_CAJA
        barra_x0, barra_y0, barra_x1, barra_y1 = BARRA_CAJA[lado]
        barra_x = caja_x + int(barra_x0 * ESCALA_CAJA)
        barra_y = caja_y + int(barra_y0 * ESCALA_CAJA)
        barra_ancho = int((barra_x1 - barra_x0 + 1) * ESCALA_CAJA)
        barra_alto = int((barra_y1 - barra_y0 + 1) * ESCALA_CAJA)
        hp_mostrado = self._hp_visible(quien, pokemon)
        proporcion = max(0.0, min(1.0, hp_mostrado / pokemon.hp))      # entre 0.0 (sin vida) y 1.0 (vida completa)
        # Color de la barra según la vida restante (verde, amarillo o rojo)
        color, brillo = colores_barra_vida(proporcion)
        ancho = int(barra_ancho * proporcion)
        # Se dibuja la barra y, encima, una franja más clara para dar brillo
        if ancho > 0:
            pygame.draw.rect(pantalla, color, (barra_x, barra_y, ancho, barra_alto), border_radius=4)
            pygame.draw.rect(pantalla, brillo, (barra_x + 2, barra_y + 2, max(0, ancho - 4), max(1, barra_alto // 3)), border_radius=3)

        # Solo la caja del jugador muestra la vida en números
        if mostrar_numeros:
            txt_hp = FUENTE_CHICA.render(f"{pokemon.hp_actual} / {pokemon.hp}", True, NEGRO)
            x_num = caja_x + int((barra_x0 + 120) * ESCALA_CAJA)   # borde derecho del texto
            y_num = caja_y + int((barra_y0 + 20) * ESCALA_CAJA)    # borde superior del texto
            pantalla.blit(txt_hp, (x_num - txt_hp.get_width(), y_num))

    # Botones que se recorren con las flechas (VOLVER solo se pulsa con mouse; con teclado es ESC).
    def zonas_navegables(self):
        zonas = []
        for accion, rect in self.zonas_clic():
            if accion != "volver":
                zonas.append((accion, rect))
        return zonas

    # Mueve el botón resaltado con las flechas.
    def mover_seleccion(self, tecla):
        self._sincronizar()
        cantidad_botones = len(self.zonas_navegables())
        if cantidad_botones <= 1:
            return
        # Botones y habilidades van en una sola fila: derecha/abajo avanzan y izquierda/arriba retroceden
        if tecla == pygame.K_RIGHT or tecla == pygame.K_DOWN:
            paso = 1
        else:
            paso = -1
        # Con el módulo (%) la selección da la vuelta de un extremo al otro
        self.seleccion = (self.seleccion + paso) % cantidad_botones

    # Devuelve la acción del botón resaltado (la que ejecuta ENTER)
    def accion_seleccionada(self):
        self._sincronizar()
        zonas = self.zonas_navegables()
        if self.seleccion >= 0 and self.seleccion < len(zonas):
            return zonas[self.seleccion][0]
        return None

    # Resalta el botón que está bajo el mouse (si hay uno).
    def seleccionar_en(self, pos_real):
        self._sincronizar()
        pos = pos_virtual(pos_real)
        zonas = self.zonas_navegables()
        for i in range(len(zonas)):
            accion, rect = zonas[i]
            if rect.collidepoint(pos):
                self.seleccion = i

    # Dibuja el botón gris VOLVER de los submenús
    def _dibujar_boton_volver(self, pantalla):
        dibujar_boton_simple(pantalla, RECT_VOLVER, GRIS_OSCURO, "VOLVER", FUENTE)

    # Lista de zonas interactuables. Cada zona es una tupla (acción, rectángulo).
    # La acción es un texto ("luchar", "cambiar", "volver", "menu") o, para habilidades y Pokémon del equipo,
    # otra tupla que dice cuál: ("habilidad", 2) o ("pokemon", 0)
    def zonas_clic(self):
        combate = self.combate
        # Combate terminado: solo queda el botón MENU (en derrota, tras 5 segundos)
        if combate.turno == "fin":
            if self._menu_fin_disponible():
                return [("menu", RECT_MENU_FIN)]
            return []
        # Mientras juega el rival no hay botones
        if combate.turno != "jugador":
            return []
        # Menú principal: LUCHAR y CAMBIAR
        if combate.sub_menu == "principal":
            return [("luchar", RECT_LUCHAR), ("cambiar", RECT_CAMBIAR)]


        # Submenús: una zona por habilidad o por Pokémon del equipo, y al final VOLVER
        zonas = []
        if combate.sub_menu == "luchar":
            usables = combate.indices_usables("jugador")
            for i in range(len(combate.pokemon_jugador.habilidades)):
                if not usables or i in usables:
                    zonas.append((("habilidad", i), rect_habilidad(i)))
        elif combate.sub_menu == "cambiar":
            for i in range(len(combate.equipo_jugador)):
                zonas.append((("pokemon", i), rect_pokemon(i)))
        else:
            return []
        zonas.append(("volver", RECT_VOLVER))
        return zonas

    # Acción del botón que está bajo la posición del mouse, o None.
    def accion_en(self, pos_real):
        pos = pos_virtual(pos_real)
        for accion, rect in self.zonas_clic():
            if rect.collidepoint(pos):
                return accion
        return None

    # Dibuja un frame completo del combate. Orden: fondo y bases, pokémons, efectos, cajas de vida, barra de mensajes y botones
    def dibujar(self, pantalla):
        # Avanza un frame la animación activa y procesa el daño recién ocurrido
        self.gestor.actualizar()
        self._procesar_eventos()
        self._sincronizar()
        self._revisar_entradas()

        self._dibujar_escenario_y_pokemons(pantalla)
        self._dibujar_cajas_de_vida(pantalla)
        self._actualizar_sonido_vida_baja()
        self._dibujar_barra_mensaje(pantalla)
        self._dibujar_menus(pantalla)
        self._dibujar_resaltes(pantalla)
        self._dibujar_overlay_derrota(pantalla)
        self._dibujar_overlay_victoria(pantalla)

    # Fondo, bases, los dos Pokémon, los efectos de las habilidades y el texto de daño
    def _dibujar_escenario_y_pokemons(self, pantalla):
        combate = self.combate

        # Cada sprite se ajusta a su caja: los grandes se reducen y todos apoyan los pies en el círculo (ver ajustar_tamano_pokemon)
        # Se usa el Pokémon mostrado (no el activo del motor) para que el derrotado siga a la vista mientras cae
        mostrado_ia = self._pokemon_mostrado("ia")
        mostrado_jugador = self._pokemon_mostrado("jugador")
        imagen_ia = obtener_pokemon(mostrado_ia.nombre, "frente", TAM_LIENZO_POKEMON["ia"], (200, 50, 50))
        sprite_ia = ajustar_tamano_pokemon(mostrado_ia.nombre, "ia", imagen_ia)
        imagen_jugador = obtener_pokemon(mostrado_jugador.nombre, "espalda", TAM_LIENZO_POKEMON["jugador"], (50, 100, 200))
        sprite_jugador = ajustar_tamano_pokemon(mostrado_jugador.nombre, "jugador", imagen_jugador)

        # Fondo y bases del escenario elegido
        pantalla.blit(obtener_fondo_escenario(self.escenario), (0, 0))
        dibujar_bases(pantalla, self.escenario)

        # Cuánto se mueve cada Pokémon durante la animación (embestida, sacudida...) y su posición final
        desplazamiento_ia = self.gestor.desplazamiento("ia")
        desplazamiento_jugador = self.gestor.desplazamiento("jugador")
        pos_ia = (POS_POKEMON_IA[0] + desplazamiento_ia[0], POS_POKEMON_IA[1] + desplazamiento_ia[1])
        pos_jug = (POS_POKEMON_JUG[0] + desplazamiento_jugador[0], POS_POKEMON_JUG[1] + desplazamiento_jugador[1])
        self._dibujar_pokemon_o_entrada(pantalla, sprite_ia, pos_ia, "ia")
        self._dibujar_pokemon_o_entrada(pantalla, sprite_jugador, pos_jug, "jugador")

        # Efectos de las habilidades (baldosas de stats sobre la silueta y partículas)
        self.gestor.dibujar_sobre_pokemons(pantalla, {"ia": (sprite_ia, pos_ia), "jugador": (sprite_jugador, pos_jug)})
        self.gestor.dibujar(pantalla)
        # Texto de daño sobre cada Pokémon
        self._dibujar_texto_flotante(pantalla, "ia", 1360, 150)
        self._dibujar_texto_flotante(pantalla, "jugador", 500, 470)

    # Cajas de vida: la del rival sin números y la del jugador con ellos (cada una aparece cuando su Pokémon ya salió de la bola)
    def _dibujar_cajas_de_vida(self, pantalla):
        combate = self.combate
        if self._caja_visible("ia"):
            self._dibujar_bandeja_equipo(pantalla, "ia")
            self._dibujar_caja_vida(pantalla, "rival", self._pokemon_mostrado("ia"), False)
        if self._caja_visible("jugador"):
            self._dibujar_bandeja_equipo(pantalla, "jugador")
            self._dibujar_caja_vida(pantalla, "jugador", self._pokemon_mostrado("jugador"), True)

    # Según el menú en el que esté el jugador se dibujan unos botones u otros
    def _dibujar_menus(self, pantalla):
        combate = self.combate
        tema = TEMAS_TIPO_COMBATE.get(combate.pokemon_jugador.tipo, TEMAS_TIPO_COMBATE["Fuego"])
        if combate.turno == "jugador" and combate.sub_menu == "principal" and not self.ocupado():
            self._dibujar_menu_principal(pantalla)
        elif combate.turno == "jugador" and combate.sub_menu == "luchar":
            self._dibujar_menu_habilidades(pantalla, tema)
        elif combate.turno == "jugador" and combate.sub_menu == "cambiar":
            self._dibujar_menu_equipo(pantalla)
        
        elif combate.turno == "fin":
            if not self._es_derrota_jugador() and not self._es_victoria_jugador():
                self._dibujar_boton_menu_final(pantalla)

    # Reproduce en bucle un sonido de alerta mientras al Pokémon del jugador le queda menos del 20 % de vida (no cuenta al terminar el combate)
    def _actualizar_sonido_vida_baja(self):
        combate = self.combate
        vida = combate.pokemon_jugador.hp_actual
        vida_baja = vida > 0 and vida <= combate.pokemon_jugador.hp * 0.2
        if combate.turno != "fin" and vida_baja:
            sonido.loop("efectos/health_low_loop")
        else:
            sonido.parar_loop("efectos/health_low_loop")

    # Dibuja la barra de mensajes (se ve siempre, también al elegir habilidad) y el texto dentro de ella
    def _dibujar_barra_mensaje(self, pantalla):
        combate = self.combate
        barra = obtener_barra_mensaje(BARRA_MSJ_RECT.w, BARRA_MSJ_RECT.h)
        # Dibuja la barra o, si falta la imagen, un rectángulo de respaldo
        if barra:
            pantalla.blit(barra, BARRA_MSJ_RECT.topleft)
        else:   # respaldo si falta assets/ui/barra_mensaje.png
            pygame.draw.rect(pantalla, (20, 20, 30), (96, 796, 1728, 228), border_radius=16)
            pygame.draw.rect(pantalla, NEGRO, (100, 800, 1720, 220), border_radius=14)
            pygame.draw.rect(pantalla, GRIS_CLARO, (110, 810, 1700, 200), border_radius=10)

        # Al elegir habilidad o Pokémon la barra queda sin mensaje
        eligiendo = combate.turno == "jugador" and (combate.sub_menu == "luchar" or combate.sub_menu == "cambiar")
        if eligiendo:
            return
        # Se parte el mensaje en líneas (sin las vacías) y el bloque se centra verticalmente en la barra
        lineas = []
        for linea in separar_texto_en_lineas(combate.mensaje, FUENTE, 1020):
            if linea.strip() != "":
                lineas.append(linea.strip())
        alto_linea = FUENTE.get_linesize()
        y_txt = BARRA_MSJ_RECT.centery - len(lineas) * alto_linea // 2
        for linea in lineas:
            pantalla.blit(FUENTE.render(linea, True, NEGRO), (BARRA_MSJ_RECT.x + 80, y_txt))
            y_txt += alto_linea

    # Menú principal: botones LUCHAR y CAMBIAR/POKÉMON (en 1v1 se llama POKÉMON porque no hay a quién cambiar)
    def _dibujar_menu_principal(self, pantalla):
        dibujar_boton_simple(pantalla, RECT_LUCHAR, ROJO_BOTON, "LUCHAR", FUENTE_GRANDE)
        if self.combate.modo == "3v3":
            etiqueta_cambiar = "CAMBIAR"
        else:
            etiqueta_cambiar = "POKÉMON"
        dibujar_boton_simple(pantalla, RECT_CAMBIAR, VERDE_BOTON, etiqueta_cambiar, FUENTE_GRANDE)

    # Submenú de habilidades: una caja por habilidad, con su nombre, sus PP y su potencia
    def _dibujar_menu_habilidades(self, pantalla, tema):
        pokemon = self.combate.pokemon_jugador
        usables = self.combate.indices_usables("jugador")
        for idx in range(len(pokemon.habilidades)):
            self._dibujar_caja_habilidad(pantalla, pokemon, idx, tema, usables)
        self._dibujar_boton_volver(pantalla)

    # Dibuja la caja de la habilidad número idx del Pokémon
    def _dibujar_caja_habilidad(self, pantalla, pokemon, idx, tema, usables):
        nombre_habilidad, potencia, tipo_habilidad = pokemon.habilidades[idx]
        rect_boton = rect_habilidad(idx)
        caja = obtener_caja_ataque(tipo_habilidad)
        sin_usos = idx not in usables

        # La habilidad que no se puede usar se ve apagada (gris)
        if caja and sin_usos:
            caja = caja.copy()
            caja.fill((90, 90, 90), special_flags=pygame.BLEND_RGB_MULT)
            caja.fill((105, 105, 110), special_flags=pygame.BLEND_RGB_ADD)
        if caja:
            pantalla.blit(caja, rect_boton.topleft)
        else:   # respaldo si falta la imagen
            pygame.draw.rect(pantalla, tema["principal"], rect_boton, border_radius=12)
            pygame.draw.rect(pantalla, NEGRO, rect_boton, 3, border_radius=12)

        # Las medidas con ESCALA_ATAQUE están en píxeles de la imagen original, por eso se multiplican por la escala.
        # La fila del nombre y los PP queda en la mitad de arriba de la caja
        y_fila_nombre = rect_boton.y + int(19 * ESCALA_ATAQUE)

        # PP restantes / máximos: letra pequeña en la esquina superior derecha de la caja (rojo si se agotaron).
        # La fila de abajo ya está ocupada por la etiqueta de tipo y la potencia, y a la derecha del nombre queda hueco
        pp_actual = pokemon.pp[idx]
        pp_max = pokemon.pp_max[idx]
        if pp_actual == 0:
            color_pp = (190, 50, 50)
        else:
            color_pp = (60, 75, 60)
        txt_pp = FUENTE_PP.render(f"{pp_actual}/{pp_max}", True, color_pp)
        borde_der_pp = rect_boton.x + int(PP_BORDE_DER * ESCALA_ATAQUE)
        pantalla.blit(txt_pp, txt_pp.get_rect(midright=(borde_der_pp, y_fila_nombre)))

        # Nombre del ataque. Llega como mucho hasta donde empiezan los PP (si es largo, se reduce)
        if sin_usos:
            color_nombre = (95, 95, 100)
        else:
            color_nombre = NEGRO
        x_nombre = rect_boton.x + int(12 * ESCALA_ATAQUE)
        ancho_disponible = borde_der_pp - txt_pp.get_width() - 8 - x_nombre
        max_ancho = min(int(100 * ESCALA_ATAQUE), ancho_disponible)
        texto_habilidad = reducir_a_ancho(FUENTE_HABILIDAD.render(nombre_habilidad, True, color_nombre), max_ancho)
        pantalla.blit(texto_habilidad, texto_habilidad.get_rect(midleft=(x_nombre, y_fila_nombre)))

        # Potencia (las habilidades de Estado no tienen)
        if potencia > 0:
            texto_potencia = f"Pot. {potencia}"
        else:
            texto_potencia = "Pot. -"
        txt_pot = FUENTE_HABILIDAD.render(texto_potencia, True, (60, 75, 60))
        pos_potencia = (rect_boton.x + int(53 * ESCALA_ATAQUE), rect_boton.y + int(36 * ESCALA_ATAQUE))
        pantalla.blit(txt_pot, txt_pot.get_rect(midleft=pos_potencia))

    # Submenú del equipo: una caja por Pokémon con miniatura, nombre y vida
    def _dibujar_menu_equipo(self, pantalla):
        combate = self.combate
        for idx in range(len(combate.equipo_jugador)):
            self._dibujar_caja_equipo(pantalla, idx)
        self._dibujar_boton_volver(pantalla)

    # Dibuja la caja del Pokémon número idx del equipo (las medidas con ESCALA_EQUIPO están en píxeles de la imagen original)
    def _dibujar_caja_equipo(self, pantalla, idx):
        combate = self.combate
        pokemon_equipo = combate.equipo_jugador[idx]
        rect_boton = rect_pokemon(idx)
        hp_actual = pokemon_equipo.hp_actual
        hp_max = pokemon_equipo.hp
        elegido = (idx == self.seleccion)
        # Se oscurece al Pokémon debilitado o al que ya está combatiendo
        apagado = hp_actual <= 0 or idx == combate.idx_activo_jugador
        caja = obtener_caja_equipo(elegido, apagado)
        if caja:
            pantalla.blit(caja, rect_boton.topleft)
        else:   # respaldo si falta la imagen
            if apagado:
                color_respaldo = GRIS_OSCURO
            else:
                color_respaldo = AZUL_BOTON
            pygame.draw.rect(pantalla, color_respaldo, rect_boton, border_radius=12)
            pygame.draw.rect(pantalla, NEGRO, rect_boton, 3, border_radius=12)

        # Miniatura del Pokémon (arriba a la izquierda)
        lado_miniatura = int(26 * ESCALA_EQUIPO)
        miniatura = obtener_pokemon(pokemon_equipo.nombre, "frente", (lado_miniatura, lado_miniatura), (90, 90, 90))
        if miniatura:
            if hp_actual <= 0:
                miniatura = miniatura.copy()
                miniatura.fill((110, 110, 110, 255), special_flags=pygame.BLEND_RGBA_MULT)
            pantalla.blit(miniatura, (rect_boton.x + int(3 * ESCALA_EQUIPO), rect_boton.y + int(3 * ESCALA_EQUIPO)))

        # Nombre (a la derecha de la miniatura; se reduce si no cabe)
        if elegido:
            color_nombre = (20, 40, 80)
        else:
            color_nombre = BLANCO
        txt_nombre = reducir_a_ancho(FUENTE_CHICA.render(pokemon_equipo.nombre.capitalize(), True, color_nombre), int(44 * ESCALA_EQUIPO))
        pos_nombre = (rect_boton.x + int(31 * ESCALA_EQUIPO), rect_boton.y + int(15 * ESCALA_EQUIPO))
        pantalla.blit(txt_nombre, txt_nombre.get_rect(midleft=pos_nombre))

        # Barra de vida (sobre la pista de la imagen)
        barra_x, barra_y, barra_ancho, barra_alto = BARRA_EQUIPO
        proporcion_vida = max(0.0, min(1.0, hp_actual / hp_max))
        color, brillo = colores_barra_vida(proporcion_vida)
        ancho_relleno = int(barra_ancho * ESCALA_EQUIPO * proporcion_vida)
        if ancho_relleno > 0:
            relleno_x = rect_boton.x + int(barra_x * ESCALA_EQUIPO)
            relleno_y = rect_boton.y + int(barra_y * ESCALA_EQUIPO)
            relleno_alto = int(barra_alto * ESCALA_EQUIPO)
            pygame.draw.rect(pantalla, color, (relleno_x, relleno_y, ancho_relleno, relleno_alto))
            pygame.draw.rect(pantalla, brillo, (relleno_x, relleno_y, ancho_relleno, max(1, relleno_alto // 3)))

        # Vida actual en número, debajo de la barra
        txt_hp = FUENTE_EQUIPO.render(f"{hp_actual} / {hp_max}", True, NEGRO)
        pos_hp = (rect_boton.x + int(74 * ESCALA_EQUIPO), rect_boton.y + int(42 * ESCALA_EQUIPO))
        pantalla.blit(txt_hp, txt_hp.get_rect(midright=pos_hp))

    # Fin del combate: botón para volver al menú
    def _dibujar_boton_menu_final(self, pantalla):
        dibujar_boton_simple(pantalla, RECT_MENU_FIN, AZUL_BOTON, "MENU", FUENTE)

    # Borde en el botón seleccionado (con flechas o con el mouse) y en VOLVER cuando el mouse está encima
    def _dibujar_resaltes(self, pantalla):
        combate = self.combate
        zonas = self.zonas_navegables()
        if self.seleccion >= 0 and self.seleccion < len(zonas) and not self.ocupado():
            # En el cambio de Pokémon la propia caja seleccionada ya marca la selección, así que no se dibuja el borde
            en_cambio = combate.turno == "jugador" and combate.sub_menu == "cambiar"
            overlay_fin = combate.turno == "fin" and (self._es_derrota_jugador() or self._es_victoria_jugador())
            if not en_cambio and not overlay_fin:
                dibujar_resalte(pantalla, zonas[self.seleccion][1])
        # VOLVER no se navega con flechas: solo se resalta cuando el mouse está encima
        pos_mouse = pos_virtual(pygame.mouse.get_pos())
        for accion, rect in self.zonas_clic():
            if accion == "volver" and rect.collidepoint(pos_mouse):
                dibujar_resalte(pantalla, rect)



    def _dibujar_overlay_derrota(self, pantalla):
        if not self._es_derrota_jugador():
            self._inicio_anim_derrota = None
            return

        ahora = pygame.time.get_ticks()
        if self._inicio_anim_derrota is None:
            self._inicio_anim_derrota = ahora

        elapsed_ms = ahora - self._inicio_anim_derrota
        t_seg = elapsed_ms / 1000.0

        # Oscurecimiento progresivo hasta alpha 175 en ~0.45 s
        alfa_velo = min(175, int(175 * min(1.0, elapsed_ms / 450.0)))
        velo = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        velo.fill((0, 0, 0, alfa_velo))
        pantalla.blit(velo, (0, 0))

        # Preparar cada letra de "DERROTA" para poder balancearla individualmente
        texto = "DERROTA"
        ancho_objetivo = int(pantalla.get_width() * 0.85)
        fuente_base = pygame.font.Font(RUTA_FUENTE, 180)
        muestra_completa = fuente_base.render(texto, True, (220, 35, 35))
        escala_x = ancho_objetivo / max(1, muestra_completa.get_width())
        alto_objetivo = int(muestra_completa.get_height() * escala_x)
        tam_fuente_ajustado = max(24, int(180 * escala_x))
        fuente_derrota = pygame.font.Font(RUTA_FUENTE, tam_fuente_ajustado)

        letras_surf = []
        sombras_surf = []
        ancho_total_letras = 0
        for ch in texto:
            s_rojo = fuente_derrota.render(ch, True, (220, 35, 35))
            s_sombra = fuente_derrota.render(ch, True, (40, 0, 0))
            letras_surf.append(s_rojo)
            sombras_surf.append(s_sombra)
            ancho_total_letras += s_rojo.get_width()

        # Caída desde arriba del todo hasta el centro en 0.65 s con aceleración suave
        duracion_caida_s = 0.65
        progreso_caida = min(1.0, t_seg / duracion_caida_s)
        ease_caida = progreso_caida ** 2

        centro_x = pantalla.get_width() // 2
        y_inicial = -alto_objetivo - 40
        y_final = pantalla.get_height() // 2 - alto_objetivo // 2
        y_actual = int(y_inicial + (y_final - y_inicial) * ease_caida)

        # Balanceo lateral suave de cada letra (empieza con sutileza y se estabiliza en un vaivén constante)
        intensidad_balanceo = min(1.0, t_seg / 0.8)
        amplitud_x = 10.0 * intensidad_balanceo
        frecuencia = 3.2

        x_cursor = centro_x - ancho_total_letras // 2
        for i, (s_rojo, s_sombra) in enumerate(zip(letras_surf, sombras_surf)):
            fase = t_seg * frecuencia + i * 0.55
            desplazamiento_x = math.sin(fase) * amplitud_x
            desplazamiento_y = math.cos(fase * 2.0) * (2.5 * intensidad_balanceo)

            pos_x = int(x_cursor + desplazamiento_x)
            pos_y = int(y_actual + desplazamiento_y)

            pantalla.blit(s_sombra, (pos_x + 6, pos_y + 6))
            pantalla.blit(s_rojo, (pos_x, pos_y))
            x_cursor += s_rojo.get_width()

        if self._menu_fin_disponible():
            self._dibujar_boton_menu_final(pantalla)
            zonas = self.zonas_navegables()
            if self.seleccion == 0 and len(zonas) == 1 and zonas[0][0] == "menu":
                dibujar_resalte(pantalla, zonas[0][1])

    def _es_victoria_jugador(self):
        combate = self.combate
        if combate.turno != "fin" or self.ocupado() or self._es_derrota_jugador():
            return False
        if hasattr(combate, "equipo_ia") and combate.equipo_ia:
            if all(p.esta_debilitado() for p in combate.equipo_ia):
                return True
        if getattr(combate, "ganador", None) in ("jugador", "usuario", "humano"):
            return True
        return False
    
    def _dibujar_overlay_victoria(self, pantalla):
        if not self._es_victoria_jugador():
            self._inicio_anim_victoria = None
            return

        ahora = pygame.time.get_ticks()
        if self._inicio_anim_victoria is None:
            self._inicio_anim_victoria = ahora

        elapsed_ms = ahora - self._inicio_anim_victoria
        t_seg = elapsed_ms / 1000.0

        # Oscurecimiento progresivo hasta alpha 175 en ~0.45 s
        alfa_velo = min(175, int(175 * min(1.0, elapsed_ms / 450.0)))
        velo = pygame.Surface(pantalla.get_size(), pygame.SRCALPHA)
        velo.fill((0, 0, 0, alfa_velo))
        pantalla.blit(velo, (0, 0))

        # Preparar cada letra de "VICTORIA" para poder balancearla individualmente
        texto = "VICTORIA"
        ancho_objetivo = int(pantalla.get_width() * 0.85)
        fuente_base = pygame.font.Font(RUTA_FUENTE, 180)
        muestra_completa = fuente_base.render(texto, True, (245, 200, 45))
        escala_x = ancho_objetivo / max(1, muestra_completa.get_width())
        alto_objetivo = int(muestra_completa.get_height() * escala_x)
        tam_fuente_ajustado = max(24, int(180 * escala_x))
        fuente_victoria = pygame.font.Font(RUTA_FUENTE, tam_fuente_ajustado)

        letras_surf = []
        sombras_surf = []
        ancho_total_letras = 0
        for ch in texto:
            s_dorado = fuente_victoria.render(ch, True, (245, 200, 45))
            s_sombra = fuente_victoria.render(ch, True, (50, 35, 0))
            letras_surf.append(s_dorado)
            sombras_surf.append(s_sombra)
            ancho_total_letras += s_dorado.get_width()

        # Caída desde arriba del todo hasta el centro en 0.65 s
        duracion_caida_s = 0.65
        progreso_caida = min(1.0, t_seg / duracion_caida_s)
        ease_caida = progreso_caida ** 2

        centro_x = pantalla.get_width() // 2
        y_inicial = -alto_objetivo - 40
        y_final = pantalla.get_height() // 2 - alto_objetivo // 2
        y_actual = int(y_inicial + (y_final - y_inicial) * ease_caida)

        # Balanceo lateral suave de cada letra
        intensidad_balanceo = min(1.0, t_seg / 0.8)
        amplitud_x = 10.0 * intensidad_balanceo
        frecuencia = 3.2

        x_cursor = centro_x - ancho_total_letras // 2
        for i, (s_dorado, s_sombra) in enumerate(zip(letras_surf, sombras_surf)):
            fase = t_seg * frecuencia + i * 0.55
            desplazamiento_x = math.sin(fase) * amplitud_x
            desplazamiento_y = math.cos(fase * 2.0) * (2.5 * intensidad_balanceo)

            pos_x = int(x_cursor + desplazamiento_x)
            pos_y = int(y_actual + desplazamiento_y)

            pantalla.blit(s_sombra, (pos_x + 6, pos_y + 6))
            pantalla.blit(s_dorado, (pos_x, pos_y))
            x_cursor += s_dorado.get_width()

        if self._menu_fin_disponible():
            self._dibujar_boton_menu_final(pantalla)
            zonas = self.zonas_navegables()
            if self.seleccion == 0 and len(zonas) == 1 and zonas[0][0] == "menu":
                dibujar_resalte(pantalla, zonas[0][1])