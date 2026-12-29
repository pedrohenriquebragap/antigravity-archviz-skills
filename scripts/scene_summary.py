"""Resumo somente leitura. Aceita PREFIX, LIMIT e OFFSET via runpy."""

import json
from collections import Counter

import bpy


def summary(scene, prefix="", limit=0, offset=0):
    if not 0 <= limit <= 20 or offset < 0:
        raise ValueError("Use limite de 0 a 20 e posição >= 0")
    items = sorted(
        (o for o in scene.objects if o.name.startswith(prefix)), key=lambda o: o.name
    )
    unit = scene.unit_settings
    result = {
        "blender": bpy.app.version_string,
        "alterado": bpy.data.is_dirty,
        "cena": scene.name,
        "modo": bpy.context.mode,
        "unidade": [unit.system, unit.scale_length],
        "motor": scene.render.engine,
        "camera": scene.camera.name if scene.camera else None,
        "total": len(items),
        "tipos": Counter(o.type for o in items),
    }
    if limit:
        result["itens"] = [
            [o.name, *[round(v, 5) for v in o.dimensions]]
            for o in items[offset : offset + limit]
        ]
        if offset + limit < len(items):
            result["proximo"] = offset + limit
    return result


print(
    json.dumps(
        summary(
            bpy.context.scene,
            globals().get("PREFIX", ""),
            globals().get("LIMIT", 0),
            globals().get("OFFSET", 0),
        ),
        ensure_ascii=False,
        separators=(",", ":"),
    )
)
