"""
Blender Python Script: Tạo cây thông Noel rừng tự nhiên (Realistic Spruce/Fir)
với hệ thống cành 3 cấp, vỏ cây 1024px, cụm lá kim nhỏ 3D giảm cảm giác mảng bẹt,
và xuất ra tệp GLB tối ưu cho Web/Mobile tại public/models/christmas-tree.glb.
"""

import math
import os
import random
import bpy  # type: ignore[import-not-found]
import bmesh  # type: ignore[import-not-found]
from mathutils import Euler, Matrix, Vector  # type: ignore[import-not-found]

SEED = 77
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPT_DIR)
OUTPUT_GLB = os.path.join(PROJECT_ROOT, "public", "models", "christmas-tree.glb")
TEX_DIR = os.path.join(SCRIPT_DIR, "_generated_textures")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def ensure_dirs():
    os.makedirs(os.path.dirname(OUTPUT_GLB), exist_ok=True)
    os.makedirs(TEX_DIR, exist_ok=True)


def create_normal_override_material():
    mat = bpy.data.materials.new("NormalOverrideMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emit = nt.nodes.new("ShaderNodeEmission")
    geom = nt.nodes.new("ShaderNodeNewGeometry")

    vec_mul = nt.nodes.new("ShaderNodeVectorMath")
    vec_mul.operation = "SCALE"
    vec_mul.inputs["Scale"].default_value = 0.5

    vec_add = nt.nodes.new("ShaderNodeVectorMath")
    vec_add.operation = "ADD"
    vec_add.inputs[1].default_value = (0.5, 0.5, 0.5)

    nt.links.new(geom.outputs["Normal"], vec_mul.inputs[0])
    nt.links.new(vec_mul.outputs["Vector"], vec_add.inputs[0])
    nt.links.new(vec_add.outputs["Vector"], emit.inputs["Color"])
    nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
    return mat


def create_pine_twig_textures():
    """
    Tạo texture nhánh lá kim nhỏ gọn, sắc nét (1024x1024) để khi rải dày
    không tạo cảm giác mảng bẹt mà thấy từng sợi lá kim mọc tự nhiên.
    """
    albedo_path = os.path.join(TEX_DIR, "twig_albedo.png")
    normal_path = os.path.join(TEX_DIR, "twig_normal.png")

    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 16
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"

    world = bpy.data.worlds.new("BakeWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bg.inputs["Strength"].default_value = 1.65

    stem_mat = bpy.data.materials.new("TwigStemMat")
    stem_mat.use_nodes = True
    bsdf_stem = stem_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf_stem:
        bsdf_stem.inputs["Base Color"].default_value = (0.16, 0.095, 0.05, 1.0)
        bsdf_stem.inputs["Roughness"].default_value = 0.88

    needle_mat = bpy.data.materials.new("TwigNeedleMat")
    needle_mat.use_nodes = True
    nt = needle_mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    obj_info = nt.nodes.new("ShaderNodeObjectInfo")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.022, 0.088, 0.026, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.5)
    e_mid.color = (0.06, 0.185, 0.042, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.135, 0.29, 0.06, 1.0)
    nt.links.new(obj_info.outputs["Random"], ramp.inputs["Fac"])
    if bsdf:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.52

    rng = random.Random(202)
    bm_stem = bmesh.new()

    def add_seg(p0, p1, r0, r1):
        vec = p1 - p0
        if vec.length < 1e-4:
            return
        rot = vec.to_track_quat("Z", "Y").to_matrix().to_4x4()
        mid = (p0 + p1) * 0.5
        bmesh.ops.create_cone(
            bm_stem,
            cap_ends=True,
            cap_tris=False,
            segments=6,
            radius1=r0,
            radius2=r1,
            depth=vec.length,
            matrix=Matrix.Translation(mid) @ rot,
        )

    # Nhánh hẹp hơn, thuôn tự nhiên (dễ chồng lớp 3D mà không bị lộ mép phẳng)
    shoots = [
        (Vector((0.0, -0.90, 0.0)), Vector((0.02, 0.88, 0.0)), 0.02, 0.007),
        (Vector((0.0, -0.58, 0.0)), Vector((-0.44, -0.05, 0.02)), 0.013, 0.004),
        (Vector((0.0, -0.50, 0.0)), Vector((0.46, 0.04, -0.01)), 0.013, 0.004),
        (Vector((0.0, -0.22, 0.0)), Vector((-0.42, 0.34, 0.02)), 0.012, 0.004),
        (Vector((0.0, -0.15, 0.0)), Vector((0.40, 0.40, -0.01)), 0.012, 0.004),
        (Vector((0.0, 0.14, 0.0)), Vector((-0.32, 0.62, 0.01)), 0.01, 0.004),
        (Vector((0.0, 0.20, 0.0)), Vector((0.30, 0.66, -0.01)), 0.01, 0.004),
        (Vector((0.01, 0.45, 0.0)), Vector((-0.18, 0.80, 0.01)), 0.008, 0.003),
        (Vector((0.01, 0.48, 0.0)), Vector((0.19, 0.82, -0.01)), 0.008, 0.003),
    ]

    for p0, p1, r0, r1 in shoots:
        add_seg(p0, p1, r0, r1)

    stem_mesh = bpy.data.meshes.new("BakeTwigStem")
    bm_stem.to_mesh(stem_mesh)
    bm_stem.free()
    stem_obj = bpy.data.objects.new("BakeTwigStem", stem_mesh)
    stem_obj.data.materials.append(stem_mat)
    scene.collection.objects.link(stem_obj)

    bm_needle = bmesh.new()
    v0 = bm_needle.verts.new((-0.009, 0.0, 0.0))
    v1 = bm_needle.verts.new((0.009, 0.0, 0.0))
    v2 = bm_needle.verts.new((0.004, 0.14, 0.022))
    v3 = bm_needle.verts.new((-0.004, 0.14, 0.022))
    v4 = bm_needle.verts.new((0.0, 0.21, 0.036))
    bm_needle.faces.new((v0, v1, v2, v3))
    bm_needle.faces.new((v3, v2, v4))
    needle_mesh = bpy.data.meshes.new("BakeNeedleMesh")
    bm_needle.to_mesh(needle_mesh)
    bm_needle.free()
    needle_mesh.materials.append(needle_mat)

    for p0, p1, _, _ in shoots:
        shoot_dir = (p1 - p0).normalized()
        shoot_len = (p1 - p0).length
        num_needles = int(shoot_len * 260)
        base_yaw = math.atan2(shoot_dir.y, shoot_dir.x) - math.pi * 0.5

        for i in range(num_needles):
            t = (i + rng.random() * 0.7) / max(1, num_needles)
            pos = p0.lerp(p1, min(1.0, t))
            side = 1.0 if i % 2 == 0 else -1.0
            spread = side * rng.uniform(0.22, 0.92)
            pitch = rng.uniform(-0.28, 0.48)

            n_obj = bpy.data.objects.new(f"N_{i}", needle_mesh)
            n_obj.location = pos
            n_obj.rotation_euler = Euler((pitch, rng.uniform(-0.35, 0.35), base_yaw + spread), "XYZ")
            s = rng.uniform(0.8, 1.2) * (1.0 - t * 0.2)
            n_obj.scale = (s, s, s)
            scene.collection.objects.link(n_obj)

    cam_data = bpy.data.cameras.new("BakeCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 1.95
    cam_obj = bpy.data.objects.new("BakeCam", cam_data)
    cam_obj.location = (0.0, 0.0, 2.0)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    scene.render.filepath = albedo_path
    bpy.ops.render.render(write_still=True)

    scene.view_layers[0].material_override = create_normal_override_material()
    scene.render.filepath = normal_path
    bpy.ops.render.render(write_still=True)
    scene.view_layers[0].material_override = None

    return albedo_path, normal_path


def create_bark_textures():
    """
    Tạo texture vỏ cây thông sần sùi 1024x1024 có rãnh dọc và sắc nâu xám tự nhiên.
    """
    albedo_path = os.path.join(TEX_DIR, "bark_albedo.png")
    normal_path = os.path.join(TEX_DIR, "bark_normal.png")

    clear_scene()
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.render.resolution_x = 1024
    scene.render.resolution_y = 1024
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGB"

    bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, 0))
    plane = bpy.context.active_object

    mat = bpy.data.materials.new("ProceduralBarkBake")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (10.0, 1.8, 1.0)

    noise1 = nt.nodes.new("ShaderNodeTexNoise")
    noise1.inputs["Scale"].default_value = 7.5
    noise1.inputs["Detail"].default_value = 12.0
    noise1.inputs["Roughness"].default_value = 0.78

    voronoi = nt.nodes.new("ShaderNodeTexVoronoi")
    voronoi.feature = "DISTANCE_TO_EDGE"
    voronoi.inputs["Scale"].default_value = 8.5

    mix_val = nt.nodes.new("ShaderNodeMix")
    mix_val.data_type = "FLOAT"
    mix_val.inputs["Factor"].default_value = 0.48

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.12
    ramp.color_ramp.elements[0].color = (0.04, 0.025, 0.018, 1.0)
    e_mid = ramp.color_ramp.elements.new(0.48)
    e_mid.color = (0.145, 0.095, 0.065, 1.0)
    ramp.color_ramp.elements[1].position = 0.90
    ramp.color_ramp.elements[1].color = (0.25, 0.185, 0.135, 1.0)

    nt.links.new(tex_coord.outputs["UV"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise1.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], voronoi.inputs["Vector"])
    nt.links.new(noise1.outputs["Fac"], mix_val.inputs["A"])
    nt.links.new(voronoi.outputs["Distance"], mix_val.inputs["B"])
    nt.links.new(mix_val.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    plane.data.materials.append(mat)

    world = bpy.data.worlds.new("BarkWorld")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bg.inputs["Strength"].default_value = 1.4

    cam_data = bpy.data.cameras.new("BarkCam")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = 2.0
    cam_obj = bpy.data.objects.new("BarkCam", cam_data)
    cam_obj.location = (0, 0, 2)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    scene.render.filepath = albedo_path
    bpy.ops.render.render(write_still=True)

    # Xuất Normal Map cho vỏ cây
    nt.nodes.clear()
    out_n = nt.nodes.new("ShaderNodeOutputMaterial")
    emit_n = nt.nodes.new("ShaderNodeEmission")
    bump_n = nt.nodes.new("ShaderNodeBump")
    bump_n.inputs["Strength"].default_value = 0.9
    tex_c2 = nt.nodes.new("ShaderNodeTexCoord")
    map2 = nt.nodes.new("ShaderNodeMapping")
    map2.inputs["Scale"].default_value = (10.0, 1.8, 1.0)
    noise2 = nt.nodes.new("ShaderNodeTexNoise")
    noise2.inputs["Scale"].default_value = 7.5
    noise2.inputs["Detail"].default_value = 12.0
    noise2.inputs["Roughness"].default_value = 0.78
    vor2 = nt.nodes.new("ShaderNodeTexVoronoi")
    vor2.feature = "DISTANCE_TO_EDGE"
    vor2.inputs["Scale"].default_value = 8.5
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "FLOAT"
    mix2.inputs["Factor"].default_value = 0.48
    v_mul = nt.nodes.new("ShaderNodeVectorMath")
    v_mul.operation = "SCALE"
    v_mul.inputs["Scale"].default_value = 0.5
    v_add = nt.nodes.new("ShaderNodeVectorMath")
    v_add.operation = "ADD"
    v_add.inputs[1].default_value = (0.5, 0.5, 0.5)

    nt.links.new(tex_c2.outputs["UV"], map2.inputs["Vector"])
    nt.links.new(map2.outputs["Vector"], noise2.inputs["Vector"])
    nt.links.new(map2.outputs["Vector"], vor2.inputs["Vector"])
    nt.links.new(noise2.outputs["Fac"], mix2.inputs["A"])
    nt.links.new(vor2.outputs["Distance"], mix2.inputs["B"])
    nt.links.new(mix2.outputs["Result"], bump_n.inputs["Height"])
    nt.links.new(bump_n.outputs["Normal"], v_mul.inputs[0])
    nt.links.new(v_mul.outputs["Vector"], v_add.inputs[0])
    nt.links.new(v_add.outputs["Vector"], emit_n.inputs["Color"])
    nt.links.new(emit_n.outputs["Emission"], out_n.inputs["Surface"])

    scene.render.filepath = normal_path
    bpy.ops.render.render(write_still=True)

    return albedo_path, normal_path


def add_branch_tube(bm, points, radii, segments=6, uv_layer=None):
    rings = []
    for idx, pt in enumerate(points):
        r = radii[idx]
        if idx < len(points) - 1:
            tangent = (points[idx + 1] - pt).normalized()
        else:
            tangent = (pt - points[idx - 1]).normalized()

        rot = tangent.to_track_quat("Z", "Y").to_matrix()
        ring = []
        for s in range(segments):
            ang = (s / segments) * math.pi * 2.0
            local = Vector((math.cos(ang) * r, math.sin(ang) * r, 0.0))
            v = bm.verts.new(pt + rot @ local)
            ring.append(v)
        rings.append(ring)

    for i in range(len(rings) - 1):
        r_curr = rings[i]
        r_next = rings[i + 1]
        v0 = i * 0.5
        v1 = (i + 1) * 0.5
        for s in range(segments):
            sn = (s + 1) % segments
            f = bm.faces.new((r_curr[s], r_curr[sn], r_next[sn], r_next[s]))
            f.smooth = True
            if uv_layer is not None:
                u0 = s / segments
                u1 = (s + 1) / segments
                f.loops[0][uv_layer].uv = (u0, v0)
                f.loops[1][uv_layer].uv = (u1, v0)
                f.loops[2][uv_layer].uv = (u1, v1)
                f.loops[3][uv_layer].uv = (u0, v1)

    if len(rings[-1]) >= 3:
        cap = bm.faces.new(rings[-1])
        cap.smooth = True


def add_foliage_sprig(bm, uv_layer, color_layer, origin, direction, up_hint, width, length, shade):
    """
    Tạo một cụm lá nhỏ gọn, uốn cong 3D (2x2 lưới) gắn trên nhánh nhỏ.
    """
    fwd = direction.normalized()
    right = fwd.cross(up_hint)
    if right.length < 1e-4:
        right = fwd.cross(Vector((1, 0, 0)))
    right.normalize()
    up = right.cross(fwd).normalized()

    grid = []
    for v_t in [0.0, 0.5, 1.0]:
        row_verts = []
        arch = math.sin(v_t * math.pi) * (length * 0.11)
        for u_t in [-0.5, 0.0, 0.5]:
            droop = -abs(u_t) * (width * 0.18)
            p = (
                origin
                + fwd * (v_t * length)
                + right * (u_t * width)
                + up * (arch + droop)
            )
            row_verts.append(bm.verts.new(p))
        grid.append(row_verts)

    uv_u = [0.0, 0.5, 1.0]
    uv_v = [0.0, 0.5, 1.0]

    for r in range(2):
        for c in range(2):
            f = bm.faces.new((
                grid[r][c],
                grid[r][c + 1],
                grid[r + 1][c + 1],
                grid[r + 1][c],
            ))
            f.smooth = True
            coords = [
                (uv_u[c], uv_v[r]),
                (uv_u[c + 1], uv_v[r]),
                (uv_u[c + 1], uv_v[r + 1]),
                (uv_u[c], uv_v[r + 1]),
            ]
            for idx, loop in enumerate(f.loops):
                loop[uv_layer].uv = coords[idx]
                loop[color_layer] = (shade[0], shade[1], shade[2], 1.0)


def add_sprig_cluster(bm, uv_layer, color_layer, origin, direction, width, length, shade, rng):
    """
    Tạo chùm 3 mặt lá đan chéo góc 60° quanh nhánh nhỏ (bottle-brush 3D),
    giúp nhìn từ mọi góc đều không thấy mảng lá bẹt.
    """
    base_roll = rng.uniform(0, math.pi)
    for roll_offset in [0.0, 1.05, 2.1]:
        ang = base_roll + roll_offset
        up_vec = (Matrix.Rotation(ang, 3, direction) @ Vector((0, 0, 1))).normalized()
        add_foliage_sprig(
            bm,
            uv_layer,
            color_layer,
            origin,
            direction,
            up_vec,
            width * rng.uniform(0.88, 1.12),
            length * rng.uniform(0.9, 1.12),
            shade,
        )


def generate_realistic_christmas_tree(twig_albedo, twig_normal, bark_albedo, bark_normal):
    clear_scene()
    rng = random.Random(SEED)
    scene = bpy.context.scene

    # 1. Vật liệu Vỏ cây
    bark_mat = bpy.data.materials.new("Tree_Bark_Mat")
    bark_mat.use_nodes = True
    nt_b = bark_mat.node_tree
    bsdf_b = nt_b.nodes.get("Principled BSDF")
    img_b_alb = bpy.data.images.load(bark_albedo)
    img_b_nor = bpy.data.images.load(bark_normal)
    img_b_nor.colorspace_settings.name = "Non-Color"

    tex_b_alb = nt_b.nodes.new("ShaderNodeTexImage")
    tex_b_alb.image = img_b_alb
    tex_b_nor = nt_b.nodes.new("ShaderNodeTexImage")
    tex_b_nor.image = img_b_nor
    nor_b = nt_b.nodes.new("ShaderNodeNormalMap")
    nor_b.inputs["Strength"].default_value = 1.2

    if bsdf_b:
        nt_b.links.new(tex_b_alb.outputs["Color"], bsdf_b.inputs["Base Color"])
        nt_b.links.new(tex_b_nor.outputs["Color"], nor_b.inputs["Color"])
        nt_b.links.new(nor_b.outputs["Normal"], bsdf_b.inputs["Normal"])
        bsdf_b.inputs["Roughness"].default_value = 0.92

    # 2. Vật liệu Lá kim (Alpha Clip + Vertex Color)
    foliage_mat = bpy.data.materials.new("Tree_Foliage_Mat")
    foliage_mat.use_nodes = True
    foliage_mat.blend_method = "CLIP" if hasattr(foliage_mat, "blend_method") else "OPAQUE"
    foliage_mat.alpha_threshold = 0.42
    foliage_mat.use_backface_culling = False

    nt_f = foliage_mat.node_tree
    bsdf_f = nt_f.nodes.get("Principled BSDF")
    img_f_alb = bpy.data.images.load(twig_albedo)
    img_f_nor = bpy.data.images.load(twig_normal)
    img_f_nor.colorspace_settings.name = "Non-Color"

    tex_f_alb = nt_f.nodes.new("ShaderNodeTexImage")
    tex_f_alb.image = img_f_alb
    tex_f_nor = nt_f.nodes.new("ShaderNodeTexImage")
    tex_f_nor.image = img_f_nor

    vcol_node = nt_f.nodes.new("ShaderNodeVertexColor")
    vcol_node.layer_name = "Col"

    mix_col = nt_f.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.blend_type = "MULTIPLY"
    mix_col.inputs["Factor"].default_value = 1.0

    nor_f = nt_f.nodes.new("ShaderNodeNormalMap")
    nor_f.inputs["Strength"].default_value = 0.9

    if bsdf_f:
        nt_f.links.new(tex_f_alb.outputs["Color"], mix_col.inputs["A"])
        nt_f.links.new(vcol_node.outputs["Color"], mix_col.inputs["B"])
        nt_f.links.new(mix_col.outputs["Result"], bsdf_f.inputs["Base Color"])
        nt_f.links.new(tex_f_alb.outputs["Alpha"], bsdf_f.inputs["Alpha"])
        nt_f.links.new(tex_f_nor.outputs["Color"], nor_f.inputs["Color"])
        nt_f.links.new(nor_f.outputs["Normal"], bsdf_f.inputs["Normal"])
        bsdf_f.inputs["Roughness"].default_value = 0.56

    # 3. Vật liệu Quả thông khô
    cone_mat = bpy.data.materials.new("Tree_Cone_Mat")
    cone_mat.use_nodes = True
    bsdf_c = cone_mat.node_tree.nodes.get("Principled BSDF")
    if bsdf_c:
        bsdf_c.inputs["Base Color"].default_value = (0.24, 0.14, 0.08, 1.0)
        bsdf_c.inputs["Roughness"].default_value = 0.82

    # --- THÂN CÂY & RỄ GỐC (Tree_Trunk) ---
    bm_trunk = bmesh.new()
    uv_trunk = bm_trunk.loops.layers.uv.new("UVMap")

    trunk_rings = []
    trunk_steps = 26
    trunk_segs = 16
    total_height = 5.0

    for i in range(trunk_steps + 1):
        t = i / trunk_steps
        z = t * total_height
        sway_x = math.sin(t * 2.8) * 0.05 + (max(0.0, t - 0.88) ** 2) * 0.85
        sway_y = math.cos(t * 2.2) * 0.035
        base_r = 0.22 * ((1.0 - t) ** 0.88) + 0.015

        ring = []
        for s in range(trunk_segs):
            ang = (s / trunk_segs) * math.pi * 2.0
            root_flare = 0.0
            if t < 0.16:
                flare_t = (0.16 - t) / 0.16
                lobe = 0.5 + 0.5 * math.sin(ang * 6.0 + 0.3)
                root_flare = (flare_t ** 1.55) * (0.1 + 0.15 * lobe)

            r = base_r + root_flare
            vx = sway_x + math.cos(ang) * r
            vy = sway_y + math.sin(ang) * r
            ring.append(bm_trunk.verts.new((vx, vy, z)))
        trunk_rings.append((ring, t))

    for i in range(len(trunk_rings) - 1):
        r0, t0 = trunk_rings[i]
        r1, t1 = trunk_rings[i + 1]
        for s in range(trunk_segs):
            sn = (s + 1) % trunk_segs
            f = bm_trunk.faces.new((r0[s], r0[sn], r1[sn], r1[s]))
            f.smooth = True
            u0 = s / trunk_segs
            u1 = (s + 1) / trunk_segs
            v0 = t0 * 7.0
            v1 = t1 * 7.0
            f.loops[0][uv_trunk].uv = (u0, v0)
            f.loops[1][uv_trunk].uv = (u1, v0)
            f.loops[2][uv_trunk].uv = (u1, v1)
            f.loops[3][uv_trunk].uv = (u0, v1)

    # --- HỆ THỐNG CÀNH 3 CẤP & CỤM LÁ KIM NHỎ 3D ---
    bm_foliage = bmesh.new()
    uv_foliage = bm_foliage.loops.layers.uv.new("UVMap")
    col_foliage = bm_foliage.loops.layers.color.new("Col")
    bm_cones = bmesh.new()

    # Một vài nhánh khô nhỏ sát phần thân dưới (ở khoảng z = 1.05..1.65 để giữ gốc thông thoáng)
    for _ in range(5):
        kz = rng.uniform(1.05, 1.65)
        kang = rng.uniform(0, math.pi * 2)
        p_start = Vector((math.cos(kang) * 0.12, math.sin(kang) * 0.12, kz))
        p_mid = p_start + Vector((math.cos(kang) * 0.25, math.sin(kang) * 0.25, -0.10))
        p_end = p_mid + Vector((math.cos(kang) * 0.18, math.sin(kang) * 0.18, -0.05))
        add_branch_tube(bm_trunk, [p_start, p_mid, p_end], [0.022, 0.012, 0.005], 5, uv_trunk)

    # 17 tầng cành bất đối xứng, bắt đầu cao hơn mặt đất (z = 1.68) để lộ rõ thân gốc
    num_tiers = 17
    for tier in range(num_tiers):
        progress = tier / (num_tiers - 1)
        tier_z = 1.68 + progress * 3.14 + rng.uniform(-0.05, 0.05)

        base_bough_len = 2.02 * (1.0 - progress * 0.85) + 0.22
        boughs_in_tier = max(4, round(rng.uniform(6.5, 9.0) - progress * 3.5))
        tier_angle_offset = rng.uniform(0, math.pi * 2)

        for b in range(boughs_in_tier):
            # Bỏ qua ngẫu nhiên 1 cành ở vài tầng để tạo khe hở nhìn thấy thân cây
            if boughs_in_tier > 5 and rng.random() < 0.12:
                continue

            ang = tier_angle_offset + (b / boughs_in_tier) * math.pi * 2.0 + rng.uniform(-0.32, 0.32)
            b_len = base_bough_len * rng.uniform(0.74, 1.24)
            z_start = tier_z + rng.uniform(-0.09, 0.09)

            trunk_t = z_start / total_height
            tx = math.sin(trunk_t * 2.8) * 0.05
            ty = math.cos(trunk_t * 2.2) * 0.035
            start_pt = Vector((tx, ty, z_start))
            horiz_dir = Vector((math.cos(ang), math.sin(ang), 0.0))

            # Cành chính chỉa xuống tự nhiên; tầng thấp rủ vừa phải để không chạm đất
            bough_pts = []
            bough_rads = []
            bough_segs = 5
            slope_factor = rng.uniform(0.26, 0.34) if progress < 0.2 else rng.uniform(0.35, 0.45)
            down_drop = b_len * slope_factor * (1.0 - progress * 0.42)

            for s in range(bough_segs + 1):
                bt = s / bough_segs
                z_curve = -down_drop * (bt ** 0.85) + (bt ** 3.2) * (down_drop * 0.14)
                side_jitter = math.sin(bt * 3.8 + b * 1.7) * 0.065
                side_vec = Vector((-horiz_dir.y, horiz_dir.x, 0.0)) * side_jitter
                pt = start_pt + horiz_dir * (bt * b_len) + Vector((0, 0, z_curve)) + side_vec
                bough_pts.append(pt)
                bough_rads.append((0.044 * (1.0 - progress * 0.55)) * (1.0 - bt * 0.78) + 0.005)

            add_branch_tube(bm_trunk, bough_pts, bough_rads, segments=6, uv_layer=uv_trunk)

            # Quả thông khô dưới cành tầng giữa
            if 0.15 < progress < 0.72 and rng.random() < 0.28:
                cone_pt = bough_pts[2] + Vector((0, 0, -0.075))
                bmesh.ops.create_icosphere(
                    bm_cones,
                    subdivisions=1,
                    radius=0.042,
                    matrix=Matrix.Translation(cone_pt) @ Matrix.Diagonal((0.7, 0.7, 1.45, 1.0)),
                )

            # Cành cấp 2 dọc theo cành chính (tỏa từ 25% đến 92% chiều dài cành)
            num_twigs = max(4, int(b_len * 6.5))
            for tw in range(1, num_twigs):
                tw_t = 0.2 + (tw / num_twigs) * 0.75
                seg_idx = min(bough_segs - 1, int(tw_t * bough_segs))
                local_t = tw_t * bough_segs - seg_idx
                twig_origin = bough_pts[seg_idx].lerp(bough_pts[seg_idx + 1], local_t)
                tangent = (bough_pts[seg_idx + 1] - bough_pts[seg_idx]).normalized()

                side = 1.0 if tw % 2 == 0 else -1.0
                yaw_offset = side * rng.uniform(0.45, 0.95)
                rot_z = Matrix.Rotation(yaw_offset, 3, "Z")
                twig_dir = (rot_z @ tangent + Vector((0, 0, rng.uniform(-0.32, -0.04)))).normalized()
                twig_len = b_len * (0.44 * (1.0 - tw_t * 0.55)) * rng.uniform(0.75, 1.25)
                twig_end = twig_origin + twig_dir * twig_len

                add_branch_tube(
                    bm_trunk,
                    [twig_origin, twig_end],
                    [0.011 * (1.0 - tw_t * 0.45), 0.004],
                    segments=4,
                    uv_layer=uv_trunk,
                )

                # Nhánh cấp 3 nhỏ tỏa ra từ cành cấp 2 + gắn cụm lá kim nhỏ 3D
                num_sub = 2 if twig_len > 0.24 else 1
                for sub_i in range(num_sub):
                    sub_t = 0.35 + sub_i * 0.35
                    sub_origin = twig_origin.lerp(twig_end, sub_t)
                    sub_side = -side if sub_i % 2 == 0 else side
                    sub_dir = (
                        Matrix.Rotation(sub_side * rng.uniform(0.4, 0.75), 3, "Z") @ twig_dir
                        + Vector((0, 0, rng.uniform(-0.22, -0.02)))
                    ).normalized()
                    sub_len = twig_len * rng.uniform(0.45, 0.65)
                    sub_end = sub_origin + sub_dir * sub_len

                    add_branch_tube(
                        bm_trunk,
                        [sub_origin, sub_end],
                        [0.005, 0.0025],
                        segments=4,
                        uv_layer=uv_trunk,
                    )

                    br_sub = 0.54 + 0.48 * tw_t + rng.uniform(-0.06, 0.08)
                    shade_sub = (br_sub * 0.94, br_sub * 1.03, br_sub * 0.9)
                    add_sprig_cluster(
                        bm_foliage,
                        uv_foliage,
                        col_foliage,
                        sub_origin - sub_dir * 0.02,
                        sub_dir,
                        width=0.22 * rng.uniform(0.85, 1.15),
                        length=max(0.24, sub_len * 1.35),
                        shade=shade_sub,
                        rng=rng,
                    )

                # Chùm lá kim nhỏ ở đầu cành cấp 2
                br_tip = 0.62 + 0.44 * tw_t + rng.uniform(-0.05, 0.08)
                shade_tip = (br_tip * 0.95, br_tip * 1.05, br_tip * 0.92)
                add_sprig_cluster(
                    bm_foliage,
                    uv_foliage,
                    col_foliage,
                    twig_origin.lerp(twig_end, 0.45),
                    twig_dir,
                    width=0.24 * (1.0 - progress * 0.25),
                    length=max(0.26, twig_len * 0.8),
                    shade=shade_tip,
                    rng=rng,
                )

            # Chùm lá ở đầu ngọn cành chính
            tip_dir = (bough_pts[-1] - bough_pts[-2]).normalized()
            add_sprig_cluster(
                bm_foliage,
                uv_foliage,
                col_foliage,
                bough_pts[-2].lerp(bough_pts[-1], 0.25),
                tip_dir,
                width=0.26 * (1.0 - progress * 0.3),
                length=0.36 * (1.0 - progress * 0.3),
                shade=(1.0, 1.08, 0.94),
                rng=rng,
            )

    # Ngọn cây thu nhỏ tự nhiên
    for az in [4.55, 4.72, 4.86]:
        for a in range(5):
            ang = a * (math.pi * 2 / 5) + az
            apex_origin = Vector((0.04, 0.0, az - 0.12))
            apex_dir = Vector((math.cos(ang) * 0.35, math.sin(ang) * 0.35, 1.0)).normalized()
            add_sprig_cluster(
                bm_foliage,
                uv_foliage,
                col_foliage,
                apex_origin,
                apex_dir,
                width=0.2,
                length=0.34,
                shade=(0.95, 1.05, 0.92),
                rng=rng,
            )

    trunk_mesh = bpy.data.meshes.new("Tree_Trunk")
    bm_trunk.to_mesh(trunk_mesh)
    bm_trunk.free()
    trunk_obj = bpy.data.objects.new("Tree_Trunk", trunk_mesh)
    trunk_obj.data.materials.append(bark_mat)
    scene.collection.objects.link(trunk_obj)

    foliage_mesh = bpy.data.meshes.new("Tree_Foliage")
    bm_foliage.to_mesh(foliage_mesh)
    bm_foliage.free()
    foliage_obj = bpy.data.objects.new("Tree_Foliage", foliage_mesh)
    foliage_obj.data.materials.append(foliage_mat)
    scene.collection.objects.link(foliage_obj)

    cone_mesh = bpy.data.meshes.new("Tree_Cones")
    bm_cones.to_mesh(cone_mesh)
    bm_cones.free()
    cone_obj = bpy.data.objects.new("Tree_Cones", cone_mesh)
    cone_obj.data.materials.append(cone_mat)
    scene.collection.objects.link(cone_obj)

    print(
        f"POLYCOUNT | Tree_Trunk: {len(trunk_mesh.polygons)} faces | "
        f"Tree_Foliage: {len(foliage_mesh.polygons)} faces | "
        f"Tree_Cones: {len(cone_mesh.polygons)} faces"
    )

    bpy.ops.export_scene.gltf(
        filepath=OUTPUT_GLB,
        export_format="GLB",
        export_apply=True,
        export_yup=True,
        export_materials="EXPORT",
        export_image_format="WEBP",
    )
    print(f"Exported realistic Christmas tree GLB to: {OUTPUT_GLB}")


def main():
    ensure_dirs()
    twig_albedo, twig_normal = create_pine_twig_textures()
    bark_albedo, bark_normal = create_bark_textures()
    generate_realistic_christmas_tree(twig_albedo, twig_normal, bark_albedo, bark_normal)


if __name__ == "__main__":
    main()
