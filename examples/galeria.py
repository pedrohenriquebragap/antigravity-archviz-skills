"""Estudo independente. Executar apenas em processo novo com --factory-startup."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

if not bpy.app.background or bpy.data.filepath or '--' not in sys.argv:
    raise RuntimeError("Use Blender em segundo plano, sem abrir um projeto.")
out = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
if any((out / name).exists() for name in ('galeria.blend', 'galeria.png')):
    raise FileExistsError("Escolha uma pasta nova.")
s = bpy.context.scene
for obj in list(s.objects):
    bpy.data.objects.remove(obj, do_unlink=True)
s.unit_settings.system = 'METRIC'
s.render.engine = 'CYCLES'
s.cycles.samples = 96
s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = 1440, 810
s.render.resolution_percentage = 100
s.view_settings.view_transform = 'AgX'
s.view_settings.look = 'AgX - Medium High Contrast'
if bpy.app.version < (5, 0, 0):
    s.world.use_nodes = True
bg = next(n for n in s.world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (.65, .8, 1, 1)
bg.inputs[1].default_value = .55


def surface(name, dark, light, scale, relief, rough=.55):
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    nodes = mat.node_tree.nodes
    link = mat.node_tree.links.new
    bs = next(n for n in nodes if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = rough
    coord = nodes.new('ShaderNodeTexCoord')
    coord.location = (-1250, 0)
    mul = nodes.new('ShaderNodeVectorMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = scale
    mul.location = (-1020, 0)
    offset = nodes.new("ShaderNodeVectorMath")
    offset.operation = "ADD"
    offset.location = (-1250, -260)
    coord.location = (-1470, 0)
    info = nodes.new("ShaderNodeObjectInfo")
    info.location = (-1470, -350)
    link(info.outputs["Random"], offset.inputs[1])
    link(coord.outputs["Object"], offset.inputs[0])
    link(offset.outputs[0], mul.inputs[0])
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-810, 0)
    noise.inputs['Scale'].default_value = 1
    noise.inputs['Detail'].default_value = 7
    noise.inputs['Distortion'].default_value = .35
    link(mul.outputs[0], noise.inputs[0])
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.location = (-560, 180)
    for elem, color, pos in zip(ramp.color_ramp.elements, (dark, light), (.28, .72)):
        elem.color = (*color, 1)
        elem.position = pos
    link(noise.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], bs.inputs['Base Color'])
    bump = nodes.new('ShaderNodeBump')
    bump.location = (-340, -160)
    bump.inputs['Strength'].default_value = .45
    bump.inputs['Distance'].default_value = relief
    link(noise.outputs[0], bump.inputs['Height'])
    link(bump.outputs[0], bs.inputs['Normal'])
    return mat


lime = surface('Cal', (.49,.44,.37), (.58,.54,.47), (85,85,85), .0004)
stone = surface('Pedra', (.245,.215,.18), (.39,.35,.29), (10,18,14), .0004, .35)
oak = surface('Nogueira longitudinal', (.042,.012,.005), (.32,.115,.034), (2,65,85), .0004, .32)
end = surface('Nogueira vertical', (.055,.017,.007), (.25,.09,.028), (60,65,2), .0004)
black = surface('Aço grafite', (.009,)*3, (.025,)*3, (90,)*3, .0001)
clay = surface('Cerâmica', (.14,.03,.009), (.21,.056,.018), (120,)*3, .00025)


def box(name, xyz, size, mat, radius=.002):
    bpy.ops.mesh.primitive_cube_add(size=1, location=xyz)
    o = bpy.context.object
    o.name = name
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    bevel = o.modifiers.new('Raio', 'BEVEL')
    bevel.width, bevel.segments = radius, 4
    o.modifiers.new('Normais', 'WEIGHTED_NORMAL')
    return o


for i in range(-5, 6):
    for j in range(-4, 2):
        box('Piso', (i, j, -.03), (.998,.998,.06), stone, .0008)
box('Parede', (0,1.59,1.78), (10,.18,3.64), lime)
box('Laje', (0,0,3.68), (10,8,.16), lime)
box('Retorno', (2.4,-.25,1.8), (.2,3.5,3.6), lime)
for i in range(18):
    box('Painel', (1.14+i*.066,1.445,1.8), (.054,.11,3.6), end)
for i in range(12):
    box('Brise', (-2.1,1.35-i*.58,1.8), (.24,.095,3.6), lime)
for i in range(5):
    box('Banco.ripa', (0,.34+i*.095,.426), (2,.09,.048), oak, .005)
for x in (-.74,.74):
    box('Banco.travessa', (x,.53,.382), (.09,.44,.04), black)
    for y in (.375,.685):
        box('Banco.pé', (x,y,.181), (.075,.075,.362), end, .004)
box('Banco.longarina', (0,.53,.306), (1.48,.054,.112), oak, .003)
# Perfil torneado com boca aberta
profile = [(0,0),(.085,0),(.09,.012),(.135,.07),(.155,.145),(.15,.205),
           (.12,.26),(.055,.31),(.048,.34),(.048,.38),(.038,.38),
           (.038,.34),(.045,.32),(.102,.26),(.135,.20),(.14,.145),(.12,.07),(.08,.02),(0,.02)]
verts, faces = [], []
for k,(r,z) in enumerate(profile):
    for i in range(96):
        a = math.tau*i/96
        verts.append((r*math.cos(a),r*math.sin(a),z))
        if k:
            b = k*96
            u,v = b+i,b+(i+1)%96
            faces.append((u-96,v-96,v,u))
mesh = bpy.data.meshes.new('Torno')
mesh.from_pydata(verts,[],faces)
import bmesh
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
bm.to_mesh(mesh)
bm.free()
o = bpy.data.objects.new('Vaso',mesh)
s.collection.objects.link(o)
o.location = (.6,.53,.45)
mesh.materials.append(clay)
for p in mesh.polygons:
    p.use_smooth = True
o.modifiers.new('Curva','SUBSURF').levels = 2


def aim(o, direction):
    o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()


bpy.ops.object.light_add(type='SUN')
sun = bpy.context.object
sun.data.energy, sun.data.angle = 7, .035
sun.data.color = (1,.81,.59)
aim(sun, (1,.48,-.49))
bpy.ops.object.light_add(type="AREA",location=(-1,-2,2.9))
fill = bpy.context.object
fill.data.energy, fill.data.size = 180, 4
aim(fill,(1,2.5,-2))
bpy.ops.object.camera_add(location=(-1.65,-3.6,1.17))
s.camera = bpy.context.object
s.camera.data.lens = 50
aim(s.camera, (1.68,4.13,0))
s.camera.data.shift_y = -.19
s.render.filepath = '//galeria.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'galeria.blend'))
bpy.ops.render.render(write_still=True)
