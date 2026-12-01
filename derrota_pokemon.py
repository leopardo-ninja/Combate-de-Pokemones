# ----------------- DERROTA DE UN POKÉMON: cae hacia abajo y se desvanece -----------------
# Misma idea que entrada_pokemon.py, pero al revés: en vez de salir de la Poké Ball, el Pokémon debilitado se hunde y desaparece.
#
# Uso desde la interfaz (EscenaCombate):
#   derrota = DerrotaPokemon("jugador")
#   cada frame: derrota.dibujar(pantalla, imagen_pokemon, pos)    # sustituye al dibujo normal del Pokémon
#   cuando derrota.terminada() es True el Pokémon ya no se dibuja

# ===== TEMA: Modularidad (Clase 10) =====
# Se importa el módulo de sonido del juego
import sonido

FRAMES_DERROTA = 36                 # duración total de la caída (el juego va a 60 fps)
DISTANCIA_CAIDA = 140               # píxeles (de la pantalla virtual 1920x1080) que baja el Pokémon
SONIDO_DERROTA = "efectos/pokemon_derrotado"    # si el archivo no existe, simplemente no suena


# ===== TEMA: POO (Clase 16) =====
# Cada derrota guarda en qué frame va; dibujar() hace todo el trabajo
class DerrotaPokemon:

    # lado: "ia" o "jugador"
    def __init__(self, lado):
        self.lado = lado
        self.frame = 0
        self._imagen = None             # copia del sprite sobre la que se cambia la opacidad (así no se toca la original)

    # True cuando la animación ya terminó
    def terminada(self):
        return self.frame >= FRAMES_DERROTA

    # ===== TEMA: Expresiones y operadores (Clase 3) =====
    # El progreso va de 0.0 a 1.0; al cuadrado hace que la caída empiece lenta y acelere
    # Dibuja un frame: el Pokémon baja desde su sitio (pos) y se vuelve cada vez más transparente
    def dibujar(self, pantalla, imagen_pokemon, pos):
        if self.frame == 0:
            sonido.efecto(SONIDO_DERROTA)
            self._imagen = imagen_pokemon.copy()
        progreso = min(1.0, self.frame / FRAMES_DERROTA)
        y = pos[1] + DISTANCIA_CAIDA * progreso * progreso
        self._imagen.set_alpha(int(255 * (1 - progreso)))
        pantalla.blit(self._imagen, (pos[0], int(y)))
        self.frame += 1