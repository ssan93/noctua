"""Cave wall behind the niches: real relief (displaced geometry), dark basalt, light grazing from above.

Run: blender -b -P blender/wall.py -- --w 2400 --h 1500 --out img/wall-desk.png
"""
import bpy, math, sys, argparse

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--w", type=int, default=2400)
ap.add_argument("--h", type=int, default=1500)
ap.add_argument("--samples", type=int, default=160)
ap.add_argument("--cpu", action="store_true")
ap.add_argument("--out", default="img/wall.png")
args = ap.parse_args(argv)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"
scn.cycles.samples = args.samples
scn.cycles.use_denoising = True
if not args.cpu:
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"; prefs.get_devices()
        for d in prefs.devices: d.use = True
        scn.cycles.device = "GPU"
    except Exception as e:
        print("GPU setup failed:", e)
scn.view_settings.view_transform = "AgX"
scn.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("w"); scn.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0

# the wall: a dense plane pushed in and out by layered noise, so light catches real ridges and hollows
aspect = args.w / args.h
W, H = 100 * max(aspect, 1), 100 / min(aspect, 1)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
wall = bpy.context.object; wall.scale = (W, H, 1); bpy.ops.object.transform_apply(scale=True)
sub = wall.modifiers.new("sub", "SUBSURF"); sub.subdivision_type = "SIMPLE"; sub.levels = sub.render_levels = 10
# same rock as the stone around each niche (blender/render.py cave_rock), at the same scale on screen
for name, size, strength, depth in (("big", 14.0, 2.4, 2), ("mid", 1.6, 0.55, 2), ("fine", 0.35, 0.1, 2)):
    tex = bpy.data.textures.new(name, "CLOUDS"); tex.noise_scale = size; tex.noise_depth = depth; tex.noise_basis = "VORONOI_F2" if name != "fine" else "BLENDER_ORIGINAL"
    d = wall.modifiers.new(name, "DISPLACE"); d.texture = tex; d.strength = -strength; d.direction = "Y"; d.mid_level = 0.0
for p in wall.data.polygons: p.use_smooth = True

m = bpy.data.materials.new("basalt"); m.use_nodes = True
nt = m.node_tree; b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 0.35; n1.inputs["Detail"].default_value = 12; n1.inputs["Roughness"].default_value = 0.62
n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 3.2; n2.inputs["Detail"].default_value = 10
for n in (n1, n2): nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
cr = nt.nodes.new("ShaderNodeValToRGB")
cr.color_ramp.elements[0].color = (0.004, 0.004, 0.005, 1); cr.color_ramp.elements[0].position = 0.38
cr.color_ramp.elements[1].color = (0.05, 0.045, 0.045, 1); cr.color_ramp.elements[1].position = 0.7
nt.links.new(n1.outputs["Fac"], cr.inputs["Fac"]); nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.35; rr.inputs["To Max"].default_value = 0.85
nt.links.new(n2.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.15
nt.links.new(n2.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
wall.data.materials.append(m)

def light(kind, loc, rot, power, color, **kw):
    ld = bpy.data.lights.new(kind, kind); ld.energy = power; ld.color = color
    for k, v in kw.items(): setattr(ld, k, v)
    o = bpy.data.objects.new(kind, ld); scn.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o

# grazing light from above, so every ridge throws a shadow downward, plus a faint cool fill from below
light("AREA", (0, -10, H * 0.5 + 26), (math.radians(-14), 0, 0), 88000 * W / 70, (1.0, 0.86, 0.72), shape="RECTANGLE", size=W * 1.2, size_y=4)
light("AREA", (0, -30, -H * 0.6), (math.radians(200), 0, 0), 9000, (0.6, 0.7, 1.0), shape="RECTANGLE", size=W, size_y=10)

cam_d = bpy.data.cameras.new("cam"); cam_d.type = "ORTHO"; cam_d.ortho_scale = max(W, H) * 0.92
cam = bpy.data.objects.new("cam", cam_d); scn.collection.objects.link(cam); scn.camera = cam
cam.location = (0, -60, 0); cam.rotation_euler = (math.radians(90), 0, 0)
scn.render.resolution_x, scn.render.resolution_y = args.w, args.h
scn.render.filepath = args.out
bpy.ops.render.render(write_still=True)
print("WROTE", args.out, flush=True)
