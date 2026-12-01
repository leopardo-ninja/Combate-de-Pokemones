# ----------------- BASE DE DATOS DE LOS 153 POKÉMON -----------------


# ===== TEMA: Tuplas (Clase 11) =====
# Cuarta habilidad de todos los Pokémon: la Poción. Es una tupla (nombre, potencia, tipo) compartida por los 153 (una tupla no se puede modificar,
# así que compartirla es seguro). No hace daño: cura un poco y activa un escudo que bloquea el siguiente ataque (ver motor_combate.py).
# Para cambiarle el nombre a todos los Pokémon a la vez basta con cambiarlo aquí
POCION = ("Recuperación", 0, "Estado")


# ===== TEMA: Funciones =====
# La categoría se calcula sola a partir de la suma de estadísticas, así no hay que escribirla en cada Pokémon.
# Para cambiar los límites o los legendarios basta con tocar estas dos líneas.
LEGENDARIOS = ("moltres", "zapdos", "articuno", "mewtwo", "mew")
LIMITE_NORMAL = 400   # suma menor a esto = DÉBIL, igual o mayor = NORMAL


def calcular_categoria(nombre, suma_estadisticas):
    if nombre in LEGENDARIOS:
        return "LEGENDARIO"
    if suma_estadisticas < LIMITE_NORMAL:
        return "DÉBIL"
    return "NORMAL"


# ===== TEMA: POO (Clase 16) =====
# Cada Pokémon es un objeto de la clase Pokemon. Guarda dos cosas:
#   1) sus datos fijos (nombre, tipo, categoría, estadísticas, descripción y habilidades)
#   2) su estado durante el combate (vida actual, PP y escudo), que se reinicia al empezar cada combate
# nombre: "charmander" (igual que el nombre de su imagen). habilidades: lista de tuplas (nombre, potencia, tipo)
# categoria: "DÉBIL", "NORMAL" o "LEGENDARIO". No se pasa al crear el Pokémon: la calcula calcular_categoria() con la suma de estadísticas y la lista LEGENDARIOS.
# El rival la usa para elegir su equipo: por cada Pokémon del jugador escoge uno de la misma categoría (ver motor_combate.py)
class Pokemon:

    def __init__(self, nombre, tipo, hp, ataque, defensa, atk_esp, def_esp, velocidad, desc, habilidades):
        # Datos fijos
        self.nombre = nombre
        self.tipo = tipo
        self.hp = hp
        self.ataque = ataque
        self.defensa = defensa
        self.atk_esp = atk_esp
        self.def_esp = def_esp
        self.velocidad = velocidad
        self.desc = desc
        self.habilidades = habilidades
        self.categoria = calcular_categoria(nombre, self.poder())  # se calcula sola, no se escribe a mano

        # Estado del combate (se deja listo con preparar_para_combate)
        self.hp_actual = hp
        self.pp = []            # usos que le quedan a cada habilidad (misma posición que en 'habilidades')
        self.pp_max = []        # usos con los que empezó el combate (para mostrar "5/5")
        self.escudo = False

    # Suma de las 6 estadísticas: mide qué tan fuerte es el Pokémon
    def poder(self):
        return self.hp + self.ataque + self.defensa + self.atk_esp + self.def_esp + self.velocidad

    # True si se quedó sin vida
    def esta_debilitado(self):
        return self.hp_actual <= 0

    # Deja al Pokémon como nuevo para empezar un combate: vida completa, los PP que le pasan (uno por habilidad) y sin escudo
    def preparar_para_combate(self, pp):
        self.hp_actual = self.hp
        self.pp = list(pp)
        self.pp_max = list(pp)
        self.escudo = False


# ===== TEMA: Listas (Clase 11) =====
# Lista con los 153 Pokémon (objetos Pokemon). Van agrupados por tipo y en el mismo orden en que se ven en la selección y en la Pokédex.
# Cada habilidad es (nombre, potencia, tipo); la cuarta siempre es la Poción (tipo "Estado", potencia 0): no hace daño, cura y da un escudo
LISTA_POKEMONS = [
    Pokemon(
        nombre="charmander", tipo="Fuego",
        hp=39, ataque=52, defensa=43, atk_esp=60, def_esp=50, velocidad=65,
        desc="Criatura de naturaleza cálida que habita en zonas montañosas y rocosas. La llama en la punta de su cola refleja su estado vital y anímico.",
        habilidades=[("Arañazo", 45, "Normal"), ("Lanzallamas", 65, "Fuego"), ("Envite Ígneo", 110, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="charmeleon", tipo="Fuego",
        hp=58, ataque=64, defensa=58, atk_esp=80, def_esp=65, velocidad=80,
        desc="Lagarto de carácter fiero que se enfurece con facilidad. La llama de su cola se aviva a medida que acumula victorias.",
        habilidades=[("Arañazo", 45, "Normal"), ("Lanzallamas", 65, "Fuego"), ("Envite Ígneo", 110, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="charizard", tipo="Fuego",
        hp=78, ataque=84, defensa=78, atk_esp=109, def_esp=85, velocidad=100,
        desc="Dragón alado cuyas llamas arden con más fuerza tras cada combate duro. Surca los cielos buscando rivales a su altura.",
        habilidades=[("Arañazo", 45, "Normal"), ("Lanzallamas", 65, "Fuego"), ("Envite Ígneo", 110, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="vulpix", tipo="Fuego",
        hp=38, ataque=41, defensa=40, atk_esp=50, def_esp=65, velocidad=65,
        desc="Ágil zorro de pelaje rojizo que manipula llamas internas a voluntad. Al nacer posee una sola cola que se ramifica con los años.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Ascuas", 60, "Fuego"), ("Giro Fuego", 105, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="ninetales", tipo="Fuego",
        hp=73, ataque=76, defensa=75, atk_esp=81, def_esp=100, velocidad=100,
        desc="Zorro de nueve colas y pelaje dorado. Cuenta la leyenda que puede vivir mil años.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Ascuas", 60, "Fuego"), ("Giro Fuego", 105, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="growlithe", tipo="Fuego",
        hp=55, ataque=70, defensa=45, atk_esp=70, def_esp=50, velocidad=60,
        desc="Fiel canino dotado de un valor inquebrantable. Protege su territorio con fiereza y guarda un fuerte lazo de lealtad con su cuidador.",
        habilidades=[("Mordisco", 50, "Normal"), ("Colmillo Ígneo", 70, "Fuego"), ("Envite Ígneo", 120, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="arcanine", tipo="Fuego",
        hp=90, ataque=110, defensa=80, atk_esp=100, def_esp=80, velocidad=95,
        desc="Canino majestuoso de pelaje anaranjado, famoso por su velocidad. Recorre enormes distancias sin cansarse y defiende a los suyos con bravura.",
        habilidades=[("Mordisco", 50, "Normal"), ("Colmillo Ígneo", 70, "Fuego"), ("Envite Ígneo", 120, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="ponyta", tipo="Fuego",
        hp=50, ataque=85, defensa=55, atk_esp=65, def_esp=65, velocidad=90,
        desc="Equino veloz cuyas patas y crines arden en llamas. Sus aptitudes para el galope se potencian al saltar obstáculos naturales.",
        habilidades=[("Patada", 45, "Normal"), ("Rueda Fuego", 65, "Fuego"), ("Nitrocarga", 110, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="rapidash", tipo="Fuego",
        hp=65, ataque=100, defensa=70, atk_esp=80, def_esp=80, velocidad=105,
        desc="Corcel de crin en llamas que galopa a gran velocidad. Le encanta competir con todo lo que corra.",
        habilidades=[("Patada", 45, "Normal"), ("Rueda Fuego", 65, "Fuego"), ("Nitrocarga", 110, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="magmar", tipo="Fuego",
        hp=65, ataque=95, defensa=57, atk_esp=100, def_esp=85, velocidad=93,
        desc="Habita inmerso en las profundidades de los cráteres volcánicos. Su temperatura corporal alcanza niveles extremos capaces de fundir la roca.",
        habilidades=[("Puño Certero", 50, "Normal"), ("Puño Fuego", 70, "Fuego"), ("Llamarada", 120, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="flareon", tipo="Fuego",
        hp=65, ataque=130, defensa=60, atk_esp=95, def_esp=110, velocidad=65,
        desc="Evolución de Eevee que guarda llamas en su cuerpo. Su temperatura sube muchísimo cuando se prepara para pelear.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="moltres", tipo="Fuego",
        hp=90, ataque=100, defensa=90, atk_esp=125, def_esp=85, velocidad=90,
        desc="Ave legendaria de plumaje en llamas. Se dice que su canto anuncia la llegada de la primavera.",
        habilidades=[("Ataque Rápido", 50, "Normal"), ("Lanzallamas", 70, "Fuego"), ("Llamarada", 120, "Fuego"), POCION]
    ),
    Pokemon(
        nombre="squirtle", tipo="Agua",
        hp=44, ataque=48, defensa=65, atk_esp=50, def_esp=64, velocidad=43,
        desc="Tortuga acuática cuyo caparazón hidroaerodinámico reduce la resistencia al nadar y sirve como poderosa defensa ante impactos.",
        habilidades=[("Placaje", 45, "Normal"), ("Pistola Agua", 60, "Agua"), ("Hidrobomba", 115, "Agua"), POCION]
    ),
    Pokemon(
        nombre="wartortle", tipo="Agua",
        hp=59, ataque=63, defensa=80, atk_esp=65, def_esp=80, velocidad=58,
        desc="Tortuga de cola peluda, símbolo de longevidad. Se esconde bajo el agua y esquiva golpes con soltura.",
        habilidades=[("Placaje", 45, "Normal"), ("Pistola Agua", 60, "Agua"), ("Hidrobomba", 115, "Agua"), POCION]
    ),
    Pokemon(
        nombre="blastoise", tipo="Agua",
        hp=79, ataque=83, defensa=100, atk_esp=85, def_esp=105, velocidad=78,
        desc="Tortuga acorazada con cañones de agua en el caparazón. Dispara chorros a presión capaces de atravesar el acero.",
        habilidades=[("Placaje", 45, "Normal"), ("Pistola Agua", 60, "Agua"), ("Hidrobomba", 115, "Agua"), POCION]
    ),
    Pokemon(
        nombre="psyduck", tipo="Agua",
        hp=50, ataque=52, defensa=48, atk_esp=65, def_esp=50, velocidad=55,
        desc="Criatura despistada que sufre jaquecas crónicas. Cuando el dolor de cabeza llega al límite, libera ondas de poder psíquico oculto.",
        habilidades=[("Arañazo", 40, "Normal"), ("Surf", 65, "Agua"), ("Hidropulso", 110, "Agua"), POCION]
    ),
    Pokemon(
        nombre="golduck", tipo="Agua",
        hp=80, ataque=82, defensa=78, atk_esp=95, def_esp=80, velocidad=85,
        desc="Nadador veloz de patas palmeadas que surca los lagos con elegancia. Alcanza su máxima rapidez cuando se concentra.",
        habilidades=[("Arañazo", 40, "Normal"), ("Surf", 65, "Agua"), ("Hidropulso", 110, "Agua"), POCION]
    ),
    Pokemon(
        nombre="poliwag", tipo="Agua",
        hp=40, ataque=50, defensa=40, atk_esp=40, def_esp=40, velocidad=90,
        desc="Anfibio de piel traslúcida que permite observar su órgano vital en espiral. Se desenvuelve con soltura en corrientes fluviales.",
        habilidades=[("Bofetón", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidrobomba", 120, "Agua"), POCION]
    ),
    Pokemon(
        nombre="poliwhirl", tipo="Agua",
        hp=65, ataque=65, defensa=65, atk_esp=50, def_esp=50, velocidad=90,
        desc="Anfibio de piel húmeda y brillante. La espiral de su vientre gira y puede hipnotizar al rival.",
        habilidades=[("Bofetón", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidrobomba", 120, "Agua"), POCION]
    ),
    Pokemon(
        nombre="poliwrath", tipo="Agua",
        hp=90, ataque=95, defensa=95, atk_esp=70, def_esp=90, velocidad=70,
        desc="Luchador acuático de músculos muy desarrollados. Es un gran nadador que apenas se cansa.",
        habilidades=[("Bofetón", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidrobomba", 120, "Agua"), POCION]
    ),
    Pokemon(
        nombre="horsea", tipo="Agua",
        hp=30, ataque=40, defensa=70, atk_esp=70, def_esp=25, velocidad=60,
        desc="Pequeño habitante marino que nada oscilando su aleta dorsal. Ante amenazas inminentes, expulsa chorros de tinta para camuflarse.",
        habilidades=[("Pistola Agua", 45, "Agua"), ("Rayos Burbuja", 65, "Agua"), ("Hidrobomba", 115, "Agua"), POCION]
    ),
    Pokemon(
        nombre="seadra", tipo="Agua",
        hp=55, ataque=65, defensa=95, atk_esp=95, def_esp=45, velocidad=85,
        desc="Criatura marina de espinas venenosas que crea remolinos al nadar. Se mueve con sigilo entre las corrientes.",
        habilidades=[("Pistola Agua", 45, "Agua"), ("Rayos Burbuja", 65, "Agua"), ("Hidrobomba", 115, "Agua"), POCION]
    ),
    Pokemon(
        nombre="staryu", tipo="Agua",
        hp=30, ataque=45, defensa=55, atk_esp=70, def_esp=55, velocidad=85,
        desc="Misterioso organismo marino con simetría estelar. Su núcleo central emite pulsos lumínicos durante las horas nocturnas.",
        habilidades=[("Rapidez", 45, "Normal"), ("Pistola Agua", 60, "Agua"), ("Rayo Hielo", 110, "Hielo"), POCION]
    ),
    Pokemon(
        nombre="starmie", tipo="Agua",
        hp=60, ataque=75, defensa=85, atk_esp=100, def_esp=85, velocidad=115,
        desc="Estrella marina cuyo núcleo brilla con varios colores. Algunos creen que su origen está en el espacio.",
        habilidades=[("Rapidez", 45, "Normal"), ("Pistola Agua", 60, "Agua"), ("Rayo Hielo", 110, "Hielo"), POCION]
    ),
    Pokemon(
        nombre="tentacool", tipo="Agua",
        hp=40, ataque=40, defensa=35, atk_esp=50, def_esp=100, velocidad=70,
        desc="Medusa marina casi transparente que flota con las corrientes. Sus tentáculos paralizan a quien se acerca demasiado.",
        habilidades=[("Constricción", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="tentacruel", tipo="Agua",
        hp=80, ataque=70, defensa=65, atk_esp=80, def_esp=120, velocidad=100,
        desc="Medusa de muchos tentáculos cargados de veneno. Atrapa a sus presas y las inmoviliza.",
        habilidades=[("Constricción", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="slowpoke", tipo="Agua",
        hp=90, ataque=65, defensa=65, atk_esp=40, def_esp=40, velocidad=15,
        desc="Criatura lenta y distraída que tarda en reaccionar a todo. Pasa los días pescando con la cola a orillas del agua.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="slowbro", tipo="Agua",
        hp=95, ataque=75, defensa=110, atk_esp=100, def_esp=80, velocidad=30,
        desc="Slowpoke con una Shellder mordiendo su cola. La mordida lo hace más listo, aunque sigue igual de distraído.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="seel", tipo="Agua",
        hp=65, ataque=45, defensa=55, atk_esp=45, def_esp=70, velocidad=45,
        desc="Mamífero marino de pelaje blanco que se desliza con soltura entre el hielo. Le encantan las aguas frías del norte.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="dewgong", tipo="Agua",
        hp=90, ataque=70, defensa=80, atk_esp=70, def_esp=95, velocidad=70,
        desc="Mamífero marino de pelaje blanco que nada con elegancia en aguas heladas. Resiste temperaturas extremas sin esfuerzo.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="shellder", tipo="Agua",
        hp=30, ataque=65, defensa=100, atk_esp=45, def_esp=25, velocidad=40,
        desc="Molusco encerrado en una concha casi indestructible. Solo abre su caparazón para atacar con su lengua.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Rayo Hielo", 105, "Hielo"), POCION]
    ),
    Pokemon(
        nombre="cloyster", tipo="Agua",
        hp=50, ataque=95, defensa=180, atk_esp=85, def_esp=45, velocidad=70,
        desc="Molusco de concha durísima cubierta de púas. Solo la abre un instante para lanzar sus ataques.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Rayo Hielo", 105, "Hielo"), POCION]
    ),
    Pokemon(
        nombre="krabby", tipo="Agua",
        hp=30, ataque=105, defensa=90, atk_esp=25, def_esp=25, velocidad=50,
        desc="Cangrejo de grandes pinzas que vive en las playas rocosas. Si pierde una pinza, le vuelve a crecer en poco tiempo.",
        habilidades=[("Bofetón", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidrobomba", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="kingler", tipo="Agua",
        hp=55, ataque=130, defensa=115, atk_esp=50, def_esp=50, velocidad=75,
        desc="Cangrejo de enorme pinza y gran fuerza. La pinza es tan pesada que a veces le cuesta controlarla.",
        habilidades=[("Bofetón", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidrobomba", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="goldeen", tipo="Agua",
        hp=45, ataque=67, defensa=60, atk_esp=35, def_esp=50, velocidad=63,
        desc="Pez de aletas largas y elegantes que nada en ríos y estanques. Su cuerno es muy resistente y lo usa para defenderse.",
        habilidades=[("Rapidez", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="seaking", tipo="Agua",
        hp=80, ataque=92, defensa=65, atk_esp=65, def_esp=80, velocidad=68,
        desc="Pez de cuerno afilado que perfora rocas para crear su nido. Nada contra la corriente sin cansarse.",
        habilidades=[("Rapidez", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="magikarp", tipo="Agua",
        hp=20, ataque=10, defensa=55, atk_esp=15, def_esp=20, velocidad=80,
        desc="Pez débil que apenas puede hacer algo más que chapotear. Aun así es muy resistente y se encuentra en cualquier lugar.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="gyarados", tipo="Agua",
        hp=95, ataque=125, defensa=79, atk_esp=60, def_esp=100, velocidad=81,
        desc="Serpiente marina de carácter violento. Cuando se enfurece, arrasa todo a su paso sin detenerse.",
        habilidades=[("Placaje", 40, "Normal"), ("Burbuja", 60, "Agua"), ("Hidropulso", 105, "Agua"), POCION]
    ),
    Pokemon(
        nombre="lapras", tipo="Agua",
        hp=130, ataque=85, defensa=80, atk_esp=85, def_esp=95, velocidad=60,
        desc="Criatura dócil y amable que transporta personas sobre el agua. Entiende el lenguaje humano y canta melodías tranquilas.",
        habilidades=[("Placaje", 45, "Normal"), ("Surf", 65, "Agua"), ("Rayo Hielo", 115, "Hielo"), POCION]
    ),
    Pokemon(
        nombre="vaporeon", tipo="Agua",
        hp=130, ataque=65, defensa=60, atk_esp=110, def_esp=95, velocidad=65,
        desc="Evolución de Eevee cuyo cuerpo se funde con el agua. Bajo la superficie se vuelve casi invisible.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="bulbasaur", tipo="Planta",
        hp=45, ataque=49, defensa=49, atk_esp=65, def_esp=65, velocidad=45,
        desc="Reptil pacífico que transporta un bulbo vegetal en el dorso. Este bulbo crece absorbiendo la luz solar durante el día.",
        habilidades=[("Placaje", 45, "Normal"), ("Látigo Cepa", 60, "Planta"), ("Rayo Solar", 115, "Planta"), POCION]
    ),
    Pokemon(
        nombre="ivysaur", tipo="Planta",
        hp=60, ataque=62, defensa=63, atk_esp=80, def_esp=80, velocidad=60,
        desc="Planta cuyo bulbo crece con la luz del sol. Cuando el capullo está a punto de florecer, su cuerpo se vuelve más fuerte.",
        habilidades=[("Placaje", 45, "Normal"), ("Látigo Cepa", 60, "Planta"), ("Rayo Solar", 115, "Planta"), POCION]
    ),
    Pokemon(
        nombre="venusaur", tipo="Planta",
        hp=80, ataque=82, defensa=83, atk_esp=100, def_esp=100, velocidad=80,
        desc="Planta de gran flor que absorbe el sol para ganar fuerza. Su aroma tiene un efecto relajante.",
        habilidades=[("Placaje", 45, "Normal"), ("Látigo Cepa", 60, "Planta"), ("Rayo Solar", 115, "Planta"), POCION]
    ),
    Pokemon(
        nombre="oddish", tipo="Planta",
        hp=45, ataque=50, defensa=55, atk_esp=75, def_esp=65, velocidad=30,
        desc="Organismo de hábitos nocturnos. Durante el día permanece enterrado absorbiendo nutrientes minerales del suelo forestal.",
        habilidades=[("Absorber", 40, "Planta"), ("Hoja Afilada", 65, "Planta"), ("Gigadrenado", 110, "Planta"), POCION]
    ),
    Pokemon(
        nombre="gloom", tipo="Planta",
        hp=60, ataque=65, defensa=70, atk_esp=85, def_esp=75, velocidad=40,
        desc="Planta de olor tan fuerte que aturde a quien se acerca. Suelta un líquido espeso cuando se siente amenazada.",
        habilidades=[("Absorber", 40, "Planta"), ("Hoja Afilada", 65, "Planta"), ("Gigadrenado", 110, "Planta"), POCION]
    ),
    Pokemon(
        nombre="vileplume", tipo="Planta",
        hp=75, ataque=80, defensa=85, atk_esp=110, def_esp=90, velocidad=50,
        desc="Flor gigante de pétalos que esparcen polen tóxico. Mientras más grande el pétalo, más potente el polen.",
        habilidades=[("Absorber", 40, "Planta"), ("Hoja Afilada", 65, "Planta"), ("Gigadrenado", 110, "Planta"), POCION]
    ),
    Pokemon(
        nombre="bellsprout", tipo="Planta",
        hp=50, ataque=75, defensa=35, atk_esp=70, def_esp=30, velocidad=40,
        desc="Planta carnívora de tallo flexible capaz de esquivar embestidas ágilmente antes de atrapar a sus presas con lianas.",
        habilidades=[("Látigo", 40, "Normal"), ("Látigo Cepa", 60, "Planta"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="weepinbell", tipo="Planta",
        hp=65, ataque=90, defensa=50, atk_esp=85, def_esp=45, velocidad=55,
        desc="Planta en forma de campana que lanza polvo venenoso. Cuelga de las ramas esperando a sus presas.",
        habilidades=[("Látigo", 40, "Normal"), ("Látigo Cepa", 60, "Planta"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="victreebel", tipo="Planta",
        hp=80, ataque=105, defensa=65, atk_esp=100, def_esp=70, velocidad=70,
        desc="Planta carnívora cuyo cuerpo es una bolsa que disuelve a sus presas. Las atrae con un aroma dulce.",
        habilidades=[("Látigo", 40, "Normal"), ("Látigo Cepa", 60, "Planta"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="tangela", tipo="Planta",
        hp=65, ataque=55, defensa=115, atk_esp=100, def_esp=40, velocidad=60,
        desc="Enigmática criatura envuelta en densas lianas azules. Si una de sus extremidades vegetales se desprende, no experimenta dolor.",
        habilidades=[("Constricción", 45, "Normal"), ("Megaagotar", 65, "Planta"), ("Látigo Cerval", 115, "Planta"), POCION]
    ),
    Pokemon(
        nombre="exeggcute", tipo="Planta",
        hp=60, ataque=40, defensa=80, atk_esp=60, def_esp=45, velocidad=40,
        desc="Conjunto de seis semillas con aspecto de frutos que se mantienen unidas y sincronizadas mediante telepatía constante.",
        habilidades=[("Confusión", 45, "Psíquico"), ("Megaagotar", 65, "Planta"), ("Psíquico", 110, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="exeggutor", tipo="Planta",
        hp=95, ataque=95, defensa=85, atk_esp=125, def_esp=75, velocidad=55,
        desc="Palmera de varias cabezas que piensan por separado. Prospera en climas tropicales y sigue creciendo bajo el sol.",
        habilidades=[("Confusión", 45, "Psíquico"), ("Megaagotar", 65, "Planta"), ("Psíquico", 110, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="pikachu", tipo="Eléctrico",
        hp=35, ataque=55, defensa=40, atk_esp=50, def_esp=50, velocidad=90,
        desc="Roedor ágil que almacena energía eléctrica en sus mejillas. Al sentirse amenazado, emite potentes descargas defensivas.",
        habilidades=[("Ataque Rápido", 45, "Normal"), ("Impactrueno", 60, "Eléctrico"), ("Trueno", 120, "Eléctrico"), POCION]
    ),
    Pokemon(
        nombre="raichu", tipo="Eléctrico",
        hp=60, ataque=90, defensa=55, atk_esp=90, def_esp=80, velocidad=110,
        desc="Roedor eléctrico que libera descargas de miles de voltios. Su cola le sirve para descargar el exceso de energía.",
        habilidades=[("Ataque Rápido", 45, "Normal"), ("Impactrueno", 60, "Eléctrico"), ("Trueno", 120, "Eléctrico"), POCION]
    ),
    Pokemon(
        nombre="magnemite", tipo="Eléctrico",
        hp=25, ataque=35, defensa=70, atk_esp=95, def_esp=55, velocidad=45,
        desc="Unidad mecánica flotante que desafía la gravedad mediante campos electromagnéticos emitidos por sus terminales laterales.",
        habilidades=[("Placaje", 40, "Normal"), ("Chispa", 65, "Eléctrico"), ("Electrocañón", 115, "Eléctrico"), POCION]
    ),
    Pokemon(
        nombre="magneton", tipo="Eléctrico",
        hp=50, ataque=60, defensa=95, atk_esp=120, def_esp=70, velocidad=70,
        desc="Tres imanes unidos por el magnetismo. Sus ondas pueden alterar el funcionamiento de los aparatos cercanos.",
        habilidades=[("Placaje", 40, "Normal"), ("Chispa", 65, "Eléctrico"), ("Electrocañón", 115, "Eléctrico"), POCION]
    ),
    Pokemon(
        nombre="voltorb", tipo="Eléctrico",
        hp=40, ataque=30, defensa=50, atk_esp=55, def_esp=55, velocidad=100,
        desc="Esfera energética inestable que guarda gran parecido con una Poké Ball. Detona ante sacudidas o estímulos bruscos.",
        habilidades=[("Placaje", 45, "Normal"), ("Impactrueno", 60, "Eléctrico"), ("Autodestrucción", 120, "Normal"), POCION]
    ),
    Pokemon(
        nombre="electrode", tipo="Eléctrico",
        hp=60, ataque=50, defensa=70, atk_esp=80, def_esp=80, velocidad=150,
        desc="Esfera que almacena tanta electricidad que estalla ante el menor golpe. Rueda a gran velocidad y suele agruparse en grandes cantidades.",
        habilidades=[("Placaje", 45, "Normal"), ("Impactrueno", 60, "Eléctrico"), ("Autodestrucción", 120, "Normal"), POCION]
    ),
    Pokemon(
        nombre="electabuzz", tipo="Eléctrico",
        hp=65, ataque=83, defensa=57, atk_esp=95, def_esp=85, velocidad=105,
        desc="Humanoide corpulento atraído por las subestaciones eléctricas. Se alimenta directamente de generadores de energía.",
        habilidades=[("Puño Certero", 50, "Normal"), ("Puño Trueno", 70, "Eléctrico"), ("Trueno", 120, "Eléctrico"), POCION]
    ),
    Pokemon(
        nombre="mareep", tipo="Eléctrico",
        hp=55, ataque=40, defensa=40, atk_esp=65, def_esp=45, velocidad=35,
        desc="Ovejita pacífica cuya suave lana acumula electricidad estática por fricción atmosférica, brillando en la oscuridad.",
        habilidades=[("Placaje", 40, "Normal"), ("Onda Shock", 60, "Eléctrico"), ("Trueno", 110, "Eléctrico"), POCION]
    ),
    Pokemon(
        nombre="jolteon", tipo="Eléctrico",
        hp=65, ataque=65, defensa=60, atk_esp=110, def_esp=95, velocidad=130,
        desc="Evolución de Eevee cuyo pelaje se eriza al acumular electricidad. Descarga rayos cuando se siente en peligro.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="zapdos", tipo="Eléctrico",
        hp=90, ataque=90, defensa=85, atk_esp=125, def_esp=90, velocidad=100,
        desc="Ave legendaria que vive entre nubes de tormenta. Dicen que cae sobre quien la desafía acompañada de rayos.",
        habilidades=[("Ataque Rápido", 50, "Normal"), ("Onda Shock", 70, "Eléctrico"), ("Trueno", 120, "Eléctrico"), POCION]
    ),
    Pokemon(
        nombre="sandshrew", tipo="Tierra",
        hp=50, ataque=75, defensa=85, atk_esp=20, def_esp=30, velocidad=40,
        desc="Mamífero cavador adaptado a entornos áridos. Al rodar sobre sí mismo absorbe impactos y amortigua caídas con su piel acorazada.",
        habilidades=[("Arañazo", 45, "Normal"), ("Disparo Lodo", 60, "Tierra"), ("Terremoto", 120, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="sandslash", tipo="Tierra",
        hp=75, ataque=100, defensa=110, atk_esp=45, def_esp=55, velocidad=65,
        desc="Roedor de púas que se enrolla como una bola para defenderse. Cava túneles en terrenos áridos.",
        habilidades=[("Arañazo", 45, "Normal"), ("Disparo Lodo", 60, "Tierra"), ("Terremoto", 120, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="geodude", tipo="Tierra",
        hp=40, ataque=80, defensa=100, atk_esp=30, def_esp=30, velocidad=20,
        desc="Formación rocosa con consciencia propia que habita en senderos montañosos, confundiéndose fácilmente con rocas ordinarias.",
        habilidades=[("Placaje", 45, "Normal"), ("Terratemblor", 65, "Tierra"), ("Terremoto", 120, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="graveler", tipo="Tierra",
        hp=55, ataque=95, defensa=115, atk_esp=45, def_esp=45, velocidad=35,
        desc="Criatura rocosa que baja rodando por las montañas llevándose todo por delante. Rara vez frena una vez que arranca.",
        habilidades=[("Placaje", 45, "Normal"), ("Terratemblor", 65, "Tierra"), ("Terremoto", 120, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="golem", tipo="Tierra",
        hp=80, ataque=120, defensa=130, atk_esp=55, def_esp=65, velocidad=45,
        desc="Coloso de roca cubierto por un caparazón resistente. Una vez al año muda su coraza para renovarla.",
        habilidades=[("Placaje", 45, "Normal"), ("Terratemblor", 65, "Tierra"), ("Terremoto", 120, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="cubone", tipo="Tierra",
        hp=50, ataque=50, defensa=95, atk_esp=40, def_esp=50, velocidad=35,
        desc="Solitaria criatura que resguarda su rostro con el cráneo de su progenitora, emitiendo melancólicos lamentos al atardecer.",
        habilidades=[("Hueso Palo", 50, "Normal"), ("Bofetón Lodo", 60, "Tierra"), ("Huesomerang", 110, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="marowak", tipo="Tierra",
        hp=60, ataque=80, defensa=110, atk_esp=50, def_esp=80, velocidad=45,
        desc="Maneja el hueso como una auténtica arma. Protege a su manada con ferocidad cuando se siente amenazado.",
        habilidades=[("Hueso Palo", 50, "Normal"), ("Bofetón Lodo", 60, "Tierra"), ("Huesomerang", 110, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="phanpy", tipo="Tierra",
        hp=90, ataque=60, defensa=60, atk_esp=40, def_esp=40, velocidad=40,
        desc="Pequeño paquidermo juguetón que utiliza su larga trompa para interactuar con su entorno y saludar a otros ejemplares.",
        habilidades=[("Placaje", 45, "Normal"), ("Disparo Lodo", 65, "Tierra"), ("Terremoto", 115, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="diglett", tipo="Tierra",
        hp=10, ataque=55, defensa=25, atk_esp=35, def_esp=45, velocidad=95,
        desc="Especie subterránea que perfora la tierra a poca profundidad para alimentarse de raíces sin exponerse al exterior.",
        habilidades=[("Arañazo", 40, "Normal"), ("Bofetón Lodo", 60, "Tierra"), ("Terremoto", 110, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="dugtrio", tipo="Tierra",
        hp=35, ataque=100, defensa=50, atk_esp=50, def_esp=70, velocidad=120,
        desc="Trío de cabezas que excavan sin descanso bajo tierra. Sus galerías pueden extenderse durante kilómetros.",
        habilidades=[("Arañazo", 40, "Normal"), ("Bofetón Lodo", 60, "Tierra"), ("Terremoto", 110, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="rhyhorn", tipo="Tierra",
        hp=80, ataque=85, defensa=95, atk_esp=30, def_esp=30, velocidad=25,
        desc="Gran rinoceronte de piel gruesa y cuerno resistente. Embiste sin pensar y se olvida de lo que hacía al instante.",
        habilidades=[("Placaje", 40, "Normal"), ("Terratemblor", 60, "Tierra"), ("Terremoto", 105, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="rhydon", tipo="Tierra",
        hp=105, ataque=130, defensa=120, atk_esp=45, def_esp=45, velocidad=40,
        desc="Perforador acorazado con un taladro natural en la frente. Su piel resiste incluso el calor de la lava.",
        habilidades=[("Placaje", 40, "Normal"), ("Terratemblor", 60, "Tierra"), ("Terremoto", 105, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="onix", tipo="Tierra",
        hp=35, ataque=45, defensa=160, atk_esp=30, def_esp=45, velocidad=70,
        desc="Serpiente de roca de gran tamaño que excava túneles bajo tierra. Con los años, su cuerpo se vuelve más duro y liso.",
        habilidades=[("Constricción", 45, "Normal"), ("Terratemblor", 65, "Tierra"), ("Terremoto", 115, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="omanyte", tipo="Tierra",
        hp=35, ataque=40, defensa=100, atk_esp=90, def_esp=55, velocidad=35,
        desc="Pokémon prehistórico que revivió desde un fósil. Nadaba con sus tentáculos y se protegía dentro de su concha espiral.",
        habilidades=[("Constricción", 40, "Normal"), ("Disparo Lodo", 60, "Tierra"), ("Terremoto", 105, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="omastar", tipo="Tierra",
        hp=70, ataque=60, defensa=125, atk_esp=115, def_esp=70, velocidad=55,
        desc="Molusco fósil de tentáculos con los que atrapa a sus presas. Su pesada concha le dificulta moverse.",
        habilidades=[("Constricción", 40, "Normal"), ("Disparo Lodo", 60, "Tierra"), ("Terremoto", 105, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="kabuto", tipo="Tierra",
        hp=30, ataque=80, defensa=90, atk_esp=55, def_esp=45, velocidad=55,
        desc="Pokémon antiguo que regresó de un fósil y casi no ha cambiado en millones de años. Se camufla en el fondo marino.",
        habilidades=[("Arañazo", 40, "Normal"), ("Disparo Lodo", 60, "Tierra"), ("Terremoto", 105, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="kabutops", tipo="Tierra",
        hp=60, ataque=115, defensa=105, atk_esp=65, def_esp=70, velocidad=80,
        desc="Fósil resucitado con guadañas afiladas en los brazos. Nada rápido y desgarra a sus presas.",
        habilidades=[("Arañazo", 40, "Normal"), ("Disparo Lodo", 60, "Tierra"), ("Terremoto", 105, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="aerodactyl", tipo="Tierra",
        hp=80, ataque=105, defensa=65, atk_esp=60, def_esp=75, velocidad=130,
        desc="Pterosaurio resucitado de un fósil que domina los cielos. Sus colmillos afilados desgarran cualquier cosa que atrapa.",
        habilidades=[("Mordisco", 45, "Normal"), ("Terratemblor", 65, "Tierra"), ("Terremoto", 115, "Tierra"), POCION]
    ),
    Pokemon(
        nombre="pidgey", tipo="Normal",
        hp=40, ataque=45, defensa=40, atk_esp=35, def_esp=35, velocidad=56,
        desc="Ave pequeña y dócil que evita los combates. Agita la arena con sus alas para esconderse de sus enemigos.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Picotazo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="pidgeotto", tipo="Normal",
        hp=63, ataque=60, defensa=55, atk_esp=50, def_esp=50, velocidad=71,
        desc="Ave de garras afiladas que vigila grandes territorios. Se lanza en picado sobre sus presas.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Picotazo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="pidgeot", tipo="Normal",
        hp=83, ataque=80, defensa=75, atk_esp=70, def_esp=70, velocidad=101,
        desc="Ave majestuosa de plumas llamativas. Vuela a gran velocidad y distingue a sus presas desde muy alto.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Picotazo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="rattata", tipo="Normal",
        hp=30, ataque=56, defensa=35, atk_esp=25, def_esp=35, velocidad=72,
        desc="Roedor ágil que se adapta a cualquier entorno. Sus dientes crecen sin parar y los usa para roer casi todo.",
        habilidades=[("Placaje", 40, "Normal"), ("Hipercolmillo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="raticate", tipo="Normal",
        hp=55, ataque=81, defensa=60, atk_esp=50, def_esp=70, velocidad=97,
        desc="Roedor de colmillos que roen cualquier cosa. Sus patas traseras con membranas le permiten nadar.",
        habilidades=[("Placaje", 40, "Normal"), ("Hipercolmillo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="spearow", tipo="Normal",
        hp=40, ataque=60, defensa=30, atk_esp=31, def_esp=31, velocidad=70,
        desc="Ave temperamental que defiende su territorio con furia. Debe batir las alas rápido porque no puede planear mucho.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Picotazo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="fearow", tipo="Normal",
        hp=65, ataque=90, defensa=65, atk_esp=61, def_esp=61, velocidad=100,
        desc="Ave de largo pico y grandes alas capaz de volar durante todo el día. Vigila su territorio desde lo alto.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Picotazo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="clefairy", tipo="Normal",
        hp=70, ataque=45, defensa=48, atk_esp=60, def_esp=65, velocidad=35,
        desc="Criatura tierna y misteriosa que baila bajo la luz de la luna llena. Su aspecto encantador la hace muy popular.",
        habilidades=[("Bofetón", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="clefable", tipo="Normal",
        hp=95, ataque=70, defensa=73, atk_esp=95, def_esp=90, velocidad=60,
        desc="Hada de pasos ligeros que casi nunca se deja ver. Se cuenta que baila bajo la luz de la luna llena.",
        habilidades=[("Bofetón", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="jigglypuff", tipo="Normal",
        hp=115, ataque=45, defensa=20, atk_esp=45, def_esp=25, velocidad=20,
        desc="Criatura de cuerpo redondo y suave que canta una melodía que da sueño. Si nadie la escucha, se enfurece.",
        habilidades=[("Bofetón", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="wigglytuff", tipo="Normal",
        hp=140, ataque=70, defensa=45, atk_esp=85, def_esp=50, velocidad=45,
        desc="Pokémon de pelaje suave que se infla con aire hasta hacerse enorme. Su pelo es tan fino que es difícil soltarlo.",
        habilidades=[("Bofetón", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="meowth", tipo="Normal",
        hp=40, ataque=45, defensa=35, atk_esp=40, def_esp=40, velocidad=90,
        desc="Gato que sale de noche en busca de objetos brillantes. La moneda de su frente cambia con su estado de ánimo.",
        habilidades=[("Arañazo", 40, "Normal"), ("Cuchillada", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="persian", tipo="Normal",
        hp=65, ataque=70, defensa=60, atk_esp=65, def_esp=65, velocidad=115,
        desc="Gato elegante de porte altivo y mirada fría. Su pelaje es suave, pero su carácter es orgulloso.",
        habilidades=[("Arañazo", 40, "Normal"), ("Cuchillada", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="farfetchd", tipo="Normal",
        hp=52, ataque=90, defensa=55, atk_esp=58, def_esp=62, velocidad=60,
        desc="Pato salvaje que siempre lleva un puerro como arma. Defiende ese puerro con su vida porque es su bien más preciado.",
        habilidades=[("Ataque Rápido", 45, "Normal"), ("Cuchillada", 65, "Normal"), ("Doble Filo", 115, "Normal"), POCION]
    ),
    Pokemon(
        nombre="doduo", tipo="Normal",
        hp=35, ataque=85, defensa=45, atk_esp=35, def_esp=35, velocidad=75,
        desc="Ave de dos cabezas que corre muy rápido en vez de volar. Sus cabezas se turnan para dormir y vigilar.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Picotazo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="dodrio", tipo="Normal",
        hp=60, ataque=110, defensa=70, atk_esp=60, def_esp=60, velocidad=100,
        desc="Ave de tres cabezas que corre a gran velocidad por las llanuras. Cada cabeza piensa y siente por separado.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Picotazo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="lickitung", tipo="Normal",
        hp=90, ataque=55, defensa=75, atk_esp=60, def_esp=75, velocidad=30,
        desc="Criatura cuya lengua es el doble de larga que su cuerpo. La usa para atrapar cosas y como mano para agarrar.",
        habilidades=[("Bofetón", 45, "Normal"), ("Golpe Cuerpo", 65, "Normal"), ("Derribo", 115, "Normal"), POCION]
    ),
    Pokemon(
        nombre="chansey", tipo="Normal",
        hp=250, ataque=5, defensa=5, atk_esp=35, def_esp=105, velocidad=50,
        desc="Pokémon bondadoso que lleva un huevo nutritivo en la bolsa. Comparte ese huevo con quienes están heridos o enfermos.",
        habilidades=[("Bofetón", 45, "Normal"), ("Golpe Cuerpo", 65, "Normal"), ("Doble Filo", 115, "Normal"), POCION]
    ),
    Pokemon(
        nombre="kangaskhan", tipo="Normal",
        hp=105, ataque=95, defensa=80, atk_esp=40, def_esp=80, velocidad=90,
        desc="Madre protectora que lleva a su cría en la bolsa del vientre. Ataca sin piedad a cualquiera que amenace a su pequeño.",
        habilidades=[("Puño Certero", 45, "Normal"), ("Golpe Cuerpo", 65, "Normal"), ("Hiperrayo", 115, "Normal"), POCION]
    ),
    Pokemon(
        nombre="tauros", tipo="Normal",
        hp=75, ataque=100, defensa=95, atk_esp=40, def_esp=70, velocidad=110,
        desc="Toro salvaje que se azota con sus colas antes de embestir. Una vez que encuentra un objetivo, nada lo detiene.",
        habilidades=[("Placaje", 45, "Normal"), ("Golpe Cuerpo", 65, "Normal"), ("Derribo", 115, "Normal"), POCION]
    ),
    Pokemon(
        nombre="ditto", tipo="Normal",
        hp=48, ataque=48, defensa=48, atk_esp=48, def_esp=48, velocidad=48,
        desc="Criatura amorfa capaz de transformarse en cualquier cosa que ve. Reorganiza sus células para copiar a otros seres.",
        habilidades=[("Placaje", 45, "Normal"), ("Golpe Cuerpo", 65, "Normal"), ("Derribo", 115, "Normal"), POCION]
    ),
    Pokemon(
        nombre="eevee", tipo="Normal",
        hp=55, ataque=55, defensa=50, atk_esp=45, def_esp=65, velocidad=55,
        desc="Criatura de genética inestable que puede evolucionar de muchas formas. Se adapta a su entorno con facilidad.",
        habilidades=[("Ataque Rápido", 40, "Normal"), ("Golpe Cuerpo", 60, "Normal"), ("Derribo", 105, "Normal"), POCION]
    ),
    Pokemon(
        nombre="porygon", tipo="Normal",
        hp=65, ataque=60, defensa=70, atk_esp=85, def_esp=75, velocidad=40,
        desc="Pokémon artificial formado por código digital. Puede entrar en el ciberespacio y moverse por redes de datos.",
        habilidades=[("Placaje", 45, "Normal"), ("Golpe Cuerpo", 65, "Normal"), ("Hiperrayo", 115, "Normal"), POCION]
    ),
    Pokemon(
        nombre="snorlax", tipo="Normal",
        hp=160, ataque=110, defensa=65, atk_esp=65, def_esp=110, velocidad=30,
        desc="Gigante que come toneladas de comida al día y duerme el resto del tiempo. Nada lo despierta salvo el hambre.",
        habilidades=[("Placaje", 50, "Normal"), ("Golpe Cuerpo", 70, "Normal"), ("Hiperrayo", 120, "Normal"), POCION]
    ),
    Pokemon(
        nombre="caterpie", tipo="Bicho",
        hp=45, ataque=30, defensa=35, atk_esp=20, def_esp=20, velocidad=45,
        desc="Oruga voraz que devora hojas sin parar. Sus antenas desprenden un olor fuerte para espantar a sus enemigos.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="metapod", tipo="Bicho",
        hp=50, ataque=20, defensa=55, atk_esp=25, def_esp=25, velocidad=30,
        desc="Capullo de cáscara dura que protege su cuerpo blando. Permanece quieto hasta el momento de evolucionar.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="butterfree", tipo="Bicho",
        hp=60, ataque=45, defensa=50, atk_esp=90, def_esp=80, velocidad=70,
        desc="Mariposa de grandes alas cubiertas de un polvo que repele el agua. Recorre largas distancias en busca de flores donde posarse.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="weedle", tipo="Bicho",
        hp=40, ataque=35, defensa=30, atk_esp=20, def_esp=20, velocidad=50,
        desc="Larva con un aguijón venenoso en la cabeza. Se esconde en el follaje de los bosques y se alimenta de hojas.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="kakuna", tipo="Bicho",
        hp=45, ataque=25, defensa=50, atk_esp=25, def_esp=25, velocidad=35,
        desc="Capullo inmóvil que espera su evolución. Endurece su cuerpo para resistir cualquier ataque mientras tanto.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="beedrill", tipo="Bicho",
        hp=65, ataque=90, defensa=40, atk_esp=45, def_esp=80, velocidad=75,
        desc="Insecto agresivo armado con tres aguijones venenosos. Ataca en enjambre para proteger su colmena de cualquier intruso.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="paras", tipo="Bicho",
        hp=35, ataque=70, defensa=55, atk_esp=45, def_esp=55, velocidad=25,
        desc="Insecto con dos hongos creciendo en su lomo. Los hongos absorben sus nutrientes y toman parte de su energía.",
        habilidades=[("Arañazo", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="parasect", tipo="Bicho",
        hp=60, ataque=95, defensa=80, atk_esp=60, def_esp=80, velocidad=30,
        desc="Insecto dominado por el hongo que crece en su lomo. El hongo es quien controla casi todas sus acciones.",
        habilidades=[("Arañazo", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="venonat", tipo="Bicho",
        hp=60, ataque=55, defensa=50, atk_esp=40, def_esp=55, velocidad=45,
        desc="Insecto peludo de ojos enormes que brillan en la noche. Atrae a su presa con luz y la envuelve con su polvo.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="venomoth", tipo="Bicho",
        hp=70, ataque=65, defensa=60, atk_esp=90, def_esp=75, velocidad=90,
        desc="Polilla de alas cubiertas de polvo venenoso. Vuela de noche atraída por la luz.",
        habilidades=[("Placaje", 40, "Normal"), ("Picadura", 60, "Bicho"), ("Zumbido", 105, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="scyther", tipo="Bicho",
        hp=70, ataque=110, defensa=80, atk_esp=55, def_esp=80, velocidad=105,
        desc="Insecto con guadañas que se mueve con una velocidad asombrosa. Sus cuchillas cortan casi cualquier cosa.",
        habilidades=[("Acuchillar", 45, "Normal"), ("Tijera X", 65, "Bicho"), ("Megacuerno", 115, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="pinsir", tipo="Bicho",
        hp=65, ataque=125, defensa=100, atk_esp=55, def_esp=70, velocidad=85,
        desc="Escarabajo de grandes pinzas que atrapa a sus presas y las aprieta con fuerza. Si no logra vencer, las lanza lejos.",
        habilidades=[("Constricción", 45, "Normal"), ("Tijera X", 65, "Bicho"), ("Megacuerno", 115, "Bicho"), POCION]
    ),
    Pokemon(
        nombre="ekans", tipo="Veneno",
        hp=35, ataque=60, defensa=44, atk_esp=40, def_esp=54, velocidad=55,
        desc="Serpiente sigilosa que se enrosca en los matorrales. Se mueve sin hacer ruido para atacar por sorpresa.",
        habilidades=[("Mordisco", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="arbok", tipo="Veneno",
        hp=60, ataque=95, defensa=69, atk_esp=65, def_esp=79, velocidad=80,
        desc="Serpiente venenosa cuya capucha lleva un dibujo que paraliza de miedo al rival. Aprieta a sus presas hasta dejarlas sin aire.",
        habilidades=[("Mordisco", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="nidoran_f", tipo="Veneno",
        hp=55, ataque=47, defensa=52, atk_esp=40, def_esp=40, velocidad=41,
        desc="Pokémon pequeño de púas venenosas. Las hembras tienen cuernos pequeños y protegen a su grupo con cuidado.",
        habilidades=[("Arañazo", 40, "Normal"), ("Picotazo Veneno", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="nidorina", tipo="Veneno",
        hp=70, ataque=62, defensa=67, atk_esp=55, def_esp=55, velocidad=56,
        desc="Hembra de temperamento tranquilo que cuida de su grupo. Sus púas se desarrollan poco a poco.",
        habilidades=[("Arañazo", 40, "Normal"), ("Picotazo Veneno", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="nidoqueen", tipo="Veneno",
        hp=90, ataque=92, defensa=87, atk_esp=75, def_esp=85, velocidad=76,
        desc="Reina protectora de cuerpo cubierto de escamas duras. Defiende a sus crías con toda su fuerza.",
        habilidades=[("Arañazo", 40, "Normal"), ("Picotazo Veneno", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="nidoran_m", tipo="Veneno",
        hp=46, ataque=57, defensa=40, atk_esp=40, def_esp=40, velocidad=50,
        desc="El macho de Nidoran mueve sus grandes orejas para detectar peligros. Su cuerno pequeño inyecta un veneno fuerte.",
        habilidades=[("Placaje", 40, "Normal"), ("Picotazo Veneno", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="nidorino", tipo="Veneno",
        hp=61, ataque=72, defensa=57, atk_esp=55, def_esp=55, velocidad=65,
        desc="Macho agresivo cuyo cuerno es tan duro que atraviesa un diamante. Siempre está alerta y listo para atacar.",
        habilidades=[("Placaje", 40, "Normal"), ("Picotazo Veneno", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="nidoking", tipo="Veneno",
        hp=81, ataque=102, defensa=77, atk_esp=85, def_esp=75, velocidad=85,
        desc="Rey imponente de piel dura como la roca. Con un golpe de su cola puede derribar un poste.",
        habilidades=[("Placaje", 40, "Normal"), ("Picotazo Veneno", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="zubat", tipo="Veneno",
        hp=40, ataque=45, defensa=35, atk_esp=30, def_esp=40, velocidad=55,
        desc="Murciélago sin ojos que vuela por cuevas oscuras usando ondas ultrasónicas. Chupa la sangre de sus presas de noche.",
        habilidades=[("Mordisco", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="golbat", tipo="Veneno",
        hp=75, ataque=80, defensa=70, atk_esp=65, def_esp=75, velocidad=90,
        desc="Murciélago de afilados colmillos que ataca de noche. Vuela sin hacer ruido y se alimenta de sangre.",
        habilidades=[("Mordisco", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="grimer", tipo="Veneno",
        hp=80, ataque=80, defensa=50, atk_esp=40, def_esp=50, velocidad=25,
        desc="Masa de lodo tóxico nacida de residuos contaminados. Se arrastra por zonas sucias y todo lo que toca se pudre.",
        habilidades=[("Placaje", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="muk", tipo="Veneno",
        hp=105, ataque=105, defensa=75, atk_esp=65, def_esp=100, velocidad=50,
        desc="Masa de lodo tóxico que contamina todo lo que toca. Allí donde pasa, la vegetación se seca.",
        habilidades=[("Placaje", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="koffing", tipo="Veneno",
        hp=40, ataque=65, defensa=95, atk_esp=60, def_esp=45, velocidad=35,
        desc="Globo de gas tóxico que flota por zonas contaminadas. Si se calienta de más, puede llegar a explotar.",
        habilidades=[("Placaje", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="weezing", tipo="Veneno",
        hp=65, ataque=90, defensa=120, atk_esp=85, def_esp=70, velocidad=60,
        desc="Dos cabezas unidas que mezclan gases tóxicos. Se infla y se desinfla según el gas que acumule.",
        habilidades=[("Placaje", 40, "Normal"), ("Ácido", 60, "Veneno"), ("Bomba Lodo", 105, "Veneno"), POCION]
    ),
    Pokemon(
        nombre="abra", tipo="Psíquico",
        hp=25, ataque=20, defensa=15, atk_esp=105, def_esp=55, velocidad=90,
        desc="Pokémon que duerme casi todo el día pero siente el peligro y se teletransporta. Rara vez se queda quieto en un lugar.",
        habilidades=[("Confusión", 40, "Psíquico"), ("Psicorrayo", 60, "Psíquico"), ("Psíquico", 105, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="kadabra", tipo="Psíquico",
        hp=40, ataque=35, defensa=30, atk_esp=120, def_esp=70, velocidad=105,
        desc="Psíquico que emite ondas capaces de causar dolor de cabeza. Cuando se concentra, su poder aumenta de golpe.",
        habilidades=[("Confusión", 40, "Psíquico"), ("Psicorrayo", 60, "Psíquico"), ("Psíquico", 105, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="alakazam", tipo="Psíquico",
        hp=55, ataque=50, defensa=45, atk_esp=135, def_esp=95, velocidad=120,
        desc="Psíquico de inteligencia prodigiosa cuyo cerebro nunca deja de crecer. Sostiene cucharas de plata con las que amplifica sus poderes.",
        habilidades=[("Confusión", 40, "Psíquico"), ("Psicorrayo", 60, "Psíquico"), ("Psíquico", 105, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="drowzee", tipo="Psíquico",
        hp=60, ataque=48, defensa=45, atk_esp=43, def_esp=90, velocidad=42,
        desc="Criatura que se alimenta de los sueños de otros. Su trompa le permite detectar quién está dormido cerca.",
        habilidades=[("Confusión", 40, "Psíquico"), ("Psicorrayo", 60, "Psíquico"), ("Psíquico", 105, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="hypno", tipo="Psíquico",
        hp=85, ataque=73, defensa=70, atk_esp=73, def_esp=115, velocidad=67,
        desc="Hipnotizador que balancea un péndulo ante sus víctimas para dormirlas. Se alimenta de los sueños de los demás.",
        habilidades=[("Confusión", 40, "Psíquico"), ("Psicorrayo", 60, "Psíquico"), ("Psíquico", 105, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="mr_mime", tipo="Psíquico",
        hp=40, ataque=45, defensa=65, atk_esp=100, def_esp=120, velocidad=90,
        desc="Mimo maestro de la pantomima que crea barreras invisibles con sus manos. Sus gestos hacen que los objetos parezcan reales.",
        habilidades=[("Confusión", 45, "Psíquico"), ("Psicorrayo", 65, "Psíquico"), ("Psíquico", 115, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="mewtwo", tipo="Psíquico",
        hp=106, ataque=110, defensa=90, atk_esp=154, def_esp=90, velocidad=130,
        desc="Pokémon creado por manipulación genética para ser el más fuerte. Su poder psíquico no tiene comparación.",
        habilidades=[("Confusión", 50, "Psíquico"), ("Psicorrayo", 70, "Psíquico"), ("Psíquico", 120, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="mew", tipo="Psíquico",
        hp=100, ataque=100, defensa=100, atk_esp=100, def_esp=100, velocidad=100,
        desc="Pokémon legendario de aspecto juguetón que posee el ADN de todos los demás. Casi nadie lo ha visto.",
        habilidades=[("Confusión", 50, "Psíquico"), ("Psicorrayo", 70, "Psíquico"), ("Psíquico", 120, "Psíquico"), POCION]
    ),
    Pokemon(
        nombre="mankey", tipo="Lucha",
        hp=40, ataque=80, defensa=35, atk_esp=35, def_esp=45, velocidad=70,
        desc="Mono de carácter explosivo que se enfurece sin motivo. Cuando se enoja, nada lo detiene hasta quedar agotado.",
        habilidades=[("Arañazo", 40, "Normal"), ("Golpe Kárate", 60, "Lucha"), ("Sumisión", 105, "Lucha"), POCION]
    ),
    Pokemon(
        nombre="primeape", tipo="Lucha",
        hp=65, ataque=105, defensa=60, atk_esp=60, def_esp=70, velocidad=95,
        desc="Simio enfurecido que se enoja con facilidad. Persigue sin descanso a quien lo provoca.",
        habilidades=[("Arañazo", 40, "Normal"), ("Golpe Kárate", 60, "Lucha"), ("Sumisión", 105, "Lucha"), POCION]
    ),
    Pokemon(
        nombre="machop", tipo="Lucha",
        hp=70, ataque=80, defensa=50, atk_esp=35, def_esp=35, velocidad=35,
        desc="Criatura de músculos muy desarrollados que entrena a todas horas. Puede levantar cien personas sin esfuerzo.",
        habilidades=[("Puño Certero", 40, "Normal"), ("Golpe Kárate", 60, "Lucha"), ("Sumisión", 105, "Lucha"), POCION]
    ),
    Pokemon(
        nombre="machoke", tipo="Lucha",
        hp=80, ataque=100, defensa=70, atk_esp=50, def_esp=60, velocidad=45,
        desc="Musculoso al extremo, usa un cinturón para contener su enorme poder. Levanta rocas sin esfuerzo.",
        habilidades=[("Puño Certero", 40, "Normal"), ("Golpe Kárate", 60, "Lucha"), ("Sumisión", 105, "Lucha"), POCION]
    ),
    Pokemon(
        nombre="machamp", tipo="Lucha",
        hp=90, ataque=130, defensa=80, atk_esp=65, def_esp=85, velocidad=55,
        desc="Luchador de cuatro brazos que golpea cientos de veces en pocos segundos. Disfruta ayudando en trabajos pesados.",
        habilidades=[("Puño Certero", 40, "Normal"), ("Golpe Kárate", 60, "Lucha"), ("Sumisión", 105, "Lucha"), POCION]
    ),
    Pokemon(
        nombre="hitmonlee", tipo="Lucha",
        hp=50, ataque=120, defensa=53, atk_esp=35, def_esp=110, velocidad=87,
        desc="Luchador de patas elásticas que patea con gran fuerza. Sus piernas se estiran para golpear desde lejos.",
        habilidades=[("Patada", 45, "Normal"), ("Doble Patada", 65, "Lucha"), ("A Bocajarro", 115, "Lucha"), POCION]
    ),
    Pokemon(
        nombre="hitmonchan", tipo="Lucha",
        hp=50, ataque=105, defensa=79, atk_esp=35, def_esp=110, velocidad=76,
        desc="Boxeador de puños veloces como un relámpago. Golpea con la fuerza de un cañón y se mueve como una sombra.",
        habilidades=[("Puño Certero", 45, "Normal"), ("Golpe Kárate", 65, "Lucha"), ("A Bocajarro", 115, "Lucha"), POCION]
    ),
    Pokemon(
        nombre="gastly", tipo="Fantasma",
        hp=30, ataque=35, defensa=30, atk_esp=100, def_esp=35, velocidad=80,
        desc="Ser gaseoso que casi no tiene cuerpo físico. Se desliza por las paredes y envuelve a sus víctimas con su gas.",
        habilidades=[("Placaje", 40, "Normal"), ("Lengüetazo", 60, "Fantasma"), ("Bola Sombra", 105, "Fantasma"), POCION]
    ),
    Pokemon(
        nombre="haunter", tipo="Fantasma",
        hp=45, ataque=50, defensa=45, atk_esp=115, def_esp=55, velocidad=95,
        desc="Espectro que vive entre las sombras y acecha a quienes se quedan solos. Su sola presencia hiela el aire.",
        habilidades=[("Placaje", 40, "Normal"), ("Lengüetazo", 60, "Fantasma"), ("Bola Sombra", 105, "Fantasma"), POCION]
    ),
    Pokemon(
        nombre="gengar", tipo="Fantasma",
        hp=60, ataque=65, defensa=60, atk_esp=130, def_esp=75, velocidad=110,
        desc="Sombra traviesa que acecha en la oscuridad. Se esconde detrás de la gente y enfría el ambiente a su alrededor.",
        habilidades=[("Placaje", 40, "Normal"), ("Lengüetazo", 60, "Fantasma"), ("Bola Sombra", 105, "Fantasma"), POCION]
    ),
    Pokemon(
        nombre="jynx", tipo="Hielo",
        hp=65, ataque=50, defensa=35, atk_esp=115, def_esp=95, velocidad=95,
        desc="Pokémon de aspecto humano que baila y emite sonidos extraños. Sus movimientos recuerdan a una danza rítmica.",
        habilidades=[("Bofetón", 45, "Normal"), ("Viento Hielo", 65, "Hielo"), ("Rayo Hielo", 115, "Hielo"), POCION]
    ),
    Pokemon(
        nombre="articuno", tipo="Hielo",
        hp=90, ataque=85, defensa=100, atk_esp=95, def_esp=125, velocidad=85,
        desc="Ave legendaria de plumas azules que parecen hechas de hielo. Se dice que aparece ante los viajeros perdidos en las montañas nevadas.",
        habilidades=[("Ataque Rápido", 50, "Normal"), ("Viento Hielo", 70, "Hielo"), ("Ventisca", 120, "Hielo"), POCION]
    ),
    Pokemon(
        nombre="dratini", tipo="Dragón",
        hp=41, ataque=64, defensa=45, atk_esp=50, def_esp=50, velocidad=50,
        desc="Dragón diminuto de cuerpo alargado que muda de piel con frecuencia. Durante mucho tiempo se creyó que no existía.",
        habilidades=[("Constricción", 40, "Normal"), ("Garra Dragón", 60, "Dragón"), ("Pulso Dragón", 105, "Dragón"), POCION]
    ),
    Pokemon(
        nombre="dragonair", tipo="Dragón",
        hp=61, ataque=84, defensa=65, atk_esp=70, def_esp=70, velocidad=70,
        desc="Dragón sereno de cuerpo ondulante rodeado de un aura suave. Se dice que puede cambiar el clima a su alrededor.",
        habilidades=[("Constricción", 40, "Normal"), ("Garra Dragón", 60, "Dragón"), ("Pulso Dragón", 105, "Dragón"), POCION]
    ),
    Pokemon(
        nombre="dragonite", tipo="Dragón",
        hp=91, ataque=134, defensa=95, atk_esp=100, def_esp=100, velocidad=80,
        desc="Dragón bondadoso que, pese a su tamaño, rodea el mundo en poco tiempo. Es conocido por rescatar a náufragos en alta mar.",
        habilidades=[("Constricción", 40, "Normal"), ("Garra Dragón", 60, "Dragón"), ("Pulso Dragón", 105, "Dragón"), POCION]
    ),
]


# ===== TEMA: Diccionarios (Clase 11) + Listas (Clase 11) =====
# Árbol de evoluciones: nombre del Pokémon -> lista con los nombres a los que evoluciona (Eevee tiene tres). Los que no aparecen como clave no evolucionan.
# Las evoluciones comparten las habilidades de su forma base; sus estadísticas ya están ajustadas a mano en LISTA_POKEMONS y su categoría se calcula con la suma de estadísticas
EVOLUCIONES = {
    "charmander": ["charmeleon"],
    "charmeleon": ["charizard"],
    "vulpix": ["ninetales"],
    "growlithe": ["arcanine"],
    "ponyta": ["rapidash"],
    "squirtle": ["wartortle"],
    "wartortle": ["blastoise"],
    "psyduck": ["golduck"],
    "poliwag": ["poliwhirl"],
    "poliwhirl": ["poliwrath"],
    "horsea": ["seadra"],
    "staryu": ["starmie"],
    "tentacool": ["tentacruel"],
    "slowpoke": ["slowbro"],
    "seel": ["dewgong"],
    "shellder": ["cloyster"],
    "krabby": ["kingler"],
    "goldeen": ["seaking"],
    "magikarp": ["gyarados"],
    "bulbasaur": ["ivysaur"],
    "ivysaur": ["venusaur"],
    "oddish": ["gloom"],
    "gloom": ["vileplume"],
    "bellsprout": ["weepinbell"],
    "weepinbell": ["victreebel"],
    "exeggcute": ["exeggutor"],
    "pikachu": ["raichu"],
    "magnemite": ["magneton"],
    "voltorb": ["electrode"],
    "sandshrew": ["sandslash"],
    "geodude": ["graveler"],
    "graveler": ["golem"],
    "cubone": ["marowak"],
    "diglett": ["dugtrio"],
    "rhyhorn": ["rhydon"],
    "omanyte": ["omastar"],
    "kabuto": ["kabutops"],
    "pidgey": ["pidgeotto"],
    "pidgeotto": ["pidgeot"],
    "rattata": ["raticate"],
    "spearow": ["fearow"],
    "clefairy": ["clefable"],
    "jigglypuff": ["wigglytuff"],
    "meowth": ["persian"],
    "doduo": ["dodrio"],
    "eevee": ["flareon", "vaporeon", "jolteon"],
    "caterpie": ["metapod"],
    "metapod": ["butterfree"],
    "weedle": ["kakuna"],
    "kakuna": ["beedrill"],
    "paras": ["parasect"],
    "venonat": ["venomoth"],
    "ekans": ["arbok"],
    "nidoran_f": ["nidorina"],
    "nidorina": ["nidoqueen"],
    "nidoran_m": ["nidorino"],
    "nidorino": ["nidoking"],
    "zubat": ["golbat"],
    "grimer": ["muk"],
    "koffing": ["weezing"],
    "abra": ["kadabra"],
    "kadabra": ["alakazam"],
    "drowzee": ["hypno"],
    "mankey": ["primeape"],
    "machop": ["machoke"],
    "machoke": ["machamp"],
    "gastly": ["haunter"],
    "haunter": ["gengar"],
    "dratini": ["dragonair"],
    "dragonair": ["dragonite"],
}


# ===== TEMA: Bucles (Clase 4) + Diccionarios (Clase 11) + Listas (Clase 11) =====
# Diccionario tipo -> lista de Pokémon de ese tipo (cada tipo es una sección en la selección y en la Pokédex).
# Se arma solo recorriendo LISTA_POKEMONS: si el tipo aún no es una clave se crea con una lista vacía, y luego se agrega el Pokémon
SECCIONES_POKEMON = {}
for pokemon in LISTA_POKEMONS:
    tipo_seccion = pokemon.tipo.upper()
    if tipo_seccion not in SECCIONES_POKEMON:
        SECCIONES_POKEMON[tipo_seccion] = []
    SECCIONES_POKEMON[tipo_seccion].append(pokemon)