"""Auditoria não destrutiva. Execute via runpy, MCP ou Blender -P."""

import json
import math
import os
import runpy
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree


def visible(scene):
    """Uma coleção pode ter vários pais. Só percorra caminhos renderizáveis."""
    pending = [scene.collection]
    visited = set()
    objects = set()
    while pending:
        collection = pending.pop()
        if collection in visited or collection.hide_render:
            continue
        visited.add(collection)
        objects.update(o for o in collection.objects if not o.hide_render)
        pending.extend(collection.children)
    return objects


def material_images(objects, scene=None):
    """Imagens usadas pelas árvores de materiais, inclusive grupos aninhados."""
    trees = [
        slot.material.node_tree
        for o in objects
        for slot in o.material_slots
        if slot.material and slot.material.node_tree
    ]
    if scene:
        for owner in [
            scene,
            scene.world,
            *(o.data for o in objects if o.type == "LIGHT"),
        ]:
            tree = getattr(owner, "node_tree", None)
            if tree:
                trees.append(tree)
    images = set()
    seen = set()
    while trees:
        tree = trees.pop()
        if tree in seen:
            continue
        seen.add(tree)
        for node in tree.nodes:
            if getattr(node, "image", None):
                images.add(node.image)
            if getattr(node, "node_tree", None):
                trees.append(node.node_tree)
    return images


def topology(obj, cfg, scale, warnings):
    def issue(code, count):
        if count:
            warnings.append([code, obj.name, count])

    mesh = obj.data
    if cfg["ngons"]:
        issue("n_gons", sum(p.loop_total > 4 for p in mesh.polygons))
    if not cfg["topologia"]:
        return
    bm = bmesh.new()
    try:
        bm.from_mesh(mesh)
        issue("arestas_nao_manifold", sum(not e.is_manifold for e in bm.edges))
        issue("vertices_soltos", sum(not v.link_edges for v in bm.verts))
        issue("arestas_sem_face", sum(not e.link_faces for e in bm.edges))
        issue(
            "normais_inconsistentes",
            sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
        )
        if bm.verts:
            kd = KDTree(len(bm.verts))
            coords = [obj.matrix_world @ v.co for v in bm.verts]
            for i, co in enumerate(coords):
                kd.insert(co, i)
            kd.balance()
            radius = cfg["duplicados_mm"] / (1000 * scale)
            issue(
                "vertices_duplicados",
                sum(
                    any(j < i for _, j, _ in kd.find_range(co, radius))
                    for i, co in enumerate(coords)
                ),
            )
        # Volume orientado por componente fechado. Não inferir fora/dentro em chapas abertas.
        unseen = set(bm.faces)
        inward = 0
        while unseen:
            seed = unseen.pop()
            origin = seed.verts[0].co.copy()
            todo = [seed]
            closed = True
            volume = 0.0
            while todo:
                face = todo.pop()
                v = [vert.co - origin for vert in face.verts]
                volume += sum(
                    v[0].dot(v[i].cross(v[i + 1])) for i in range(1, len(v) - 1)
                )
                for edge in face.edges:
                    if not edge.is_manifold or not edge.is_contiguous:
                        closed = False
                    for other in edge.link_faces:
                        if other in unseen:
                            unseen.remove(other)
                            todo.append(other)
            if closed and volume < 0:
                inward += 1
        issue("normais_invertidas", inward)
    finally:
        bm.free()


class Solid:
    def __init__(self, verts, faces):
        self.verts = verts
        self.faces = faces
        self.low = Vector(tuple(min(v[i] for v in verts) for i in range(3)))
        self.high = Vector(tuple(max(v[i] for v in verts) for i in range(3)))
        self._tree = None

    @property
    def tree(self):
        if self._tree is None:
            self._tree = BVHTree.FromPolygons(
                self.verts, self.faces, all_triangles=True
            )
        return self._tree

    def inside(self, point, eps):
        if any(
            point[i] <= self.low[i] + eps or point[i] >= self.high[i] - eps
            for i in range(3)
        ):
            return False
        if self.tree.find_nearest(point, eps)[0] is not None:
            return False
        # Paridade de cruzamentos. O raio oblíquo evita diagonais dos cubos alinhados.
        direction = Vector((1, 0.372931, 0.129233)).normalized()
        odd = False
        for _ in range(len(self.faces) + 1):
            hit = self.tree.ray_cast(point, direction)[0]
            if hit is None:
                return odd
            odd = not odd
            nxt = hit + direction * eps
            if (nxt - point).dot(direction) <= 0:
                return False
            point = nxt
        raise ValueError(
            "Não foi possível classificar o ponto. Confira a malha e a escala."
        )


def collide(a, b, eps):
    """Descarte amplo por caixa e teste de volume nas superfícies trianguladas."""
    lo = Vector(tuple(max(a.low[i], b.low[i]) for i in range(3)))
    hi = Vector(tuple(min(a.high[i], b.high[i]) for i in range(3)))
    if min(hi - lo) <= 2 * eps:
        return False
    middle = (lo + hi) * 0.5
    if a.inside(middle, eps) and b.inside(middle, eps):
        return True
    # Interseção de faces sem vértices interiores (travessas cruzadas).
    from mathutils.geometry import intersect_ray_tri

    for i, j in a.tree.overlap(b.tree):
        ta = [a.verts[k] for k in a.faces[i]]
        tb = [b.verts[k] for k in b.faces[j]]
        hits = []
        for tri, other in ((ta, tb), (tb, ta)):
            for k, start in enumerate(tri):
                delta = tri[k - 1] - start
                if delta.length <= eps:
                    continue
                point = intersect_ray_tri(*other, delta.normalized(), start, True)
                if point is not None and (point - start).length <= delta.length + eps:
                    hits.append(point)
        if len(hits) < 2:
            continue
        point = sum(hits, Vector()) / len(hits)
        na = (ta[1] - ta[0]).cross(ta[2] - ta[0]).normalized()
        nb = (tb[1] - tb[0]).cross(tb[2] - tb[0]).normalized()
        for d in (na + nb, na - nb, nb - na, -na - nb):
            probe = point + d.normalized() * (4 * eps)
            if a.inside(probe, eps) and b.inside(probe, eps):
                return True
    # Inclusão total ou componentes desconectados sem cruzamento de superfícies.
    return any(b.inside(v, eps) for v in a.verts) or any(
        a.inside(v, eps) for v in b.verts
    )


def collisions(meshes, cfg, scale, warnings):
    depsgraph = bpy.context.evaluated_depsgraph_get()
    by_name = {o.name: o for o in meshes}
    cache = {}
    eps = 1e-6 / scale

    def get(name):
        if name in cache:
            return cache[name]
        obj = by_name.get(name)
        solid = None
        if obj is None:
            warnings.append(["alvo_ausente_ou_oculto", name])
        else:
            ev = obj.evaluated_get(depsgraph)
            mesh = ev.to_mesh()
            try:
                if mesh and mesh.polygons:
                    mesh.calc_loop_triangles()
                    faces = [tuple(t.vertices) for t in mesh.loop_triangles]
                    if faces:
                        # A geometria solta não pode fazer o papel de um sólido.
                        indices = sorted({i for face in faces for i in face})
                        remap = {old: new for new, old in enumerate(indices)}
                        verts = [ev.matrix_world @ mesh.vertices[i].co for i in indices]
                        faces = [tuple(remap[i] for i in f) for f in faces]
                        solid = Solid(verts, faces)
                if solid is None:
                    warnings.append(["sem_volume_para_colisao", name])
            finally:
                ev.to_mesh_clear()
        cache[name] = solid
        return solid

    pairs = {tuple(sorted(pair)) for pair in cfg["pares"]}
    if cfg["colisoes"]:
        # Varredura em X descarta pares sem sobreposição de caixas.
        ordered = sorted((s.low.x, name) for name in by_name if (s := get(name)))
        active = []
        for left, name in ordered:
            active = [k for k in active if get(k).high.x > left + eps]
            cur = get(name)
            pairs.update(
                tuple(sorted((k, name)))
                for k in active
                if all(
                    get(k).high[i] > cur.low[i] + eps
                    and cur.high[i] > get(k).low[i] + eps
                    for i in (1, 2)
                )
            )
            active.append(name)
    for x, y in sorted(pairs):
        a, b = get(x), get(y)
        if a and b and collide(a, b, eps):
            warnings.append(["colisao_3d", x, y])
    for door in cfg["portas"]:
        name = door["objeto"]
        src = get(name)
        if not src:
            continue
        pivot = (
            Vector(door["pivo_m"]) / scale
            if "pivo_m" in door
            else by_name[name].matrix_world.translation.copy()
        )
        remaining = {n: item for n in door["obstaculos"] if (item := get(n))}
        angle = door["angulo_graus"]
        steps = math.ceil(abs(angle) / door.get("passo_graus", 2))
        for index in range(steps + 1):
            if not remaining:
                break
            degrees = angle * index / steps
            rot = Matrix.Rotation(math.radians(degrees), 3, "Z")
            moving = Solid([pivot + rot @ (v - pivot) for v in src.verts], src.faces)
            for key, obstacle in list(remaining.items()):
                if obstacle and collide(moving, obstacle, eps):
                    warnings.append(["colisao_abertura", name, key, round(degrees, 4)])
                    del remaining[key]


def auditar(scene, limit=8, offset=0, motor_entrega="CYCLES", auditoria=None):
    if not 1 <= limit <= 30 or offset < 0:
        raise ValueError("Página inválida")
    config = globals().get("AUDIT_CONFIG")
    if (
        config is None
        and "__file__" in globals()
        and Path(__file__).name == "auditoria.py"
    ):
        config = runpy.run_path(
            str(Path(__file__).resolve().parents[3] / "scripts/audit_config.py")
        )
    if config is None:
        if auditoria or motor_entrega != "CYCLES":
            raise ValueError(
                "Para auditoria avançada use runpy com o plugin instalado ou forneça AUDIT_CONFIG"
            )
        cfg = {
            "ngons": False,
            "topologia": False,
            "pares": [],
            "portas": [],
            "colisoes": False,
            "duplicados_mm": 0.01,
        }
    else:
        cfg = config["options"]({} if auditoria is None else auditoria)
        motor_entrega = config["motor"](motor_entrega)
    avisos = []
    shown = visible(scene)
    meshes = [o for o in scene.objects if o.type == "MESH" and o in shown]
    fator = scene.unit_settings.scale_length
    if scene.unit_settings.system != "METRIC" or fator != 1:
        avisos.append(["conferir_unidade", scene.unit_settings.system, fator])
    if scene.camera is None:
        avisos.append(["sem_camera"])
    actual = scene.render.engine
    if ("BLENDER_EEVEE" if actual == "BLENDER_EEVEE_NEXT" else actual) != motor_entrega:
        avisos.append(["conferir_motor", actual])
    if not meshes:
        avisos.append(["sem_malhas"])
    for obj in meshes:
        if not obj.material_slots or any(not m.material for m in obj.material_slots):
            avisos.append(["material_ausente", obj.name])
        if any(abs(v - 1) > 1e-5 for v in obj.scale):
            avisos.append(["conferir_escala", obj.name])
        if obj.matrix_world.to_3x3().determinant() <= 0:
            avisos.append(["transformacao_invertida_ou_nula", obj.name])
        if not obj.data.polygons:
            avisos.append(["sem_faces_na_base", obj.name])
        if cfg["topologia"] or cfg["ngons"]:
            topology(obj, cfg, fator, avisos)
    if cfg["colisoes"] or cfg["pares"] or cfg["portas"]:
        collisions(meshes, cfg, fator, avisos)
    hidden_only = material_images(set(scene.objects) - shown) - material_images(
        shown, scene
    )
    for img in bpy.data.images:
        if (
            img.users
            and img not in hidden_only
            and img.source == "FILE"
            and not img.packed_file
            and not os.path.isfile(bpy.path.abspath(img.filepath, library=img.library))
        ):
            avisos.append(["imagem_ausente", img.name])
    r = scene.render
    return {
        "blender": bpy.app.version_string,
        "malhas": len(meshes),
        "motor": actual,
        "motor_entrega": motor_entrega,
        "auditoria": cfg,
        "camera": scene.camera.name if scene.camera else None,
        "pixels": [
            v * r.resolution_percentage // 100 for v in (r.resolution_x, r.resolution_y)
        ],
        "cor": scene.view_settings.view_transform,
        "total": len(avisos),
        "avisos": avisos[offset : offset + limit],
        "proximo": offset + limit if offset + limit < len(avisos) else None,
    }


if globals().get("EXECUTAR", True):
    print(
        "ARCHVIZ_JSON "
        + json.dumps(
            auditar(
                bpy.context.scene,
                globals().get("LIMIT", 8),
                globals().get("OFFSET", 0),
                globals().get("MOTOR_ENTREGA", "CYCLES"),
                globals().get("AUDITORIA"),
            ),
            ensure_ascii=False,
            separators=(",", ":"),
        )
    )
