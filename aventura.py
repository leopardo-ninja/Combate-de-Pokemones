# ----------------- MODO AVENTURA (POKÉMON UMA EDITION) -----------------
# Escenas del modo aventura: elegir entrenador, exploración exterior (96×72) e interiores
# caminables (Laboratorio UMA, Farmatodo, Excelsior Gama y Gimnasio UMA), elección del
# Pokémon inicial sobre la mesa del Prof. Ávila, Bicicleta (tecla B), Following Pokémon
# estilo HGSS, captura de salvajes, Mochila, NPCs/entrenadores de ruta e Historia.

import os
import random
import pygame

import mapa
import interiores
import historia
import sonido
import progreso_pokemon as pp
from mapa import TILE
from config import (
    ANCHO_VIRTUAL, ALTO_VIRTUAL, BLANCO, NEGRO, GRIS_CLARO, GRIS_OSCURO, AZUL_DS, AZUL_OSCURO,
    VERDE_BOTON, AMARILLO_ALERTA, ROJO_ALERTA, BORDE_CAJA, FUENTE, FUENTE_CHICA, FUENTE_GRANDE,
)
from entrenadores import (
    ENTRENADORES, ORDEN_ENTRENADORES,
    crear_sprites, crear_busto, crear_sprites_npc, crear_sprites_overworld_pokemon,
)
from pokemons import CATALOGO_POKEMONS
from ui.utilidades import pos_virtual, separar_texto_en_lineas
from ui.recursos import obtener_pokemon

CARPETA_OBJETOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "objetos")
_CACHE_ICONOS_OBJ = {}

AMARILLO_SEL = (255, 230, 50)

DINERO_INICIAL = 600
VELOCIDAD_CAMINAR = 4      # 16 frames por casilla
VELOCIDAD_CORRER = 8       # 8 frames por casilla
VELOCIDAD_BICI = 12        # rápido estilo Bicicleta Pokémon
CICLO_CAMINAR = (0, 1, 0, 2)

LIDER_GIMNASIO = "Líder Añil"
EQUIPO_LIDER = ["electabuzz", "magmar", "staryu"]
NIVEL_LIDER = 15
PREMIO_GIMNASIO = 1200
PREMIO_REVANCHA = 400

ARTICULOS_FARMATODO = [
    ("Poké Ball", "pokeball", 200, "Atrapa Pokémon salvajes en combate para llenar tu equipo (máx. 3)."),
    ("Super Ball", "superball", 500, "Mayor probabilidad de captura que una Poké Ball estándar."),
    ("Poción", "pocion", 250, "Restaura 50 HP a un Pokémon. Úsala en combate o desde la Mochila."),
    ("Superpoción", "superpocion", 500, "Restaura 120 HP a un Pokémon herido. Ideal para rutas difíciles."),
    ("Vitamina XP", "vitamina_xp", 800, "Sube 1 nivel completo al Pokémon elegido desde la Mochila (puede activar evolución)."),
    ("Repelente", "repelente", 350, "Ahuyenta Pokémon salvajes durante 60 pasos."),
    ("Salir", None, 0, "Terminar compras y volver al pasillo de Farmatodo."),
]

OBJETOS_MOCHILA = [
    ("pocion", "Poción (+50 HP)"),
    ("superpocion", "Superpoción (+120 HP)"),
    ("vitamina_xp", "Vitamina XP (+1 Nivel)"),
    ("repelente", "Repelente (60 pasos)"),
]

DIRECCIONES = {
    pygame.K_UP: ("arriba", 0, -1), pygame.K_w: ("arriba", 0, -1),
    pygame.K_DOWN: ("abajo", 0, 1), pygame.K_s: ("abajo", 0, 1),
    pygame.K_LEFT: ("izquierda", -1, 0), pygame.K_a: ("izquierda", -1, 0),
    pygame.K_RIGHT: ("derecha", 1, 0), pygame.K_d: ("derecha", 1, 0),
}
VECTOR_DIR = {"arriba": (0, -1), "abajo": (0, 1), "izquierda": (-1, 0), "derecha": (1, 0)}
DIR_OPUESTA = {"arriba": "abajo", "abajo": "arriba", "izquierda": "derecha", "derecha": "izquierda"}


def dibujar_panel(pantalla, rect, color=GRIS_CLARO, borde=BORDE_CAJA):
    pygame.draw.rect(pantalla, (20, 20, 30), rect.inflate(8, 8), border_radius=16)
    pygame.draw.rect(pantalla, color, rect, border_radius=12)
    pygame.draw.rect(pantalla, borde, rect, 3, border_radius=12)


def dibujar_barra_hp(pantalla, x, y, ancho, hp, hp_max, alto=14):
    proporcion = max(0.0, min(1.0, hp / hp_max)) if hp_max else 0
    color = VERDE_BOTON
    if proporcion <= 0.5:
        color = AMARILLO_ALERTA
    if proporcion <= 0.2:
        color = ROJO_ALERTA
    pygame.draw.rect(pantalla, GRIS_OSCURO, (x, y, ancho, alto), border_radius=5)
    pygame.draw.rect(pantalla, color, (x, y, max(0, int(ancho * proporcion)), alto), border_radius=5)


def dibujar_barra_xp(pantalla, x, y, ancho, xp_actual, xp_meta):
    proporcion = max(0.0, min(1.0, xp_actual / xp_meta)) if xp_meta else 0
    pygame.draw.rect(pantalla, (195, 205, 225), (x, y, ancho, 7), border_radius=3)
    if proporcion > 0:
        pygame.draw.rect(pantalla, (50, 145, 235), (x, y, max(2, int(ancho * proporcion)), 7), border_radius=3)


# ----------------- Pokémon acompañante (Following Pokémon estilo HGSS) -----------------
class SeguidorPokemon:
    def __init__(self, jugador):
        self.jugador = jugador
        self.x, self.y = jugador.x, jugador.y
        self.destino = (self.x, self.y)
        self.direccion = "arriba"
        self.moviendo = False

    def sincronizar_teletransporte(self):
        j = self.jugador
        self.x, self.y = j.x, j.y
        self.destino = (j.x, j.y)
        self.direccion = j.direccion
        self.moviendo = False

    def al_iniciar_paso_jugador(self, origen_jugador):
        if (self.x, self.y) == origen_jugador:
            self.moviendo = False
            self.destino = origen_jugador
            return
        self.destino = origen_jugador
        dx = origen_jugador[0] - self.x
        dy = origen_jugador[1] - self.y
        if dx > 0:
            self.direccion = "derecha"
        elif dx < 0:
            self.direccion = "izquierda"
        elif dy > 0:
            self.direccion = "abajo"
        elif dy < 0:
            self.direccion = "arriba"
        self.moviendo = True

    def al_completar_paso_jugador(self):
        if self.moviendo:
            self.x, self.y = self.destino
            self.moviendo = False

    def posicion_px(self):
        px, py = self.x * TILE, self.y * TILE
        if self.moviendo and self.jugador.moviendo:
            frac = min(1.0, self.jugador.progreso / TILE)
            dx = self.destino[0] - self.x
            dy = self.destino[1] - self.y
            px += dx * frac * TILE
            py += dy * frac * TILE
        return px, py

    def casilla_actual(self):
        if self.moviendo and self.jugador.moviendo and self.jugador.progreso >= TILE // 2:
            return self.destino
        return (self.x, self.y)


# ----------------- Jugador -----------------
class Jugador:
    def __init__(self, entrenador, equipo=None):
        pp.asegurar_evoluciones_en_catalogo()
        self.entrenador = entrenador
        self.equipo = list(equipo) if equipo else []
        self.niveles = {pp.obtener_especie(p): pp.NIVEL_INICIAL_AVENTURA for p in self.equipo}
        self.xp = {pp.obtener_especie(p): 0 for p in self.equipo}
        self.hp = {pp.obtener_especie(p): self.hp_max_de(p) for p in self.equipo}
        self.dinero = DINERO_INICIAL
        self.mochila = {
            "pokeball": 0,
            "superball": 0,
            "pocion": 2,
            "superpocion": 0,
            "vitamina_xp": 0,
            "repelente": 0,
        }
        self.pasos_repelente = 0
        self.medallas = 0
        self.vencidos = set()
        self.tiene_bici = False
        self.en_bici = False

        self.x, self.y = mapa.INICIO
        self.ultimo_gama = (59, 36)
        self.direccion = "arriba"
        self.moviendo = False
        self.progreso = 0
        self.destino = (self.x, self.y)
        self.distancia_paso = 0

        self.seguidor = SeguidorPokemon(self)

    @property
    def nombre(self):
        return ENTRENADORES[self.entrenador]["nombre"]

    def agregar_pokemon(self, especie, nivel=pp.NIVEL_INICIAL_AVENTURA, hp_actual=None):
        esp = pp.obtener_especie(especie)
        if len(self.equipo) >= 3 or esp in [pp.obtener_especie(p) for p in self.equipo]:
            return False
        self.equipo.append(esp)
        self.niveles[esp] = nivel
        self.xp[esp] = 0
        hp_max = pp.stats_en_nivel(esp, nivel)["hp"]
        self.hp[esp] = hp_max if hp_actual is None else max(1, min(hp_max, hp_actual))
        if len(self.equipo) == 1:
            self.seguidor.sincronizar_teletransporte()
        return True

    def stats_de(self, pokemon):
        especie = pp.obtener_especie(pokemon)
        nivel = pp.obtener_nivel(pokemon, self)
        return pp.stats_en_nivel(especie, nivel)

    def hp_max_de(self, pokemon):
        return self.stats_de(pokemon)["hp"]

    def pokemon_lider(self):
        for p in self.equipo:
            esp = pp.obtener_especie(p)
            if self.hp.get(esp, 0) > 0:
                return esp
        return pp.obtener_especie(self.equipo[0]) if self.equipo else None

    def curar_equipo(self):
        for p in self.equipo:
            esp = pp.obtener_especie(p)
            self.hp[esp] = self.hp_max_de(p)

    def equipo_debilitado(self):
        if not self.equipo:
            return True
        return all(self.hp.get(pp.obtener_especie(p), 0) <= 0 for p in self.equipo)

    def volver_al_gama(self):
        self.x, self.y = self.ultimo_gama
        self.destino = (self.x, self.y)
        self.moviendo = False
        self.progreso = 0
        self.en_bici = False
        self.direccion = "abajo"
        self.seguidor.sincronizar_teletransporte()

    def posicion_px(self):
        px, py = self.x * TILE, self.y * TILE
        if self.moviendo:
            dx, dy = self.destino[0] - self.x, self.destino[1] - self.y
            px += dx * self.progreso
            py += dy * self.progreso
        return px, py

    def frame_actual(self):
        if not self.moviendo:
            return 0
        fase = (self.distancia_paso // (TILE // 2)) % len(CICLO_CAMINAR)
        return CICLO_CAMINAR[fase]

    def casilla_de_los_pies(self):
        if self.moviendo and self.progreso >= TILE // 2:
            return self.destino
        return (self.x, self.y)


# ----------------- Elegir entrenador -----------------
class EscenaElegirEntrenador:
    def __init__(self):
        self.indice = 0
        self.peticion = None
        self.tarjetas = [pygame.Rect(150 + i * 560, 200, 500, 680) for i in range(len(ORDEN_ENTRENADORES))]

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_RIGHT, pygame.K_d):
                self.indice = (self.indice + 1) % len(ORDEN_ENTRENADORES)
            elif evento.key in (pygame.K_LEFT, pygame.K_a):
                self.indice = (self.indice - 1) % len(ORDEN_ENTRENADORES)
            elif evento.key == pygame.K_RETURN:
                self.peticion = ("elegido", ORDEN_ENTRENADORES[self.indice])
            elif evento.key == pygame.K_ESCAPE:
                self.peticion = ("menu",)
        elif evento.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.tarjetas):
                if r.collidepoint(pos_virtual(evento.pos)):
                    self.indice = i
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                for i, r in enumerate(self.tarjetas):
                    if r.collidepoint(pos_virtual(evento.pos)):
                        self.peticion = ("elegido", ORDEN_ENTRENADORES[i])
            elif evento.button == 3:
                self.peticion = ("menu",)

    def dibujar(self, pantalla):
        pantalla.fill((20, 35, 60))
        titulo = FUENTE_GRANDE.render("ELIGE A TU ENTRENADOR", True, BLANCO)
        pantalla.blit(titulo, titulo.get_rect(center=(ANCHO_VIRTUAL // 2, 110)))

        animacion = (pygame.time.get_ticks() // 210) % 4
        for i, (nombre, r) in enumerate(zip(ORDEN_ENTRENADORES, self.tarjetas)):
            elegido = i == self.indice
            fondo = (45, 70, 120) if elegido else (35, 45, 70)
            pygame.draw.rect(pantalla, fondo, r, border_radius=20)
            pygame.draw.rect(pantalla, AMARILLO_SEL if elegido else (80, 100, 140), r, 6 if elegido else 3, border_radius=20)

            ventana = pygame.Rect(r.x + 26, r.y + 22, 448, 448)
            for k in range(0, 448, 8):
                tono = 70 + k // 8 if elegido else 50 + k // 10
                pygame.draw.rect(pantalla, (tono // 2, tono // 2 + 20, tono + 40), (ventana.x, ventana.y + k, 448, 8))
            pantalla.blit(crear_busto(nombre, 448), ventana)
            pygame.draw.rect(pantalla, AMARILLO_SEL if elegido else (80, 100, 140), ventana, 4)

            datos = ENTRENADORES[nombre]
            txt_nombre = FUENTE_GRANDE.render(datos["nombre"].upper(), True, AMARILLO_SEL if elegido else BLANCO)
            pantalla.blit(txt_nombre, txt_nombre.get_rect(center=(r.centerx, r.y + 500)))
            txt_frase = FUENTE_CHICA.render(datos["frase"], True, (200, 215, 240))
            pantalla.blit(txt_frase, txt_frase.get_rect(center=(r.centerx, r.y + 540)))

            sprites = crear_sprites(nombre, 96)
            frame = CICLO_CAMINAR[animacion] if elegido else 0
            for j, d in enumerate(("abajo", "izquierda", "arriba", "derecha")):
                pantalla.blit(sprites[d][frame], (r.centerx - 152 + j * 80, r.y + 570))

        ayuda = FUENTE_CHICA.render("Flechas IZQ/DER: cambiar  |  ENTER o clic: elegir  |  ESC: volver", True, (180, 195, 220))
        pantalla.blit(ayuda, ayuda.get_rect(center=(ANCHO_VIRTUAL // 2, 960)))


# ----------------- Mapa (exterior 96×72 + 4 interiores caminables) -----------------
class EscenaMapa:
    def __init__(self, jugador, mapa_inicial="lab_uma"):
        self.jugador = jugador
        self.historia = historia.GestorHistoria()
        self.mapa_actual = "exterior"
        self.npcs_por_mapa = {
            "exterior": [dict(n) for n in mapa.NPCS_INICIALES],
            **{k: [dict(n) for n in v["npcs"]] for k, v in interiores.INTERIORES.items()},
        }
        self.peticion = None
        self.sub = None              # None, "farmatodo", "gama", "mochila" o "elegir_inicial"
        self.dialogo = None          # (texto, accion_al_aceptar o None, se_puede_cancelar)
        self._dialogo_ref = None
        self.dialogo_chars = 0.0
        self.transicion = 0
        self.fade_warp = 0
        self.puerta_anim = None      # (tipo_edificio, (px, py), frame_actual, destino_interior)
        self.efectos_hierba = []     # [(x, y, frame_float), ...]
        self.combate_pendiente = None
        self.info_combate_activo = None
        self.alerta_npc = None
        self.evoluciones_pendientes = []
        self.inicial_preview = None

        # Estado Farmatodo
        self.sel_tienda = 0
        self.msg_tienda = "Farmacéutica de Farmatodo: ¡Bienvenido! ¿Qué deseas llevar?"
        self.rects_tienda = [pygame.Rect(340, 225 + i * 88, 740, 76) for i in range(len(ARTICULOS_FARMATODO))]
        self.rect_cerrar_tienda = pygame.Rect(1490, 114, 126, 52)
        self.rect_btn_comprar = pygame.Rect(1140, 610, 430, 62)

        # Estado Excelsior Gama
        self.gama_anim = 0
        self.msg_gama = "Enfermera Gama: ¡Hola! ¿Quieres curar gratis a todo tu equipo Pokémon?"
        self.rect_btn_gama = pygame.Rect(340 + 1240 // 2 - 220, 170 + 720 - 95, 440, 62)
        self.rect_cerrar_gama = pygame.Rect(1430, 188, 126, 52)

        # Estado Mochila (flujo guiado en 2 pasos: 1 = elegir objeto, 2 = elegir Pokémon)
        self.paso_mochila = 1
        self.sel_objeto = 0
        self.sel_mochila = 0
        self.msg_mochila = "Paso 1: Elige un objeto con ARR/ABA o haciendo clic."
        self.rects_objetos = [pygame.Rect(240, 270 + i * 105, 560, 86) for i in range(len(OBJETOS_MOCHILA))]
        self.rect_cerrar_mochila = pygame.Rect(1590, 128, 126, 52)
        self.rects_mochila = []
        self._actualizar_rects_mochila()

        self._hierba_delante = {}
        mapa.superficie_mapa()

        if mapa_inicial != "exterior":
            self.ir_a_interior(mapa_inicial, con_fade=False)
            if not jugador.equipo:
                self.dialogo = (historia.TEXTO_INTRO_LAB.format(nombre=jugador.nombre), None, False)

    @property
    def npcs(self):
        return self.npcs_por_mapa[self.mapa_actual]

    def _actualizar_rects_mochila(self):
        self.rects_mochila = [pygame.Rect(880, 270 + i * 165, 800, 145) for i in range(len(self.jugador.equipo))]

    # ---------- Warps entre exterior e interiores ----------
    def ir_a_interior(self, interior_id, con_fade=True):
        datos = interiores.INTERIORES[interior_id]
        j = self.jugador
        self.mapa_actual = interior_id
        j.en_bici = False
        j.x, j.y = datos["entrada"]
        j.destino = (j.x, j.y)
        j.moviendo = False
        j.progreso = 0
        j.direccion = "arriba"
        j.seguidor.sincronizar_teletransporte()
        if con_fade:
            self.fade_warp = 18

    def salir_al_exterior(self):
        if self.mapa_actual == "exterior":
            return
        datos = interiores.INTERIORES[self.mapa_actual]
        j = self.jugador
        self.mapa_actual = "exterior"
        j.x, j.y = datos["salida_exterior"]
        j.destino = (j.x, j.y)
        j.moviendo = False
        j.progreso = 0
        j.direccion = datos.get("dir_salida", "abajo")
        j.seguidor.sincronizar_teletransporte()
        self.fade_warp = 18

    # ---------- Colisiones y NPCs ----------
    def npc_en(self, x, y):
        for n in self.npcs:
            if n["x"] == x and n["y"] == y:
                return n
        return None

    def _es_solido_actual(self, x, y):
        if self.mapa_actual == "exterior":
            return mapa.es_solido(x, y)
        return interiores.es_solido_interior(self.mapa_actual, x, y)

    def _bloqueado(self, x, y):
        if self._es_solido_actual(x, y):
            return True
        return self.npc_en(x, y) is not None

    # ---------- Eventos ----------
    def manejar_evento(self, evento):
        if self.transicion > 0 or self.alerta_npc is not None or self.fade_warp > 0 or self.puerta_anim is not None:
            return
        if self.dialogo is not None:
            self._evento_dialogo(evento)
        elif self.sub == "elegir_inicial":
            self._evento_elegir_inicial(evento)
        elif self.sub == "farmatodo":
            self._evento_farmatodo(evento)
        elif self.sub == "gama":
            self._evento_gama(evento)
        elif self.sub == "mochila":
            self._evento_mochila(evento)
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_m:
                self.abrir_mochila()
            elif evento.key == pygame.K_b:
                self.alternar_bicicleta()
            elif evento.key in (pygame.K_e, pygame.K_RETURN, pygame.K_SPACE):
                self.interactuar_frente()
            elif evento.key == pygame.K_ESCAPE:
                self.dialogo = (
                    "¿Volver al menú principal? Se perderá el progreso actual de la aventura.",
                    lambda: setattr(self, "peticion", ("menu",)),
                    True,
                )

    def alternar_bicicleta(self):
        j = self.jugador
        if not j.tiene_bici:
            self.dialogo = ("Aún no tienes la Bicicleta UMA. Completa tu primer combate en el Laboratorio UMA.", None, True)
            return
        if self.mapa_actual != "exterior":
            self.dialogo = ("Prof. Ávila (por radio): ¡Recuerda que cada cosa tiene su momento! No uses la bici adentro.", None, True)
            return
        j.en_bici = not j.en_bici

    def _evento_dialogo(self, evento):
        texto, accion, cancelable = self.dialogo
        aceptar = (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e)) or \
                  (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1)
        cancelar = (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE) or \
                   (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 3)
        if (aceptar or cancelar) and self.dialogo_chars < len(texto):
            # Primer toque mientras se escribe: completa el texto al instante
            self.dialogo_chars = float(len(texto))
            return
        if aceptar:
            sonido.efecto("interfaz/select_1", 0.5)
            self.dialogo = None
            if accion:
                accion()
            else:
                self._despachar_evolucion_pendiente()
        elif cancelar:
            sonido.efecto("interfaz/select_1", 0.4)
            self.dialogo = None
            if not cancelable and accion:
                accion()
            else:
                self._despachar_evolucion_pendiente()

    def _evento_elegir_inicial(self, evento):
        aceptar = (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e)) or \
                  (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1)
        cancelar = (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE) or \
                   (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 3)
        if aceptar and self.inicial_preview:
            esp = self.inicial_preview
            self.inicial_preview = None
            self.sub = None
            self.jugador.agregar_pokemon(esp, pp.NIVEL_INICIAL_AVENTURA)
            self._actualizar_rects_mochila()
            msg = self.historia.al_elegir_inicial(esp)
            self.dialogo = (msg, None, False)
        elif cancelar:
            self.inicial_preview = None
            self.sub = None

    def _evento_farmatodo(self, evento):
        n = len(ARTICULOS_FARMATODO)
        if evento.type == pygame.KEYDOWN:
            if evento.key in (pygame.K_DOWN, pygame.K_s):
                self.sel_tienda = (self.sel_tienda + 1) % n
            elif evento.key in (pygame.K_UP, pygame.K_w):
                self.sel_tienda = (self.sel_tienda - 1) % n
            elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.comprar_farmatodo(self.sel_tienda)
            elif evento.key == pygame.K_ESCAPE:
                self.sub = None
        elif evento.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects_tienda):
                if r.collidepoint(pos_virtual(evento.pos)):
                    self.sel_tienda = i
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                pv = pos_virtual(evento.pos)
                if self.rect_cerrar_tienda.collidepoint(pv):
                    self.sub = None
                    return
                if self.rect_btn_comprar.collidepoint(pv):
                    self.comprar_farmatodo(self.sel_tienda)
                    return
                for i, r in enumerate(self.rects_tienda):
                    if r.collidepoint(pv):
                        self.sel_tienda = i
                        self.comprar_farmatodo(i)
            elif evento.button == 3:
                self.sub = None

    def _evento_gama(self, evento):
        if self.gama_anim > 0:
            return
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and self.rect_cerrar_gama.collidepoint(pos_virtual(evento.pos)):
            self.sub = None
            return
        aceptar = (evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_e)) or \
                  (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and self.rect_btn_gama.collidepoint(pos_virtual(evento.pos)))
        salir = (evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE) or \
                (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 3)
        if aceptar:
            self.curar_en_gama()
        elif salir:
            self.sub = None

    def _evento_mochila(self, evento):
        n_eq = len(self.jugador.equipo)
        n_obj = len(OBJETOS_MOCHILA)
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_m:
                self.sub = None
            elif evento.key == pygame.K_ESCAPE:
                if self.paso_mochila == 2:
                    self.paso_mochila = 1
                    self.msg_mochila = "Paso 1: Elige un objeto con ARR/ABA o haciendo clic."
                else:
                    self.sub = None
            elif self.paso_mochila == 1:
                if evento.key in (pygame.K_DOWN, pygame.K_s):
                    self.sel_objeto = (self.sel_objeto + 1) % n_obj
                elif evento.key in (pygame.K_UP, pygame.K_w):
                    self.sel_objeto = (self.sel_objeto - 1) % n_obj
                elif evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT, pygame.K_d):
                    clave = OBJETOS_MOCHILA[self.sel_objeto][0]
                    if clave == "repelente":
                        self.usar_objeto_mochila(self.sel_objeto, 0)
                    elif self.jugador.mochila.get(clave, 0) <= 0:
                        self.msg_mochila = f"No te queda {OBJETOS_MOCHILA[self.sel_objeto][1]}. Cómpralo en Farmatodo."
                    elif n_eq == 0:
                        self.msg_mochila = "Aún no tienes Pokémon en tu equipo."
                    else:
                        self.paso_mochila = 2
                        self.msg_mochila = "Paso 2: Elige a qué Pokémon aplicárselo (ARR/ABA + ENTER o clic)."
            else:  # paso 2: elegir Pokémon
                if n_eq > 0 and evento.key in (pygame.K_DOWN, pygame.K_s):
                    self.sel_mochila = (self.sel_mochila + 1) % n_eq
                elif n_eq > 0 and evento.key in (pygame.K_UP, pygame.K_w):
                    self.sel_mochila = (self.sel_mochila - 1) % n_eq
                elif evento.key in (pygame.K_LEFT, pygame.K_a):
                    self.paso_mochila = 1
                    self.msg_mochila = "Paso 1: Elige un objeto con ARR/ABA o haciendo clic."
                elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.usar_objeto_mochila(self.sel_objeto, self.sel_mochila)
                    self.paso_mochila = 1
        elif evento.type == pygame.MOUSEMOTION:
            pv = pos_virtual(evento.pos)
            for i, r in enumerate(self.rects_objetos):
                if r.collidepoint(pv):
                    self.sel_objeto = i
            for i, r in enumerate(self.rects_mochila):
                if r.collidepoint(pv):
                    self.sel_mochila = i
        elif evento.type == pygame.MOUSEBUTTONDOWN:
            if evento.button == 1:
                pv = pos_virtual(evento.pos)
                if self.rect_cerrar_mochila.collidepoint(pv):
                    self.sub = None
                    return
                for i, r in enumerate(self.rects_objetos):
                    if r.collidepoint(pv):
                        self.sel_objeto = i
                        if OBJETOS_MOCHILA[i][0] == "repelente":
                            self.usar_objeto_mochila(i, 0)
                        else:
                            self.paso_mochila = 2
                            self.msg_mochila = "Paso 2: Ahora haz clic en el Pokémon al que quieres dárselo."
                        return
                for i, r in enumerate(self.rects_mochila):
                    if r.collidepoint(pv):
                        self.sel_mochila = i
                        self.usar_objeto_mochila(self.sel_objeto, i)
                        self.paso_mochila = 1
                        return
            elif evento.button == 3:
                if self.paso_mochila == 2:
                    self.paso_mochila = 1
                else:
                    self.sub = None

    # ---------- Interacción con NPCs, Mostradores, Mesa de Iniciales, Carteles y Seguidor ----------
    def interactuar_frente(self):
        j = self.jugador
        dx, dy = VECTOR_DIR[j.direccion]
        fx, fy = j.x + dx, j.y + dy

        # 1. En el Laboratorio UMA: ¿estamos frente a una Poké Ball de la mesa?
        if self.mapa_actual == "lab_uma":
            iniciales = interiores.INTERIORES["lab_uma"]["iniciales_mesa"]
            if (fx, fy) in iniciales:
                if self.historia.inicial_elegido is None:
                    self.inicial_preview = iniciales[(fx, fy)]
                    self.sub = "elegir_inicial"
                else:
                    self.dialogo = ("Ya elegiste a tu compañero inicial. ¡Cuídalo mucho en tu aventura!", None, True)
                return

        # 2. ¿Hay un NPC directamente enfrente?
        npc = self.npc_en(fx, fy)
        # 3. En interiores: si miramos a un mostrador 'M', hablamos con quien atiende detrás
        if npc is None and self.mapa_actual != "exterior" and interiores.letra_interior(self.mapa_actual, fx, fy) == "M":
            npc = self.npc_en(fx + dx, fy + dy)

        if npc is not None:
            npc["direccion"] = DIR_OPUESTA[j.direccion]
            self._hablar_con_npc(npc)
            return

        # 4. Carteles en el exterior
        if self.mapa_actual == "exterior":
            texto_cartel = mapa.cartel_en(fx, fy)
            if texto_cartel:
                self.dialogo = (texto_cartel, None, True)
                return

        # 5. Hablar con nuestro Pokémon acompañante
        if j.equipo and (j.seguidor.x, j.seguidor.y) == (fx, fy):
            lider = j.pokemon_lider()
            if lider:
                lugar = self._nombre_lugar_actual()
                hp_ratio = j.hp.get(lider, 0) / max(1, j.hp_max_de(lider))
                if hp_ratio <= 0.35:
                    msg = f"¡{lider.capitalize()} parece cansado! Llévalo con la Enfermera en Excelsior Gama."
                else:
                    msg = f"¡{lider.capitalize()} te mira feliz en {lugar} y da un saltito lleno de energía!"
                self.dialogo = (msg, None, True)

    def _hablar_con_npc(self, npc):
        rol = npc["rol"]
        if rol == "profesor_lab":
            self.dialogo = (self.historia.al_hablar_profesor_lab(self.jugador), None, True)
        elif rol == "profesor":
            self.dialogo = (self.historia.al_hablar_profesor(self.jugador), None, True)
        elif rol == "rival_lab":
            if self.historia.inicial_elegido is None:
                self.dialogo = ("Rival Alex: ¡Primero elige tu Pokémon de la mesa del Prof. Ávila!", None, True)
            elif "rival_lab" in self.jugador.vencidos:
                self.dialogo = ("Rival Alex: ¡Gran pelea! Nos vemos en las rutas afuera del campus.", None, True)
            else:
                poke_rival = historia.RIVAL_POR_INICIAL.get(self.historia.inicial_elegido, "pikachu")
                info = {"tipo": "entrenador", "npc_id": "rival_lab", "nombre_rival": "Rival Alex", "nivel": 5, "premio": 250}
                self.dialogo = (
                    f"Rival Alex: ¡Genial! ¡Probemos nuestros iniciales: tu {self.historia.inicial_elegido.capitalize()} contra mi {poke_rival.capitalize()}!",
                    lambda: self._iniciar_combate([poke_rival], "campus", info),
                    False,
                )
        elif rol == "atencion_farmatodo":
            self.sub = "farmatodo"
            self.sel_tienda = 0
            self.msg_tienda = self.historia.al_hablar_farmaceutica(self.jugador)
        elif rol == "atencion_gama":
            self.sub = "gama"
            self.gama_anim = 0
            self.msg_gama = "Enfermera Gama: ¡Bienvenido a Excelsior Gama! Pulsa ENTER para curar gratis a tu equipo."
        elif rol == "lider_gimnasio":
            if self.jugador.equipo_debilitado():
                self.dialogo = (f"{LIDER_GIMNASIO}: Tu equipo está agotado. Cúralo gratis en el Excelsior Gama y vuelve.", None, True)
                return
            if self.jugador.medallas:
                texto = f"{LIDER_GIMNASIO}: ¿Vienes por la revancha en el podio del Gimnasio UMA? (ENTER: pelear, ESC: salir)"
            else:
                texto = f"{LIDER_GIMNASIO}: ¡Llegaste hasta el podio! Demuestra lo aprendido en el campus. (ENTER: pelear, ESC: salir)"
            info = {"tipo": "gimnasio", "nivel": NIVEL_LIDER, "nombre_rival": LIDER_GIMNASIO,
                    "premio": PREMIO_REVANCHA if self.jugador.medallas else PREMIO_GIMNASIO}
            self.dialogo = (texto, lambda: self._iniciar_combate(list(EQUIPO_LIDER), "gimnasio", info), True)
        elif rol == "guardia_gym":
            if self.historia.gimnasio_desbloqueado():
                self.dialogo = ("Coordinador: ¡El Gimnasio UMA está abierto! Entra para retar a los discípulos y al Líder Añil.", None, True)
            else:
                self.dialogo = (npc["dialogo"], None, True)
        elif rol == "entrenador":
            if npc["id"] in self.jugador.vencidos:
                self.dialogo = (npc["dialogo_despues"], None, True)
            elif self.jugador.equipo_debilitado():
                self.dialogo = (f"{npc['nombre']}: Tu equipo está debilitado. Cúralo gratis en el Excelsior Gama y vuelve.", None, True)
            else:
                self.dialogo = (npc["dialogo_antes"], lambda n=npc: self._iniciar_combate_npc(n), False)
        else:
            self.dialogo = (npc["dialogo"], None, True)

    # ---------- Acciones de Farmatodo, Gama, Mochila y Puertas ----------
    def abrir_mochila(self):
        self.sub = "mochila"
        self.paso_mochila = 1
        self.sel_mochila = 0
        self._actualizar_rects_mochila()
        self.msg_mochila = "Paso 1: Elige un objeto con ARR/ABA o haciendo clic."

    def comprar_farmatodo(self, indice):
        nombre, clave, precio, _ = ARTICULOS_FARMATODO[indice]
        j = self.jugador
        if clave is None:
            self.sub = None
            return
        if precio <= 0:
            return
        if j.dinero < precio:
            self.msg_tienda = f"Saldo insuficiente para {nombre} (cuesta ${precio})."
            return
        j.dinero -= precio
        j.mochila[clave] = j.mochila.get(clave, 0) + 1
        self.msg_tienda = f"¡Compraste 1 {nombre} en Farmatodo! Ahora tienes {j.mochila[clave]}."

    def curar_en_gama(self):
        self.jugador.curar_equipo()
        self.jugador.ultimo_gama = (59, 36)
        self.gama_anim = 48
        sonido.efecto("efectos/curar_gama", 0.65)
        self.msg_gama = "¡Listo! Todo tu equipo fue restaurado al 100% en Excelsior Gama (gratis)."

    def usar_objeto_mochila(self, idx_obj, idx_poke):
        j = self.jugador
        clave, etiqueta = OBJETOS_MOCHILA[idx_obj]
        if j.mochila.get(clave, 0) <= 0:
            self.msg_mochila = f"No te queda {etiqueta}. Cómpralo dentro de Farmatodo."
            return
        if clave == "repelente":
            j.mochila[clave] -= 1
            j.pasos_repelente += 60
            self.msg_mochila = f"¡Repelente activado! ({j.pasos_repelente} pasos sin Pokémon salvajes)."
            return
        if not j.equipo:
            self.msg_mochila = "Aún no tienes Pokémon en tu equipo."
            return

        instancia = j.equipo[idx_poke]
        especie = pp.obtener_especie(instancia)
        hp_max = j.hp_max_de(instancia)

        if clave in ("pocion", "superpocion"):
            cura = 50 if clave == "pocion" else 120
            if j.hp.get(especie, 0) <= 0:
                self.msg_mochila = f"{especie.capitalize()} está debilitado. Llévalo gratis a Excelsior Gama."
            elif j.hp.get(especie, 0) >= hp_max:
                self.msg_mochila = f"{especie.capitalize()} ya tiene la vida al máximo."
            else:
                curado = min(cura, hp_max - j.hp[especie])
                j.hp[especie] += curado
                j.mochila[clave] -= 1
                self.msg_mochila = f"{especie.capitalize()} recuperó {curado} HP."
        elif clave == "vitamina_xp":
            nivel_actual = pp.obtener_nivel(instancia, j, idx_poke)
            if nivel_actual >= pp.NIVEL_MAXIMO:
                self.msg_mochila = f"{especie.capitalize()} ya alcanzó el nivel máximo."
                return
            _, xp_meta = pp.obtener_xp(instancia, j, idx_poke)
            j.mochila[clave] -= 1
            res = pp.otorgar_xp_a_instancia(instancia, xp_meta, j, idx_poke)
            self.msg_mochila = f"¡{especie.capitalize()} subió a Nivel {res['nivel_nuevo']}!"
            if res["evolucion"]:
                self.sub = None
                self.peticion = ("evolucion", idx_poke, especie, res["evolucion"])

    def entrar_edificio(self, edificio):
        tipo = edificio["tipo"]
        if tipo == "gimnasio" and not self.historia.gimnasio_desbloqueado():
            self.dialogo = (
                "Gimnasio UMA cerrado temporalmente por la sobrecarga energética. "
                "Vence a los encargados de El Ávila (norte) y La Guaira (este) para reabrirlo.",
                None,
                True,
            )
            return
        destino_int = "lab_uma" if tipo == "uma" else tipo
        sonido.efecto("efectos/puerta", 0.65)
        self.puerta_anim = [tipo, edificio["puerta"], 0, destino_int]

    def _iniciar_combate_npc(self, npc):
        zona = "gimnasio" if self.mapa_actual == "gimnasio" else mapa.zona_en(self.jugador.x, self.jugador.y)
        info = {
            "tipo": "entrenador",
            "npc_id": npc["id"],
            "nombre_rival": npc["nombre"],
            "nivel": npc["nivel"],
            "premio": npc["premio"],
        }
        self._iniciar_combate(list(npc["equipo"]), zona, info)

    def _iniciar_combate(self, rival, zona, info):
        self.combate_pendiente = (rival, zona, info)
        self.transicion = 32

    def _despachar_evolucion_pendiente(self):
        if self.evoluciones_pendientes:
            idx, origen, destino = self.evoluciones_pendientes.pop(0)
            self.peticion = ("evolucion", idx, origen, destino)

    def abandonar_combate(self, combate):
        j = self.jugador
        info = self.info_combate_activo or {"tipo": "salvaje"}
        self.info_combate_activo = None
        for p in j.equipo:
            esp = pp.obtener_especie(p)
            if esp in combate.hp_jugador:
                j.hp[esp] = max(0, combate.hp_jugador[esp])
        if j.equipo_debilitado():
            perdida = j.dinero // 2
            j.dinero = max(0, j.dinero - perdida)
            j.curar_equipo()
            self.mapa_actual = "exterior"
            j.volver_al_gama()
            self.dialogo = (f"Te retiraste sin Pokémon en pie... Volviste a Excelsior Gama y perdiste ${perdida}.", None, True)
        elif info.get("tipo") == "salvaje":
            self.dialogo = ("Escapaste del Pokémon salvaje. Tu equipo conserva el daño recibido.", None, True)
        else:
            self.dialogo = ("Te retiraste del combate de entrenador. Tu equipo conserva el daño recibido.", None, True)

    def terminar_combate(self, combate):
        j = self.jugador
        info = self.info_combate_activo or {"tipo": "salvaje"}
        self.info_combate_activo = None

        for p in j.equipo:
            esp = pp.obtener_especie(p)
            if esp in combate.hp_jugador:
                j.hp[esp] = combate.hp_jugador[esp]

        if combate.resultado == "captura" and combate.capturado:
            esp_cap, nv_cap, hp_cap = combate.capturado
            j.agregar_pokemon(esp_cap, nv_cap, hp_cap)
            self._actualizar_rects_mochila()
            self.dialogo = (f"¡{esp_cap.capitalize()} (Nv.{nv_cap}) fue capturado y ahora forma parte de tu equipo!", None, True)
            return

        if combate.resultado == "victoria":
            es_entrenador = info["tipo"] != "salvaje"
            xp_total = pp.calcular_xp_recompensa(combate.equipo_ia, combate.niveles_rival, es_entrenador=es_entrenador)
            subidas_txt = []
            for idx, inst in enumerate(j.equipo):
                esp = pp.obtener_especie(inst)
                if j.hp.get(esp, 0) <= 0:
                    continue
                ganada = xp_total if esp in combate.participantes else xp_total // 2
                res = pp.otorgar_xp_a_instancia(inst, ganada, j, idx)
                if res["subio"] > 0:
                    subidas_txt.append(f"{esp.capitalize()} -> Nv.{res['nivel_nuevo']}")
                if res["evolucion"]:
                    self.evoluciones_pendientes.append((idx, esp, res["evolucion"]))

            extra_historia = None
            if info["tipo"] == "gimnasio":
                premio = info.get("premio", PREMIO_GIMNASIO)
                self.historia.al_vencer_gimnasio()
                if not j.medallas:
                    j.medallas = 1
                    texto = f"¡Venciste a {LIDER_GIMNASIO}! Ganaste la Medalla Añil, ${premio} y +{xp_total} XP."
                else:
                    texto = f"¡Venciste otra vez a {LIDER_GIMNASIO}! Ganaste ${premio} y +{xp_total} XP."
            elif info["tipo"] == "entrenador":
                premio = info.get("premio", 350)
                npc_id = info.get("npc_id")
                if npc_id:
                    j.vencidos.add(npc_id)
                    extra_historia = self.historia.al_vencer_entrenador(npc_id, j)
                texto = f"¡Derrotaste a {info.get('nombre_rival', 'tu rival')}! Recibiste ${premio} y +{xp_total} XP."
            else:
                premio = random.randint(90, 180)
                texto = f"¡Victoria! Ganaste ${premio} y +{xp_total} XP."

            j.dinero += premio
            if subidas_txt:
                sonido.efecto("efectos/nivel_up", 0.65)
                texto += "  Subieron de nivel: " + ", ".join(subidas_txt) + "."
            if extra_historia:
                self.dialogo = (texto, lambda m=extra_historia: setattr(self, "dialogo", (m, None, False)), False)
            else:
                self.dialogo = (texto, None, True)
        else:
            perdida = j.dinero // 2
            j.dinero = max(0, j.dinero - perdida)
            j.curar_equipo()
            if self.mapa_actual != "lab_uma":
                self.mapa_actual = "exterior"
                j.volver_al_gama()
                self.dialogo = (
                    f"Tu equipo quedó debilitado... Volviste al Excelsior Gama donde curaron a tus Pokémon. Perdiste ${perdida}.",
                    None,
                    True,
                )
            else:
                self.dialogo = ("¡Buen intento! El Prof. Ávila curó a tu Pokémon en el laboratorio. ¡Inténtalo de nuevo!", None, True)

    # ---------- Lógica por frame ----------
    def _direccion_pulsada(self, teclas):
        for tecla, (direccion, dx, dy) in DIRECCIONES.items():
            if teclas[tecla]:
                return direccion, dx, dy
        return None

    def _velocidad_actual(self, teclas):
        if self.jugador.en_bici and self.mapa_actual == "exterior":
            return VELOCIDAD_BICI
        if teclas[pygame.K_LSHIFT] or teclas[pygame.K_RSHIFT]:
            return VELOCIDAD_CORRER
        return VELOCIDAD_CAMINAR

    def _revisar_vista_entrenadores(self):
        j = self.jugador
        if j.equipo_debilitado():
            return False
        for npc in self.npcs:
            if npc["rol"] != "entrenador" or npc["id"] in j.vencidos:
                continue
            alcance = npc.get("alcance_vista", 0)
            if alcance <= 0:
                continue
            vx, vy = VECTOR_DIR[npc["direccion"]]
            for dist in range(1, alcance + 1):
                tx, ty = npc["x"] + vx * dist, npc["y"] + vy * dist
                if (tx, ty) == (j.x, j.y):
                    self.alerta_npc = (npc, 34)
                    return True
                if self._es_solido_actual(tx, ty):
                    break
        return False

    def _iniciar_paso(self, direccion, dx, dy):
        j = self.jugador
        j.direccion = direccion
        destino = (j.x + dx, j.y + dy)
        if self.mapa_actual == "exterior":
            edificio = mapa.puerta_en(*destino)
            if edificio:
                self.entrar_edificio(edificio)
                return False
        else:
            if interiores.es_salida_interior(self.mapa_actual, *destino):
                if self.mapa_actual == "lab_uma" and self.historia.inicial_elegido is None:
                    self.dialogo = ("Prof. Ávila: ¡Espera! No salgas al campus sin elegir tu primer Pokémon de la mesa.", None, True)
                    return False
                if self.mapa_actual == "lab_uma" and not self.historia.rival_lab_vencido:
                    self.dialogo = ("Rival Alex: ¡Ey! Antes de salir del laboratorio, ¡ven a nuestro primer combate!", None, True)
                    return False
                self.salir_al_exterior()
                return False

        if not self._bloqueado(*destino):
            origen = (j.x, j.y)
            j.destino = destino
            j.moviendo = True
            j.seguidor.al_iniciar_paso_jugador(origen)
            return True
        return False

    def actualizar(self, teclas):
        # Avanzar efecto máquina de escribir si hay diálogo activo
        if self.dialogo is not None:
            if self._dialogo_ref is not self.dialogo:
                self._dialogo_ref = self.dialogo
                self.dialogo_chars = 0.0
            self.dialogo_chars = min(float(len(self.dialogo[0])), self.dialogo_chars + 2.2)
        else:
            self._dialogo_ref = None
            self.dialogo_chars = 0.0

        # Avanzar partículas de hojas de hierba alta
        if self.efectos_hierba:
            nuevos_ef = []
            for ex, ey, fr in self.efectos_hierba:
                if fr + 0.25 < 4.0:
                    nuevos_ef.append((ex, ey, fr + 0.25))
            self.efectos_hierba = nuevos_ef

        # Animación de puerta abriéndose antes de entrar al interior
        if self.puerta_anim is not None:
            self.puerta_anim[2] += 1
            if self.puerta_anim[2] >= 18:
                destino_int = self.puerta_anim[3]
                self.puerta_anim = None
                self.ir_a_interior(destino_int)
            return

        if self.fade_warp > 0:
            self.fade_warp -= 1
            return

        if self.transicion > 0:
            self.transicion -= 1
            if self.transicion == 0 and self.combate_pendiente:
                rival, zona, info = self.combate_pendiente
                self.combate_pendiente = None
                self.info_combate_activo = info
                self.peticion = ("combate", rival, zona, info)
            return

        if self.alerta_npc is not None:
            npc, frames = self.alerta_npc
            if frames > 1:
                self.alerta_npc = (npc, frames - 1)
            else:
                self.alerta_npc = None
                self.dialogo = (npc["dialogo_antes"], lambda n=npc: self._iniciar_combate_npc(n), False)
            return

        if self.sub == "gama" and self.gama_anim > 0:
            self.gama_anim -= 1
            return

        if self.dialogo is not None or self.sub is not None:
            return

        j = self.jugador
        if j.moviendo:
            velocidad = self._velocidad_actual(teclas)
            j.progreso += velocidad
            j.distancia_paso = (j.distancia_paso + velocidad) % (TILE * 2)
            if j.progreso >= TILE:
                excedente = j.progreso - TILE
                j.x, j.y = j.destino
                j.moviendo = False
                j.progreso = 0
                j.seguidor.al_completar_paso_jugador()

                evento_activado = self._al_pisar_casilla()
                if not evento_activado and self.dialogo is None and self.sub is None and self.transicion == 0 and self.fade_warp == 0:
                    pulsada = self._direccion_pulsada(teclas)
                    if pulsada and self._iniciar_paso(*pulsada):
                        j.progreso = min(excedente, TILE - 1)
            return

        pulsada = self._direccion_pulsada(teclas)
        if pulsada and self._iniciar_paso(*pulsada):
            velocidad = self._velocidad_actual(teclas)
            j.progreso = min(velocidad, TILE - 1)
            j.distancia_paso = (j.distancia_paso + velocidad) % (TILE * 2)

    def _al_pisar_casilla(self):
        j = self.jugador
        if j.pasos_repelente > 0:
            j.pasos_repelente -= 1

        if self._revisar_vista_entrenadores():
            return True

        if self.mapa_actual != "exterior":
            return False
        if mapa.letra_en(j.x, j.y) != "H":
            return False
        # Efecto visual oficial de hojas saltando al pisar hierba alta
        self.efectos_hierba.append((j.x, j.y, 1.0))
        if j.pasos_repelente > 0:
            return False
        if random.random() >= mapa.PROBABILIDAD_ENCUENTRO:
            return False
        if j.equipo_debilitado():
            self.dialogo = ("¡Algo se mueve en la hierba! Pero tu equipo está agotado... cúralo gratis en el Gama.", None, True)
            return True
        zona = mapa.zona_en(j.x, j.y)
        salvaje = random.choice(mapa.ENCUENTROS_POR_ZONA[zona])
        nv_min, nv_max = mapa.NIVEL_POR_ZONA.get(zona, (5, 7))
        nivel_salvaje = random.randint(nv_min, nv_max)
        self._iniciar_combate([salvaje], zona, {"tipo": "salvaje", "nivel": nivel_salvaje})
        return True

    # ---------- Dibujo ----------
    def _nombre_lugar_actual(self):
        if self.mapa_actual == "exterior":
            return mapa.NOMBRES_ZONA[mapa.zona_en(self.jugador.x, self.jugador.y)]
        return interiores.INTERIORES[self.mapa_actual]["nombre"]

    def _camara(self):
        px, py = self.jugador.posicion_px()
        if self.mapa_actual == "exterior":
            ancho_mundo, alto_mundo = mapa.COLUMNAS * TILE, mapa.FILAS * TILE
            cx = min(max(0, px + TILE // 2 - ANCHO_VIRTUAL // 2), ancho_mundo - ANCHO_VIRTUAL)
            cy = min(max(0, py + TILE // 2 - ALTO_VIRTUAL // 2), alto_mundo - ALTO_VIRTUAL)
            return int(cx), int(cy)
        sup_int = interiores.superficie_interior(self.mapa_actual)
        # Centrar interior en la pantalla 1920×1080
        ox = (sup_int.get_width() - ANCHO_VIRTUAL) // 2
        oy = (sup_int.get_height() - ALTO_VIRTUAL) // 2
        return int(ox), int(oy)

    def _hierba(self, zona):
        if zona not in self._hierba_delante:
            self._hierba_delante[zona] = mapa.crear_hierba_delante(zona)
        return self._hierba_delante[zona]

    def _dibujar_bici_bajo_jugador(self, pantalla, ex, ey, cx, cy, direccion):
        bx = ex - cx + TILE // 2
        by = ey - cy + TILE - 10
        if direccion in ("izquierda", "derecha"):
            pygame.draw.circle(pantalla, (30, 34, 42), (bx - 16, by), 10, 3)
            pygame.draw.circle(pantalla, (30, 34, 42), (bx + 16, by), 10, 3)
            pygame.draw.line(pantalla, (220, 48, 48), (bx - 16, by), (bx, by - 12), 4)
            pygame.draw.line(pantalla, (220, 48, 48), (bx, by - 12), (bx + 16, by), 4)
        else:
            pygame.draw.rect(pantalla, (30, 34, 42), (bx - 4, by - 6, 8, 14), border_radius=3)
            pygame.draw.line(pantalla, (220, 48, 48), (bx - 14, by - 12), (bx + 14, by - 12), 4)

    def dibujar(self, pantalla):
        j = self.jugador
        cx, cy = self._camara()
        ticks = pygame.time.get_ticks()

        if self.mapa_actual == "exterior":
            pantalla.blit(mapa.superficie_mapa(), (0, 0), pygame.Rect(cx, cy, ANCHO_VIRTUAL, ALTO_VIRTUAL))
            mapa.dibujar_agua_animada(pantalla, cx, cy, ANCHO_VIRTUAL, ALTO_VIRTUAL, ticks)
            # Animación oficial de puerta abriéndose
            if self.puerta_anim is not None:
                tipo_p, (px_p, py_p), tick_p, _ = self.puerta_anim
                f_puerta = mapa.frames_puerta(tipo_p)
                if f_puerta:
                    idx_f = min(len(f_puerta) - 1, tick_p // 6)
                    spr_p = f_puerta[idx_f]
                    pantalla.blit(spr_p, (px_p * TILE - cx, (py_p + 1) * TILE - cy - spr_p.get_height()))
        else:
            pantalla.fill((18, 22, 34))
            sup_int = interiores.superficie_interior(self.mapa_actual)
            pantalla.blit(sup_int, (-cx, -cy))
            # Dibujar las 3 Poké Balls sobre la mesa en el Laboratorio UMA
            if self.mapa_actual == "lab_uma":
                pb = interiores.obtener_icono_pokeball()
                for (tx, ty), esp in interiores.INTERIORES["lab_uma"]["iniciales_mesa"].items():
                    if self.historia.inicial_elegido == esp:
                        continue
                    pantalla.blit(pb, pb.get_rect(center=(tx * TILE - cx + TILE // 2, ty * TILE - cy + TILE // 2 - 4)))

        # Recolectar entidades para Y-sorting
        entidades = []
        jpx, jpy = j.posicion_px()
        sprite_j = crear_sprites(j.entrenador, 96)[j.direccion][j.frame_actual()]
        entidades.append(("jugador", jpy + TILE, jpx, jpy, sprite_j, None))

        lider = j.pokemon_lider()
        if lider and not j.en_bici:
            spx, spy = j.seguidor.posicion_px()
            frame_ow = (ticks // 260) % 2 if not j.moviendo else (j.distancia_paso // (TILE // 2)) % 2
            sprite_p = crear_sprites_overworld_pokemon(lider, 68)[j.seguidor.direccion][frame_ow]
            entidades.append(("pokemon", spy + TILE, spx, spy, sprite_p, None))

        for npc in self.npcs:
            npx, npy = npc["x"] * TILE, npc["y"] * TILE
            if -TILE <= npx - cx <= ANCHO_VIRTUAL + TILE and -TILE <= npy - cy <= ALTO_VIRTUAL + TILE:
                sprite_n = crear_sprites_npc(npc["sprite"], 86)[npc["direccion"]][0]
                entidades.append(("npc", npy + TILE, npx, npy, sprite_n, npc))

        entidades.sort(key=lambda item: item[1])
        for tipo, _, ex, ey, spr, extra in entidades:
            sx = ex - cx - (spr.get_width() - TILE) // 2
            sy = ey - cy - (spr.get_height() - TILE) - (8 if tipo == "jugador" and j.en_bici else 0)
            ancho_sombra = 46 if tipo == "pokemon" else 56
            sombra = pygame.Surface((ancho_sombra, 16), pygame.SRCALPHA)
            pygame.draw.ellipse(sombra, (0, 0, 0, 72), sombra.get_rect())
            pantalla.blit(sombra, (ex - cx + (TILE - ancho_sombra) // 2, ey - cy + TILE - 13))
            if tipo == "jugador" and j.en_bici:
                self._dibujar_bici_bajo_jugador(pantalla, ex, ey, cx, cy, j.direccion)
            pantalla.blit(spr, (sx, sy))

            if tipo == "npc" and self.alerta_npc and self.alerta_npc[0] is extra:
                burbuja = pygame.Rect(ex - cx + 16, sy - 44, 34, 36)
                pygame.draw.rect(pantalla, BLANCO, burbuja, border_radius=8)
                pygame.draw.rect(pantalla, ROJO_ALERTA, burbuja, 3, border_radius=8)
                exc = FUENTE.render("!", True, ROJO_ALERTA)
                pantalla.blit(exc, exc.get_rect(center=burbuja.center))

        if self.mapa_actual == "exterior":
            for hx, hy in (j.casilla_de_los_pies(), j.seguidor.casilla_actual()):
                if mapa.letra_en(hx, hy) == "H":
                    pantalla.blit(self._hierba(mapa.zona_en(hx, hy)), (hx * TILE - cx, hy * TILE - cy))
            # Hojas saltando al caminar en hierba alta
            hojas = mapa.frames_hojas_hierba()
            if hojas and self.efectos_hierba:
                for ex, ey, fr in self.efectos_hierba:
                    idx_h = min(len(hojas) - 1, int(fr))
                    pantalla.blit(hojas[idx_h], (ex * TILE - cx, ey * TILE - cy))

        self._dibujar_hud(pantalla)

        if self.sub == "elegir_inicial":
            self._dibujar_preview_inicial(pantalla)
        elif self.sub == "farmatodo":
            self._dibujar_farmatodo(pantalla)
        elif self.sub == "gama":
            self._dibujar_gama(pantalla)
        elif self.sub == "mochila":
            self._dibujar_mochila(pantalla)

        if self.dialogo is not None:
            self._dibujar_dialogo(pantalla, self.dialogo[0])

        if self.transicion > 0:
            velo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL))
            velo.fill(BLANCO if (self.transicion // 5) % 2 == 0 else NEGRO)
            velo.set_alpha(150 if self.transicion > 10 else 255)
            pantalla.blit(velo, (0, 0))
        elif self.fade_warp > 0:
            velo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL))
            velo.fill(NEGRO)
            velo.set_alpha(min(255, self.fade_warp * 16))
            pantalla.blit(velo, (0, 0))

    def _dibujar_hud(self, pantalla):
        j = self.jugador
        caja = pygame.Rect(24, 24, 510, 152)
        dibujar_panel(pantalla, caja)
        marco = pygame.Rect(caja.x + 12, caja.y + 12, 128, 128)
        pygame.draw.rect(pantalla, (150, 180, 220), marco, border_radius=8)
        pantalla.blit(crear_busto(j.entrenador, 128), marco)
        pygame.draw.rect(pantalla, BORDE_CAJA, marco, 3, border_radius=8)
        x_txt = caja.x + 156
        pantalla.blit(FUENTE.render(j.nombre, True, NEGRO), (x_txt, caja.y + 16))
        pantalla.blit(FUENTE_CHICA.render(self._nombre_lugar_actual(), True, AZUL_OSCURO), (x_txt, caja.y + 54))
        extra = ""
        if j.en_bici:
            extra += "  |  [BICI]"
        if j.pasos_repelente > 0:
            extra += f"  |  Rep:{j.pasos_repelente}"
        pantalla.blit(FUENTE_CHICA.render(f"Dinero: ${j.dinero}{extra}", True, NEGRO), (x_txt, caja.y + 86))
        medalla = "Medalla Añil [OK]" if j.medallas else "Sin medallas"
        pantalla.blit(FUENTE_CHICA.render(medalla, True, (170, 120, 20) if j.medallas else GRIS_OSCURO),
                      (x_txt, caja.y + 116))

        # Banner de misión de historia
        mision = pygame.Rect(556, 24, 900, 62)
        dibujar_panel(pantalla, mision, (240, 246, 255), AZUL_OSCURO)
        txt_mision = FUENTE_CHICA.render(self.historia.objetivo_actual(), True, AZUL_OSCURO)
        if txt_mision.get_width() > mision.w - 30:
            esc = (mision.w - 30) / txt_mision.get_width()
            txt_mision = pygame.transform.smoothscale(txt_mision, (mision.w - 30, int(txt_mision.get_height() * esc)))
        pantalla.blit(txt_mision, txt_mision.get_rect(center=mision.center))

        # Panel equipo (o aviso antes de elegir inicial)
        alto_eq = max(92, 36 + 78 * len(j.equipo))
        equipo = pygame.Rect(ANCHO_VIRTUAL - 440, 24, 416, alto_eq)
        dibujar_panel(pantalla, equipo)
        if not j.equipo:
            txt_sin = FUENTE_CHICA.render("Elige tu inicial en la mesa", True, GRIS_OSCURO)
            pantalla.blit(txt_sin, txt_sin.get_rect(center=equipo.center))
        else:
            for i, p in enumerate(j.equipo):
                esp = pp.obtener_especie(p)
                nv = pp.obtener_nivel(p, j, i)
                xp_act, xp_meta = pp.obtener_xp(p, j, i)
                hp_act = j.hp.get(esp, 0)
                hp_max = j.hp_max_de(p)
                y = equipo.y + 16 + i * 78
                icono = obtener_pokemon(esp, "frente", (64, 64))
                if icono:
                    pantalla.blit(icono, (equipo.x + 10, y - 4))
                color = NEGRO if hp_act > 0 else GRIS_OSCURO
                pantalla.blit(FUENTE_CHICA.render(f"{esp.capitalize()}  Nv.{nv}", True, color), (equipo.x + 82, y))
                dibujar_barra_hp(pantalla, equipo.x + 82, y + 30, 220, hp_act, hp_max, alto=12)
                dibujar_barra_xp(pantalla, equipo.x + 82, y + 48, 220, xp_act, xp_meta)
                pantalla.blit(FUENTE_CHICA.render(f"{hp_act}", True, color), (equipo.x + 314, y + 22))

        if self.sub is None and self.dialogo is None:
            ayuda_bici = "  |  B: bici" if j.tiene_bici else ""
            ayuda = FUENTE_CHICA.render(f"WASD/Flechas: caminar  |  Shift: correr{ayuda_bici}  |  E: hablar  |  M: mochila  |  ESC: menú", True, BLANCO)
            fondo = ayuda.get_rect(center=(ANCHO_VIRTUAL // 2, ALTO_VIRTUAL - 36)).inflate(34, 14)
            velo = pygame.Surface(fondo.size, pygame.SRCALPHA)
            velo.fill((0, 0, 0, 145))
            pantalla.blit(velo, fondo)
            pantalla.blit(ayuda, ayuda.get_rect(center=fondo.center))

    def _dibujar_preview_inicial(self, pantalla):
        esp = self.inicial_preview
        if not esp:
            return
        datos = CATALOGO_POKEMONS[esp]
        velo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 160))
        pantalla.blit(velo, (0, 0))
        panel = pygame.Rect(560, 220, 800, 560)
        dibujar_panel(pantalla, panel, (242, 248, 255), AZUL_OSCURO)
        icono = obtener_pokemon(esp, "frente", (240, 240))
        if icono:
            pantalla.blit(icono, icono.get_rect(center=(panel.centerx, panel.y + 165)))
        t1 = FUENTE_GRANDE.render(f"{esp.upper()} — Tipo {datos['tipo']}", True, AZUL_OSCURO)
        pantalla.blit(t1, t1.get_rect(center=(panel.centerx, panel.y + 320)))
        for k, linea in enumerate(separar_texto_en_lineas(datos["desc"], FUENTE_CHICA, 720)[:3]):
            t_desc = FUENTE_CHICA.render(linea, True, NEGRO)
            pantalla.blit(t_desc, t_desc.get_rect(center=(panel.centerx, panel.y + 375 + k * 32)))
        conf = FUENTE.render("¿Elegir a este Pokémon?  ENTER: Sí   |   ESC: Ver otro", True, (30, 110, 50))
        pantalla.blit(conf, conf.get_rect(center=(panel.centerx, panel.bottom - 52)))

    def _dibujar_dialogo(self, pantalla, texto):
        # Cuadro de diálogo clásico estilo Pokémon GBA/DS con doble marco y efecto máquina de escribir
        caja = pygame.Rect(90, 815, 1740, 210)
        pygame.draw.rect(pantalla, (18, 24, 38), caja.inflate(14, 14), border_radius=18)
        pygame.draw.rect(pantalla, (44, 118, 176), caja.inflate(6, 6), border_radius=14)
        pygame.draw.rect(pantalla, (250, 252, 255), caja, border_radius=10)
        pygame.draw.rect(pantalla, (28, 42, 68), caja, 3, border_radius=10)
        # Detalles en las esquinas del marco
        for cx_e, cy_e in ((caja.x + 10, caja.y + 10), (caja.right - 16, caja.y + 10),
                           (caja.x + 10, caja.bottom - 16), (caja.right - 16, caja.bottom - 16)):
            pygame.draw.rect(pantalla, (232, 188, 62), (cx_e, cy_e, 6, 6), border_radius=2)

        visibles = len(texto) if self._dialogo_ref is not self.dialogo else int(self.dialogo_chars)
        texto_parcial = texto[:visibles]
        for i, linea in enumerate(separar_texto_en_lineas(texto_parcial, FUENTE, 1650)):
            pantalla.blit(FUENTE.render(linea, True, NEGRO), (caja.x + 42, caja.y + 34 + i * 44))

        if visibles >= len(texto):
            bob = 5 if (pygame.time.get_ticks() // 280) % 2 == 0 else 0
            tx, ty = caja.right - 52, caja.bottom - 38 + bob
            pygame.draw.polygon(pantalla, (215, 52, 52), [(tx - 12, ty - 8), (tx + 12, ty - 8), (tx, ty + 8)])

    def _dibujar_farmatodo(self, pantalla):
        j = self.jugador
        velo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 155))
        pantalla.blit(velo, (0, 0))

        panel = pygame.Rect(280, 95, 1360, 895)
        dibujar_panel(pantalla, panel, (238, 246, 255), (0, 72, 148))
        pygame.draw.rect(pantalla, (0, 88, 172), (panel.x, panel.y, panel.w, 92),
                         border_top_left_radius=12, border_top_right_radius=12)
        pygame.draw.rect(pantalla, (42, 168, 216), (panel.x, panel.y + 92, panel.w, 8))
        pantalla.blit(FUENTE_GRANDE.render("FARMATODO — Caja de Autoservicio", True, BLANCO), (panel.x + 36, panel.y + 22))
        txt_dinero = FUENTE.render(f"Saldo: ${j.dinero}", True, BLANCO)
        pantalla.blit(txt_dinero, txt_dinero.get_rect(topright=(self.rect_cerrar_tienda.x - 24, panel.y + 28)))
        pygame.draw.rect(pantalla, (196, 52, 52), self.rect_cerrar_tienda, border_radius=10)
        pygame.draw.rect(pantalla, BLANCO, self.rect_cerrar_tienda, 2, border_radius=10)
        txt_x = FUENTE_CHICA.render("X CERRAR", True, BLANCO)
        pantalla.blit(txt_x, txt_x.get_rect(center=self.rect_cerrar_tienda.center))

        for i, ((nombre, clave, precio, _), r) in enumerate(zip(ARTICULOS_FARMATODO, self.rects_tienda)):
            sel = i == self.sel_tienda
            pygame.draw.rect(pantalla, (255, 250, 218) if sel else BLANCO, r, border_radius=12)
            pygame.draw.rect(pantalla, AMARILLO_SEL if sel else (140, 175, 220), r, 4 if sel else 2, border_radius=12)
            self._icono_articulo(pantalla, clave, (r.x + 44, r.centery))
            pantalla.blit(FUENTE.render(nombre, True, NEGRO), (r.x + 88, r.y + 20))
            if clave is not None:
                txt_precio = FUENTE.render(f"${precio}", True, (0, 72, 148))
                pantalla.blit(txt_precio, txt_precio.get_rect(midright=(r.right - 26, r.centery)))
                pantalla.blit(FUENTE_CHICA.render(f"Tienes: {j.mochila.get(clave, 0)}", True, GRIS_OSCURO), (r.x + 390, r.y + 25))

        desc = ARTICULOS_FARMATODO[self.sel_tienda][3]
        info = pygame.Rect(1110, 225, 490, 460)
        pygame.draw.rect(pantalla, BLANCO, info, border_radius=12)
        pygame.draw.rect(pantalla, (140, 175, 220), info, 2, border_radius=12)
        pantalla.blit(FUENTE.render("Descripción", True, (0, 88, 172)), (info.x + 24, info.y + 20))
        for k, linea in enumerate(separar_texto_en_lineas(desc, FUENTE_CHICA, 440)):
            pantalla.blit(FUENTE_CHICA.render(linea, True, NEGRO), (info.x + 24, info.y + 72 + k * 34))
        pantalla.blit(FUENTE_CHICA.render("Nota: para curar gratis a tu equipo,", True, GRIS_OSCURO), (info.x + 24, info.y + 260))
        pantalla.blit(FUENTE_CHICA.render("visita el EXCELSIOR GAMA al este.", True, (180, 48, 48)), (info.x + 24, info.y + 292))
        # Botón directo de compra
        art_sel = ARTICULOS_FARMATODO[self.sel_tienda]
        if art_sel[1] is not None:
            puede = j.dinero >= art_sel[2]
            pygame.draw.rect(pantalla, (42, 168, 92) if puede else GRIS_OSCURO, self.rect_btn_comprar, border_radius=12)
            pygame.draw.rect(pantalla, NEGRO, self.rect_btn_comprar, 2, border_radius=12)
            lbl_c = FUENTE.render(f"COMPRAR (${art_sel[2]})", True, BLANCO)
            pantalla.blit(lbl_c, lbl_c.get_rect(center=self.rect_btn_comprar.center))

        for k, linea in enumerate(separar_texto_en_lineas(self.msg_tienda, FUENTE_CHICA, 1260)):
            pantalla.blit(FUENTE_CHICA.render(linea, True, (0, 72, 148)), (panel.x + 45, panel.bottom - 102 + k * 30))
        ayuda = FUENTE_CHICA.render("Flechas: elegir  |  ENTER/Clic: comprar  |  ESC: salir", True, GRIS_OSCURO)
        pantalla.blit(ayuda, (panel.x + 45, panel.bottom - 38))

    def _dibujar_gama(self, pantalla):
        j = self.jugador
        velo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 155))
        pantalla.blit(velo, (0, 0))

        panel = pygame.Rect(340, 170, 1240, 720)
        dibujar_panel(pantalla, panel, (254, 248, 238), (180, 40, 40))
        pygame.draw.rect(pantalla, (212, 48, 48), (panel.x, panel.y, panel.w, 92),
                         border_top_left_radius=12, border_top_right_radius=12)
        pygame.draw.rect(pantalla, (46, 164, 78), (panel.x, panel.y + 92, panel.w, 10))
        pygame.draw.rect(pantalla, (242, 148, 36), (panel.x, panel.y + 102, panel.w, 6))
        pantalla.blit(FUENTE_GRANDE.render("EXCELSIOR GAMA — Mostrador de Curación", True, BLANCO), (panel.x + 36, panel.y + 22))
        pygame.draw.rect(pantalla, (124, 24, 24), self.rect_cerrar_gama, border_radius=10)
        pygame.draw.rect(pantalla, BLANCO, self.rect_cerrar_gama, 2, border_radius=10)
        txt_xg = FUENTE_CHICA.render("X SALIR", True, BLANCO)
        pantalla.blit(txt_xg, txt_xg.get_rect(center=self.rect_cerrar_gama.center))

        for i, p in enumerate(j.equipo):
            esp = pp.obtener_especie(p)
            hp_act = j.hp.get(esp, 0)
            hp_max = j.hp_max_de(p)
            card = pygame.Rect(panel.x + 70 + i * 375, panel.y + 165, 345, 290)
            brillo_cura = self.gama_anim > 0 and (self.gama_anim // 6) % 2 == 0
            pygame.draw.rect(pantalla, (255, 252, 210) if brillo_cura else BLANCO, card, border_radius=14)
            pygame.draw.rect(pantalla, (46, 164, 78) if hp_act == hp_max else (212, 48, 48), card, 3, border_radius=14)
            icono = obtener_pokemon(esp, "frente", (140, 140))
            if icono:
                pantalla.blit(icono, icono.get_rect(center=(card.centerx, card.y + 95)))
            lbl_p = FUENTE.render(f"{esp.capitalize()} Nv.{pp.obtener_nivel(p, j, i)}", True, NEGRO)
            pantalla.blit(lbl_p, lbl_p.get_rect(center=(card.centerx, card.y + 195)))
            dibujar_barra_hp(pantalla, card.x + 35, card.y + 224, card.w - 70, hp_act, hp_max)
            txt_hp = FUENTE_CHICA.render(f"{hp_act} / {hp_max} HP", True, NEGRO)
            pantalla.blit(txt_hp, txt_hp.get_rect(center=(card.centerx, card.y + 260)))

        for k, linea in enumerate(separar_texto_en_lineas(self.msg_gama, FUENTE, 1140)):
            pantalla.blit(FUENTE.render(linea, True, (150, 32, 32)), (panel.x + 50, panel.bottom - 185 + k * 40))

        btn = self.rect_btn_gama
        pygame.draw.rect(pantalla, (46, 164, 78), btn, border_radius=12)
        pygame.draw.rect(pantalla, NEGRO, btn, 3, border_radius=12)
        lbl = FUENTE.render("CURAR EQUIPO GRATIS (ENTER)", True, BLANCO)
        pantalla.blit(lbl, lbl.get_rect(center=btn.center))
        ayuda = FUENTE_CHICA.render("ESC / Clic derecho: volver al mostrador", True, GRIS_OSCURO)
        pantalla.blit(ayuda, ayuda.get_rect(center=(panel.centerx, panel.bottom - 18)))

    def _icono_articulo(self, pantalla, clave, centro):
        x, y = centro
        if clave is not None:
            if clave not in _CACHE_ICONOS_OBJ:
                ruta = os.path.join(CARPETA_OBJETOS, f"{clave}.png")
                if os.path.exists(ruta):
                    img = pygame.image.load(ruta).convert_alpha()
                    _CACHE_ICONOS_OBJ[clave] = pygame.transform.scale(img, (48, 48))
                else:
                    _CACHE_ICONOS_OBJ[clave] = None
            icono = _CACHE_ICONOS_OBJ[clave]
            if icono is not None:
                pantalla.blit(icono, icono.get_rect(center=centro))
                return
        pygame.draw.polygon(pantalla, GRIS_OSCURO, [(x + 12, y - 14), (x - 12, y), (x + 12, y + 14)])

    def _dibujar_mochila(self, pantalla):
        j = self.jugador
        velo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 155))
        pantalla.blit(velo, (0, 0))

        panel = pygame.Rect(180, 110, 1560, 860)
        dibujar_panel(pantalla, panel, (255, 246, 228), (170, 100, 30))
        pygame.draw.rect(pantalla, (225, 150, 40), (panel.x, panel.y, panel.w, 88),
                         border_top_left_radius=12, border_top_right_radius=12)
        pantalla.blit(FUENTE_GRANDE.render("MOCHILA", True, BLANCO), (panel.x + 36, panel.y + 20))
        txt_d = FUENTE_CHICA.render(f"Saldo: ${j.dinero}  |  Poké Balls: {j.mochila.get('pokeball', 0)}  |  Super Balls: {j.mochila.get('superball', 0)}", True, BLANCO)
        pantalla.blit(txt_d, txt_d.get_rect(topright=(self.rect_cerrar_mochila.x - 24, panel.y + 32)))
        pygame.draw.rect(pantalla, (186, 52, 42), self.rect_cerrar_mochila, border_radius=10)
        pygame.draw.rect(pantalla, BLANCO, self.rect_cerrar_mochila, 2, border_radius=10)
        txt_xm = FUENTE_CHICA.render("X CERRAR", True, BLANCO)
        pantalla.blit(txt_xm, txt_xm.get_rect(center=self.rect_cerrar_mochila.center))

        # Encabezados de pasos claros
        c_p1 = (170, 90, 10) if self.paso_mochila == 1 else GRIS_OSCURO
        c_p2 = (30, 110, 50) if self.paso_mochila == 2 else GRIS_OSCURO
        pantalla.blit(FUENTE.render("1. ELIGE UN OBJETO", True, c_p1), (240, 224))
        pantalla.blit(FUENTE.render("2. ELIGE EL POKÉMON", True, c_p2), (880, 224))

        for i, ((clave, etiqueta), r) in enumerate(zip(OBJETOS_MOCHILA, self.rects_objetos)):
            sel = i == self.sel_objeto
            pygame.draw.rect(pantalla, (255, 248, 212) if sel else BLANCO, r, border_radius=12)
            pygame.draw.rect(pantalla, AMARILLO_SEL if sel else (210, 170, 120), r, 4 if sel else 2, border_radius=12)
            self._icono_articulo(pantalla, clave, (r.x + 42, r.centery))
            pantalla.blit(FUENTE.render(etiqueta, True, NEGRO), (r.x + 86, r.y + 16))
            pantalla.blit(FUENTE_CHICA.render(f"Cantidad: {j.mochila.get(clave, 0)}", True, GRIS_OSCURO), (r.x + 86, r.y + 52))

        for i, (p, r) in enumerate(zip(j.equipo, self.rects_mochila)):
            esp = pp.obtener_especie(p)
            nv = pp.obtener_nivel(p, j, i)
            xp_act, xp_meta = pp.obtener_xp(p, j, i)
            hp_act = j.hp.get(esp, 0)
            hp_max = j.hp_max_de(p)
            sel = i == self.sel_mochila
            pygame.draw.rect(pantalla, (255, 250, 220) if sel else BLANCO, r, border_radius=12)
            pygame.draw.rect(pantalla, AMARILLO_SEL if sel else (210, 170, 120), r, 4 if sel else 2, border_radius=12)
            icono = obtener_pokemon(esp, "frente", (112, 112))
            if icono:
                pantalla.blit(icono, (r.x + 14, r.y + 14))
            pantalla.blit(FUENTE.render(f"{esp.capitalize()}   Nv.{nv}", True, NEGRO), (r.x + 146, r.y + 18))
            dibujar_barra_hp(pantalla, r.x + 146, r.y + 66, 400, hp_act, hp_max)
            pantalla.blit(FUENTE_CHICA.render(f"{hp_act} / {hp_max} HP", True, NEGRO), (r.x + 566, r.y + 58))
            dibujar_barra_xp(pantalla, r.x + 146, r.y + 98, 400, xp_act, xp_meta)
            pantalla.blit(FUENTE_CHICA.render(f"XP {xp_act}/{xp_meta}", True, AZUL_OSCURO), (r.x + 566, r.y + 88))

        pantalla.blit(FUENTE.render(self.msg_mochila, True, (150, 80, 10)), (panel.x + 50, panel.bottom - 108))
        ayuda = FUENTE_CHICA.render("IZQ/DER: objeto  |  ARR/ABA: Pokémon  |  ENTER/Clic: usar  |  M o ESC: cerrar", True, GRIS_OSCURO)
        pantalla.blit(ayuda, (panel.x + 50, panel.bottom - 46))
