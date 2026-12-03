# ----------------- HISTORIA: POKÉMON UMA EDITION (CRÓNICAS DEL CAMPUS) -----------------
# Módulo narrativo desacoplado de la lógica de renderizado.
# Etapas del Acto I (estilo clásico Pokémon):
#   0 -> Prólogo (en Laboratorio UMA): elegir tu Pokémon inicial de la mesa del Prof. Ávila.
#   1 -> Cap. 1A (en Laboratorio UMA): primer combate contra el Rival Alex (Nv. 5).
#   2 -> Cap. 1B: salir al Campus UMA, entrar al FARMATODO y hablar con la Farmacéutica.
#   3 -> Cap. 2:  recorrer El Ávila (norte) y La Guaira (este) y vencer a sus encargados.
#   4 -> Cap. 3:  entrar al GIMNASIO UMA, superar a los discípulos y retar al Líder Añil.
#   5 -> Epílogo Acto I: Medalla Añil ganada, exploración libre y revanchas abiertas.

OBJETIVOS_HISTORIA = {
    0: "Prólogo: Acércate a la mesa del Laboratorio UMA y elige tu Pokémon inicial (tecla E).",
    1: "Cap. 1: ¡Tu primer combate! Habla con el Rival Alex en el laboratorio.",
    2: "Cap. 1: Sal al Campus, entra al FARMATODO y habla con la Farmacéutica (tecla B: Bici).",
    3: "Cap. 2: Vence a los encargados de El Ávila (norte) y La Guaira (este) ({avance}/2).",
    4: "Cap. 3: El GIMNASIO UMA está abierto. ¡Entra y reta al Líder Añil!",
    5: "Acto I completado: ¡Medalla Añil ganada! Captura, evoluciona y explora todo el mapa.",
}

TEXTO_INTRO_LAB = (
    "Prof. Ávila: ¡Bienvenido al Laboratorio UMA, {nombre}! "
    "Una sobrecarga misteriosa en los generadores alteró a los Pokémon desde El Ávila hasta La Guaira. "
    "Acércate a la mesa central y pulsa E sobre una de las 3 Poké Balls para elegir a tu compañero inicial."
)

# El Rival elige el inicial MÁS DÉBIL frente al tipo que escogió el jugador
RIVAL_POR_INICIAL = {
    "charmander": "bulbasaur",
    "squirtle": "charmander",
    "bulbasaur": "squirtle",
}


class GestorHistoria:
    """Administra el progreso narrativo, banderas de eventos y diálogos contextuales."""

    def __init__(self):
        self.etapa = 0
        self.inicial_elegido = None
        self.rival_lab_vencido = False
        self.kit_farmatodo_recibido = False
        self.rutas_completadas = set()   # {"avila", "guaira"}
        self.rival_ruta_vencido = False
        self.gimnasio_vencido = False

    def objetivo_actual(self):
        plantilla = OBJETIVOS_HISTORIA.get(self.etapa, OBJETIVOS_HISTORIA[5])
        return plantilla.format(avance=len(self.rutas_completadas))

    def gimnasio_desbloqueado(self):
        return self.etapa >= 4

    def al_elegir_inicial(self, especie):
        self.inicial_elegido = especie
        if self.etapa < 1:
            self.etapa = 1
        rival_poke = RIVAL_POR_INICIAL.get(especie, "pikachu")
        return (
            f"¡Recibiste a {especie.capitalize()}! "
            f"Rival Alex: ¡Genial! Entonces yo elijo a {rival_poke.capitalize()}. "
            "¡Ven a hablar conmigo para nuestro primer combate aquí mismo!"
        )

    def al_hablar_profesor_lab(self, jugador):
        if self.etapa == 0:
            return (
                f"Prof. Ávila: {jugador.nombre}, elige una de las 3 Poké Balls sobre la mesa "
                "(Charmander, Squirtle o Bulbasaur) acercándote y pulsando E."
            )
        if self.etapa == 1:
            return (
                "Prof. Ávila: ¡Excelente elección! Habla con el Rival Alex aquí en el laboratorio "
                "para tu primer combate de práctica."
            )
        return self.al_hablar_profesor(jugador)

    def al_hablar_profesor(self, jugador):
        if self.etapa <= 2:
            return (
                f"Prof. Ávila: Ya tienes 5 Poké Balls y tu Bicicleta (pulsa B en exteriores). "
                "Pasa por dentro del FARMATODO (oeste) y habla con la Farmacéutica para recibir tu kit, "
                "y recuerda que en EXCELSIOR GAMA (este) la Enfermera cura gratis a tu equipo."
            )
        if self.etapa == 3:
            faltan = []
            if "avila" not in self.rutas_completadas:
                faltan.append("El Ávila (norte)")
            if "guaira" not in self.rutas_completadas:
                faltan.append("La Guaira (este)")
            return (
                f"Prof. Ávila: Necesitamos los reportes de {', '.join(faltan)}. "
                "Usa Poké Balls en la hierba alta para capturar más compañeros (hasta 3 en tu equipo) "
                "y súbelos de nivel para verlos evolucionar."
            )
        if self.etapa == 4:
            return (
                "Prof. Ávila: ¡Los generadores se estabilizaron! El GIMNASIO UMA está abierto. "
                "Entra, supera a sus entrenadores y reta al Líder Añil."
            )
        return (
            f"Prof. Ávila: ¡Orgullo universitario, {jugador.nombre}! Con la Medalla Añil eres referente del campus. "
            "Explora los Médanos del sur y las Colinas del oeste en bici para capturar Pokémon más fuertes."
        )

    def al_hablar_farmaceutica(self, jugador):
        """Entrega el kit gratuito la primera vez que hablas con la Farmacéutica dentro de Farmatodo."""
        if not self.kit_farmatodo_recibido and self.etapa >= 2:
            self.kit_farmatodo_recibido = True
            jugador.mochila["pocion"] = jugador.mochila.get("pocion", 0) + 2
            if self.etapa < 3:
                self.etapa = 3
            return (
                "Farmacéutica de Farmatodo: ¡Hola! El Prof. Ávila nos avisó que salías a las rutas. "
                "Aquí tienes tu kit de cortesía (+2 Pociones). ¿Deseas comprar algo más?"
            )
        return "Farmacéutica de Farmatodo: ¡Bienvenido a Farmatodo! ¿Qué deseas llevar hoy?"

    def al_vencer_entrenador(self, npc_id, jugador=None):
        """Actualiza la historia tras derrotar a un entrenador narrativo."""
        if npc_id == "rival_lab":
            self.rival_lab_vencido = True
            if self.etapa < 2:
                self.etapa = 2
            if jugador is not None:
                jugador.tiene_bici = True
                jugador.mochila["pokeball"] = jugador.mochila.get("pokeball", 0) + 5
            return (
                "Prof. Ávila: ¡Gran primer combate! Toma 5 Poké Balls para capturar salvajes "
                "y tu BICICLETA UMA (pulsa B cuando salgas al exterior). "
                "Sal por el tapete rojo y pasa por dentro del FARMATODO al oeste."
            )
        if npc_id == "rival_uma":
            self.rival_ruta_vencido = True
            return (
                "Rival Alex: ¡Cada vez eres más fuerte! Sigue subiendo a El Ávila "
                "y luego ve a La Guaira para abrir el Gimnasio UMA."
            )
        if npc_id == "encargado_avila":
            self.rutas_completadas.add("avila")
            if len(self.rutas_completadas) >= 2 and self.etapa < 4:
                self.etapa = 4
                return (
                    "Guía del Ávila: ¡Impresionante! Con este reporte y el de la costa ya tenemos todo. "
                    "¡Acaban de reabrir el GIMNASIO UMA en la plaza central!"
                )
            return (
                "Guía del Ávila: El generador de El Ávila quedó estable. "
                "Ahora ve hacia la costa de La Guaira (este) para ayudar al otro equipo."
            )
        if npc_id == "encargada_guaira":
            self.rutas_completadas.add("guaira")
            if len(self.rutas_completadas) >= 2 and self.etapa < 4:
                self.etapa = 4
                return (
                    "Capitana Marisol: ¡Tremendo combate! Reporte completado. "
                    "¡El GIMNASIO UMA ya abrió sus puertas para retar al Líder Añil!"
                )
            return (
                "Capitana Marisol: La costa volvió a la normalidad. "
                "Falta revisar el puesto del Parque Nacional El Ávila al norte."
            )
        return None

    def al_vencer_gimnasio(self):
        self.gimnasio_vencido = True
        if self.etapa < 5:
            self.etapa = 5
