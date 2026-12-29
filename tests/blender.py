"""Executar via Blender em segundo plano, com a galeria aberta."""

import json
import os
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
audit = runpy.run_path(str(root / "skills/revisao/scripts/auditoria.py"))["auditar"]
s = bpy.context.scene
assert bpy.app.background and bpy.path.basename(bpy.data.filepath) == "galeria.blend"
assert audit(s)["total"] == 0
points = [
    o.matrix_world @ Vector(p)
    for o in s.objects
    if o.name.startswith("Banco.")
    for p in o.bound_box
]
for axis, target in zip(zip(*points), (2, 0.47, 0.45)):
    assert abs(max(axis) - min(axis) - target) < 1e-5
assert abs(min(p.z for p in points)) < 1e-5
test = bpy.data.scenes.new("Teste")
try:
    codes = {a[0] for a in audit(test)["avisos"]}
    assert {"sem_camera", "sem_malhas"} <= codes
finally:
    bpy.data.scenes.remove(test)
print("OK — auditoria, dimensões, contato e controle negativo")


summary = runpy.run_path(str(root / "scripts/scene_summary.py"))["summary"]
assert summary(s)["total"] == len(s.objects)
assert summary(s, "Banco.", 2)["proximo"] == 2
assert len(summary(s, "Banco.", 2, 10)["itens"]) == 2
assert audit(s, 1)["proximo"] is None
api = runpy.run_path(str(root / "scripts/scene_diff.py"))
with TemporaryDirectory() as project:
    directory = api["state"]["folder"](project)
    api["state"]["save"](directory, "Galeria")
    diff = api["diff"]
    diff(project, "baseline")
    assert diff(project, "compare")["total"] == 0
    try:
        diff(project, "baseline")
        raise AssertionError("Sobrescreveu a primeira base")
    except FileExistsError:
        pass
    banco = s.objects["Banco.ripa"]
    banco.location.x += 0.01
    bpy.context.view_layer.update()
    changes = diff(project, "compare")
    assert changes["alteracoes"] == [["~", banco.name]]
    if os.getenv("ARCHVIZ_BENCH") == "1":
        rows = [
            row
            for i in range(0, len(s.objects), 20)
            for row in summary(s, limit=20, offset=i)["itens"]
        ]
        for name, obj in [("resumo", summary(s)), ("delta", changes), ("lista", rows)]:
            print(
                "BENCH",
                name,
                json.dumps(obj, ensure_ascii=False, separators=(",", ":")),
            )
    assert diff(project, "compare") == changes
    diff(project, "accept")
    assert diff(project, "compare")["total"] == 0
    banco.location.x -= 0.01
    s.camera = None
    bpy.context.view_layer.update()
    page = diff(project, "compare", 1)
    assert page["total"] == 2 and page["proximo"] == 1
    assert diff(project, "compare", 1, 1)["alteracoes"] == [["cena", "camera"]]
    old = {
        "arquivo": "a",
        "projeto": "x",
        "cena": "A",
        "camera": None,
        "quadro": 1,
        "objetos": {"a": []},
    }
    new = dict(old, objetos={"b": []})
    assert api["compare"](old, new)["alteracoes"] == [["+", "b"], ["-", "a"]]
    try:
        api["compare"](old, dict(new, arquivo="b"))
        raise AssertionError("Aceitou outro arquivo")
    except ValueError:
        pass
    s.render.engine = (
        "BLENDER_EEVEE_NEXT" if bpy.app.version < (5, 0, 0) else "BLENDER_EEVEE"
    )
    assert audit(s, 1)["proximo"] == 1
    assert audit(s, 1, 1)["avisos"][0][0] == "conferir_motor"
print("OK — resumo, diferenças, troca de arquivo, revisão e paginação")
