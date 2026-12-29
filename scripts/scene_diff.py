"""Compara metadados locais sem alterar a cena. Requer PROJECT e ACTION."""

import json
import os
import runpy
import tempfile
from pathlib import Path

import bpy

state = runpy.run_path(str(Path(__file__).with_name("state.py")))


def snapshot(scene):
    if not bpy.data.filepath:
        raise ValueError("Salve uma cópia identificada antes do primeiro snapshot")
    rows = {}
    for o in scene.objects:
        key = o.name_full
        if key in rows:
            raise ValueError("Nome de objeto ambíguo")
        rows[key] = [
            o.type,
            [round(v, 6) for row in o.matrix_world for v in row],
            [round(v, 6) for v in o.dimensions],
            o.hide_render,
            [slot.name for slot in o.material_slots],
            [[m.name, m.type, m.show_render] for m in o.modifiers],
        ]
    return {
        "arquivo": str(Path(bpy.data.filepath).resolve()),
        "cena": scene.name,
        "camera": scene.camera.name_full if scene.camera else None,
        "quadro": scene.frame_current,
        "objetos": rows,
    }


def compare(old, new, limit=5, offset=0):
    if not 1 <= limit <= 20 or offset < 0:
        raise ValueError("Página inválida")
    if any(old[k] != new[k] for k in ("arquivo", "cena", "projeto")):
        raise ValueError("Arquivo, cena ou projeto mudou. Confira antes de continuar.")
    a, b = old["objetos"], new["objetos"]
    changes = [["+", k] for k in sorted(b.keys() - a.keys())]
    changes += [["-", k] for k in sorted(a.keys() - b.keys())]
    changes += [["~", k] for k in sorted(a.keys() & b.keys()) if a[k] != b[k]]
    for k in ("camera", "quadro"):
        if old[k] != new[k]:
            changes.append(["cena", k])
    result = {"total": len(changes), "alteracoes": changes[offset : offset + limit]}
    if offset + limit < len(changes):
        result["proximo"] = offset + limit
    return result


def diff(project, action, limit=5, offset=0):
    directory = state["folder"](project)
    memory = state["read"](directory)
    path = directory / "snapshot.json"
    if path.is_symlink():
        raise ValueError("Snapshot inválido")
    new = snapshot(bpy.context.scene)
    new["projeto"] = memory["projeto"]
    if memory["cena"] and memory["cena"] != new["cena"]:
        raise ValueError("Cena divergente da memória")
    if action == "compare":
        return compare(json.loads(path.read_text(encoding="utf8")), new, limit, offset)
    if action == "baseline":
        with path.open("x", encoding="utf8") as f:
            json.dump(new, f)
    elif action == "accept":
        old = json.loads(path.read_text(encoding="utf8"))
        compare(old, new)
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as tmp:
            tmp.write(json.dumps(new).encode("utf8"))
        os.replace(tmp.name, path)
    else:
        raise ValueError("Use baseline, compare ou accept")
    return {"base": action, "objetos": len(new["objetos"])}


if "PROJECT" in globals():
    print(
        json.dumps(
            diff(
                globals()["PROJECT"],
                globals()["ACTION"],
                globals().get("LIMIT", 5),
                globals().get("OFFSET", 0),
            ),
            ensure_ascii=False,
            separators=(",", ":"),
        )
    )
