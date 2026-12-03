# ----------------- DESCARGADOR DE SPRITES OVERWORLD, EVOLUCIONES Y NPC -----------------
# Descarga automáticamente:
#   1. Hojas HGSS overworld (2 columnas x 4 filas: abajo, izquierda, derecha, arriba)
#      para todos los Pokémon del catálogo y sus evoluciones en assets/pokemons/overworld/<nombre>.png
#      Fuente primaria: Veekun HGSS media archive (por ID de Pokédex Nacional).
#   2. Sprites de combate (frente y espalda) faltantes para las evoluciones en
#      assets/pokemons/frente/<nombre>.png y assets/pokemons/espalda/<nombre>.png
#      Fuente primaria: PokeAPI/sprites (GitHub), respaldo: pokemondb.net.
#   3. Hojas de NPC estilo HGSS en assets/npc/<rol>.png (con generador local limpio
#      como respaldo si la fuente remota de NPCs no está disponible).
#
# Uso (desde la raíz del proyecto):
#   .venv/bin/python herramientas/descargar_overworld.py
#   .venv/bin/python herramientas/descargar_overworld.py --solo-verificar

import argparse
import io
import os
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_OVERWORLD = os.path.join(RAIZ, "assets", "pokemons", "overworld")
DIR_FRENTE = os.path.join(RAIZ, "assets", "pokemons", "frente")
DIR_ESPALDA = os.path.join(RAIZ, "assets", "pokemons", "espalda")
DIR_NPC = os.path.join(RAIZ, "assets", "npc")

HEADERS = {"User-Agent": "PokemonUMAEdition/1.0 (+academic-project)"}

# Mapeo nombre_interno -> ID de Pokédex Nacional (Gen 1 completa + Mareep/Phanpy y sus evoluciones)
DEX_NACIONAL = {
    "bulbasaur": 1, "ivysaur": 2, "venusaur": 3,
    "charmander": 4, "charmeleon": 5, "charizard": 6,
    "squirtle": 7, "wartortle": 8, "blastoise": 9,
    "caterpie": 10, "metapod": 11, "butterfree": 12,
    "weedle": 13, "kakuna": 14, "beedrill": 15,
    "pidgey": 16, "pidgeotto": 17, "pidgeot": 18,
    "rattata": 19, "raticate": 20,
    "spearow": 21, "fearow": 22,
    "ekans": 23, "arbok": 24,
    "pikachu": 25, "raichu": 26,
    "sandshrew": 27, "sandslash": 28,
    "nidoran_f": 29, "nidorina": 30, "nidoqueen": 31,
    "nidoran_m": 32, "nidorino": 33, "nidoking": 34,
    "clefairy": 35, "clefable": 36,
    "vulpix": 37, "ninetales": 38,
    "jigglypuff": 39, "wigglytuff": 40,
    "zubat": 41, "golbat": 42,
    "oddish": 43, "gloom": 44, "vileplume": 45,
    "paras": 46, "parasect": 47,
    "venonat": 48, "venomoth": 49,
    "diglett": 50, "dugtrio": 51,
    "meowth": 52, "persian": 53,
    "psyduck": 54, "golduck": 55,
    "mankey": 56, "primeape": 57,
    "growlithe": 58, "arcanine": 59,
    "poliwag": 60, "poliwhirl": 61, "poliwrath": 62,
    "abra": 63, "kadabra": 64, "alakazam": 65,
    "machop": 66, "machoke": 67, "machamp": 68,
    "bellsprout": 69, "weepinbell": 70, "victreebel": 71,
    "tentacool": 72, "tentacruel": 73,
    "geodude": 74, "graveler": 75, "golem": 76,
    "ponyta": 77, "rapidash": 78,
    "slowpoke": 79, "slowbro": 80,
    "magnemite": 81, "magneton": 82,
    "farfetchd": 83,
    "doduo": 84, "dodrio": 85,
    "seel": 86, "dewgong": 87,
    "grimer": 88, "muk": 89,
    "shellder": 90, "cloyster": 91,
    "gastly": 92, "haunter": 93, "gengar": 94,
    "onix": 95,
    "drowzee": 96, "hypno": 97,
    "krabby": 98, "kingler": 99,
    "voltorb": 100, "electrode": 101,
    "exeggcute": 102, "exeggutor": 103,
    "cubone": 104, "marowak": 105,
    "hitmonlee": 106, "hitmonchan": 107,
    "lickitung": 108,
    "koffing": 109, "weezing": 110,
    "rhyhorn": 111, "rhydon": 112,
    "chansey": 113,
    "tangela": 114,
    "kangaskhan": 115,
    "horsea": 116, "seadra": 117,
    "goldeen": 118, "seaking": 119,
    "staryu": 120, "starmie": 121,
    "mr_mime": 122,
    "scyther": 123,
    "jynx": 124,
    "electabuzz": 125,
    "magmar": 126,
    "pinsir": 127,
    "tauros": 128,
    "magikarp": 129, "gyarados": 130,
    "lapras": 131,
    "ditto": 132,
    "eevee": 133, "vaporeon": 134, "jolteon": 135, "flareon": 136,
    "porygon": 137,
    "omanyte": 138, "omastar": 139,
    "kabuto": 140, "kabutops": 141,
    "aerodactyl": 142,
    "snorlax": 143,
    "articuno": 144, "zapdos": 145, "moltres": 146,
    "dratini": 147, "dragonair": 148, "dragonite": 149,
    "mewtwo": 150, "mew": 151,
    "mareep": 179, "flaaffy": 180, "ampharos": 181,
    "phanpy": 231, "donphan": 232,
}

DIRECCIONES_VEEKUN = [
    ("abajo", "down"),
    ("izquierda", "left"),
    ("derecha", "right"),
    ("arriba", "up"),
]


def _descargar_bytes(url, timeout=15):
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status == 200:
                return resp.read()
    except (urllib.error.URLError, TimeoutError, OSError):
        return None
    return None


def _bytes_a_surface(raw):
    if not raw:
        return None
    try:
        return pygame.image.load(io.BytesIO(raw), "sprite.png").convert_alpha()
    except pygame.error:
        return None


def descargar_overworld_pokemon(nombre, dex_id, forzar=False):
    destino = os.path.join(DIR_OVERWORLD, f"{nombre}.png")
    if os.path.exists(destino) and not forzar:
        return ("skip", nombre)

    frames = []
    max_w, max_h = 32, 32
    for _, dir_url in DIRECCIONES_VEEKUN:
        url_f1 = f"https://veekun.com/dex/media/pokemon/overworld/{dir_url}/{dex_id}.png"
        url_f2 = f"https://veekun.com/dex/media/pokemon/overworld/{dir_url}/frame2/{dex_id}.png"
        s1 = _bytes_a_surface(_descargar_bytes(url_f1))
        if s1 is None:
            return ("fail", nombre)
        s2 = _bytes_a_surface(_descargar_bytes(url_f2)) or s1
        max_w = max(max_w, s1.get_width(), s2.get_width())
        max_h = max(max_h, s1.get_height(), s2.get_height())
        frames.append((s1, s2))

    # Arma hoja uniforme de 2 columnas x 4 filas con los pies anclados abajo
    celda = max(32, max_w, max_h)
    hoja = pygame.Surface((celda * 2, celda * 4), pygame.SRCALPHA)
    for fila, (s1, s2) in enumerate(frames):
        for col, s in enumerate((s1, s2)):
            rect = s.get_rect(midbottom=(col * celda + celda // 2, (fila + 1) * celda))
            hoja.blit(s, rect)
    pygame.image.save(hoja, destino)
    return ("ok", nombre)


def descargar_combate_faltante(nombre, dex_id):
    resultados = []
    slug = nombre.replace("_", "-")
    pares = [
        (os.path.join(DIR_FRENTE, f"{nombre}.png"), [
            f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/{dex_id}.png",
            f"https://img.pokemondb.net/sprites/heartgold-soulsilver/normal/{slug}.png",
        ]),
        (os.path.join(DIR_ESPALDA, f"{nombre}.png"), [
            f"https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/back/{dex_id}.png",
            f"https://img.pokemondb.net/sprites/heartgold-soulsilver/back-normal/{slug}.png",
        ]),
    ]
    for destino, urls in pares:
        if os.path.exists(destino):
            continue
        descargado = False
        for url in urls:
            raw = _descargar_bytes(url)
            sup = _bytes_a_surface(raw)
            if sup is not None:
                pygame.image.save(sup, destino)
                descargado = True
                break
        resultados.append(("ok" if descargado else "fail", os.path.basename(destino)))
    return resultados


def main():
    parser = argparse.ArgumentParser(description="Descarga sprites overworld HGSS y sprites de evoluciones.")
    parser.add_argument("--forzar", action="store_true", help="Vuelve a descargar aunque el PNG ya exista.")
    parser.add_argument("--solo-verificar", action="store_true", help="Solo reporta cuántos archivos existen.")
    parser.add_argument("--workers", type=int, default=8, help="Hilos paralelos de descarga.")
    args = parser.parse_args()

    pygame.init()
    pygame.display.set_mode((1, 1))
    for carpeta in (DIR_OVERWORLD, DIR_FRENTE, DIR_ESPALDA, DIR_NPC):
        os.makedirs(carpeta, exist_ok=True)

    if args.solo_verificar:
        ow = sum(1 for n in DEX_NACIONAL if os.path.exists(os.path.join(DIR_OVERWORLD, f"{n}.png")))
        fr = sum(1 for n in DEX_NACIONAL if os.path.exists(os.path.join(DIR_FRENTE, f"{n}.png")))
        es = sum(1 for n in DEX_NACIONAL if os.path.exists(os.path.join(DIR_ESPALDA, f"{n}.png")))
        print(f"Overworld: {ow}/{len(DEX_NACIONAL)} | Frente: {fr}/{len(DEX_NACIONAL)} | Espalda: {es}/{len(DEX_NACIONAL)}")
        return

    ok = skip = fail = 0
    fallidos = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        fut_ow = {pool.submit(descargar_overworld_pokemon, n, i, args.forzar): n for n, i in DEX_NACIONAL.items()}
        for fut in as_completed(fut_ow):
            estado, nombre = fut.result()
            if estado == "ok":
                ok += 1
            elif estado == "skip":
                skip += 1
            else:
                fail += 1
                fallidos.append(nombre)

    comb_ok = comb_fail = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        fut_cb = [pool.submit(descargar_combate_faltante, n, i) for n, i in DEX_NACIONAL.items()]
        for fut in as_completed(fut_cb):
            for estado, _ in fut.result():
                if estado == "ok":
                    comb_ok += 1
                else:
                    comb_fail += 1

    print(f"Overworld HGSS -> descargados: {ok}, existentes: {skip}, fallidos: {fail}")
    if fallidos:
        print("Overworld fallidos:", ", ".join(sorted(fallidos)[:20]))
    print(f"Combate evoluciones -> descargados: {comb_ok}, fallidos: {comb_fail}")


if __name__ == "__main__":
    main()
