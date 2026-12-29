"""Cenas de controle em processo Blender separado, sem escrita no projeto."""

import json
import math
import runpy
from pathlib import Path

import bmesh
import bpy

root = Path(__file__).resolve().parents[1]
assert bpy.app.background and not bpy.data.filepath
audit = runpy.run_path(
    str(root / "skills/revisao/scripts/auditoria.py"), init_globals={"EXECUTAR": False}
)["auditar"]
s = bpy.context.scene
s.render.engine = "CYCLES"
s.unit_settings.system = "METRIC"
mat = bpy.data.materials.new("Teste")
cube = s.objects["Cube"]
cube.data.materials.append(mat)


def check(**kwargs):
    bpy.context.view_layer.update()
    return audit(s, 30, auditoria=kwargs)


def codes(**kwargs):
    return [a[0] for a in check(**kwargs)["avisos"]]


def box(name, center, size):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    o = bpy.context.object
    o.name = name
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return o


parent = bpy.data.collections.new("Guias")
child = bpy.data.collections.new("Eixos")
s.collection.children.link(parent)
parent.children.link(child)
parent.hide_render = True
guide = bpy.data.objects.new("Wireframe", bpy.data.meshes.new("Vazia"))
child.objects.link(guide)
assert check()["malhas"] == 1 and not codes()
s.collection.objects.link(guide)
assert check()["malhas"] == 2 and "sem_faces_na_base" in codes()
s.collection.objects.unlink(guide)
s.collection.children.link(child)
assert check()["malhas"] == 2
s.collection.children.unlink(child)
hidden_mat = bpy.data.materials.new("Oculto")
if bpy.app.version < (5, 0, 0):
    hidden_mat.use_nodes = True
tex = hidden_mat.node_tree.nodes.new("ShaderNodeTexImage")
img = bpy.data.images.new("Faltante", 4, 4)
img.source = "FILE"
img.filepath = "//arquivoinexistente.png"
tex.image = img
guide.data.materials.append(hidden_mat)
assert not codes(), check()
cube.data.materials.append(hidden_mat)
assert "imagem_ausente" in codes()
cube.data.materials.pop(index=len(cube.data.materials) - 1)
assert not codes(topologia=True, ngons=True), check(topologia=True, ngons=True)
print("OK — ancestrais ocultos, caminhos múltiplos e imagens compartilhadas")

bm = bmesh.new()
bm.from_mesh(cube.data)
bmesh.ops.reverse_faces(bm, faces=list(bm.faces))
bm.to_mesh(cube.data)
assert codes(topologia=True) == ["normais_invertidas"]
bm.faces.ensure_lookup_table()
bmesh.ops.reverse_faces(bm, faces=[bm.faces[0]])
bm.to_mesh(cube.data)
assert "normais_inconsistentes" in codes(topologia=True)
bm.free()
cube.hide_render = True
mesh = bpy.data.meshes.new("Pentágono")
mesh.from_pydata(
    [(0, 0, 0), (1, 0, 0), (2, 1, 0), (1, 2, 0), (0, 1, 0), (0, 0, 0), (3, 3, 3)],
    [],
    [(0, 1, 2, 3, 4)],
)
bad = bpy.data.objects.new("Pentágono", mesh)
s.collection.objects.link(bad)
mesh.materials.append(mat)
assert not codes()
assert codes(ngons=True) == ["n_gons"]
assert {a[0]: a[-1] for a in check(topologia=True)["avisos"]} == {
    "arestas_nao_manifold": 5,
    "vertices_soltos": 2,
    "vertices_duplicados": 1,
}
bad.hide_render = True
print("OK — topologia, n-gons, faces invertidas, vértices soltos e duplicados")

a = box("A", (0, 0, 0), (1, 1, 1))
b = box("B", (1, 0, 0), (1, 1, 1))
assert not codes(colisoes=True)
b.location.x = 0.9
assert codes(colisoes=True) == ["colisao_3d"]
b.location.x = 0
b.scale = (0.1, 0.1, 0.1)
assert "colisao_3d" in codes(pares=[["A", "B"]])
b.scale = (1, 1, 1)
b.location.x = 1.22
b.location.y = 0.98
b.rotation_euler.z = math.pi / 4
assert "colisao_3d" not in codes(colisoes=True)
b.location.y = 0.51
b.location.x = 1.1
assert "colisao_3d" in codes(colisoes=True)
b.hide_render = True
assert "alvo_ausente_ou_oculto" in codes(pares=[["A", "B"]])
a.hide_render = True
print("OK — toque, interpenetração, contenção e caixas sobrepostas sem colisão")

p1 = box("P1", (0.5, 0, 0.5), (1, 0.04, 1))
p2 = box("P2", (2.5, 0, 0.5), (1, 0.04, 1))
fridge = box("Geladeira", (0.62, 0.62, 0.5), (0.15, 0.15, 1))
counter = box("Balcão", (2.62, -0.62, 0.5), (0.15, 0.15, 1))
assert not codes(colisoes=True)
example = json.loads(
    (root / "examples/auditoria/cozinha.json").read_text(encoding="utf8")
)
doors = example["auditoria"]["portas"]
doors[0]["pivo_m"] = [0, 0, 0]
doors[1]["pivo_m"] = [2, 0, 0]
before = [o.matrix_world.copy() for o in (p1, p2)]
issues = check(**example["auditoria"])["avisos"]
assert (
    len(issues) == 2
    and issues[0][:3] == ["colisao_abertura", "P1", "Geladeira"]
    and issues[1][:3] == ["colisao_abertura", "P2", "Balcão"]
), issues
assert 0 < issues[0][3] < 90 and -90 < issues[1][3] < 0
assert before == [o.matrix_world for o in (p1, p2)]
# Origens nas dobradiças dispensam pivo_m.
for o, door in zip((p1, p2), doors, strict=True):
    for vertex in o.data.vertices:
        vertex.co.x += 0.5
    o.location.x -= 0.5
    del door["pivo_m"]
assert check(portas=doors)["avisos"] == issues
fridge.location.z = 3
assert len(check(portas=doors)["avisos"]) == 1
print("OK — aberturas em sentidos opostos, sem mudar transformações", issues)
s.render.engine = (
    "BLENDER_EEVEE_NEXT" if bpy.app.version < (5, 0, 0) else "BLENDER_EEVEE"
)
assert audit(s, motor_entrega="BLENDER_EEVEE")["total"] == 0
assert "conferir_motor" in codes()
print("OK — motor", s.render.engine)
