"""Somente para a galeria de demonstração aberta em background."""

import shutil
from pathlib import Path

import bpy

source = Path(bpy.data.filepath)
if not bpy.app.background or source.name != "galeria.blend":
    raise RuntimeError("Abra a galeria de demonstração em background.")
root = source.parent
s = bpy.context.scene
if s.objects.get("Banco.ripa") is None or not (root / "galeria.png").exists():
    raise RuntimeError("Gere a galeria antes das provas.")
for name in (
    "base.blend",
    "look.blend",
    "final.blend",
    "final.png",
    "prova.png",
    "neutra.png",
):
    if (root / name).exists():
        raise FileExistsError(root / name)
for output in ("look.blend", "final.blend"):
    shutil.copyfile(source, root / output)
shutil.copyfile(root / "galeria.png", root / "final.png")
s.render.resolution_percentage = 40
s.cycles.samples = 12
s.render.filepath = "//prova.png"
bpy.ops.render.render(write_still=True)
mat = bpy.data.materials.new("Clay")
mat.diffuse_color = (0.32, 0.32, 0.32, 1)
bpy.context.view_layer.material_override = mat
s.render.filepath = "//neutra.png"
bpy.ops.wm.save_as_mainfile(filepath=str(root / "base.blend"), compress=False)
bpy.ops.render.render(write_still=True)
