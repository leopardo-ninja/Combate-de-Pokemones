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
PP_ESTADO = 3          # Habilidades de Estado (ahora son el Escudo): pocos usos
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
PRECISION_ESTADO = 100
ESQUIVA_POR_VELOCIDAD = 0.15   # Puntos de esquiva por cada punto de velocidad que el defensor le saca al atacante
ESQUIVA_MAX = 15               # Tope de esquiva por velocidad (en puntos porcentuales)

# ----------------- ESCUDO (las habilidades de Estado) -----------------
# ===== TEMA: Expresiones y operadores (Clase 3) =====
# El Escudo bloquea el siguiente ataque que reciba el Pokémon y lo cura un poco, más si está en estado crítico
ESCUDO_CURA = 0.10            # Cura normal: % de la vida máxima
ESCUDO_CURA_CRITICO = 0.25    # Cura si está en estado crítico: % de la vida máxima
UMBRAL_CRITICO = 0.30         # Estado crítico: vida por debajo de este % de la vida máxima
IA_UMBRAL_ESCUDO = 0.50       # El rival solo usa el Escudo cuando le queda este % de vida o menos
IA_PROB_FUERTE = 0.30         # Probabilidad de que el rival use la habilidad fuerte cuando le quedan PP (baja para que no gaste los 5 usos de golpe)

# ===== TEMA: Tuplas (Clase 11) =====
# Habilidad de emergencia: igual que las demás es una tupla (nombre, potencia, tipo). No tiene PP y se usa cuando no queda ninguna opción
FORCEJEO = ("Forcejeo", 50, "Normal")


# ===== TEMA: Funciones (Clase 7) + Algoritmos: pre y post condiciones (Clase 2) =====
# Entrada: la tupla de una habilidad. Salida (post-condición): True solo si es un ataque (no de Estado) con potencia desde POTENCIA_FUERTE
# Dice si una habilidad es la "fuerte" (la de más potencia y menos PP)
def es_fuerte(habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad
    return tipo_habilidad != "Estado" and potencia >= POTENCIA_FUERTE


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Algoritmos: pre y post condiciones (Clase 2) =====
# Entrada: la tupla de una habilidad. Salida (post-condición): un entero > 0; los if con return van de la más específica a la más general
# Devuelve los PP (usos por combate) de una habilidad según su tipo y su potencia
def calcular_pp(habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad
    # Las de Estado tienen potencia 0, por eso se revisan primero
    if tipo_habilidad == "Estado":
        return PP_ESTADO
    if potencia >= POTENCIA_FUERTE:
        return PP_FUERTE
    if potencia >= POTENCIA_MEDIA:
        return PP_MEDIO
    return PP_BASICO


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Algoritmos: pre y post condiciones (Clase 2) =====
# Entrada: la tupla de una habilidad. Salida (post-condición): un porcentaje entre 0 y 100
# Devuelve el porcentaje base de acierto de una habilidad según su tipo y su potencia
def calcular_precision(habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad
    if tipo_habilidad == "Estado":
        return PRECISION_ESTADO
    if potencia >= POTENCIA_FUERTE:
        return PRECISION_FUERTE
    if potencia >= POTENCIA_MEDIA:
        return PRECISION_MEDIO
    return PRECISION_BASICO


# ===== TEMA: Funciones (Clase 7) + Tuplas (Clase 11) + Diccionarios (Clase 11) =====
# Retorna dos valores como tupla: (probabilidad de acierto, puntos de esquiva). La esquiva solo aparece si el defensor es más rápido
# Probabilidad final = precisión de la habilidad - esquiva por velocidad (un defensor veloz esquiva más)
def calcular_prob_acierto(atacante, defensor, habilidad):
    precision = calcular_precision(habilidad)
    # Diferencia de velocidad a favor del defensor; max() evita que sea negativa y min() la limita al tope
    ventaja_defensor = (defensor.velocidad - atacante.velocidad) * ESQUIVA_POR_VELOCIDAD
    esquiva = min(max(ventaja_defensor, 0), ESQUIVA_MAX)
    return precision - esquiva, esquiva


# ===== TEMA: Funciones (Clase 7) + Tuplas (Clase 11) =====
# Desempaqueta la tupla habilidad; retorna dos valores (daño, multiplicador) como tupla
# Calcula el daño de una habilidad. La usan tanto el jugador como la IA, así el cálculo está solo aquí
# atacante y defensor son objetos Pokemon del catálogo; habilidad es (nombre, potencia, tipo)
# Devuelve (daño, multiplicador de tipos)
def calcular_daño(atacante, defensor, habilidad):
    nombre_habilidad, potencia, tipo_habilidad = habilidad

    # ===== TEMA: Condicionales (Clase 4) =====
    # return anticipado: si es de Estado el daño es 0
    # Las habilidades de Estado no hacen daño
    if tipo_habilidad == "Estado":
        return 0, 1.0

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

    # Bono por usar una habilidad del propio tipo
    bono = 1.0
    if tipo_habilidad == atacante.tipo:
        bono = BONO_STAB

    # min() y max() mantienen la proporción ataque/defensa entre RATIO_MIN y RATIO_MAX para que las estadísticas extremas no rompan el balance
    proporcion = min(max(ataque / defensa, RATIO_MIN), RATIO_MAX)
    daño = int(potencia * proporcion * FACTOR_DAÑO * multiplicador * bono)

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
        # Cada Pokémon guarda su propio estado (vida, PP y escudo): aquí se deja listo para empezar.
        # Los PP salen de una lista con un valor por habilidad (misma posición que en su lista 'habilidades'); se crea con una comprensión
        for pokemon in self.equipo_jugador + self.equipo_ia:
            pokemon.preparar_para_combate([calcular_pp(habilidad) for habilidad in pokemon.habilidades])

        # ===== TEMA: Listas (Clase 11) + Tuplas (Clase 11) =====
        # Lista de tuplas que se va llenando con append
        # Sucesos para que la interfaz los anime, ej: ("daño", "ia", 30)
        self.eventos = []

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
    # Retorna una lista de índices (posiciones en la lista de 4 habilidades); for + range, append y varias condiciones
    # Índices de las habilidades que el bando puede usar ahora: las que tienen PP y el Escudo solo si no lo tiene ya activo
    def indices_usables(self, bando):
        pokemon = self.pokemon_de(bando)
        usables = []
        for indice in range(len(pokemon.habilidades)):
            habilidad = pokemon.habilidades[indice]
            if habilidad[2] == "Estado":
                if pokemon.pp[indice] > 0 and not pokemon.escudo:
                    usables.append(indice)
            elif pokemon.pp[indice] > 0:
                usables.append(indice)
        return usables

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Listas (Clase 11) =====
    # Retorna la tupla de la habilidad, FORCEJEO si no se puede usar ninguna o None si esa habilidad no está disponible
    # Decide qué habilidad usa el jugador (indice_habilidad es su posición en la lista de 4 habilidades)
    def habilidad_para_jugador(self, indice_habilidad):
        usables = self.indices_usables("jugador")
        # Sin ninguna opción se usa Forcejeo, así el combate nunca se queda trabado
        if not usables:
            return FORCEJEO
        # Esa habilidad se puede usar: se devuelve su tupla (nombre, potencia, tipo)
        if indice_habilidad in usables:
            return self.pokemon_jugador.habilidades[indice_habilidad]
        # No está disponible (sin PP o ya hay escudo)
        return None

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
    # Retorna el texto que explica por qué el jugador no puede usar esa habilidad (la interfaz lo muestra en la barra de mensajes)
    def mensaje_no_disponible(self, indice_habilidad):
        pokemon = self.pokemon_jugador
        habilidad = pokemon.habilidades[indice_habilidad]
        if habilidad[2] == "Estado" and pokemon.escudo:
            return f"¡{pokemon.nombre.capitalize()} ya tiene el escudo activo!"
        return f"¡No quedan PP en {habilidad[0]}!"

    # ===== TEMA: Listas (Clase 11) + Funciones (Clase 7) =====
    # Lista con las habilidades usables; random.choice elige una. El rival a veces elige la fuerte (si le quedan PP) y solo usa el Escudo con poca vida
    # El rival elige entre las habilidades que puede usar (Forcejeo si no puede ninguna)
    def elegir_habilidad_ia(self):
        usables = self.indices_usables("ia")
        if not usables:
            return FORCEJEO
        habilidades = self.pokemon_ia.habilidades
        opciones = []
        for indice in usables:
            habilidad = habilidades[indice]
            if habilidad[2] == "Estado":
                # El Escudo solo tiene sentido con la vida baja
                if self.pokemon_ia.hp_actual <= self.pokemon_ia.hp * IA_UMBRAL_ESCUDO:
                    opciones.append(habilidad)
            else:
                opciones.append(habilidad)
        # Si el filtro dejó la lista vacía (solo quedaba el Escudo), se usa lo que haya
        if not opciones:
            opciones = [habilidades[indice] for indice in usables]
        # Con la fuerte disponible la usa con probabilidad IA_PROB_FUERTE (no siempre, para no ser predecible)
        fuertes = [habilidad for habilidad in opciones if es_fuerte(habilidad)]
        if fuertes and random.random() < IA_PROB_FUERTE:
            return random.choice(fuertes)
        return random.choice(opciones)

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) + Diccionarios (Clase 11) =====
    # Aplica una habilidad de "bando" ("jugador" o "ia") sobre el otro: PP, escudo, acierto, daño y mensajes.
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

        # ===== TEMA: Condicionales (Clase 4) + Expresiones y operadores (Clase 3) =====
        # Habilidad de Estado = Escudo: bloquea el siguiente ataque recibido y cura (más si está en estado crítico)
        if tipo_habilidad == "Estado":
            if atacante.hp_actual <= atacante.hp * UMBRAL_CRITICO:
                cura = int(atacante.hp * ESCUDO_CURA_CRITICO)
            else:
                cura = int(atacante.hp * ESCUDO_CURA)
            # min() evita pasar de la vida máxima; la cura real puede ser menor que la calculada
            cura_real = min(cura, atacante.hp - atacante.hp_actual)
            atacante.hp_actual = atacante.hp_actual + cura_real
            atacante.escudo = True
            if cura_real > 0:
                self.eventos.append(("curar", bando, cura_real, 1.0))
            self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}! Se protege con un escudo y recupera {cura_real} HP."
        else:
            # ===== TEMA: Condicionales (Clase 4) + Funciones (Clase 7) =====
            # random.random() da un número entre 0 y 1; si el "dado" (0-100) cae en o por encima de la probabilidad, el ataque falla
            prob_acierto, esquiva = calcular_prob_acierto(atacante, defensor, habilidad)
            if random.random() * 100 >= prob_acierto:
                self.eventos.append(("fallo", rival, 0, 1.0))
                if esquiva > 0:
                    self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}! ¡{etiqueta_defensor} lo esquivó!"
                else:
                    self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}, pero falló!"
            # Si el defensor tenía el Escudo activo, bloquea el golpe y el escudo se gasta
            elif defensor.escudo:
                defensor.escudo = False
                self.eventos.append(("escudo", rival, 0, 1.0))
                self.mensaje = f"¡{etiqueta_atacante} usó {nombre_habilidad}! ¡El escudo de {etiqueta_defensor} bloqueó el ataque!"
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

    # ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
    # if/else anidados; la tupla habilidad se desempaqueta
    # Ejecuta la habilidad del jugador (indice_habilidad es su posición en la lista de 4 habilidades)
    def ejecutar_turno(self, indice_habilidad):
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

        # Gasta PP, comprueba si acierta, el escudo del rival y aplica el daño (todo en aplicar_habilidad)
        self.aplicar_habilidad("jugador", habilidad)

        # ===== TEMA: Condicionales (Clase 4) + Listas (Clase 11) =====
        # if anidado; len() y los índices de la lista del equipo
        # Si el rival se debilita: entra el siguiente de su equipo o, si no quedan, el jugador gana
        if self.pokemon_ia.esta_debilitado():
            if self.idx_activo_ia < len(self.equipo_ia) - 1:
                self.idx_activo_ia += 1
                self.cargar_pokemons_activos()
                self.mensaje = f"¡El rival envió a {self.pokemon_ia.nombre.capitalize()}!"
                # El Pokémon nuevo del rival ataca enseguida (así el jugador no recibe un turno doble gratis al debilitar a un rival)
                self.turno = "ia"
                self.sub_menu = "principal"
                return
            else:
                self.mensaje = "¡Has derrotado a todos los rivales! ¡Victoria!"
                self.turno = "fin"
                return

        # Si el rival sigue en pie, le toca atacar a él
        self.turno = "ia"
        self.sub_menu = "principal"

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

        # El escudo del que sale se pierde (su vida, PP y energía se quedan guardados en el propio Pokémon) y se carga el nuevo
        self.pokemon_jugador.escudo = False
        self.idx_activo_jugador = nuevo_indice
        self.cargar_pokemons_activos()
        self.mensaje = f"¡Adelante, {self.pokemon_jugador.nombre.capitalize()}!"
        # Cambiar de Pokémon gasta el turno: ahora ataca el rival
        self.turno = "ia"
        self.sub_menu = "principal"

    # ===== TEMA: Funciones (Clase 7) =====
    # Parámetro opcional (habilidad=None): si no llega, se elige al azar
    # Turno del rival. La interfaz puede elegir la habilidad antes (para animarla); si no, se elige al azar
    def turno_ia(self, habilidad=None):
        # Turno de la ia (la interfaz puede elegir la habilidad antes, para animarla)
        if self.turno != "ia":
            return

        # Si no llegó habilidad, el rival elige una según sus PP y su vida
        if habilidad is None:
            habilidad = self.elegir_habilidad_ia()

        # Misma lógica que el jugador (PP, acierto, escudo y daño), pero con el bando "ia"
        self.aplicar_habilidad("ia", habilidad)

        # ===== TEMA: Bucles (Clase 4) + Listas (Clase 11) =====
        # for/range con break: busca el primer Pokémon vivo; -1 indica que no queda ninguno
        # Si cae el Pokémon del jugador: entra el primero vivo del equipo o, si no queda ninguno, se pierde
        if self.pokemon_jugador.esta_debilitado():
            # -1 significa que no queda ningún Pokémon vivo para reemplazarlo
            siguiente_indice = -1
            for indice in range(len(self.equipo_jugador)):
                if not self.equipo_jugador[indice].esta_debilitado() and indice != self.idx_activo_jugador:
                    siguiente_indice = indice
                    break

            if siguiente_indice != -1:
                self.idx_activo_jugador = siguiente_indice
                self.cargar_pokemons_activos()
                self.mensaje = f"¡{self.pokemon_jugador.nombre.capitalize()} entra al combate!"
                self.turno = "jugador"
            else:
                self.mensaje = "¡Tu equipo ha caído debilitado! Derrota..."
                self.turno = "fin"
        else:
            self.turno = "jugador"