# Combate de Pokemones — Guía de proyecto para agentes

Juego 2D en Python con `pygame-ce` (resolución virtual 1920×1080 escalada) que combina combate por turnos (1v1 / equipos) y modo aventura con mapa, tienda, mochila y gimnasio.

## Entorno y ejecución

- **Intérprete Python**: `.venv/bin/python` (Python 3.15.2)
- **Dependencia principal**: `pygame-ce` 2.5.8
- **Arrancar el juego**:
  ```bash
  .venv/bin/python combate_juego.py
  ```
- **Verificación rápida de sintaxis** (sin abrir ventana):
  ```bash
  .venv/bin/python -m py_compile combate_juego.py aventura.py motor_combate.py mapa.py ui.py config.py pokemons.py entrenadores.py datos_personajes.py
  ```

## Mapa de módulos

| Archivo / Carpeta | Responsabilidad |
| --- | --- |
| `combate_juego.py` | Punto de entrada (`main`), bucle principal, estados de la app (`menu_principal`, combate, aventura, librería) y despacho de teclado/mouse. |
| `config.py` | Inicialización de Pygame, constantes de resolución (`MODO_VENTANA`, `ANCHO_VIRTUAL`, `ALTO_VIRTUAL`), paleta de colores y fuentes. |
| `motor_combate.py` | Lógica de turnos, daño, tipos, cambios de Pokémon, pociones e IA rival (`Combate`). |
| `aventura.py` | Escenas del modo aventura (`Jugador`, selección de entrenador, exploración, tienda, mochila, gimnasio). |
| `mapa.py` | Definición del mapa de tiles (`TILE`), colisiones, zonas de encuentro y punto de inicio (`INICIO`). |
| `ui.py` | Renderizado de interfaz, escalado de coordenadas (`pos_virtual`), carga/caché de sprites (`obtener_sprite`) y utilidades de texto. |
| `pokemons.py` | Catálogo de Pokémon (`CATALOGO_POKEMONS`), secciones y listas planas. |
| `entrenadores.py` | Registro de entrenadores (`ENTRENADORES`, `ORDEN_ENTRENADORES`) y construcción de sprites/bustos. |
| `datos_personajes.py` | Datos compartidos de personajes jugables. |
| `personajes/` | Definiciones pixel-art/sprites por personaje (`tortuga.py`, `leopardo.py`, `tullio.py`). |
| `descargar_sprites.py` | Script auxiliar para descargar sprites a `assets/`. |
| `herramientas/` | Utilidades de generación/conversión de sprites (IA, foto a pixel, exportación PNG). `herramientas/fotos/` está ignorado en git. |
| `assets/` | Recursos gráficos (`fondos/`, `pokemons/`, `entrenadores/`). |

## Convenciones y cuidados

- **CodeGraph**: Este repositorio tiene índice local en `.codegraph/` (ignorado en `.git/info/exclude`). Usar `codegraph explore` antes de búsquedas sueltas.
- **No tocar `MODO_VENTANA` por accidente**: `config.py` ejecuta `pygame.init()` al importarse; si corres comprobaciones headless sin display, usa `SDL_VIDEODRIVER=dummy`.
- **No subir archivos privados ni generados**: `.venv/`, `__pycache__/`, `herramientas/fotos/` y `.codegraph/` no deben entrar en commits.
- **Ramas**: Revisar `git branch` antes de commitear (trabajo activo en `feature-characters/map`, rama base `main`).
