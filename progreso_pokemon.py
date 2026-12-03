# ----------------- SISTEMA DE NIVELES, XP Y EVOLUCIÓN (ADAPTADOR DUAL) -----------------
# Diseñado para funcionar SIN cambios de contrato tanto con la representación actual
# (cadenas str + diccionarios del catálogo) como con diccionarios de instancia y con
# futuros objetos `class Pokemon` que agregue el resto del equipo.
#
# Solo afecta al Modo Aventura; los modos 1v1 y 3v3 de Arena conservan el balance base
# de CATALOGO_POKEMONS sin alteraciones.

import math
import random
import pygame

from config import (
    ANCHO_VIRTUAL, ALTO_VIRTUAL, BLANCO, NEGRO, AZUL_OSCURO, BORDE_CAJA,
    FUENTE, FUENTE_CHICA, FUENTE_GRANDE,
)
from pokemons import CATALOGO_POKEMONS, POCION
from ui.recursos import obtener_pokemon
from ui.utilidades import separar_texto_en_lineas

NIVEL_INICIAL_AVENTURA = 5
NIVEL_MAXIMO = 50
NIVEL_REFERENCIA_CATALOGO = 15

# Tabla de evoluciones por nivel calibrada para partidas de Modo Aventura (Nv. 7..28).
# Si un objeto Pokemon futuro o CATALOGO_POKEMONS ya define sus propios metadatos de
# evolución, esos metadatos tienen prioridad automática sobre esta tabla.
TABLA_EVOLUCIONES_RESPALDO = {
    "bulbasaur": (10, "ivysaur"),
    "ivysaur": (20, "venusaur"),
    "charmander": (10, "charmeleon"),
    "charmeleon": (20, "charizard"),
    "squirtle": (10, "wartortle"),
    "wartortle": (20, "blastoise"),
    "caterpie": (7, "metapod"),
    "metapod": (10, "butterfree"),
    "weedle": (7, "kakuna"),
    "kakuna": (10, "beedrill"),
    "pidgey": (9, "pidgeotto"),
    "pidgeotto": (18, "pidgeot"),
    "rattata": (11, "raticate"),
    "spearow": (12, "fearow"),
    "ekans": (12, "arbok"),
    "pikachu": (14, "raichu"),
    "sandshrew": (12, "sandslash"),
    "nidoran_f": (10, "nidorina"),
    "nidorina": (18, "nidoqueen"),
    "nidoran_m": (10, "nidorino"),
    "nidorino": (18, "nidoking"),
    "clefairy": (14, "clefable"),
    "vulpix": (14, "ninetales"),
    "jigglypuff": (14, "wigglytuff"),
    "zubat": (12, "golbat"),
    "oddish": (10, "gloom"),
    "gloom": (18, "vileplume"),
    "paras": (13, "parasect"),
    "venonat": (14, "venomoth"),
    "diglett": (13, "dugtrio"),
    "meowth": (13, "persian"),
    "psyduck": (14, "golduck"),
    "mankey": (14, "primeape"),
    "growlithe": (15, "arcanine"),
    "poliwag": (11, "poliwhirl"),
    "poliwhirl": (19, "poliwrath"),
    "abra": (10, "kadabra"),
    "kadabra": (20, "alakazam"),
    "machop": (12, "machoke"),
    "machoke": (22, "machamp"),
    "bellsprout": (10, "weepinbell"),
    "weepinbell": (18, "victreebel"),
    "tentacool": (14, "tentacruel"),
    "geodude": (12, "graveler"),
    "graveler": (22, "golem"),
    "ponyta": (16, "rapidash"),
    "slowpoke": (16, "slowbro"),
    "magnemite": (14, "magneton"),
    "doduo": (15, "dodrio"),
    "seel": (16, "dewgong"),
    "grimer": (16, "muk"),
    "shellder": (15, "cloyster"),
    "gastly": (12, "haunter"),
    "haunter": (22, "gengar"),
    "drowzee": (14, "hypno"),
    "krabby": (14, "kingler"),
    "voltorb": (14, "electrode"),
    "exeggcute": (15, "exeggutor"),
    "cubone": (14, "marowak"),
    "koffing": (15, "weezing"),
    "rhyhorn": (18, "rhydon"),
    "horsea": (15, "seadra"),
    "goldeen": (15, "seaking"),
    "staryu": (15, "starmie"),
    "magikarp": (15, "gyarados"),
    "eevee": (14, "jolteon"),
    "omanyte": (16, "omastar"),
    "kabuto": (16, "kabutops"),
    "dratini": (14, "dragonair"),
    "dragonair": (26, "dragonite"),
    "mareep": (10, "flaaffy"),
    "flaaffy": (20, "ampharos"),
    "phanpy": (14, "donphan"),
}

# Multiplicadores de mejora estadística al evolucionar una especie cuando aún no existe
# entrada oficial de la evolución en pokemons.py.
_CATALOGO_EVOLUCIONES_REGISTRADO = False


def asegurar_evoluciones_en_catalogo():
    """Registra entradas de respaldo en CATALOGO_POKEMONS solo si aún no existen.

    Cuando los compañeros agreguen las evoluciones oficiales a pokemons.py,
    `setdefault` cede automáticamente prioridad a los datos oficiales.
    """
    global _CATALOGO_EVOLUCIONES_REGISTRADO
    if _CATALOGO_EVOLUCIONES_REGISTRADO:
        return
    # Recorremos en varias pasadas para cubrir evoluciones en cadena (ej. charmander -> charmeleon -> charizard)
    for _ in range(3):
        for base, (_, destino) in TABLA_EVOLUCIONES_RESPALDO.items():
            if destino in CATALOGO_POKEMONS or base not in CATALOGO_POKEMONS:
                continue
            origen = CATALOGO_POKEMONS[base]
            habilidades = []
            for nombre_hab, pot, tipo_hab in origen["habilidades"]:
                if tipo_hab == "Estado":
                    habilidades.append(POCION)
                else:
                    habilidades.append((nombre_hab, min(125, int(pot * 1.12)), tipo_hab))
            CATALOGO_POKEMONS.setdefault(destino, {
                "tipo": origen["tipo"],
                "hp": min(185, int(origen["hp"] * 1.18)),
                "ataque": min(145, int(origen["ataque"] * 1.20)),
                "defensa": min(145, int(origen["defensa"] * 1.18)),
                "atk_esp": min(145, int(origen["atk_esp"] * 1.20)),
                "def_esp": min(145, int(origen["def_esp"] * 1.18)),
                "velocidad": min(140, int(origen["velocidad"] * 1.14)),
                "desc": f"Forma evolucionada de {base.capitalize()}. Posee mayor fuerza y resistencia en combate.",
                "habilidades": habilidades,
            })
    _CATALOGO_EVOLUCIONES_REGISTRADO = True


# ----------------- Capa Adaptadora Dual (str / dict / Objeto Pokemon) -----------------
def obtener_especie(instancia):
    """Extrae la clave de especie en minúsculas desde str, dict o futuro objeto Pokemon."""
    asegurar_evoluciones_en_catalogo()
    if isinstance(instancia, str):
        return instancia.lower()
    if isinstance(instancia, dict):
        clave = instancia.get("especie") or instancia.get("clave") or instancia.get("nombre")
        if isinstance(clave, str):
            return clave.lower()
    for attr in ("especie", "clave", "id_catalogo", "species", "nombre", "name"):
        val = getattr(instancia, attr, None)
        if isinstance(val, str) and val.strip():
            return val.strip().lower()
    raise ValueError(f"No se pudo determinar la especie de {instancia!r}")


def obtener_nivel(instancia, jugador=None, idx=None):
    """Obtiene el nivel actual desde objeto Pokemon, dict o estado de Jugador."""
    if isinstance(instancia, dict) and "nivel" in instancia:
        return int(instancia["nivel"])
    for attr in ("nivel", "level"):
        val = getattr(instancia, attr, None)
        if isinstance(val, (int, float)):
            return int(val)
    if jugador is not None:
        especie = obtener_especie(instancia)
        if hasattr(jugador, "niveles"):
            if idx is not None and idx in jugador.niveles:
                return int(jugador.niveles[idx])
            if especie in jugador.niveles:
                return int(jugador.niveles[especie])
    return NIVEL_INICIAL_AVENTURA


def obtener_xp(instancia, jugador=None, idx=None):
    """Devuelve (xp_actual, xp_requerida) para el siguiente nivel."""
    nivel = obtener_nivel(instancia, jugador, idx)
    meta = xp_para_siguiente_nivel(nivel)
    if isinstance(instancia, dict) and "xp" in instancia:
        return int(instancia["xp"]), meta
    for attr in ("xp", "experiencia", "exp"):
        val = getattr(instancia, attr, None)
        if isinstance(val, (int, float)):
            return int(val), meta
    if jugador is not None and hasattr(jugador, "xp"):
        especie = obtener_especie(instancia)
        if idx is not None and idx in jugador.xp:
            return int(jugador.xp[idx]), meta
        if especie in jugador.xp:
            return int(jugador.xp[especie]), meta
    return 0, meta


def xp_para_siguiente_nivel(nivel):
    """Curva de XP ágil para que el jugador suba varios niveles y evolucione en aventura."""
    nivel = max(1, int(nivel))
    return 25 * nivel * (nivel + 1) // 2


def calcular_xp_recompensa(especies_rival, niveles_rival, es_entrenador=False):
    """XP otorgada al vencer un combate en Modo Aventura."""
    total = 0
    for esp in especies_rival:
        nv = niveles_rival.get(esp, NIVEL_INICIAL_AVENTURA) if niveles_rival else NIVEL_INICIAL_AVENTURA
        base = 24 + nv * 14
        if es_entrenador:
            base = int(base * 1.55)
        total += base
    return max(60, total)


def stats_en_nivel(especie, nivel):
    """Escala las estadísticas del catálogo según el nivel (solo Modo Aventura)."""
    asegurar_evoluciones_en_catalogo()
    clave = especie.lower()
    base = CATALOGO_POKEMONS[clave]
    nv = max(1, min(NIVEL_MAXIMO, int(nivel)))
    # En nivel 15 el multiplicador es ~1.095; en nivel 5 es ~0.845; en nivel 30 es ~1.47
    factor = 0.72 + 0.025 * nv
    return {
        "tipo": base["tipo"],
        "hp": max(30, int(round(base["hp"] * factor))),
        "ataque": max(15, int(round(base["ataque"] * factor))),
        "defensa": max(15, int(round(base["defensa"] * factor))),
        "atk_esp": max(15, int(round(base["atk_esp"] * factor))),
        "def_esp": max(15, int(round(base["def_esp"] * factor))),
        "velocidad": max(10, int(round(base["velocidad"] * factor))),
        "desc": base["desc"],
        "habilidades": list(base["habilidades"]),
    }


def _regla_evolucion(instancia, especie):
    """Resuelve (nivel_requerido, especie_destino) dando prioridad al objeto/catálogo oficial."""
    # 1. Atributos directos en un futuro objeto Pokemon
    evo_obj = getattr(instancia, "evolucion", None) or getattr(instancia, "evoluciona_a", None)
    nv_obj = getattr(instancia, "nivel_evolucion", None)
    if isinstance(evo_obj, str) and evo_obj.strip():
        return (int(nv_obj) if nv_obj is not None else 10), evo_obj.strip().lower()
    if isinstance(evo_obj, (tuple, list)) and len(evo_obj) == 2:
        if isinstance(evo_obj[0], int):
            return int(evo_obj[0]), str(evo_obj[1]).lower()
        return int(evo_obj[1]), str(evo_obj[0]).lower()

    # 2. Metadatos oficiales en CATALOGO_POKEMONS (si los compañeros los agregan)
    datos = CATALOGO_POKEMONS.get(especie, {})
    evo_cat = datos.get("evolucion") or datos.get("evoluciona_a")
    if isinstance(evo_cat, str) and evo_cat.strip():
        nv_cat = datos.get("nivel_evolucion", 12)
        return int(nv_cat), evo_cat.strip().lower()
    if isinstance(evo_cat, dict) and "especie" in evo_cat:
        return int(evo_cat.get("nivel", 12)), str(evo_cat["especie"]).lower()
    if isinstance(evo_cat, (tuple, list)) and len(evo_cat) == 2:
        if isinstance(evo_cat[0], int):
            return int(evo_cat[0]), str(evo_cat[1]).lower()
        return int(evo_cat[1]), str(evo_cat[0]).lower()

    # 3. Tabla de respaldo integrada
    return TABLA_EVOLUCIONES_RESPALDO.get(especie)


def verificar_evolucion(instancia, jugador=None, idx=None):
    """Devuelve el nombre de la especie evolucionada si cumple nivel, o None."""
    asegurar_evoluciones_en_catalogo()
    especie = obtener_especie(instancia)
    nivel = obtener_nivel(instancia, jugador, idx)
    regla = _regla_evolucion(instancia, especie)
    if not regla:
        return None
    nivel_req, destino = regla
    if nivel >= nivel_req and destino in CATALOGO_POKEMONS and destino != especie:
        return destino
    return None


def otorgar_xp_a_instancia(instancia, cantidad, jugador=None, idx=None):
    """Suma XP a una instancia (str/dict/Objeto) y devuelve dict con niveles subidos y evolución pendiente."""
    asegurar_evoluciones_en_catalogo()
    especie = obtener_especie(instancia)
    nivel_inicial = obtener_nivel(instancia, jugador, idx)
    xp_actual, _ = obtener_xp(instancia, jugador, idx)

    nivel = nivel_inicial
    xp = xp_actual + max(0, int(cantidad))
    subio = 0
    while nivel < NIVEL_MAXIMO:
        meta = xp_para_siguiente_nivel(nivel)
        if xp < meta:
            break
        xp -= meta
        nivel += 1
        subio += 1

    # Persistir según representación
    if isinstance(instancia, dict):
        instancia["nivel"] = nivel
        instancia["xp"] = xp
        if subio > 0 and "hp" in instancia:
            viejo_max = stats_en_nivel(especie, nivel_inicial)["hp"]
            nuevo_max = stats_en_nivel(especie, nivel)["hp"]
            instancia["hp"] = min(nuevo_max, instancia["hp"] + max(0, nuevo_max - viejo_max))
    elif not isinstance(instancia, str):
        if hasattr(instancia, "nivel"):
            setattr(instancia, "nivel", nivel)
        elif hasattr(instancia, "level"):
            setattr(instancia, "level", nivel)
        if hasattr(instancia, "xp"):
            setattr(instancia, "xp", xp)
        elif hasattr(instancia, "experiencia"):
            setattr(instancia, "experiencia", xp)
    elif jugador is not None:
        if hasattr(jugador, "niveles"):
            jugador.niveles[especie] = nivel
        if hasattr(jugador, "xp"):
            jugador.xp[especie] = xp
        if subio > 0 and hasattr(jugador, "hp") and especie in jugador.hp:
            viejo_max = stats_en_nivel(especie, nivel_inicial)["hp"]
            nuevo_max = stats_en_nivel(especie, nivel)["hp"]
            if jugador.hp[especie] > 0:
                jugador.hp[especie] = min(nuevo_max, jugador.hp[especie] + max(0, nuevo_max - viejo_max))

    evolucion = verificar_evolucion(instancia, jugador, idx) if subio > 0 else None
    return {
        "especie": especie,
        "nivel_anterior": nivel_inicial,
        "nivel_nuevo": nivel,
        "subio": subio,
        "xp_ganada": max(0, int(cantidad)),
        "evolucion": evolucion,
    }


def aplicar_evolucion(equipo, idx, nueva_especie, jugador=None):
    """Evoluciona el Pokémon en `equipo[idx]` funcionando con str, dict o futuro objeto Pokemon.

    Devuelve (especie_anterior, nueva_especie).
    """
    asegurar_evoluciones_en_catalogo()
    instancia = equipo[idx]
    especie_anterior = obtener_especie(instancia)
    nivel = obtener_nivel(instancia, jugador, idx)
    nuevo_max = stats_en_nivel(nueva_especie, nivel)["hp"]
    viejo_max = stats_en_nivel(especie_anterior, nivel)["hp"]
    bono_hp = max(0, nuevo_max - viejo_max)

    if isinstance(instancia, str):
        equipo[idx] = nueva_especie
        if jugador is not None:
            hp_prev = jugador.hp.pop(especie_anterior, viejo_max)
            jugador.hp[nueva_especie] = min(nuevo_max, hp_prev + bono_hp) if hp_prev > 0 else 0
            if hasattr(jugador, "niveles"):
                nv_prev = jugador.niveles.pop(especie_anterior, nivel)
                jugador.niveles[nueva_especie] = nv_prev
            if hasattr(jugador, "xp"):
                xp_prev = jugador.xp.pop(especie_anterior, 0)
                jugador.xp[nueva_especie] = xp_prev
    elif isinstance(instancia, dict):
        if "especie" in instancia:
            instancia["especie"] = nueva_especie
        if "nombre" in instancia:
            instancia["nombre"] = nueva_especie
        if "hp" in instancia and instancia["hp"] > 0:
            instancia["hp"] = min(nuevo_max, instancia["hp"] + bono_hp)
        instancia["hp_max"] = nuevo_max
    else:
        # Objeto Pokemon futuro: usar método oficial si existe, o mutar atributos estándar
        if callable(getattr(instancia, "evolucionar", None)):
            try:
                instancia.evolucionar(nueva_especie)
            except TypeError:
                instancia.evolucionar()
        else:
            for attr in ("especie", "clave", "species", "nombre", "name"):
                if hasattr(instancia, attr):
                    setattr(instancia, attr, nueva_especie)
            if hasattr(instancia, "hp_max"):
                setattr(instancia, "hp_max", nuevo_max)
            if hasattr(instancia, "hp") and getattr(instancia, "hp") > 0:
                setattr(instancia, "hp", min(nuevo_max, getattr(instancia, "hp") + bono_hp))

    return especie_anterior, nueva_especie


# ----------------- Escena Visual de Evolución -----------------
class EscenaEvolucion:
    """Animación clásica de evolución en pantalla completa (cancelable con ESC antes de finalizar)."""

    DURACION_TRANSICION = 150  # 2.5 segundos a 60 FPS

    def __init__(self, jugador, idx_equipo, especie_origen, especie_destino):
        self.jugador = jugador
        self.idx_equipo = idx_equipo
        self.especie_origen = especie_origen
        self.especie_destino = especie_destino
        self.fase = "evolucionando"   # "evolucionando" | "completada" | "cancelada"
        self.timer = 0
        self.terminada = False
        self.evoluciono = False
        self.particulas = [
            (random.randint(120, ANCHO_VIRTUAL - 120), random.randint(80, 740), random.uniform(0.5, 2.5))
            for _ in range(42)
        ]
        self.sprite_origen = obtener_pokemon(especie_origen, "frente", (380, 380))
        self.sprite_destino = obtener_pokemon(especie_destino, "frente", (380, 380))
        self.silueta_origen = self._silueta_blanca(self.sprite_origen)
        self.silueta_destino = self._silueta_blanca(self.sprite_destino)

    @staticmethod
    def _silueta_blanca(superficie):
        if superficie is None:
            return None
        mascara = pygame.mask.from_surface(superficie)
        return mascara.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))

    def manejar_evento(self, evento):
        if evento.type == pygame.KEYDOWN:
            if self.fase == "evolucionando" and evento.key == pygame.K_ESCAPE:
                self.fase = "cancelada"
                self.evoluciono = False
            elif self.fase in ("completada", "cancelada") and evento.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self.terminada = True
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.fase in ("completada", "cancelada"):
                self.terminada = True

    def actualizar(self):
        self.timer += 1
        if self.fase == "evolucionando" and self.timer >= self.DURACION_TRANSICION:
            aplicar_evolucion(self.jugador.equipo, self.idx_equipo, self.especie_destino, self.jugador)
            self.fase = "completada"
            self.evoluciono = True

    def dibujar(self, pantalla):
        # Fondo azul estrellado
        pantalla.fill((14, 24, 52))
        cx, cy = ANCHO_VIRTUAL // 2, 430
        for px, py, vel in self.particulas:
            brillo = 140 + int(110 * abs(math.sin((self.timer * 0.05 * vel) + px)))
            radio = 3 if vel < 1.5 else 5
            pygame.draw.circle(pantalla, (brillo, brillo, 255), (int(px), int((py - self.timer * vel) % 780)), radio)

        # Halo central
        pulso = int(20 * math.sin(self.timer * 0.18))
        for r, alfa in ((260 + pulso, 45), (190 + pulso // 2, 75), (120, 110)):
            halo = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(halo, (130, 210, 255, alfa), (r, r), r)
            pantalla.blit(halo, (cx - r, cy - r))

        # Sprite mostrado según fase
        if self.fase == "evolucionando":
            progreso = self.timer / self.DURACION_TRANSICION
            frecuencia = 14 - int(progreso * 10)  # acelera del principio al final
            mostrar_destino = (self.timer // max(3, frecuencia)) % 2 == 1
            if progreso < 0.20:
                imagen = self.sprite_origen
            else:
                imagen = self.silueta_destino if mostrar_destino else self.silueta_origen
            texto = f"¡¿Qué?! ¡{self.especie_origen.capitalize()} está evolucionando!  (Pulsa ESC para cancelar)"
        elif self.fase == "completada":
            imagen = self.sprite_destino
            texto = f"¡Felicidades! ¡Tu {self.especie_origen.capitalize()} evolucionó a {self.especie_destino.capitalize()}!"
        else:
            imagen = self.sprite_origen
            texto = f"¡{self.especie_origen.capitalize()} dejó de evolucionar!"

        if imagen is not None:
            pantalla.blit(imagen, imagen.get_rect(center=(cx, cy)))

        # Destello al completar
        if self.fase == "completada" and self.timer < self.DURACION_TRANSICION + 18:
            velo = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL), pygame.SRCALPHA)
            alfa = max(0, 220 - (self.timer - self.DURACION_TRANSICION) * 12)
            velo.fill((255, 255, 255, alfa))
            pantalla.blit(velo, (0, 0))

        # Caja de diálogo inferior
        caja = pygame.Rect(100, 820, 1720, 200)
        pygame.draw.rect(pantalla, (20, 20, 30), caja.inflate(8, 8), border_radius=16)
        pygame.draw.rect(pantalla, (245, 245, 250), caja, border_radius=12)
        pygame.draw.rect(pantalla, BORDE_CAJA, caja, 3, border_radius=12)
        for i, linea in enumerate(separar_texto_en_lineas(texto, FUENTE, 1640)):
            pantalla.blit(FUENTE.render(linea, True, NEGRO), (caja.x + 40, caja.y + 42 + i * 44))
        if self.fase != "evolucionando":
            aviso = FUENTE_CHICA.render("ENTER / Clic para continuar >>", True, AZUL_OSCURO)
            pantalla.blit(aviso, (caja.right - 340, caja.bottom - 44))
