"""Contrato comum ao spec, à auditoria no Blender e à validação dos relatórios."""

import math


def motor(value):
    if value in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        return "BLENDER_EEVEE"
    if value == "CYCLES":
        return value
    raise ValueError("motor_entrega deve ser CYCLES ou BLENDER_EEVEE")


def between(v, low, high):
    return type(v) in (int, float) and math.isfinite(v) and low <= v <= high


def name(v):
    return isinstance(v, str) and bool(v.strip())


def options(raw):
    defaults = {
        "topologia": False,
        "ngons": False,
        "colisoes": False,
        "pares": [],
        "portas": [],
        "duplicados_mm": 0.01,
    }
    if not isinstance(raw, dict) or raw.keys() - defaults.keys():
        raise ValueError("Campos de auditoria inválidos")
    cfg = {**defaults, **raw}
    for key in ("topologia", "ngons", "colisoes"):
        if type(cfg[key]) is not bool:
            raise ValueError(f"{key} deve ser booleano")
    if not between(cfg["duplicados_mm"], 0.000001, 10):
        raise ValueError("duplicados_mm deve ficar entre 0.000001 e 10 mm")
    for key in ("pares", "portas"):
        if type(cfg[key]) is not list:
            raise ValueError(f"{key} deve ser uma lista")
    for pair in cfg["pares"]:
        if (
            not isinstance(pair, list)
            or len(pair) != 2
            or not all(map(name, pair))
            or pair[0] == pair[1]
        ):
            raise ValueError("Cada par deve conter duas malhas distintas")
    for door in cfg["portas"]:
        if not isinstance(door, dict) or door.keys() - {
            "objeto",
            "obstaculos",
            "angulo_graus",
            "passo_graus",
            "pivo_m",
        }:
            raise ValueError("Campos inválidos em portas")
        obstacles = door.get("obstaculos")
        if not (
            name(door.get("objeto"))
            and isinstance(obstacles, list)
            and obstacles
            and all(map(name, obstacles))
            and door["objeto"] not in obstacles
        ):
            raise ValueError("Informe objeto e obstáculos distintos para cada porta")
        if (
            not between(door.get("angulo_graus"), -360, 360)
            or door["angulo_graus"] == 0
            or not between(door.get("passo_graus", 2), 0.1, 30)
        ):
            raise ValueError("Abertura não nula até ±360° e passo entre 0.1° e 30°")
        if "pivo_m" in door:
            pivot = door["pivo_m"]
            if (
                not isinstance(pivot, list)
                or len(pivot) != 3
                or not all(between(v, -1e9, 1e9) for v in pivot)
            ):
                raise ValueError("pivo_m exige três coordenadas mundiais em metros")
    return cfg
