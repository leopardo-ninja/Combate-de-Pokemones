# ===== TEMA: Modularidad (Clase 10) =====
# Se importan librerías externas (sys, pygame) y módulos propios (ui, config, motor_combate, sonido, aventura, historia, progreso_pokemon)
import sys
import pygame
import ui
import sonido
import aventura
import historia
import mapa
import progreso_pokemon as pp

from config import (
    ANCHO_VIRTUAL, ALTO_VIRTUAL, ANCHO_REAL, ALTO_REAL, MODO_VENTANA, AZUL_OSCURO,
)
from motor_combate import Combate
from ui.utilidades import Boton, dibujar_boton_menu

# Acción de cada botón del menú de pausa en el combate (en el mismo orden en que aparecen en pantalla)
ACCIONES_PAUSA = ("continuar", "menu")


# ===== TEMA: Funciones (Clase 7) =====
# Reproduce el sonido al elegir una opción en los menús o en el combate
def sonido_seleccion():
    sonido.efecto("interfaz/select_1")


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
# Traduce una tecla del combate a una acción (la misma que produce un clic).
def tecla_a_accion(tecla, escena):
    if tecla in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_UP, pygame.K_DOWN):
        escena.mover_seleccion(tecla)
    elif tecla == pygame.K_RETURN:
        return escena.accion_seleccionada()
    elif tecla == pygame.K_ESCAPE:
        return "volver"
    return None


# ===== TEMA: Funciones (Clase 7) + Condicionales (Clase 4) =====
# Ejecuta sobre el motor una acción de combate (venga del teclado o del mouse).
def aplicar_accion(accion, combate, modo_juego, escena):
    # ===== TEMA: Algoritmos: pre y post condiciones (Clase 2) =====
    if combate.turno != "jugador" or escena.ocupado():
        return
    if accion != "volver":
        sonido_seleccion()
    if accion == "luchar":
        combate.sub_menu = "luchar"
    elif accion == "cambiar":
        if len(combate.equipo_jugador) > 1:
            combate.sub_menu = "cambiar"
        else:
            combate.mensaje = "¡Solo tienes 1 Pokémon en 1v1!"
    elif accion == "mochila":
        if combate.mochila is not None:
            combate.sub_menu = "mochila"
    elif accion == "volver":
        combate.sub_menu = "principal"
    # ===== TEMA: Tuplas (Clase 11) =====
    elif isinstance(accion, tuple):
        tipo, valor = accion
        if tipo == "habilidad":
            # ===== TEMA: Condicionales (Clase 4) + Algoritmos: pre y post condiciones (Clase 2) =====
            habilidad = combate.habilidad_para_jugador(valor)
            if habilidad is None:
                combate.mensaje = combate.mensaje_no_disponible(valor)
                combate.sub_menu = "principal"
                return
            # ===== TEMA: Funciones (Clase 7) =====
            escena.lanzar_habilidad("jugador", habilidad, lambda: combate.ejecutar_turno(valor),
                                    f"¡{combate.nombre_jugador.capitalize()} usó {habilidad[0]}!")
        elif tipo == "pokemon":
            combate.cambiar_pokemon_jugador(valor)
        elif tipo == "objeto":
            combate.usar_objeto_aventura(valor)


def _crear_combate_aventura(jugador, rival, info):
    """Construye un Combate de Modo Aventura con stats escalados por nivel."""
    pp.asegurar_evoluciones_en_catalogo()
    eq_j = [pp.obtener_especie(p) for p in jugador.equipo]
    niveles_j = {pp.obtener_especie(p): pp.obtener_nivel(p, jugador, i) for i, p in enumerate(jugador.equipo)}
    stats_j = {esp: pp.stats_en_nivel(esp, niveles_j[esp]) for esp in eq_j}

    nivel_base_r = info.get("nivel", pp.NIVEL_INICIAL_AVENTURA)
    niveles_r = {esp: nivel_base_r + (i if len(rival) > 1 else 0) for i, esp in enumerate(rival)}
    stats_r = {esp: pp.stats_en_nivel(esp, niveles_r[esp]) for esp in rival}

    return Combate(
        eq_j,
        "aventura",
        equipo_rival=rival,
        hp_jugador=jugador.hp,
        stats_jugador=stats_j,
        stats_rival=stats_r,
        niveles_jugador=niveles_j,
        niveles_rival=niveles_r,
        mochila=jugador.mochila,
        salvaje=(info.get("tipo") == "salvaje"),
        nombre_rival_entrenador=info.get("nombre_rival"),
    )


# ===== TEMA: Funciones (Clase 7) + Modularidad (Clase 10) =====
def main():
    # ===== TEMA: Condicionales (Clase 4) + Pygame (fuera de temario) =====
    if MODO_VENTANA:
        pantalla_real = pygame.display.set_mode((ANCHO_REAL, ALTO_REAL))
    else:
        pantalla_real = pygame.display.set_mode((ANCHO_REAL, ALTO_REAL), pygame.FULLSCREEN | pygame.SCALED)
    pantalla = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL))
    pygame.display.set_caption("Combate Proyecto - Pokémon UMA Edition")

    # ===== TEMA: Expresiones y operadores (Clase 3) =====
    estado_app = "menu_principal"
    modo_juego = "1v1"
    escenario_sel = 0
    escena_arena = ui.EscenaArena()

    seleccion_idx = 0
    escena_seleccion = None
    equipo_seleccionado = []
    escena_pokedex = None

    # Escenas del Modo Aventura
    escena_eleccion = None
    escena_mapa = None
    escena_evolucion = None
    entrenador_elegido = None

    reloj = pygame.time.Clock()
    ejecutando = True
    combate = None
    escena_combate = None
    retraso_ia = 0
    pausa = False
    fondo_pausa = None
    botones_pausa = [
        Boton(ANCHO_VIRTUAL // 2 - 125, ALTO_VIRTUAL // 2 - 80, 250, 70, "Continuar"),
        Boton(ANCHO_VIRTUAL // 2 - 125, ALTO_VIRTUAL // 2 + 10, 250, 70, "Salir"),
    ]
    seleccion_pausa = 0

    botones_menu = ui.crear_botones_menu()

    # ===== TEMA: Bucles (Clase 4) =====
    while ejecutando:
        pantalla.fill(AZUL_OSCURO)
        activar_opcion = False
        comenzar_combate = False

        # ===== TEMA: Bucles (Clase 4) + Condicionales (Clase 4) =====
        for evento in pygame.event.get():
            accion_combate = None
            if evento.type == pygame.QUIT:
                ejecutando = False

            # --- Escenas propias del Modo Aventura ---
            elif estado_app == "elegir_entrenador":
                escena_eleccion.manejar_evento(evento)

            elif estado_app == "mapa":
                escena_mapa.manejar_evento(evento)

            elif estado_app == "evolucion":
                escena_evolucion.manejar_evento(evento)

            # ===== TEMA: Bucles (Clase 4) =====
            # --- Mouse en el menú principal ---
            elif evento.type == pygame.MOUSEMOTION and estado_app == "menu_principal":
                for i, boton in enumerate(botones_menu):
                    if boton.contiene(evento.pos):
                        seleccion_idx = i

            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and estado_app == "menu_principal":
                for i, boton in enumerate(botones_menu):
                    if boton.contiene(evento.pos):
                        seleccion_idx = i
                        activar_opcion = True

            # --- Mouse en la arena ---
            elif evento.type == pygame.MOUSEMOTION and estado_app == "arena":
                escena_arena.pasar_mouse(evento.pos)

            elif evento.type == pygame.MOUSEBUTTONDOWN and estado_app == "arena":
                if evento.button == 1:
                    resultado = escena_arena.clic(evento.pos)
                    if resultado is not None:
                        sonido_seleccion()
                    if resultado == "continuar":
                        modo_juego = escena_arena.modo
                        escenario_sel = escena_arena.escenario
                        estado_app = "seleccion"
                        seleccion_idx = 0
                        escena_seleccion = ui.EscenaSeleccion(modo_juego)
                elif evento.button == 3:
                    estado_app = "menu_principal"
                    seleccion_idx = 0

            # --- Mouse en la selección de pokémons ---
            elif evento.type == pygame.MOUSEMOTION and estado_app == "seleccion":
                escena_seleccion.pasar_mouse(evento.pos)

            elif evento.type == pygame.MOUSEWHEEL and estado_app == "seleccion":
                escena_seleccion.desplazar(evento.y)

            elif evento.type == pygame.MOUSEBUTTONDOWN and estado_app == "seleccion":
                if evento.button == 1:
                    resultado = escena_seleccion.clic(evento.pos)
                    if resultado is not None:
                        sonido_seleccion()
                    if resultado == "completo":
                        equipo_seleccionado = list(escena_seleccion.equipo)
                        if modo_juego == "aventura":
                            jugador = aventura.Jugador(entrenador_elegido, equipo_seleccionado)
                            escena_mapa = aventura.EscenaMapa(jugador)
                            escena_mapa.dialogo = (
                                historia.TEXTO_INTRO_AVENTURA.format(nombre=jugador.nombre),
                                None,
                                True,
                            )
                            estado_app = "mapa"
                        else:
                            estado_app = "estadisticas"
                elif evento.button == 3:
                    estado_app = "elegir_entrenador" if modo_juego == "aventura" else "arena"

            # --- Mouse en las estadísticas del equipo ---
            elif evento.type == pygame.MOUSEBUTTONDOWN and estado_app == "estadisticas":
                if evento.button == 1 and ui.clic_comenzar(evento.pos):
                    comenzar_combate = True
                elif evento.button == 3:
                    escena_seleccion.deshacer_ultimo()
                    estado_app = "seleccion"

            # --- Mouse en la pokédex ---
            elif evento.type == pygame.MOUSEMOTION and estado_app == "pokedex":
                escena_pokedex.pasar_mouse(evento.pos)

            elif evento.type == pygame.MOUSEWHEEL and estado_app == "pokedex":
                escena_pokedex.desplazar(evento.y)

            elif evento.type == pygame.MOUSEBUTTONDOWN and estado_app == "pokedex":
                if evento.button == 1:
                    if escena_pokedex.clic(evento.pos) is not None:
                        sonido_seleccion()
                elif evento.button == 3:
                    estado_app = "menu_principal"
                    seleccion_idx = 0

            # --- Mouse en el combate ---
            elif evento.type == pygame.MOUSEMOTION and estado_app == "combate":
                if pausa:
                    for i, boton in enumerate(botones_pausa):
                        if boton.contiene(evento.pos):
                            seleccion_pausa = i
                else:
                    escena_combate.seleccionar_en(evento.pos)

            elif evento.type == pygame.MOUSEBUTTONDOWN and estado_app == "combate":
                if pausa:
                    if evento.button == 1:
                        for i, boton in enumerate(botones_pausa):
                            if boton.contiene(evento.pos):
                                accion_combate = ACCIONES_PAUSA[i]
                elif evento.button == 1:
                    accion_combate = escena_combate.accion_en(evento.pos)
                elif evento.button == 3:
                    accion_combate = "volver"

            # --- Teclado ---
            # ===== TEMA: Condicionales (Clase 4) + Expresiones y operadores (Clase 3) =====
            elif evento.type == pygame.KEYDOWN:
                if estado_app == "menu_principal":
                    if evento.key == pygame.K_DOWN:
                        seleccion_idx = (seleccion_idx + 1) % len(botones_menu)
                    elif evento.key == pygame.K_UP:
                        seleccion_idx = (seleccion_idx - 1) % len(botones_menu)
                    elif evento.key == pygame.K_RETURN:
                        activar_opcion = True
                    elif evento.key == pygame.K_ESCAPE:
                        ejecutando = False

                elif estado_app == "arena":
                    if evento.key == pygame.K_ESCAPE:
                        estado_app = "menu_principal"
                        seleccion_idx = 0
                    elif evento.key == pygame.K_RETURN:
                        sonido_seleccion()
                        if escena_arena.elegir() == "continuar":
                            modo_juego = escena_arena.modo
                            escenario_sel = escena_arena.escenario
                            estado_app = "seleccion"
                            seleccion_idx = 0
                            escena_seleccion = ui.EscenaSeleccion(modo_juego)
                    else:
                        escena_arena.mover(evento.key)

                elif estado_app == "seleccion":
                    if evento.key == pygame.K_ESCAPE:
                        estado_app = "elegir_entrenador" if modo_juego == "aventura" else "arena"
                    elif evento.key == pygame.K_RETURN:
                        sonido_seleccion()
                        if escena_seleccion.elegir() == "completo":
                            equipo_seleccionado = list(escena_seleccion.equipo)
                            if modo_juego == "aventura":
                                jugador = aventura.Jugador(entrenador_elegido, equipo_seleccionado)
                                escena_mapa = aventura.EscenaMapa(jugador)
                                escena_mapa.dialogo = (
                                    historia.TEXTO_INTRO_AVENTURA.format(nombre=jugador.nombre),
                                    None,
                                    True,
                                )
                                estado_app = "mapa"
                            else:
                                estado_app = "estadisticas"
                    else:
                        escena_seleccion.mover(evento.key)

                elif estado_app == "estadisticas":
                    if evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                        comenzar_combate = True
                    elif evento.key == pygame.K_ESCAPE:
                        escena_seleccion.deshacer_ultimo()
                        estado_app = "seleccion"

                elif estado_app == "combate":
                    if pausa:
                        if evento.key in (pygame.K_UP, pygame.K_DOWN):
                            seleccion_pausa = (seleccion_pausa + 1) % len(botones_pausa)
                        elif evento.key == pygame.K_RETURN:
                            accion_combate = ACCIONES_PAUSA[seleccion_pausa]
                        elif evento.key == pygame.K_ESCAPE:
                            accion_combate = "continuar"
                    elif evento.key == pygame.K_ESCAPE and combate.sub_menu == "principal" and combate.turno != "fin":
                        sonido_seleccion()
                        pausa = True
                        seleccion_pausa = 0
                        fondo_pausa = None
                    else:
                        accion_combate = tecla_a_accion(evento.key, escena_combate)

                elif estado_app == "pokedex":
                    if evento.key == pygame.K_ESCAPE:
                        estado_app = "menu_principal"
                        seleccion_idx = 0
                    else:
                        escena_pokedex.mover(evento.key)

            # --- Selección combate ---
            if accion_combate is not None:
                if accion_combate == "menu":
                    sonido_seleccion()
                    pausa = False
                    fondo_pausa = None
                    if combate.modo == "aventura" and combate.turno == "fin":
                        escena_mapa.terminar_combate(combate)
                        estado_app = "mapa"
                    elif combate.modo == "aventura":
                        # Huir desde pausa conserva el HP actual del combate y limpia el estado activo
                        combate.actualizar_hp_actual()
                        escena_mapa.abandonar_combate(combate)
                        estado_app = "mapa"
                    else:
                        estado_app = "menu_principal"
                        seleccion_idx = 0
                elif accion_combate == "continuar":
                    sonido_seleccion()
                    pausa = False
                    fondo_pausa = None
                else:
                    aplicar_accion(accion_combate, combate, modo_juego, escena_combate)

        # ===== TEMA: POO (Clase 16) =====
        # --- Comenzar combate Arena (desde estadísticas) ---
        if comenzar_combate and estado_app == "estadisticas":
            sonido_seleccion()
            combate = Combate(equipo_seleccionado, modo_juego)
            escena_combate = ui.EscenaCombate(combate, escenario_sel)
            estado_app = "combate"
            pausa = False
            fondo_pausa = None

        # ===== TEMA: Condicionales (Clase 4) =====
        # --- Selección Menú Principal ---
        if activar_opcion and estado_app == "menu_principal":
            sonido_seleccion()
            if seleccion_idx == 0:
                escena_eleccion = aventura.EscenaElegirEntrenador()
                estado_app = "elegir_entrenador"
            elif seleccion_idx == 1:
                estado_app = "arena"
            elif seleccion_idx == 2:
                estado_app = "pokedex"
                escena_pokedex = ui.EscenaPokedex()
            elif seleccion_idx == 3:
                ejecutando = False

        # --- Peticiones de las escenas del Modo Aventura ---
        if estado_app == "elegir_entrenador" and escena_eleccion.peticion:
            peticion = escena_eleccion.peticion
            escena_eleccion.peticion = None
            sonido_seleccion()
            if peticion[0] == "elegido":
                entrenador_elegido = peticion[1]
                modo_juego = "aventura"
                jugador = aventura.Jugador(entrenador_elegido, equipo=[])
                escena_mapa = aventura.EscenaMapa(jugador, mapa_inicial="lab_uma")
                estado_app = "mapa"
            else:
                estado_app = "menu_principal"
                seleccion_idx = 0

        if estado_app == "mapa":
            escena_mapa.actualizar(pygame.key.get_pressed())
            peticion = escena_mapa.peticion
            escena_mapa.peticion = None
            if peticion and peticion[0] == "combate":
                _, rival, zona, info = peticion
                combate = _crear_combate_aventura(escena_mapa.jugador, rival, info)
                escenario_av = mapa.ESCENARIO_POR_ZONA.get(zona, 0)
                escena_combate = ui.EscenaCombate(combate, escenario_av)
                retraso_ia = 0
                pausa = False
                fondo_pausa = None
                estado_app = "combate"
            elif peticion and peticion[0] == "evolucion":
                _, idx_eq, origen, destino = peticion
                escena_evolucion = pp.EscenaEvolucion(escena_mapa.jugador, idx_eq, origen, destino)
                estado_app = "evolucion"
            elif peticion and peticion[0] == "menu":
                estado_app = "menu_principal"
                seleccion_idx = 0

        if estado_app == "evolucion":
            escena_evolucion.actualizar()
            if escena_evolucion.terminada:
                if escena_mapa.evoluciones_pendientes:
                    idx_eq, origen, destino = escena_mapa.evoluciones_pendientes.pop(0)
                    escena_evolucion = pp.EscenaEvolucion(escena_mapa.jugador, idx_eq, origen, destino)
                else:
                    escena_evolucion = None
                    estado_app = "mapa"

        # ===== TEMA: Condicionales (Clase 4) + Modularidad (Clase 10) =====
        # ================= RENDERIZADO VISUAL RESPONSIVO =================
        if estado_app != "combate":
            sonido.parar_loop("efectos/health_low_loop")

        if estado_app == "combate":
            sonido.musica("musica/battle_1", 0.2)
        elif estado_app == "mapa" and escena_mapa is not None:
            if escena_mapa.mapa_actual == "exterior":
                sonido.musica("musica/campus_uma", 0.18)
            else:
                sonido.musica("musica/interior", 0.16)
        else:
            sonido.parar_musica()

        if estado_app == "menu_principal":
            ui.dibujar_menu_principal(pantalla, botones_menu, seleccion_idx)

        elif estado_app == "arena":
            escena_arena.dibujar(pantalla)

        elif estado_app == "seleccion":
            escena_seleccion.dibujar(pantalla)

        elif estado_app == "estadisticas":
            ui.dibujar_estadisticas(pantalla, equipo_seleccionado)

        elif estado_app == "elegir_entrenador":
            escena_eleccion.dibujar(pantalla)

        elif estado_app == "mapa":
            escena_mapa.dibujar(pantalla)

        elif estado_app == "evolucion":
            escena_evolucion.dibujar(pantalla)

        elif estado_app == "combate":
            if pausa:
                if fondo_pausa is None:
                    escena_combate.dibujar(pantalla)
                    fondo_pausa = pantalla.copy()
                    capa_oscura = pygame.Surface((ANCHO_VIRTUAL, ALTO_VIRTUAL))
                    capa_oscura.set_alpha(160)
                    fondo_pausa.blit(capa_oscura, (0, 0))
                pantalla.blit(fondo_pausa, (0, 0))
                for i, boton in enumerate(botones_pausa):
                    dibujar_boton_menu(pantalla, boton, i == seleccion_pausa)
            else:
                # ===== TEMA: Condicionales (Clase 4) + Listas (Clase 11) =====
                if combate.turno == "ia" and not escena_combate.ocupado():
                    retraso_ia += 1
                    if retraso_ia > 60:
                        # ===== TEMA: Funciones (Clase 7) + Listas (Clase 11) =====
                        habilidad_ia = combate.elegir_habilidad_ia()
                        escena_combate.lanzar_habilidad(
                            "ia", habilidad_ia, lambda elegida=habilidad_ia: combate.turno_ia(elegida),
                            f"¡{combate.nombre_ia.capitalize()} rival usó {habilidad_ia[0]}!")
                        retraso_ia = 0
                escena_combate.dibujar(pantalla)

        elif estado_app == "pokedex":
            escena_pokedex.dibujar(pantalla)

        # ===== TEMA: Pygame (fuera de temario) =====
        pantalla_real.blit(pygame.transform.smoothscale(pantalla, (ANCHO_REAL, ALTO_REAL)), (0, 0))
        pygame.display.flip()
        reloj.tick(60)

    pygame.quit()
    sys.exit()


# ===== TEMA: Modularidad (Clase 10) =====
if __name__ == "__main__":
    main()
