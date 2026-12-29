"""Leitura da cena ativa. Executável via MCP ou blender -b arquivo.blend -P ..."""
import json
import bpy


def auditar(scene):
    avisos = []
    meshes = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render]
    fator = scene.unit_settings.scale_length
    if scene.unit_settings.system != 'METRIC' or fator != 1:
        avisos.append(['conferir_unidade', scene.unit_settings.system, fator])
    if scene.camera is None:
        avisos.append(['sem_camera'])
    if scene.render.engine != 'CYCLES':
        avisos.append(['conferir_motor', scene.render.engine])
    if not meshes:
        avisos.append(['sem_malhas'])
    for obj in meshes:
        if not obj.material_slots or any(not m.material for m in obj.material_slots):
            avisos.append(['material_ausente', obj.name])
        if any(abs(v-1) > 1e-5 for v in obj.scale):
            avisos.append(['conferir_escala', obj.name])
        if obj.matrix_world.to_3x3().determinant() <= 0:
            avisos.append(['transformacao_invertida_ou_nula', obj.name])
        if not obj.data.polygons:
            avisos.append(['sem_faces_na_base', obj.name])
    for img in bpy.data.images:
        if img.users and img.source == 'FILE' and not img.packed_file:
            import os
            if not os.path.isfile(bpy.path.abspath(img.filepath, library=img.library)):
                avisos.append(['imagem_ausente', img.name])
    r = scene.render
    return dict(blender=bpy.app.version_string, malhas=len(meshes),
                camera=scene.camera.name if scene.camera else None,
                pixels=[v*r.resolution_percentage//100 for v in (r.resolution_x,r.resolution_y)],
                cor=scene.view_settings.view_transform, total=len(avisos), avisos=avisos[:30])


print('ARCHVIZ_JSON ' + json.dumps(auditar(bpy.context.scene), ensure_ascii=False))
