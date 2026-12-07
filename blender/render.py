"""Noctua product renders.

Builds one fictional watch in a stone niche and renders it with Cycles.
Run:  blender -b -P blender/render.py -- --watch ambre --shot niche --samples 256 --out renders/
Units: 1 Blender unit = 1 cm of the real object (light powers are tuned for that).
"""
import bpy, bmesh, math, sys, os, argparse
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--watch", default="ambre")
ap.add_argument("--shot", default="niche", choices=["niche", "macro", "turn"])
ap.add_argument("--frames", type=int, default=36)
ap.add_argument("--only", type=int, default=-1)
ap.add_argument("--samples", type=int, default=256)
ap.add_argument("--scale", type=int, default=100)
ap.add_argument("--out", default="renders")
ap.add_argument("--cpu", action="store_true")
ap.add_argument("--export", default="")
args = ap.parse_args(argv)

def lin(hexs):
    h = hexs.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

W = {
    "ambre":  dict(metal="gold",  dial="#5a2f12", ink="#f3d9a4", strap="#2e170b", light="#ffb46e", glow="#ff9a4a", idx="gold",  sec="#c98a3c", text="Ambre"),
    "aurore": dict(metal="rose",  dial="#e2ab9c", ink="#5b2a25", strap="#6a3a36", thread="#f3e2d6", light="#ffd0dc", glow="#ff8fb0", idx="rose",  sec="#a33b3b", text="Aurore"),
    "sauge":  dict(metal="steel", dial="#4f6e50", ink="#eef3e8", strap="#2c3a28", light="#e9fbe3", glow="#9fe08c", idx="steel", sec="#e7efe2", text="Sauge"),
    "maree":  dict(metal="titan", dial="#0b2a6e", ink="#eaf1ff", strap="#0c1733", light="#dfe9ff", glow="#4f8dff", idx="lume",  sec="#ff5a2a", text="Marée", diver=True),
    "opera":  dict(metal="ceramic", dial="#4a0c1b", ink="#e9c99a", strap="#0c0c0d", light="#ffd9e0", glow="#ff3d6a", idx="gold", sec="#d8a548", text="Opéra"),
}[args.watch]

# ---------- scene reset ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"
cy = scn.cycles
cy.samples = args.samples
cy.use_adaptive_sampling = True
cy.use_denoising = True
cy.max_bounces = 10
cy.transmission_bounces = 10
cy.glossy_bounces = 6
if args.cpu:
    cy.device = "CPU"
else:
  try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    cy.device = "GPU"
  except Exception as e:
    print("GPU setup failed, CPU render:", e)
scn.view_settings.view_transform = "AgX"
scn.view_settings.look = "AgX - Medium High Contrast"
scn.view_settings.exposure = 0.0
world = bpy.data.worlds.new("w"); scn.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0

# ---------- helpers ----------
def mat(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    for k, v in kw.items():
        b.inputs[k].default_value = v
    return m

def link(m, a, out, b, inp):
    m.node_tree.links.new(a.outputs[out], b.inputs[inp])

def assign(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o

def bevel(o, w, seg=3, angle=50):
    md = o.modifiers.new("bev", "BEVEL"); md.width = w; md.segments = seg
    md.limit_method = "ANGLE"; md.angle_limit = math.radians(angle); md.harden_normals = False
    return o

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def cyl(r, d, loc=(0, 0, 0), v=96, rot=(0, 0, 0), name="cyl"):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=d, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; return smooth(o)

def box(sx, sy, sz, loc=(0, 0, 0), rot=(0, 0, 0), name="box"):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (sx, sy, sz); o.name = name
    bpy.ops.object.transform_apply(scale=True); return o

def ring(r_out, r_in, d, loc, name="ring", v=160):
    o = cyl(r_out, d, loc, v, name=name)
    cut = cyl(r_in, d * 3, loc, v, name=name + "_cut")
    b = o.modifiers.new("b", "BOOLEAN"); b.object = cut; b.operation = "DIFFERENCE"
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="b")
    bpy.data.objects.remove(cut); return o

def parent(objs, p):
    for o in objs: o.parent = p

def poly_prism(pts, thick, z, name):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new((x, y, 0)) for x, y in pts]
    f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.z += thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location.z = z
    return o

FONT_SERIF = "/System/Library/Fonts/Supplemental/Didot.ttc"
FONT_SANS = "/System/Library/Fonts/Avenir Next.ttc"
def text(s, size, loc, font, m, extrude=0.004, spacing=1.0, name="txt"):
    cu = bpy.data.curves.new(name, "FONT"); cu.body = s; cu.size = size; cu.extrude = extrude
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.space_character = spacing
    try: cu.font = bpy.data.fonts.load(font, check_existing=True)
    except Exception: pass
    o = bpy.data.objects.new(name, cu); bpy.context.collection.objects.link(o); o.location = loc
    o.data.materials.append(m); return o

print("S1", flush=True)
# ---------- materials ----------
METALS = {
    "gold":  dict(c=(1.0, 0.74, 0.36, 1), r=0.16),
    "rose":  dict(c=(0.98, 0.64, 0.52, 1), r=0.17),
    "steel": dict(c=(0.80, 0.80, 0.81, 1), r=0.14),
    "titan": dict(c=(0.62, 0.61, 0.60, 1), r=0.26),
}
def metal_mat(kind, brushed=False):
    if kind == "ceramic":
        return mat("ceramic", **{"Base Color": (0.012, 0.012, 0.013, 1), "Roughness": 0.18, "Coat Weight": 0.6, "Coat Roughness": 0.05})
    d = METALS[kind]
    m = mat(kind + ("_b" if brushed else ""), **{"Base Color": d["c"], "Metallic": 1.0, "Roughness": d["r"] + (0.12 if brushed else 0)})
    if brushed:
        b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Anisotropic"].default_value = 0.7
    return m

case_m = metal_mat(W["metal"], brushed=True)
pol_m = metal_mat(W["metal"])
hand_m = metal_mat(W["idx"]) if W["idx"] in METALS else mat("lume", **{"Base Color": (0.86, 0.9, 0.82, 1), "Roughness": 0.45, "Emission Color": (0.45, 1.0, 0.6, 1), "Emission Strength": 0.25})
idx_m = hand_m
ink_m = mat("ink", **{"Base Color": lin(W["ink"]), "Roughness": 0.45})
sec_m = mat("sec", **{"Base Color": lin(W["sec"]), "Roughness": 0.3, "Metallic": 0.4})

dial_m = mat("dial", **{"Base Color": lin(W["dial"]), "Metallic": 0.35, "Roughness": 0.34, "Anisotropic": 0.85})
nt = dial_m.node_tree; tg = nt.nodes.new("ShaderNodeTangent"); tg.direction_type = "RADIAL"; tg.axis = "Z"
link(dial_m, tg, "Tangent", nt.nodes["Principled BSDF"], "Tangent")
# soft radial gradient: lighter centre, darker edge
gc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.32, 0.32, 0.32)
link(dial_m, gc, "Object", mp, "Vector"); link(dial_m, mp, "Vector", gr, "Vector")
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
mix.inputs["A"].default_value = tuple(c * 0.45 for c in lin(W["dial"])[:3]) + (1,)
mix.inputs["B"].default_value = tuple(min(1, c * 1.5) for c in lin(W["dial"])[:3]) + (1,)
link(dial_m, gr, "Fac", mix, "Factor"); link(dial_m, mix, "Result", nt.nodes["Principled BSDF"], "Base Color")

glass_m = mat("glass", **{"Base Color": (1, 1, 1, 1), "Roughness": 0.0, "Transmission Weight": 1.0, "IOR": 1.12})
leather_m = mat("leather", **{"Base Color": lin(W["strap"]), "Roughness": 0.62 if not W.get("diver") else 0.75, "Coat Weight": 0.15, "Coat Roughness": 0.4})
lt = leather_m.node_tree; lb = lt.nodes["Principled BSDF"]; ltc = lt.nodes.new("ShaderNodeTexCoord")
vo = lt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 26 if not W.get("diver") else 4; vo.feature = "SMOOTH_F1"
nz = lt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 140; nz.inputs["Detail"].default_value = 10
for n in (vo, nz): link(leather_m, ltc, "Object", n, "Vector")
hm = lt.nodes.new("ShaderNodeMath"); hm.operation = "MULTIPLY_ADD"; hm.inputs[1].default_value = 0.25
link(leather_m, nz, "Fac", hm, 0); link(leather_m, vo, "Distance", hm, 2)
bp = lt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45 if not W.get("diver") else 0.15; bp.inputs["Distance"].default_value = 0.03
link(leather_m, hm, "Value", bp, "Height"); link(leather_m, bp, "Normal", lb, "Normal")
rr = lt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.38; rr.inputs["To Max"].default_value = 0.72
link(leather_m, vo, "Distance", rr, "Value"); link(leather_m, rr, "Result", lb, "Roughness")
cc = lt.nodes.new("ShaderNodeMix"); cc.data_type = "RGBA"; cc.inputs["Factor"].default_value = 0.35
cc.inputs["A"].default_value = lin(W["strap"]); cc.inputs["B"].default_value = tuple(c * 0.55 for c in lin(W["strap"])[:3]) + (1,)
link(leather_m, vo, "Distance", cc, "Factor"); link(leather_m, cc, "Result", lb, "Base Color")
edge_m = mat("leather_edge", **{"Base Color": tuple(c * 0.35 for c in lin(W["strap"])[:3]) + (1,), "Roughness": 0.25, "Coat Weight": 0.6, "Coat Roughness": 0.1})
thread_m = mat("thread", **{"Base Color": lin(W.get("thread", "#d8c9ae")), "Roughness": 0.7, "Sheen Weight": 0.4})
suede_m = mat("suede", **{"Base Color": (0.045, 0.04, 0.038, 1), "Roughness": 1.0, "Sheen Weight": 1.0, "Sheen Roughness": 0.35})

def stone_mat(name, base, hi, scale, rough, bump):
    m = mat(name, **{"Roughness": rough})
    t = m.node_tree; b = t.nodes["Principled BSDF"]
    tc = t.nodes.new("ShaderNodeTexCoord")
    n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = scale; n1.inputs["Detail"].default_value = 15; n1.inputs["Roughness"].default_value = 0.68
    n2 = t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = scale * 9; n2.inputs["Detail"].default_value = 6
    vo = t.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = scale * 0.6
    for n in (n1, n2, vo): link(m, tc, "Object", n, "Vector")
    cr = t.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = base; cr.color_ramp.elements[1].color = hi
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.72
    link(m, n1, "Fac", cr, "Fac"); link(m, cr, "Color", b, "Base Color")
    add = t.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    mul = t.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 0.35
    link(m, n2, "Fac", mul, 0); link(m, n1, "Fac", add, 0); link(m, mul, "Value", add, 1)
    crack = t.nodes.new("ShaderNodeMath"); crack.operation = "LESS_THAN"; crack.inputs[1].default_value = 0.03
    link(m, vo, "Distance", crack, 0)
    sub = t.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
    link(m, add, "Value", sub, 0); link(m, crack, "Value", sub, 1)
    bpn = t.nodes.new("ShaderNodeBump"); bpn.inputs["Strength"].default_value = bump; bpn.inputs["Distance"].default_value = 0.4
    link(m, sub, "Value", bpn, "Height"); link(m, bpn, "Normal", b, "Normal")
    return m

niche_m = stone_mat("niche", (0.06, 0.06, 0.065, 1), (0.30, 0.29, 0.29, 1), 0.22, 0.9, 0.9)
wall_m = stone_mat("wall", (0.006, 0.006, 0.007, 1), (0.05, 0.05, 0.055, 1), 0.12, 0.55, 0.6)
ped_m = mat("ped", **{"Base Color": (0.008, 0.008, 0.009, 1), "Roughness": 0.1, "Coat Weight": 0.3})

print("S2", flush=True)
# ---------- niche ----------
NW, NH, ND = 12.0, 20.0, 12.0
def slab(sx, sy, sz, loc, m):
    o = box(sx, sy, sz, loc); assign(o, m); return o
slab(NW, ND, 0.6, (0, ND / 2, -0.3), niche_m)            # floor
slab(NW, ND, 0.6, (0, ND / 2, NH + 0.3), niche_m)        # ceiling
slab(0.6, ND, NH, (-NW / 2 - 0.3, ND / 2, NH / 2), niche_m)
slab(0.6, ND, NH, (NW / 2 + 0.3, ND / 2, NH / 2), niche_m)
slab(NW + 1, 0.6, NH + 1, (0, ND + 0.3, NH / 2), niche_m)  # back
# front wall: the same cave rock as the page background, cut around the opening. A dense grid with the
# opening removed, pushed toward the camera by layered noise; the push fades to zero at the opening's edge
# so the niche walls still meet it.
def cave_rock():
    m = bpy.data.materials.new("cave"); m.use_nodes = True
    t = m.node_tree; b = t.nodes["Principled BSDF"]; tc = t.nodes.new("ShaderNodeTexCoord")
    n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.35; n1.inputs["Detail"].default_value = 12; n1.inputs["Roughness"].default_value = 0.62
    n2 = t.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.2; n2.inputs["Detail"].default_value = 10
    for n in (n1, n2): t.links.new(tc.outputs["Object"], n.inputs["Vector"])
    cr = t.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color = (0.004, 0.004, 0.005, 1); cr.color_ramp.elements[0].position = 0.38
    cr.color_ramp.elements[1].color = (0.05, 0.045, 0.045, 1); cr.color_ramp.elements[1].position = 0.7
    t.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); t.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    rr = t.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.35; rr.inputs["To Max"].default_value = 0.85
    t.links.new(n2.outputs["Fac"], rr.inputs["Value"]); t.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    bp = t.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.15
    t.links.new(n2.outputs["Fac"], bp.inputs["Height"]); t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
GX, GZ0, GZ1, STEP = 34.0, -16.0, 36.0, 0.22
bm = bmesh.new(); nx, nz = int(2 * GX / STEP), int((GZ1 - GZ0) / STEP)
verts = [[bm.verts.new((-GX + i * STEP, 0.0, GZ0 + k * STEP)) for k in range(nz + 1)] for i in range(nx + 1)]
inside = lambda x, z: -NW / 2 < x < NW / 2 and 0 < z < NH
for i in range(nx):
    for k in range(nz):
        cx, cz = -GX + (i + .5) * STEP, GZ0 + (k + .5) * STEP
        if not inside(cx, cz): bm.faces.new((verts[i][k], verts[i + 1][k], verts[i + 1][k + 1], verts[i][k + 1]))
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
me = bpy.data.meshes.new("rock"); bm.to_mesh(me); bm.free()
rock = bpy.data.objects.new("rock", me); bpy.context.collection.objects.link(rock)
vg = rock.vertex_groups.new(name="push")
for v in me.vertices:
    x, z = v.co.x, v.co.z
    dx = max(abs(x) - NW / 2, 0); dz = max(-z, z - NH, 0)
    d = math.hypot(dx, dz)
    w = min(1.0, max(0.0, (d - 0.05) / 1.4)); vg.add([v.index], w * w * (3 - 2 * w), "REPLACE")
for name, size, strength in (("big", 14.0, -2.4), ("mid", 1.6, -0.55), ("fine", 0.35, -0.1)):
    tex = bpy.data.textures.new("rock_" + name, "CLOUDS"); tex.noise_scale = size; tex.noise_basis = "VORONOI_F2" if name != "fine" else "BLENDER_ORIGINAL"
    dm = rock.modifiers.new(name, "DISPLACE"); dm.texture = tex; dm.strength = strength; dm.direction = "Y"; dm.vertex_group = "push"; dm.mid_level = 0.0
for pgon in me.polygons: pgon.use_smooth = True
assign(rock, cave_rock())
ped = slab(8.0, 7.0, 5.0, (0, ND * 0.52, 2.5), ped_m); bevel(ped, 0.12, 4)

# light fixture + coloured edge strip (the niche's signature glow)
fx = cyl(0.9, 0.25, (0, ND * 0.45, NH - 0.12), 64, name="fixture")
assign(fx, mat("fx", **{"Base Color": (1, 1, 1, 1), "Emission Color": lin(W["light"]), "Emission Strength": 25.0}))
strip = box(0.15, 0.3, NH - 1, (NW / 2 - 0.08, 1.2, NH / 2), name="strip")
assign(strip, mat("strip", **{"Base Color": (0, 0, 0, 1), "Emission Color": lin(W["glow"]), "Emission Strength": 18.0}))

def light(kind, name, loc, rot, power, color, **kw):
    ld = bpy.data.lights.new(name, kind); ld.energy = power; ld.color = color[:3]
    for k, v in kw.items(): setattr(ld, k, v)
    o = bpy.data.objects.new(name, ld); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = rot; return o

# the niche's own glow spilling out of the opening onto the rock around it
light("POINT", "spill", (0, -1.0, NH * 0.42), (0, 0, 0), 2200, lin(W["light"]), shadow_soft_size=5.0)
light("POINT", "spill2", (NW / 2 + 0.6, -0.6, NH * 0.5), (0, 0, 0), 1200, lin(W["glow"]), shadow_soft_size=1.5)
# the same grazing light from above as the cave background, so the rock reads the same way
light("AREA", "graze", (0, -10, NH + 26), (math.radians(-14), 0, 0), 40000, (1.0, 0.86, 0.72), shape="RECTANGLE", size=70, size_y=4)
spot = light("SPOT", "key", (0, ND * 0.45, NH - 0.5), (0, 0, 0), 9000, lin(W["light"]), spot_size=math.radians(62), spot_blend=0.75, shadow_soft_size=0.9)
light("AREA", "glow", (NW / 2 - 0.6, 3.0, NH / 2), (0, math.radians(-90), 0), 900, lin(W["glow"]), shape="RECTANGLE", size=0.6, size_y=NH - 2)
light("AREA", "softbox", (-30, -26, 22), (0, 0, 0), 1.4e4, (1, 0.97, 0.94), shape="RECTANGLE", size=18, size_y=30)
light("AREA", "rim", (26, -14, 6), (0, 0, 0), 5000, (1, 1, 1), shape="RECTANGLE", size=4, size_y=26)
light("AREA", "top", (2, -12, 34), (0, 0, 0), 5000, (1, 0.98, 0.95), shape="RECTANGLE", size=14, size_y=3)
# the two front lights only reach the watch, not the stone
for name in ("softbox", "rim", "top"):
    ob = bpy.data.objects[name]
    ob.visible_camera = False

print("S3", flush=True)
# ---------- watch (built dial-up, 12 o'clock +Y) ----------
parts = []
R = 2.0
diver = W.get("diver", False)
case = cyl(R, 0.95, (0, 0, -0.13), 192, name="case"); bevel(case, 0.12, 5, 30); assign(case, case_m); parts.append(case)
back = cyl(1.75, 0.3, (0, 0, -0.58), 128, name="back"); bevel(back, 0.08, 3); assign(back, case_m); parts.append(back)
if diver:
    bz = ring(R + 0.08, 1.62, 0.34, (0, 0, 0.52), "bezel"); bevel(bz, 0.04, 3); assign(bz, mat("bezel", **{"Base Color": lin("#0a1f55"), "Roughness": 0.12, "Coat Weight": 0.8})); parts.append(bz)
    for i in range(60):
        a = i / 60 * math.tau
        if i % 10 == 0 and i:
            t = text(str(i), 0.2, (math.sin(a) * 1.86, math.cos(a) * 1.86, 0.705), FONT_SANS, pol_m, 0.006, name=f"bn{i}")
            t.rotation_euler = (0, 0, -a); parts.append(t)
        elif i == 0:
            tri = poly_prism([(-0.12, 0.08), (0.12, 0.08), (0, -0.14)], 0.012, 0.70, "tri"); tri.location.x = 0; tri.location.y = 1.88; assign(tri, pol_m); parts.append(tri)
        elif i % 5 == 0 or i < 15:
            l = 0.16 if i % 5 == 0 else 0.08
            tk = box(0.035 if i % 5 else 0.06, l, 0.012, (math.sin(a) * (1.98 - l / 2), math.cos(a) * (1.98 - l / 2), 0.705), (0, 0, -a)); assign(tk, pol_m); parts.append(tk)
else:
    bz = ring(R + 0.02, 1.76, 0.3, (0, 0, 0.5), "bezel"); bevel(bz, 0.08, 5); assign(bz, pol_m); parts.append(bz)

DR = 1.6 if diver else 1.74
dial = cyl(DR, 0.06, (0, 0, 0.36), 192, name="dial"); assign(dial, dial_m); parts.append(dial)
DZ = 0.39
for i in range(60):  # minute track
    a = i / 60 * math.tau; big = i % 5 == 0; l = 0.11 if big else 0.07
    t = box(0.022 if big else 0.012, l, 0.004, (math.sin(a) * (DR - 0.1 - l / 2), math.cos(a) * (DR - 0.1 - l / 2), DZ), (0, 0, -a)); assign(t, ink_m); parts.append(t)
for i in range(12):  # applied indices
    a = i / 12 * math.tau; l = 0.42 if i % 3 == 0 else 0.3; w = 0.12 if not diver else 0.16
    r = DR - 0.32 - l / 2
    if i == 0 and not diver:
        for s in (-1, 1):
            ix = box(0.08, l, 0.07, (s * 0.07, r, DZ + 0.03)); bevel(ix, 0.018, 2); assign(ix, idx_m); parts.append(ix)
        continue
    ix = box(w, l, 0.07, (math.sin(a) * r, math.cos(a) * r, DZ + 0.03), (0, 0, -a)); bevel(ix, 0.018, 2); assign(ix, idx_m); parts.append(ix)
parts.append(text("NOCTUA", 0.24, (0, 0.62, DZ), FONT_SERIF, ink_m, 0.003, 1.35, "logo"))
parts.append(text("GENÈVE · PARIS" if False else ("PROFONDEUR 300 M" if diver else "AUTOMATIQUE"), 0.085, (0, -0.55, DZ), FONT_SANS, ink_m, 0.002, 1.5, "sub"))
parts.append(text(W["text"], 0.12, (0, -0.74, DZ), FONT_SERIF, ink_m, 0.002, 1.1, "name"))

def hand(length, width, tail, z, m, angle, name, shape="baton"):
    if shape == "dauphine":
        pts = [(0, -tail), (width / 2, 0.0), (0.0, length), (-width / 2, 0.0)]
    elif shape == "sword":
        pts = [(-width * 0.25, -tail), (width * 0.25, -tail), (width / 2, length * 0.12), (width * 0.38, length * 0.86), (0, length), (-width * 0.38, length * 0.86), (-width / 2, length * 0.12)]
    else:
        pts = [(-width / 2, -tail), (width / 2, -tail), (width / 2, length - width / 2), (0, length), (-width / 2, length - width / 2)]
    o = poly_prism(pts, 0.025, z, name); bevel(o, 0.006, 2, 30); assign(o, m); o.rotation_euler = (0, 0, -angle); return o

hh, mm, ss = 10, 9, 36
ha = (hh % 12 + mm / 60) / 12 * math.tau; ma = (mm + ss / 60) / 60 * math.tau; sa = ss / 60 * math.tau
shape = "sword" if diver else "dauphine"
parts.append(hand(DR * 0.6, 0.2, 0.14, DZ + 0.11, hand_m, ha, "hour", shape))
parts.append(hand(DR * 0.88, 0.15, 0.14, DZ + 0.15, hand_m, ma, "min", shape))
sh = hand(DR * 0.92, 0.025, 0.42, DZ + 0.19, sec_m, sa, "sec"); parts.append(sh)
pin = cyl(0.07, 0.24, (0, 0, DZ + 0.12), 32, name="pin"); assign(pin, pol_m); parts.append(pin)
cap = cyl(0.05, 0.06, (0, 0, DZ + 0.235), 32, name="cap"); assign(cap, sec_m); parts.append(cap)

glass = cyl(DR + 0.04, 0.12, (0, 0, 0.66), 192, name="crystal"); bevel(glass, 0.05, 6, 20); assign(glass, glass_m); parts.append(glass)
crown = cyl(0.27, 0.38, (R + 0.16, 0, 0), 64, (0, math.radians(90), 0), name="crown"); bevel(crown, 0.05, 3); assign(crown, pol_m); parts.append(crown)
for sx in (-1, 1):
    for sy in (-1, 1):
        lg = box(0.34, 0.95, 0.5, (sx * 1.15, sy * 1.92, -0.15), (sy * math.radians(-24), 0, 0), name="lug"); bevel(lg, 0.09, 4, 30); assign(lg, case_m); parts.append(lg)

print("S4", flush=True)
# strap: a closed band around the cushion, behind and below the case
def strap_path():
    pts = [(2.25, -0.25), (2.85, -1.2), (3.0, -2.6), (2.6, -4.2), (1.3, -5.15), (0, -5.4), (-1.3, -5.15), (-2.6, -4.2), (-3.0, -2.6), (-2.85, -1.2), (-2.25, -0.25), (0, -0.78)]
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = (Vector(pts[(i + k) % n]) for k in (-1, 0, 1, 2))
        for s in range(12):
            t = s / 12; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return out
sp = strap_path()
me = bpy.data.meshes.new("strap"); bm = bmesh.new(); SW = 2.0 if not diver else 2.2
L = [bm.verts.new((-SW / 2, p.x, p.y)) for p in sp]; Rr = [bm.verts.new((SW / 2, p.x, p.y)) for p in sp]
for i in range(len(sp)):
    j = (i + 1) % len(sp); bm.faces.new((L[i], L[j], Rr[j], Rr[i]))
bm.to_mesh(me); bm.free()
strap = bpy.data.objects.new("strap", me); bpy.context.collection.objects.link(strap); assign(strap, leather_m); smooth(strap)
strap.data.materials.append(edge_m)
so = strap.modifiers.new("s", "SOLIDIFY"); so.thickness = 0.32; so.offset = 1; so.material_offset_rim = 1
if not diver:
    sm = bpy.data.meshes.new("stitches"); sb = bmesh.new(); n = len(sp)
    for i in range(n):
        if i % 2: continue
        p0, p1 = sp[i], sp[(i + 1) % n]; t = (p1 - p0).normalized()
        out = Vector((-t.y, t.x)) * -1  # outward from the loop (faces point inward)
        out = out if (p0 + out * 0.1).length > p0.length else -out
        for sx in (-1, 1):
            c = Vector((sx * (SW / 2 - 0.17), p0.x + out.x * 0.012, p0.y + out.y * 0.012))
            ang = math.atan2(t.y, t.x)
            mtx = Matrix.Translation(c) @ Matrix.Rotation(ang, 4, "X") @ Matrix.Diagonal((0.035, 0.1, 0.03, 1))
            r = bmesh.ops.create_cube(sb, size=1.0, matrix=mtx)
    sb.to_mesh(sm); sb.free()
    st = bpy.data.objects.new("stitches", sm); bpy.context.collection.objects.link(st); assign(st, thread_m); bevel(st, 0.01, 2, 30); parts.append(st)
bevel(strap, 0.08, 3, 30); parts.append(strap)
cush = cyl(2.45, 1.9, (0, 0, -2.9), 96, (0, math.radians(90), 0), name="cushion"); bevel(cush, 0.5, 6, 30)
cush.scale = (1, 1.1, 0.96); assign(cush, suede_m); parts.append(cush)

wroot = bpy.data.objects.new("watch", None); bpy.context.collection.objects.link(wroot)
parent(parts, wroot)
# stand it up: dial faces the camera (-Y), 12 o'clock up, leaning back a little; loop rests on the pedestal
wroot.rotation_euler = (math.radians(90 - 9), 0, 0)
wroot.scale = (1.12, 1.12, 1.12)
wroot.location = (0, ND * 0.42, 5.0 + 3.05 * 1.12 + 0.2)

if args.export:
    # Web 3D model: the watch alone, upright, centred on the dial. Materials keep their names
    # so the page can swap in tuned versions (crystal, sunburst dial, brushed case).
    wroot.rotation_euler = (math.radians(90), 0, 0); wroot.scale = (1, 1, 1); wroot.location = (0, 0, 0)
    bpy.ops.object.select_all(action="DESELECT")
    texts = [o for o in parts if o.type == "FONT"]
    for o in texts: o.select_set(True)
    if texts:
        bpy.context.view_layer.objects.active = texts[0]
        bpy.ops.object.convert(target="MESH")
    bpy.ops.object.select_all(action="DESELECT")
    for o in wroot.children: o.select_set(True)
    wroot.select_set(True)
    bpy.ops.export_scene.gltf(filepath=args.export, export_format="GLB", use_selection=True, export_apply=True,
                              export_cameras=False, export_lights=False, export_yup=True)
    print("EXPORTED", args.export, flush=True)
    sys.exit(0)

print("S5", flush=True)
# the studio lights are there for reflections on the watch: they must not light the cave rock
lit = bpy.data.collections.new("lit_by_studio"); bpy.context.scene.collection.children.link(lit)
for o in list(bpy.context.scene.objects):
    if o.type == "MESH" and o.name != "rock" or o.type == "FONT": lit.objects.link(o)
for name in ("softbox", "rim", "top"):
    try: bpy.data.objects[name].light_linking.receiver_collection = lit
    except Exception as e: print("light linking unavailable:", e)
rockonly = bpy.data.collections.new("rock_only"); bpy.context.scene.collection.children.link(rockonly)
rockonly.objects.link(bpy.data.objects["rock"])
for name in ("spill", "spill2", "graze"):
    bpy.data.objects[name].light_linking.receiver_collection = rockonly
for name in ("softbox", "rim", "top"):
    c = bpy.data.objects[name].constraints.new("TRACK_TO"); c.target = wroot; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
# ---------- camera ----------
cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); bpy.context.collection.objects.link(cam); scn.camera = cam
tgt = bpy.data.objects.new("tgt", None); bpy.context.collection.objects.link(tgt)
tc = cam.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
cam_d.dof.use_dof = True; cam_d.dof.focus_object = wroot
if args.shot == "niche":
    scn.render.resolution_x, scn.render.resolution_y = 1300, 1900
    cam_d.lens = 38; cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 24
    cam.location = (0, -41, 10.4); tgt.location = (0, 0, 10.0)
    cam_d.dof.aperture_fstop = 0.9
elif args.shot == "turn":
    # the gallery camera exactly, so the watch turns inside the whole niche and its rock (frame 0 = the gallery photo)
    scn.render.resolution_x, scn.render.resolution_y = 1300, 1900
    cam_d.lens = 38; cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 24
    cam.location = (0, -41, 10.4); tgt.location = (0, 0, 10.0)
    cam_d.dof.aperture_fstop = 0.9
    scn.render.use_persistent_data = True
else:
    scn.render.resolution_x, scn.render.resolution_y = 1400, 1400
    cam_d.lens = 100; cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_height = 24
    wc = wroot.location
    cam.location = (wc.x - 7.5, wc.y - 24, wc.z + 3.2); tgt.location = (wc.x + 0.2, wc.y - 0.6, wc.z + 0.1)
    cam_d.dof.aperture_fstop = 0.35
scn.render.resolution_percentage = args.scale
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_depth = "8"
os.makedirs(args.out, exist_ok=True)
print("S6", flush=True)
if args.shot == "turn":
    # the watch turns on its stand; camera and lights stay put, like a display turntable
    base = wroot.rotation_euler.copy()
    os.makedirs(os.path.join(args.out, args.watch), exist_ok=True)
    for f in range(args.frames):
        if args.only >= 0 and f != args.only: continue
        fp = os.path.join(args.out, args.watch, f"{f:02d}.png")
        if os.path.exists(fp): continue
        wroot.rotation_euler = (base.x, base.y, base.z + f / args.frames * math.tau)
        scn.render.filepath = fp
        bpy.ops.render.render(write_still=True)
        print("WROTE", fp, flush=True)
else:
    scn.render.filepath = os.path.join(args.out, f"{args.watch}-{args.shot}.png")
    bpy.ops.render.render(write_still=True)
    print("WROTE", scn.render.filepath)
