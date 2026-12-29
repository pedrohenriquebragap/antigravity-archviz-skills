"""Executar via Blender em segundo plano, com a galeria aberta."""
from pathlib import Path
import runpy
import bpy
from mathutils import Vector

root = Path(__file__).resolve().parents[1]
audit = runpy.run_path(str(root/'skills/revisao/scripts/auditoria.py'))['auditar']
s = bpy.context.scene
assert bpy.app.background and bpy.path.basename(bpy.data.filepath) == 'galeria.blend'
assert audit(s)['total'] == 0
points = [o.matrix_world @ Vector(p) for o in s.objects
          if o.name.startswith('Banco.') for p in o.bound_box]
for axis, target in zip(zip(*points), (2, .47, .45)):
    assert abs(max(axis)-min(axis)-target) < 1e-5
assert abs(min(p.z for p in points)) < 1e-5
test = bpy.data.scenes.new('Teste')
try:
    codes = {a[0] for a in audit(test)['avisos']}
    assert {'sem_camera', 'sem_malhas'} <= codes
finally:
    bpy.data.scenes.remove(test)
print('OK — auditoria, dimensões, contato e controle negativo')
