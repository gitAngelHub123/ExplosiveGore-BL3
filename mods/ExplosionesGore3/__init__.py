# Explosiones con gore (Explosive Gore) - Borderlands 3
# Los enemigos que mueren por una explosión revientan y sueltan un gran círculo de sangre
# (estilo escopeta Flayer). El círculo crece con el nivel de "Cantidad de sangre" y cada chorro dura 0,8 s.
# MIT License (c) 2026 Angel - ver LICENSE
#
# REGLA DE SEGURIDAD (BL3 se cerró por esto en las pruebas): nunca se guardan objetos del juego
# entre un tick y otro; solo WeakPointer, que avisa si el objeto ya no existe.
import random
import time
from pathlib import Path
from typing import Any

import unrealsdk
from unrealsdk import make_struct
from unrealsdk.unreal import WeakPointer
from mods_base import build_mod, hook, get_pc, BoolOption, SliderOption, SpinnerOption
from unrealsdk.hooks import Type

REGISTRO = Path(__file__).parent / "registro.txt"
EXPLOSIVOS = ("grenade", "rocket", "explosi", "heavyweapon", "launcher", "barrel", "nuke", "radiation_deathexplosion", "vanquisherpod", "bullet_heavy")
EFECTOS = [
    "/Game/Common/Effects/Gore/Systems/PS_Gib_Explosion_Red.PS_Gib_Explosion_Red",
    "/Game/Common/Effects/Gore/Systems/PS_Bullet_Impact_Red_Blood.PS_Bullet_Impact_Red_Blood",
    "/Game/Common/Effects/Gore/Systems/PS_Melee_Impact_Flesh_Red_Blood.PS_Melee_Impact_Flesh_Red_Blood",
    "/Game/Common/Effects/Gore/Systems/PS_Gore_Head_Decapitation_Blood_Spray_Red.PS_Gore_Head_Decapitation_Blood_Spray_Red",
]
DURACION = 0.8          # segundos que dura cada chorro
MAX_POR_SEGUNDO = 6     # muertes con gore por segundo, como tope de seguridad

op_reventar = BoolOption("Reventar en pedazos", True)
op_sangre = SliderOption("Cantidad de sangre", 10, 1, 10, 1, is_integer=True)
op_todas = BoolOption("También con balas", False)

_enemigos: list[WeakPointer] = []
_muertos: set[str] = set()
_chorros: list[tuple[float, WeakPointer]] = []
_t = {"scan": 0.0, "lista": 0.0, "ventana": 0.0, "n": 0}
_tipos_vistos: set[str] = set()


def log(t: str) -> None:
    try:
        with open(REGISTRO, "a", encoding="utf-8") as f:
            f.write(t + "\n")
    except Exception:
        pass


def _es_explosivo(fuente) -> bool:
    n = str(fuente).lower()
    return any(e in n for e in EXPLOSIVOS)


def _sangre(pawn, pc) -> None:
    nivel = int(op_sangre.value)
    cant = 4 * nivel                         # 4 a 40 chorros
    escala = 0.75 + 0.225 * nivel            # 0,98 a 3,0: el círculo crece con el nivel
    gs = unrealsdk.find_class("GameplayStatics").ClassDefaultObject
    plantillas = []
    for r in EFECTOS:
        try:
            plantillas.append(unrealsdk.find_object("ParticleSystem", r))
        except Exception:
            pass
    if not plantillas:
        return
    loc = pawn.K2_GetActorLocation()
    esc = make_struct("Vector", X=escala, Y=escala, Z=escala)
    fin = time.monotonic() + DURACION
    for i in range(cant):
        rot = make_struct("Rotator", Pitch=random.uniform(5, 40), Yaw=360.0 * i / cant, Roll=0)
        psc = gs.SpawnEmitterAtLocation(pc, plantillas[i % len(plantillas)], loc, rot, esc, True, 0, None)
        if psc is not None:
            _chorros.append((fin, WeakPointer(psc)))


def _quitar_efecto(psc) -> None:
    """Apaga, oculta y destruye un efecto. (En BL3/UE4 no existe DeactivateSystem: por eso antes quedaban colgados.)"""
    for f in (lambda: psc.Deactivate(), lambda: psc.SetHiddenInGame(True, True), lambda: psc.K2_DestroyComponent(psc)):
        try:
            f()
        except Exception:
            pass


def _cortar_chorros(ahora: float) -> None:
    while _chorros and _chorros[0][0] <= ahora:
        psc = _chorros.pop(0)[1]()
        if psc is not None:
            _quitar_efecto(psc)
    if len(_chorros) > 500:
        del _chorros[:-500]


def _hay_cupo(ahora: float) -> bool:
    if ahora - _t["ventana"] >= 1.0:
        _t["ventana"], _t["n"] = ahora, 0
    _t["n"] += 1
    return _t["n"] <= MAX_POR_SEGUNDO


@hook("/Script/Engine.Actor:ReceiveTick", Type.POST)
def _tick(obj: Any, _a: Any, _r: Any, _f: Any) -> None:
    if "BPCont_Player" not in obj.Class.Name or obj != get_pc():
        return
    ahora = time.monotonic()
    _cortar_chorros(ahora)
    if ahora - _t["scan"] < 0.1:
        return
    _t["scan"] = ahora
    try:
        yo = obj.Pawn
        if ahora - _t["lista"] > 1.0:
            _t["lista"] = ahora
            _enemigos.clear()
            for a in unrealsdk.find_all("OakCharacter", exact=False):
                ruta = a._path_name()
                if a == yo or ":PersistentLevel." not in ruta or "Template" in ruta or "Default__" in ruta:
                    continue
                _enemigos.append(WeakPointer(a))
                if op_reventar.value:
                    dc = a.DamageComponent
                    if dc is not None and not dc.bCurrentlyDead:
                        g = dc.DeathGoreModifiers
                        if g.GibModifier < 50.0:
                            g.GibModifier = 50.0
            if len(_muertos) > 2000:
                _muertos.clear()
        for wp in _enemigos:
            a = wp()
            if a is None:
                continue
            dc = a.DamageComponent
            if dc is None or not dc.bCurrentlyDead:
                continue
            clave = a._path_name()
            if clave in _muertos:
                continue
            _muertos.add(clave)
            fuente = getattr(a, "LastDamageSourceClass", None)
            if str(fuente) not in _tipos_vistos and len(_tipos_vistos) < 40:
                _tipos_vistos.add(str(fuente))
                log("Tipo de muerte nuevo: " + str(fuente) + (" (explosivo)" if _es_explosivo(fuente) else ""))
            if (op_todas.value or _es_explosivo(fuente)) and _hay_cupo(ahora):
                _sangre(a, obj)
    except Exception as e:
        log("error " + repr(e))


def _textos(ingles: bool) -> None:
    op_reventar.display_name = "Blow apart" if ingles else "Reventar en pedazos"
    op_reventar.description = ("Enemies burst into pieces much more often when they die." if ingles
                               else "Los enemigos revientan en pedazos mucho más seguido al morir.")
    op_sangre.display_name = "Blood amount" if ingles else "Cantidad de sangre"
    op_sangre.description = ("Size of the blood circle on every explosive kill, from 1 to 10." if ingles
                             else "Tamaño del círculo de sangre en cada muerte explosiva, de 1 a 10.")
    op_todas.display_name = "Bullets too" if ingles else "También con balas"
    op_todas.description = ("Apply the blood burst to every kill, not only explosive ones." if ingles
                            else "Aplicar la sangre a todas las muertes, no solo a las explosivas.")
    for o in (op_reventar, op_sangre, op_todas):
        o.description_title = o.display_name


def _aplicar_idioma(_op, valor) -> None:
    _textos(valor == "English")


op_idioma = SpinnerOption("Idioma / Language", "Español", ["Español", "English"], wrap_enabled=True,
                          description="Idioma del menú del mod / Mod menu language. "
                                      "Cierra y vuelve a abrir el menú / Close and reopen the menu.",
                          on_change_anytime=_aplicar_idioma)

try:
    if REGISTRO.exists() and REGISTRO.stat().st_size > 200_000:
        REGISTRO.write_text("", encoding="utf-8")
except Exception:
    pass
log("=== Explosiones con gore BL3 1.0.1 cargado")
build_mod(options=[op_idioma, op_reventar, op_sangre, op_todas])
_aplicar_idioma(op_idioma, op_idioma.value)
