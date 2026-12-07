# ===== TEMA: Modularidad (Clase 10) =====
# Se importa random y la lista de Pokémon del módulo pokemons
import random

from pokemons import LISTA_POKEMONS


# ===== TEMA: Funciones (Clase 7) + Algoritmos: pre y post condiciones (Clase 2) =====
# Entrada: dos tipos. Salida (post-condición): 0.0, 0.5, 1.0 o 2.0
# Devuelve cuánto se multiplica el daño según el tipo del ataque y el del defensor:
# 0.0 = no afecta, 2.0 = muy eficaz, 0.5 = poco eficaz, 1.0 = daño normal
def calcular_multiplicador(tipo_ataque, tipo_defensor):
    # Caso especial: los de tipo Tierra son inmunes a los ataques Eléctricos
    if tipo_ataque == "Eléctrico" and tipo_defensor == "Tierra":
        return 0.0
    # ===== TEMA: Diccionarios (Clase 11) =====
    # Diccionario tipo -> lista de tipos contra los que es eficaz
    # Cada tipo atacante -> lista de tipos contra los que es muy eficaz
    tablas_ventajas = {
        "Normal": [],
        "Fuego": ["Planta", "Bicho", "Hielo"],
        "Agua": ["Fuego", "Tierra"],
        "Planta": ["Agua", "Tierra"],
        "Eléctrico": ["Agua"],
        "Tierra": ["Fuego", "Eléctrico", "Veneno"],
        "Bicho": ["Planta", "Psíquico"],
        "Veneno": ["Planta", "Bicho"],
        "Psíquico": ["Lucha", "Veneno"],
        "Lucha": ["Normal", "Hielo"],
        "Fantasma": ["Fantasma", "Psíquico"],
        "Hielo": ["Planta", "Tierra", "Dragón"],
        "Dragón": ["Dragón"],
    }
    # ===== TEMA: Condicionales (Clase 4) + Expresiones y operadores (Clase 3) =====
    # Operadores and e in sobre un diccionario y una lista
    # El ataque tiene ventaja sobre el defensor: daño doble
    if tipo_ataque in tablas_ventajas and tipo_defensor in tablas_ventajas[tipo_ataque]:
        return 2.0
    # ===== TEMA: Bucles (Clase 4) + Diccionarios (Clase 11) =====
    # for con .items() recorre el diccionario
    # Desventaja: si el defensor tendría ventaja sobre este tipo de ataque, el golpe es poco eficaz
    for atacante, defensores in tablas_ventajas.items():
        if tipo_defensor == atacante and tipo_ataque in defensores:
            return 0.5
    # Cualquier otra combinación hace daño normal
    return 1.0


# ===== TEMA: Expresiones y operadores (Clase 3) =====
# Constantes numéricas que equilibran el juego
# ----------------- AJUSTES DEL DAÑO (se pueden cambiar para equilibrar el juego) -----------------
FACTOR_DAÑO = 0.30   # Multiplicador general: más alto = combates más cortos
TOPE_DAÑO = 0.40     # Ningún golpe quita más de este % de la vida máxima del rival (evita one-shots)
BONO_STAB = 1.5      # Bono si la habilidad es del mismo tipo que el Pokémon que la usa
RATIO_MIN = 0.75     # La proporción ataque/defensa nunca baja de este valor (un Pokémon de ataque muy bajo igual hace algo de daño)
RATIO_MAX = 1.35     # ...ni sube de este valor (uno de defensa muy baja no recibe siempre el golpe máximo)

# ----------------- PP: USOS DE CADA HABILIDAD (se pueden cambiar para equilibrar el juego) -----------------
# ===== TEMA: Expresiones y operadores (Clase 3) =====
# Constantes numéricas: cuántos usos por combate tiene cada tipo de habilidad y desde qué potencia cuenta como media o fuerte
PP_BASICO = 30         # Ataques sencillos (potencia baja): muchos usos, son el "salvavidas"
PP_MEDIO = 15          # Ataques intermedios
PP_FUERTE = 5          # Ataques fuertes: pocos usos, hay que decidir cuándo gastarlos
POTENCIA_MEDIA = 55    # Desde esta potencia el ataque cuenta como medio
POTENCIA_FUERTE = 100  # Desde esta potencia el ataque cuenta como fuerte

# ----------------- PRECISIÓN Y ESQUIVA (porcentajes de acierto) -----------------
# ===== TEMA: Expresiones y operadores (Clase 3) =====
# Porcentaje base de acierto según el tipo de habilidad. Cuanto más fuerte, más fácil de fallar
PRECISION_BASICO = 95
PRECISION_MEDIO = 90
PRECISION_FUERTE = 80
ESQUIVA_POR_VELOCIDAD = 0.15   # Puntos de esquiva por cada punto de velocidad que el defensor le saca al atacante
ESQUIVA_MAX = 15               # Tope de esquiva por velocidad (en puntos porcentuales)

# ----------------- RIVAL (inteligencia artificial) -----------------
# ===== TEMA: Expresiones y operadores (Clase 3) =====
IA_PROB_FUERTE = 0.30         # Probabilidad de que el rival use la habilidad fuerte cuando le quedan PP (baja para que no gaste los 5 usos de golpe)

# ===== TEMA: Tuplas (Clase 11) =====
# Habilidad de emergencia: igual que las demás es una tupla (nombre, potencia, tipo). No tiene PP y se usa cuando no queda ninguna opción
FORCEJEO = ("Forcejeo", 50, "Normal")

# ===== TEMA: Diccionarios (Clase 11) + Listas (Clase 11) =====
# Efecto de cada ataque de estado: "estado" (el que causa) y "prob" (% de que ocurra), "etapas" (cuánto sube o baja una estadística),
# "objetivo" ("propio" = lo recibe quien lo usa; si no aparece lo recibe el rival) y "precision" (% de acierto propio del ataque).
# Los ataques que no aparecen aquí funcionan como siempre
EFECTOS_HABILIDAD = {
    "Polvo Veneno": {"estado": "envenenado", "prob": 100, "precision": 75},
    "Fuego Fatuo": {"estado": "quemado", "prob": 100, "precision": 85},
    "Onda Trueno": {"estado": "paralizado", "prob": 100, "precision": 90},
    "Hipnosis": {"estado": "dormido", "prob": 100, "precision": 60},
    "Rayo Confuso": {"estado": "confuso", "prob": 100, "precision": 100},
    "Drenadoras": {"estado": "drenado", "prob": 100, "precision": 90},
    "Torbellino": {"estado": "atrapado", "prob": 100, "precision": 85},
    "Puño Hielo": {"estado": "congelado", "prob": 10, "precision": 100},      # 10 % de congelar, como en el juego original
    "Puño Dinámico": {"estado": "confuso", "prob": 100, "precision": 50},
    "Gruñido": {"etapas": {"ataque": -1}, "precision": 100},
    "Ataque Arena": {"etapas": {"precision": -1}, "precision": 100},
    "Disparo Demora": {"etapas": {"velocidad": -1}, "precision": 95},
    "Danza Dragón": {"etapas": {"ataque": 1, "velocidad": 1}, "objetivo": "propio"},
}

# Los estados principales: un Pokémon solo puede tener uno a la vez (la confusión, las Drenadoras y el torbellino van aparte)
ESTADOS_PRINCIPALES = ["envenenado", "quemado", "paralizado", "congelado", "dormido"]

# Tipos que no pueden sufrir cada estado (igual que en el juego original)
INMUNES = {
    "envenenado": ["Veneno"],
    "quemado": ["Fuego"],
    "paralizado": ["Eléctrico"],
    "congelado": ["Hielo"],
    "drenado": ["Planta"],
}

# Frase que se muestra cuando alguien recibe cada estado ({} es el nombre del Pokémon)
TEXTO_ESTADO = {
    "envenenado": "¡{} fue envenenado!",
    "quemado": "¡{} se quemó!",
    "paralizado": "¡{} está paralizado! Le costará moverse.",
    "congelado": "¡{} quedó congelado!",
    "dormido": "¡{} se quedó dormido!",
    "confuso": "¡{} está confuso!",
    "drenado": "¡{} fue sembrado con Drenadoras!",
    "atrapado": "¡{} quedó atrapado en el torbellino!",
}

# Cuánta vida se pierde en cada turno: 1/8 de la vida máxima con veneno y Drenadoras, 1/16 con quemadura y torbellino
FRACCION_VENENO = 8
FRACCION_DRENADORAS = 8
FRACCION_QUEMADURA = 16
FRACCION_TORBELLINO = 16
FRACCION_GOLPE_CONFUSION = 8     # el golpe que se da un Pokémon confuso a sí mismo
PROB_PARALISIS = 25              # % de turnos en los que un paralizado no puede moverse
PROB_DESCONGELAR = 20            # % de turnos en los que un congelado se descongela
PROB_GOLPE_CONFUSION = 50        # % de turnos en los que un confuso se golpea a sí mismo
ETAPA_MAX = 6                    # las estadísticas suben o bajan como mucho 6 niveles
PP_ESTADO = 10                   # usos de los ataques de estado (los de potencia 0)
# Rondas que dura cada estado: 1 = hasta que el afectado termina su siguiente acción (ahí sufre el daño del estado y se le quita).
# Sube este número para que duren más rondas
DURACION_ESTADO = 1
# Frase que se muestra cuando se acaba cada estado ({} es el nombre del Pokémon)
FIN_ESTADO = {
    "envenenado": "¡{} ya no está envenenado!",
    "quemado": "¡{} ya no está quemado!",
    "paralizado": "¡{} ya no está paralizado!",
    "congelado": "¡{} se descongeló!",
    "dormido": "¡{} se despertó!",
}
NOMBRE_ETAPA = {"ataque": "el ataque", "velocidad": "la velocidad", "precision": "la precisión"}


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
# Entrada: el nivel de subida o bajada (de -6 a +6). Salida: por cuánto se multiplica la estadística (ataque o velocidad)
def multiplicador_etapa(etapa):
    if etapa >= 0:
        return (2 + etapa) / 2
    return 2 / (2 - etapa)


# Igual que la anterior pero para la precisión (sube y baja más despacio: -1 deja la precisión en 3/4)
def multiplicador_precision(etapa):
    if etapa >= 0:
        return (3 + etapa) / 3
    return 3 / (3 - etapa)


# Velocidad real de un Pokémon en combate: sus niveles de velocidad y, si está paralizado, la mitad
def velocidad_efectiva(pokemon):
    velocidad = pokemon.velocidad * multiplicador_etapa(pokemon.etapas["velocidad"])
    if pokemon.estado == "paralizado":
        velocidad = velocidad * 0.5
    return velocidad


# ===== TEMA: Funciones (Clase 7) + Algoritmos: pre y post condiciones (Clase 2) =====
# Entrada: la tupla de una habilidad. Salida (post-condición): True solo si su potencia es desde POTENCIA_FUERTE
# Dice si una habilidad es la "fuerte" (la de más potencia y menos PP)
def es_fuerte(habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad
    return potencia >= POTENCIA_FUERTE


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Algoritmos: pre y post condiciones (Clase 2) =====
# Entrada: la tupla de una habilidad. Salida (post-condición): un entero > 0; los if con return van de la más específica a la más general
# Devuelve los PP (usos por combate) de una habilidad según su potencia
def calcular_pp(habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad
    if potencia == 0:
        return PP_ESTADO
    if potencia >= POTENCIA_FUERTE:
        return PP_FUERTE
    if potencia >= POTENCIA_MEDIA:
        return PP_MEDIO
    return PP_BASICO


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Algoritmos: pre y post condiciones (Clase 2) =====
# Entrada: la tupla de una habilidad. Salida (post-condición): un porcentaje entre 0 y 100
# Devuelve el porcentaje base de acierto de una habilidad según su potencia
def calcular_precision(habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad
    if nombre_habilidad in EFECTOS_HABILIDAD and "precision" in EFECTOS_HABILIDAD[nombre_habilidad]:
        return EFECTOS_HABILIDAD[nombre_habilidad]["precision"]
    if potencia >= POTENCIA_FUERTE:
        return PRECISION_FUERTE
    if potencia >= POTENCIA_MEDIA:
        return PRECISION_MEDIO
    return PRECISION_BASICO


# ===== TEMA: Funciones (Clase 7) + Tuplas (Clase 11) + Diccionarios (Clase 11) =====
# Retorna dos valores como tupla: (probabilidad de acierto, puntos de esquiva). La esquiva solo aparece si el defensor es más rápido
# Probabilidad final = precisión de la habilidad - esquiva por velocidad (un defensor veloz esquiva más)
def calcular_prob_acierto(atacante, defensor, habilidad):
    precision = calcular_precision(habilidad) * multiplicador_precision(atacante.etapas["precision"])
    # Diferencia de velocidad a favor del defensor; max() evita que sea negativa y min() la limita al tope
    ventaja_defensor = (velocidad_efectiva(defensor) - velocidad_efectiva(atacante)) * ESQUIVA_POR_VELOCIDAD
    esquiva = min(max(ventaja_defensor, 0), ESQUIVA_MAX)
    return precision - esquiva, esquiva


# ===== TEMA: Funciones (Clase 7) + Tuplas (Clase 11) =====
# Desempaqueta la tupla habilidad; retorna dos valores (daño, multiplicador) como tupla
# Calcula el daño de una habilidad. La usan tanto el jugador como la IA, así el cálculo está solo aquí
# atacante y defensor son objetos Pokemon del catálogo; habilidad es (nombre, potencia, tipo)
# Devuelve (daño, multiplicador de tipos)
def calcular_daño(atacante, defensor, habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad

    multiplicador = calcular_multiplicador(tipo_habilidad, defensor.tipo)

    # ===== TEMA: Condicionales (Clase 4) + POO (Clase 16) =====
    # if/else; max() compara estadísticas guardadas como atributos del objeto
    # Las Normales usan ataque/defensa; las elementales usan la mejor estadística ofensiva y defensiva
    if tipo_habilidad == "Normal":
        ataque = atacante.ataque
        defensa = defensor.defensa
    else:
        ataque = max(atacante.ataque, atacante.atk_esp)
        defensa = max(defensor.defensa, defensor.def_esp)

    ataque = ataque * multiplicador_etapa(atacante.etapas["ataque"])

    # Bono por usar una habilidad del propio tipo
    bono = 1.0
    if tipo_habilidad == atacante.tipo:
        bono = BONO_STAB

    # min() y max() mantienen la proporción ataque/defensa entre RATIO_MIN y RATIO_MAX para que las estadísticas extremas no rompan el balance
    proporcion = min(max(ataque / defensa, RATIO_MIN), RATIO_MAX)
    daño = int(potencia * proporcion * FACTOR_DAÑO * multiplicador * bono)
    if atacante.estado == "quemado" and tipo_habilidad == "Normal":
        daño = daño // 2

    # ===== TEMA: Expresiones y operadores (Clase 3) =====
    # min() limita el daño; int() convierte a entero
    # Tope por golpe: un solo ataque nunca supera el % de vida máxima del rival
    daño = min(daño, int(defensor.hp * TOPE_DAÑO))
    return daño, multiplicador


# ===== TEMA: Funciones (Clase 7) + Listas (Clase 11) + Bucles (Clase 4) + Condicionales (Clase 4) + POO (Clase 16) =====
# Entrada: la lista con el equipo del jugador (1 o 3 objetos Pokemon). Salida (post-condición): una lista del mismo tamaño con el equipo rival
# Por cada Pokémon del jugador (en el mismo orden) el rival escoge uno de la MISMA categoría (débil, normal o legendario), sin repetir.
# Si ya no quedan de esa categoría (hay solo 5 legendarios), escoge el que tenga el poder más cercano; min() con key= busca el más parecido
def elegir_equipo_rival(equipo_jugador):
    equipo_rival = []
    for pokemon_jugador in equipo_jugador:
        disponibles = [pokemon for pokemon in LISTA_POKEMONS if pokemon not in equipo_jugador and pokemon not in equipo_rival]
        misma_categoria = [pokemon for pokemon in disponibles if pokemon.categoria == pokemon_jugador.categoria]
        if misma_categoria:
            elegido = random.choice(misma_categoria)
        else:
            poder_jugador = pokemon_jugador.poder()
            elegido = min(disponibles, key=lambda pokemon: abs(pokemon.poder() - poder_jugador))
        equipo_rival.append(elegido)
    return equipo_rival


# ===== TEMA: POO (Clase 16) =====
# Clase Combate: guarda el estado del combate (equipos, vida, turno y mensajes)
# ----------------- CLASE DE COMBATE -----------------
# Guarda todo el estado del combate (equipos, vida, turno y mensajes). No dibuja nada: de eso se encarga la interfaz
class Combate:
    # ===== TEMA: POO (Clase 16) =====
    # Constructor: crea los atributos de la clase Combate
    def __init__(self, equipo_jugador, modo):
        # modo es "1v1" o "3v3"
        self.modo = modo
        # Equipo del jugador (lista de objetos Pokemon) y posición (índice) del Pokémon que está combatiendo ahora
        self.equipo_jugador = list(equipo_jugador)
        self.idx_activo_jugador = 0

        # ===== TEMA: Listas (Clase 11) + Funciones (Clase 7) =====
        # El rival recibe un equipo del mismo tamaño y de las mismas categorías (débil, normal, legendario) que el del jugador, sin repetir pokémons
        self.equipo_ia = elegir_equipo_rival(self.equipo_jugador)
        self.idx_activo_ia = 0

        # ===== TEMA: POO (Clase 16) + Listas (Clase 11) + Bucles (Clase 4) =====
        # Cada Pokémon guarda su propio estado (vida y PP): aquí se deja listo para empezar.
        # Los PP salen de una lista con un valor por habilidad (misma posición que en su lista 'habilidades'); se crea con una comprensión
        for pokemon in self.equipo_jugador + self.equipo_ia:
            pokemon.preparar_para_combate([calcular_pp(habilidad) for habilidad in pokemon.habilidades])

        # ===== TEMA: Listas (Clase 11) + Tuplas (Clase 11) =====
        # Lista de tuplas que se va llenando con append
        # Sucesos para que la interfaz los anime, ej: ("daño", "ia", 30)
        self.eventos = []
        self.prefijo_mensaje = ""
        self.residual_pendiente = None

        # Carga los dos pokémons que combaten
        self.cargar_pokemons_activos()
        # turno: "jugador", "ia" o "fin"
        # sub_menu: menú que se muestra en combate ("principal", "luchar" o "cambiar")
        self.turno = "jugador"
        self.sub_menu = "principal"
        self.mensaje = f"¡El rival envió a {self.pokemon_ia.nombre.capitalize()}!"

    # ===== TEMA: POO (Clase 16) + Listas (Clase 11) =====
    # Método que actualiza datos del propio objeto (self)
    # Guarda en pokemon_jugador y pokemon_ia los objetos Pokemon que combaten ahora (los que están en la posición activa de cada equipo)
    def cargar_pokemons_activos(self):
        self.pokemon_jugador = self.equipo_jugador[self.idx_activo_jugador]
        self.pokemon_ia = self.equipo_ia[self.idx_activo_ia]

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
    # Retorna el Pokémon que combate ahora en un bando ("jugador" o "ia"); evita repetir if/else del jugador y la IA en cada método
    def pokemon_de(self, bando):
        if bando == "jugador":
            return self.pokemon_jugador
        return self.pokemon_ia

    # ===== TEMA: Listas (Clase 11) + Bucles (Clase 4) + Condicionales (Clase 4) =====
    # Retorna una lista de índices (posiciones en la lista de habilidades); for + range y append
    # Índices de las habilidades que el bando puede usar ahora: las que todavía tienen PP
    def indices_usables(self, bando):
        pokemon = self.pokemon_de(bando)
        usables = []
        for indice in range(len(pokemon.habilidades)):
            if pokemon.pp[indice] > 0:
                usables.append(indice)
        return usables

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Listas (Clase 11) =====
    # Retorna la tupla de la habilidad, FORCEJEO si no se puede usar ninguna o None si esa habilidad no está disponible
    # Decide qué habilidad usa el jugador (indice_habilidad es su posición en la lista de habilidades)
    def habilidad_para_jugador(self, indice_habilidad):
        usables = self.indices_usables("jugador")
        # Sin ninguna opción se usa Forcejeo, así el combate nunca se queda trabado
        if not usables:
            return FORCEJEO
        # Esa habilidad se puede usar: se devuelve su tupla (nombre, potencia, tipo)
        if indice_habilidad in usables:
            return self.pokemon_jugador.habilidades[indice_habilidad]
        # No está disponible (sin PP)
        return None

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
    # Retorna el texto que explica por qué el jugador no puede usar esa habilidad (la interfaz lo muestra en la barra de mensajes)
    def mensaje_no_disponible(self, indice_habilidad):
        pokemon = self.pokemon_jugador
        habilidad = pokemon.habilidades[indice_habilidad]
        return f"¡No quedan PP en {habilidad[0]}!"

    # ===== TEMA: Listas (Clase 11) + Funciones (Clase 7) =====
    # Lista con las habilidades usables; random.choice elige una. El rival a veces elige la fuerte (si le quedan PP)
    # El rival elige entre las habilidades que puede usar (Forcejeo si no puede ninguna)
    def elegir_habilidad_ia(self):
        usables = self.indices_usables("ia")
        if not usables:
            return FORCEJEO
        habilidades = self.pokemon_ia.habilidades
        opciones = [habilidades[indice] for indice in usables]
        utiles = [habilidad for habilidad in opciones if self._es_util("ia", habilidad)]
        if utiles:
            opciones = utiles
        # Con la fuerte disponible la usa con probabilidad IA_PROB_FUERTE (no siempre, para no ser predecible)
        fuertes = [habilidad for habilidad in opciones if es_fuerte(habilidad)]
        if fuertes and random.random() < IA_PROB_FUERTE:
            return random.choice(fuertes)
        return random.choice(opciones)

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
    # Nombre del Pokémon activo de un bando tal como se escribe en los mensajes ("Pikachu" o "Pikachu rival")
    def _etiqueta(self, bando):
        if bando == "jugador":
            return self.pokemon_jugador.nombre.capitalize()
        return f"{self.pokemon_ia.nombre.capitalize()} rival"

    # El bando contrario
    def _otro(self, bando):
        if bando == "jugador":
            return "ia"
        return "jugador"

    # Resta vida a un Pokémon por un estado (veneno, quemadura...) y avisa a la interfaz para animar el daño
    def _perder_vida(self, bando, cantidad):
        pokemon = self.pokemon_de(bando)
        pokemon.hp_actual = max(0, pokemon.hp_actual - cantidad)
        self.eventos.append(("daño", bando, cantidad, 1.0))

    # Entrada: el bando que recibe el estado y el nombre del estado. Salida: (se aplicó, frase para el mensaje)
    # No se aplica si el Pokémon es inmune por su tipo, si ya tiene un estado principal o si ya tiene esa confusión, torbellino o Drenadoras
    def _aplicar_estado(self, bando_objetivo, estado):
        objetivo = self.pokemon_de(bando_objetivo)
        nombre = self._etiqueta(bando_objetivo)
        if objetivo.esta_debilitado():
            return False, ""
        if objetivo.tipo in INMUNES.get(estado, []):
            return False, f"{nombre} es inmune."
        if estado in ESTADOS_PRINCIPALES:
            if objetivo.estado is not None:
                return False, f"{nombre} ya tiene un estado."
            objetivo.estado = estado
            objetivo.turnos_estado = DURACION_ESTADO
        elif estado == "confuso":
            if objetivo.confuso > 0:
                return False, f"{nombre} ya está confuso."
            objetivo.confuso = DURACION_ESTADO
        elif estado == "drenado":
            if objetivo.drenado:
                return False, f"{nombre} ya tiene Drenadoras."
            objetivo.drenado = DURACION_ESTADO
        elif estado == "atrapado":
            if objetivo.atrapado > 0:
                return False, f"{nombre} ya está atrapado."
            objetivo.atrapado = DURACION_ESTADO
        return True, TEXTO_ESTADO[estado].format(nombre)

    # Sube o baja estadísticas ({"ataque": -1, ...}) del Pokémon de un bando. Devuelve la frase para el mensaje
    def _cambiar_etapas(self, bando_objetivo, cambios):
        pokemon = self.pokemon_de(bando_objetivo)
        nombre = self._etiqueta(bando_objetivo)
        cambiadas = []
        sube = False
        for estadistica, cambio in cambios.items():
            nueva = pokemon.etapas[estadistica] + cambio
            if nueva > ETAPA_MAX or nueva < -ETAPA_MAX:
                continue
            pokemon.etapas[estadistica] = nueva
            cambiadas.append(NOMBRE_ETAPA[estadistica])
            sube = cambio > 0
        if not cambiadas:
            return f"¡Las estadísticas de {nombre} no pueden cambiar más!"
        if sube:
            self.eventos.append(("etapa", bando_objetivo, 1, 1.0))
            verbo = "subió" if len(cambiadas) == 1 else "subieron"
        else:
            self.eventos.append(("etapa", bando_objetivo, -1, 1.0))
            verbo = "bajó" if len(cambiadas) == 1 else "bajaron"
        texto = " y ".join(cambiadas)
        return f"¡{texto[0].upper() + texto[1:]} de {nombre} {verbo}!"

    # True si el ataque sirve de algo en este momento (la IA lo usa para no gastar un ataque de estado inútil)
    def _es_util(self, bando, habilidad):
        nombre_habilidad, potencia, tipo_habilidad = habilidad
        efecto = EFECTOS_HABILIDAD.get(nombre_habilidad)
        if potencia > 0 or efecto is None:
            return True
        if efecto.get("objetivo") == "propio":
            objetivo = self.pokemon_de(bando)
        else:
            objetivo = self.pokemon_de(self._otro(bando))
        if "estado" in efecto:
            estado = efecto["estado"]
            if objetivo.tipo in INMUNES.get(estado, []):
                return False
            if estado in ESTADOS_PRINCIPALES:
                return objetivo.estado is None
            if estado == "confuso":
                return objetivo.confuso == 0
            if estado == "drenado":
                return not objetivo.drenado
            if estado == "atrapado":
                return objetivo.atrapado == 0
        if "etapas" in efecto:
            for estadistica, cambio in efecto["etapas"].items():
                if abs(objetivo.etapas[estadistica] + cambio) <= ETAPA_MAX:
                    return True
            return False
        return True

    # ===== TEMA: Condicionales (Clase 4) + Funciones (Clase 7) =====
    # Dice si el Pokémon activo del bando puede actuar este turno. La interfaz la llama ANTES de animar el ataque.
    # Devuelve None si puede actuar o el mensaje que explica por qué no (dormido, congelado, paralizado o confuso).
    # Aquí se tira el dado de cada estado, por eso solo se debe llamar una vez por turno
    def intentar_actuar(self, bando):
        pokemon = self.pokemon_de(bando)
        nombre = self._etiqueta(bando)
        if pokemon.estado == "dormido":
            return f"¡{nombre} está dormido y no puede moverse!"
        if pokemon.estado == "congelado":
            return f"¡{nombre} está congelado y no puede moverse!"
        if pokemon.estado == "paralizado" and random.random() * 100 < PROB_PARALISIS:
            return f"¡{nombre} está paralizado! ¡No se puede mover!"
        if pokemon.confuso > 0 and random.random() * 100 < PROB_GOLPE_CONFUSION:
            daño = max(1, pokemon.hp // FRACCION_GOLPE_CONFUSION)
            self._perder_vida(bando, daño)
            return f"¡{nombre} está confuso y se golpeó a sí mismo! Se hizo {daño}."
        return None

    # Daño de los estados de un Pokémon: veneno, quemadura, Drenadoras (la vida se la lleva el rival) y torbellino.
    def aplicar_residuales(self, bando):
        pokemon = self.pokemon_de(bando)
        if pokemon.esta_debilitado():
            return
        nombre = self._etiqueta(bando)
        avisos = []
        if pokemon.estado == "envenenado":
            self._perder_vida(bando, max(1, pokemon.hp // FRACCION_VENENO))
            avisos.append(f"¡{nombre} sufre por el veneno!")
        elif pokemon.estado == "quemado":
            self._perder_vida(bando, max(1, pokemon.hp // FRACCION_QUEMADURA))
            avisos.append(f"¡{nombre} sufre por la quemadura!")
        if pokemon.drenado and not pokemon.esta_debilitado():
            cantidad = max(1, pokemon.hp // FRACCION_DRENADORAS)
            self._perder_vida(bando, cantidad)
            rival = self.pokemon_de(self._otro(bando))
            if not rival.esta_debilitado():
                rival.hp_actual = min(rival.hp, rival.hp_actual + cantidad)
            pokemon.drenado = pokemon.drenado - 1
            avisos.append(f"¡Las Drenadoras absorben la energía de {nombre}!")
        if pokemon.atrapado > 0 and not pokemon.esta_debilitado():
            self._perder_vida(bando, max(1, pokemon.hp // FRACCION_TORBELLINO))
            pokemon.atrapado -= 1
            avisos.append(f"¡{nombre} sufre por el torbellino!")
        # Fin de la ronda: se acaban el estado principal y la confusión (si le quedaban más rondas, se les resta una)
        if pokemon.estado is not None and not pokemon.esta_debilitado():
            pokemon.turnos_estado -= 1
            if pokemon.turnos_estado <= 0:
                avisos.append(FIN_ESTADO[pokemon.estado].format(nombre))
                pokemon.estado = None
        if pokemon.confuso > 0 and not pokemon.esta_debilitado():
            pokemon.confuso -= 1
            if pokemon.confuso == 0:
                avisos.append(f"¡{nombre} ya no está confuso!")
        if avisos:
            self.mensaje = " ".join(avisos)

    # Deja programado que, al terminar la animación de la acción de "bando", sufra el daño de sus estados.
    # Solo si siguió en pie y tiene algún estado; la interfaz espera la animación y llama a resolver_residuales
    def _programar_residual(self, bando, sigue_en_pie):
        pokemon = self.pokemon_de(bando)
        tiene_estados = pokemon.estado is not None or pokemon.confuso > 0 or pokemon.drenado or pokemon.atrapado > 0
        if sigue_en_pie and tiene_estados and self.turno != "fin":
            self.residual_pendiente = bando

    # La interfaz la llama cuando terminó la animación de la acción: se aplica el daño de los estados del que actuó
    # (la interfaz lo muestra con el "-N HP" de siempre) y, si ese Pokémon cae, entra el siguiente
    def resolver_residuales(self):
        bando = self.residual_pendiente
        self.residual_pendiente = None
        if bando is None or self.turno == "fin":
            return
        self.aplicar_residuales(bando)
        if self.pokemon_de(bando).esta_debilitado():
            if bando == "jugador":
                self._reemplazar_jugador()
            else:
                self._reemplazar_ia()

    # El Pokémon activo del jugador cayó: entra el primer vivo. Devuelve False si no queda ninguno (derrota)
    def _reemplazar_jugador(self):
        siguiente_indice = -1
        for indice in range(len(self.equipo_jugador)):
            if not self.equipo_jugador[indice].esta_debilitado() and indice != self.idx_activo_jugador:
                siguiente_indice = indice
                break
        if siguiente_indice == -1:
            self.mensaje = "¡Tu equipo ha caído debilitado! Derrota..."
            self.turno = "fin"
            return False
        self.idx_activo_jugador = siguiente_indice
        self.cargar_pokemons_activos()
        self.mensaje = f"¡{self.pokemon_jugador.nombre.capitalize()} entra al combate!"
        return True

    # El Pokémon activo del rival cayó: entra el siguiente de su equipo. Devuelve False si no quedan (victoria)
    def _reemplazar_ia(self):
        if self.idx_activo_ia < len(self.equipo_ia) - 1:
            self.idx_activo_ia += 1
            self.cargar_pokemons_activos()
            self.mensaje = f"¡El rival envió a {self.pokemon_ia.nombre.capitalize()}!"
            return True
        self.mensaje = "¡Has derrotado a todos los rivales! ¡Victoria!"
        self.turno = "fin"
        return False

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Diccionarios (Clase 11) =====
    # Aplica una habilidad de "bando" ("jugador" o "ia") sobre el otro: PP, acierto, daño, estados y mensajes.
    # La usan ejecutar_turno y turno_ia, así esta lógica está solo aquí. No cambia el turno: de eso se encargan ellas
    def aplicar_habilidad(self, bando, habilidad):
        nombre_habilidad, potencia, tipo_habilidad = habilidad

        # Quién ataca y quién defiende (objetos Pokemon) y cómo se nombran en los mensajes
        if bando == "jugador":
            rival = "ia"
            atacante, defensor = self.pokemon_jugador, self.pokemon_ia
            etiqueta_atacante = atacante.nombre.capitalize()
            etiqueta_defensor = f"{defensor.nombre.capitalize()} rival"
        else:
            rival = "jugador"
            atacante, defensor = self.pokemon_ia, self.pokemon_jugador
            etiqueta_atacante = f"{atacante.nombre.capitalize()} rival"
            etiqueta_defensor = defensor.nombre.capitalize()

        # ===== TEMA: Listas (Clase 11) + Condicionales (Clase 4) =====
        # .index() busca la posición de la habilidad y se le resta 1 PP. Forcejeo (no está en la lista) no gasta PP
        if habilidad in atacante.habilidades:
            posicion = atacante.habilidades.index(habilidad)
            atacante.pp[posicion] = max(0, atacante.pp[posicion] - 1)

        efecto = EFECTOS_HABILIDAD.get(nombre_habilidad, {})
        sobre_si_mismo = efecto.get("objetivo") == "propio"

        # ===== TEMA: Condicionales (Clase 4) + Funciones (Clase 7) =====
        # random.random() da un número entre 0 y 1; si el "dado" (0-100) cae en o por encima de la probabilidad, el ataque falla
        prob_acierto, esquiva = calcular_prob_acierto(atacante, defensor, habilidad)
        if not sobre_si_mismo and random.random() * 100 >= prob_acierto:
            self.eventos.append(("fallo", rival, 0, 1.0))
            if esquiva > 0:
                self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}! ¡{etiqueta_defensor} lo esquivó!"
            else:
                self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}, pero falló!"
        elif potencia == 0:
            textos = []
            if not sobre_si_mismo and calcular_multiplicador(tipo_habilidad, defensor.tipo) == 0.0:
                textos.append("¡No afecta!")
            else:
                if "estado" in efecto:
                    aplicado, texto = self._aplicar_estado(rival, efecto["estado"])
                    if aplicado:
                        textos.append(texto)
                    elif texto:
                        textos.append(f"Pero no tuvo efecto. {texto}")
                if "etapas" in efecto:
                    if sobre_si_mismo:
                        textos.append(self._cambiar_etapas(bando, efecto["etapas"]))
                    else:
                        textos.append(self._cambiar_etapas(rival, efecto["etapas"]))
            self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}! " + " ".join(textos)
        else:
            # El daño depende de la potencia, las estadísticas, el tipo y el tope (ver calcular_daño). La vida nunca baja de 0
            daño, multiplicador = calcular_daño(atacante, defensor, habilidad)
            defensor.hp_actual = max(0, defensor.hp_actual - daño)

            # Avisa a la interfaz para que anime el daño (parpadeo, texto flotante y sonido)
            self.eventos.append(("daño", rival, daño, multiplicador))

            # ===== TEMA: Condicionales (Clase 4) =====
            # if/elif/elif con comparación de floats
            # Texto extra del mensaje según la eficacia del ataque
            info_mult = ""
            if multiplicador == 2.0:
                info_mult = " ¡Es muy eficaz!"
            elif multiplicador == 0.5:
                info_mult = " No es muy eficaz..."
            elif multiplicador == 0.0:
                info_mult = " ¡No afecta!"

            self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}! Hizo {daño}.{info_mult}"

            if defensor.estado == "congelado" and tipo_habilidad == "Fuego" and daño > 0:
                defensor.estado = None
                self.mensaje += f" ¡{etiqueta_defensor} se descongeló!"
            if "estado" in efecto and not defensor.esta_debilitado() and multiplicador > 0:
                if random.random() * 100 < efecto["prob"]:
                    aplicado, texto = self._aplicar_estado(rival, efecto["estado"])
                    if aplicado:
                        self.mensaje += " " + texto

        self.mensaje = self.prefijo_mensaje + self.mensaje
        self.prefijo_mensaje = ""

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
    # if/else anidados; la tupla habilidad se desempaqueta
    # Ejecuta la habilidad del jugador (indice_habilidad es su posición en la lista de habilidades)
    def ejecutar_turno(self, indice_habilidad, bloqueado=False):
        # ===== TEMA: Algoritmos: pre y post condiciones (Clase 2) =====
        # Pre-condición: si no es el turno del jugador, la función no hace nada (return)
        # Turno del jugador
        if self.turno != "jugador":
            return

        # ===== TEMA: Algoritmos: pre y post condiciones (Clase 2) + Condicionales (Clase 4) =====
        # Pre-condición: la habilidad debe estar disponible; si no (retorna None) la función termina y no se gasta el turno
        habilidad = self.habilidad_para_jugador(indice_habilidad)
        if habilidad is None:
            return

        # Gasta PP, comprueba si acierta y aplica el daño (todo en aplicar_habilidad)
        if not bloqueado:
            self.aplicar_habilidad("jugador", habilidad)

        # Si el jugador cayó (por golpearse confuso) entra el siguiente; si no queda ninguno, pierde
        cayo_jugador = self.pokemon_jugador.esta_debilitado()
        cayo_ia = self.pokemon_ia.esta_debilitado()
        if cayo_jugador and not self._reemplazar_jugador():
            return

        # ===== TEMA: Condicionales (Clase 4) + Listas (Clase 11) =====
        # if anidado; len() y los índices de la lista del equipo
        # Si el rival se debilita: entra el siguiente de su equipo o, si no quedan, el jugador gana
        if cayo_ia:
            if not self._reemplazar_ia():
                return
            # El Pokémon nuevo del rival entra sin atacar: el primer movimiento es del jugador
            self.turno = "jugador"
        else:
            # Si el rival sigue en pie, le toca atacar a él
            self.turno = "ia"
        self.sub_menu = "principal"
        self._programar_residual("jugador", not cayo_jugador)

    # ===== TEMA: Condicionales (Clase 4) =====
    # Validaciones con return anticipado (pre-condiciones)
    # Cambia el Pokémon activo del jugador por el del índice nuevo_indice (gasta el turno)
    def cambiar_pokemon_jugador(self, nuevo_indice):
        # No se puede cambiar al Pokémon que ya está combatiendo
        if nuevo_indice == self.idx_activo_jugador:
            self.mensaje = "¡Ese Pokémon ya está combatiendo!"
            self.sub_menu = "principal"
            return
        
        nuevo_pokemon = self.equipo_jugador[nuevo_indice]
        # Tampoco a uno que ya está debilitado
        if nuevo_pokemon.esta_debilitado():
            self.mensaje = f"¡{nuevo_pokemon.nombre.capitalize()} está debilitado y no puede combatir!"
            self.sub_menu = "principal"
            return

        if self.pokemon_jugador.atrapado > 0:
            self.mensaje = f"¡{self.pokemon_jugador.nombre.capitalize()} está atrapado y no puede salir!"
            self.sub_menu = "principal"
            return
        self.pokemon_jugador.limpiar_estados()
        # La vida y los PP del que sale se quedan guardados en el propio Pokémon; se carga el nuevo
        self.idx_activo_jugador = nuevo_indice
        self.cargar_pokemons_activos()
        self.mensaje = f"¡Adelante, {self.pokemon_jugador.nombre.capitalize()}!"
        # Cambiar de Pokémon gasta el turno: ahora ataca el rival
        self.turno = "ia"
        self.sub_menu = "principal"

    # ===== TEMA: Funciones (Clase 7) =====
    # Parámetro opcional (habilidad=None): si no llega, se elige al azar
    # Turno del rival. La interfaz puede elegir la habilidad antes (para animarla); si no, se elige al azar
    def turno_ia(self, habilidad=None, bloqueado=False):
        # Turno de la ia (la interfaz puede elegir la habilidad antes, para animarla)
        if self.turno != "ia":
            return

        # Si no llegó habilidad, el rival elige una según sus PP y su vida
        if habilidad is None:
            habilidad = self.elegir_habilidad_ia()

        # Misma lógica que el jugador (PP, acierto y daño), pero con el bando "ia"
        if not bloqueado:
            self.aplicar_habilidad("ia", habilidad)

        cayo_ia = self.pokemon_ia.esta_debilitado()
        cayo_jugador = self.pokemon_jugador.esta_debilitado()
        # Si el rival cayó (por golpearse confuso) entra el siguiente de su equipo (o el jugador gana)
        if cayo_ia and not self._reemplazar_ia():
            return
        # Si cae el Pokémon del jugador: entra el primero vivo del equipo o, si no queda ninguno, se pierde
        if cayo_jugador:
            if not self._reemplazar_jugador():
                return
            # Quien debilitó al Pokémon contrario ataca primero al que entra
            self.turno = "ia"
        else:
            self.turno = "jugador"
        self._programar_residual("ia", not cayo_ia)