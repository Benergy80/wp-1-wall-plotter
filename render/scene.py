"""Studio renders and film shots of the wp-3 wall plotter, in Blender Cycles.

    blender -b --factory-startup -P scene.py -- <shot> [preview|still|product|anim] [first last]

Stills go to render/out/<shot>.png (and <shot>_product.png: the bot alone on a clear background, for laying back over
an AI-enhanced copy). Film shots go to render/out/<shot>/0001.png ...  The bot comes from site/models/bot.glb, so it
is whatever the CAD last exported. Units here are metres; the bot's own frame is x across, y up the wall, z out.
"""
import bpy, math, os, sys
from mathutils import Vector, Matrix, Euler

ARGS = sys.argv[sys.argv.index("--") + 1:]
SHOT = ARGS[0]
WHAT = ARGS[1] if len(ARGS) > 1 else "preview"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "out")
MM = 0.001
FPS = 24

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = FPS
C_ROOM = bpy.data.collections.new("room"); scene.collection.children.link(C_ROOM)
C_PROD = bpy.data.collections.new("product"); scene.collection.children.link(C_PROD)


def rgb(h):
    h = h.lstrip("#")
    return tuple(((int(h[i:i + 2], 16) / 255) / 12.92 if int(h[i:i + 2], 16) / 255 <= 0.04045
                  else ((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4) for i in (0, 2, 4))


def to_coll(o, coll):
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)
    return o


def mat(name, col, rough=0.5, metal=0.0, coat=0.0, emit=None, emit_strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb(emit), 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    return m


M = dict(
    body=mat("body grey", "#d2d2cd", 0.42),
    orange=mat("orange", "#ff4f12", 0.36),
    black=mat("black plastic", "#141518", 0.38),
    marker=mat("marker", "#0e0f11", 0.22, coat=0.4),
    motor=mat("motor", "#17181b", 0.5, metal=0.2),
    steel=mat("steel", "#b9bcc2", 0.28, metal=1.0),
    brass=mat("brass", "#c9a24a", 0.3, metal=1.0),
    pcb=mat("pcb green", "#15663a", 0.35, coat=0.3),
    pcb_blue=mat("pcb blue", "#17376e", 0.35, coat=0.3),
    chip=mat("chip", "#111214", 0.35),
    servo=mat("servo blue", "#2447a0", 0.4),
    fuse_b=mat("fuse brown", "#9a6a45", 0.3),
    fuse_u=mat("fuse blue", "#345fd0", 0.3),
    cream=mat("cream", "#e2dfd3", 0.5),
    glass=mat("glass black", "#050506", 0.06, coat=1.0),
    belt=mat("belt", "#0d0d0f", 0.7),
    ink=mat("ink", "#0c0c10", 0.6),
    barrel=mat("marker barrel", "#f3f2ee", 0.3, coat=0.25),
    felt=mat("felt", "#08080a", 0.95),
    phone=mat("phone", "#1a1b1e", 0.25, metal=0.6),
)
BY_GROUP = {"chassis": "body", "pen_sleeve": "orange", "wheel": "orange", "lift_arm": "black", "marker": "marker",
            "foot_1": "black", "foot_2": "black", "foot_3": "black", "foot_4": "black",
            "pulley_left": "steel", "pulley_right": "steel", "idler_left": "steel", "idler_right": "steel"}
BY_LEAF = {"cover_body": "body", "cover_inlay": "orange", "pcb": "pcb", "motor_body": "motor", "motor_shaft": "steel",
           "motor_plug": "cream", "servo_case": "servo", "servo_spline": "brass", "pd_pcb": "pcb_blue", "usb_c_port": "steel",
           "usb_b": "steel", "oled_pcb": "pcb_blue", "oled_glass": "glass", "encoder_body": "chip", "encoder_bushing": "steel",
           "encoder_shaft": "steel", "sd_pcb": "pcb_blue", "sd_socket": "steel", "sd_card": "chip", "esp_pcb": "chip",
           "esp_module": "steel", "esp_usb": "steel", "esp_pins": "brass", "fuse_f1": "fuse_b", "fuse_f2": "fuse_b",
           "fuse_f3": "fuse_u"}


# ---------------------------------------------------------------- the bot
PARTS = {}      # group name -> [objects]


def load_bot(parent=None):
    """returns an empty that carries one whole bot, face up, feet on z=0"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "site", "models", "bot.glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    root = bpy.data.objects.new("bot", None); C_PROD.objects.link(root)
    parts = {}
    for o in new:
        if o.type != "MESH":
            continue
        chain = []
        p = o
        while p is not None:
            chain.append(p.name.split(".")[0]); p = p.parent
        group = chain[-2] if len(chain) > 1 else chain[0]      # the node under the glTF root
        leaf = chain[0].split("/")[-1]
        mw = o.matrix_world.copy()
        o.parent = None
        o.data = o.data.copy(); o.data.transform(mw); o.matrix_world = Matrix.Identity(4)
        key = BY_LEAF.get(leaf) or BY_GROUP.get(group) or ("chip" if group in ("mini_rambo",) else None)
        if key:
            o.data.materials.clear(); o.data.materials.append(M[key])
        for poly in o.data.polygons:
            poly.use_smooth = True
        mod = o.modifiers.new("smooth", "NODES") if False else None
        try:
            o.data.set_sharp_from_angle(angle=math.radians(32))
        except Exception:
            pass
        to_coll(o, C_PROD)
        o.parent = root
        parts.setdefault(group, []).append(o)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    return root, parts


def cyl(name, r, z0, z1, x, y, m, parent, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r * MM, depth=(z1 - z0) * MM, location=(x * MM, y * MM, (z0 + z1) / 2 * MM))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    to_coll(o, C_PROD); o.parent = parent
    return o


def box(name, lo, hi, m, coll=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.name = name
    o.scale = [(hi[i] - lo[i]) for i in range(3)]; o.location = [(hi[i] + lo[i]) / 2 for i in range(3)]
    o.data.materials.append(m)
    to_coll(o, coll or C_ROOM)
    if parent:
        o.parent = parent
    return o


FEET = ((28, 52.2), (-28, 52.2), (31, -143), (-31, -143))


def cone(name, r0, r1, z0, z1, m, parent):
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r0 * MM, radius2=r1 * MM, depth=(z1 - z0) * MM, location=(0, 0, (z0 + z1) / 2 * MM))
    o = bpy.context.object; o.name = name; o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    try:
        o.data.set_sharp_from_angle(angle=math.radians(40))
    except Exception:
        pass
    to_coll(o, C_PROD); o.parent = parent
    return o


def marker(root, parts):
    """replace the plain CAD marker with one that reads as a broad-line washable marker, cap off:
    white barrel, black bands and ends, conical felt nib (shape and colours only, no brand artwork)"""
    for o in parts.get("marker", []):
        bpy.data.objects.remove(o)
    m = [cone("nib", 1.1, 3.2, 0, 7, M["felt"], root),
         cone("nib_holder", 3.4, 6.3, 7, 17, M["marker"], root),
         cyl("barrel", 7.6, 17, 119, 0, 0, M["barrel"], root),
         cyl("band1", 7.68, 92, 100, 0, 0, M["marker"], root),
         cyl("band2", 7.68, 102.5, 104, 0, 0, M["marker"], root),
         cyl("end1", 7.0, 119, 127, 0, 0, M["marker"], root),
         cyl("end2", 5.6, 127, 131, 0, 0, M["marker"], root)]
    parts["marker"] = m


def dress(root, parts):
    """hardware the CAD export leaves out: corner bolts, thumb screw, the marker, and the lit screen"""
    marker(root, parts)
    for i, (x, y) in enumerate(FEET):
        cyl(f"bolt{i}", 2.75, 62.5, 65.3, x, y, M["steel"], root)
        cyl(f"bolt{i}hex", 1.45, 65.0, 65.35, x, y, M["chip"], root, verts=6)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=4.5 * MM, depth=3 * MM, location=(26.5 * MM, 0, 72 * MM), rotation=(0, math.pi / 2, 0))
    t = bpy.context.object; t.name = "thumbscrew"; t.data.materials.append(M["steel"]); to_coll(t, C_PROD); t.parent = root
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=1.5 * MM, depth=10 * MM, location=(20 * MM, 0, 72 * MM), rotation=(0, math.pi / 2, 0))
    t2 = bpy.context.object; t2.name = "thumbscrew_shank"; t2.data.materials.append(M["steel"]); to_coll(t2, C_PROD); t2.parent = root
    # screen: an emissive picture just above the glass
    bpy.ops.mesh.primitive_plane_add(size=1, location=(8 * MM, -85 * MM, 64.15 * MM))
    s = bpy.context.object; s.name = "screen"; s.scale = (30 * MM, 16 * MM, 1)
    sm = bpy.data.materials.new("screen"); sm.use_nodes = True
    nt = sm.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(HERE, "screen", "list_0.png")); tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    em.inputs["Strength"].default_value = 3.0
    s.data.materials.append(sm); to_coll(s, C_PROD); s.parent = root
    return dict(screen_tex=tex, screen_em=em)


# ---------------------------------------------------------------- rooms and light
def world(col, strength):
    w = bpy.data.worlds.new("w"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*rgb(col), 1); bg.inputs[1].default_value = strength
    scene.world = w


def area(name, loc, target, size, energy, col=(1, 1, 1), size_y=None):
    L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.color = col
    L.shape = "RECTANGLE" if size_y else "SQUARE"; L.size = size
    if size_y:
        L.size_y = size_y
    o = bpy.data.objects.new(name, L); C_ROOM.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def sweep(col="#e6e6e2"):
    """seamless: a floor that curves up into a back wall"""
    import bmesh
    bm = bmesh.new()
    prof = [(-3.0, 0.0), (0.9, 0.0)]
    R, n = 0.6, 14
    for i in range(1, n + 1):
        a = math.pi / 2 * i / n
        prof.append((0.9 + R * math.sin(a), R - R * math.cos(a)))
    prof.append((1.5, 3.0))
    rows = []
    for x in (-3.0, 3.0):
        rows.append([bm.verts.new((x, y, z)) for y, z in prof])
    for i in range(len(prof) - 1):
        bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
    me = bpy.data.meshes.new("sweep"); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("sweep", me); C_ROOM.objects.link(o)
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat("sweep", col, 0.55))
    return o


def light_studio():
    world("#e9e9e6", 0.22)
    sweep()
    area("key", (-0.35, -0.5, 0.9), (0, -0.03, 0.03), 0.9, 11)
    area("fill", (0.7, -0.4, 0.35), (0, -0.05, 0.03), 0.6, 2.2)
    area("back", (0.1, 0.7, 0.5), (0, 0, 0.03), 0.5, 4)


def light_dark():
    world("#000000", 0.0)
    f = box("floor", (-3, -3, -0.002), (3, 3, 0), mat("dark floor", "#050506", 0.25))
    area("rim", (0.02, 0.32, 0.16), (0, -0.07, 0.05), 0.5, 5.0, size_y=0.035)
    area("kick", (-0.4, -0.3, 0.25), (0, -0.1, 0.05), 0.25, 0.5)


cam_data = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_data); C_ROOM.objects.link(cam); scene.camera = cam
cam_data.sensor_width = 36; cam_data.clip_start = 0.01; cam_data.clip_end = 50


def aim(loc, target, lens, fstop=None, focus=None, roll=0.0):
    cam.location = loc; cam_data.lens = lens
    q = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    cam.rotation_euler = (q @ Euler((0, 0, roll)).to_quaternion()).to_euler()
    cam_data.dof.use_dof = bool(fstop)
    if fstop:
        cam_data.dof.aperture_fstop = fstop
        cam_data.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length


def setup(res, exposure=0.0, look="Medium High Contrast"):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    try:
        prefs.compute_device_type = "METAL"; prefs.get_devices()
        for dv in prefs.devices:
            dv.use = True
        scene.cycles.device = "GPU"
    except Exception as e:
        print("GPU unavailable:", e)
    if os.environ.get("WP_CPU"):                 # the Mini's GPU hangs when driven over ssh
        scene.cycles.device = "CPU"
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.view_settings.view_transform = "Standard"; scene.view_settings.look = look; scene.view_settings.exposure = exposure
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"


# ---------------------------------------------------------------- pose helpers
EXPLODE = {"cover": 110, "pd_trigger": 110, "oled": 110, "sd_module": 110, "encoder": 110, "esp32": 110, "wheel": 150,
           "marker": 210, "pen_sleeve": 75, "lift_arm": 42, "servo_mg90s": 42, "mini_rambo": 48, "pulley_left": 16,
           "pulley_right": 16, "idler_left": 30, "idler_right": 30, "stepper_left": -38, "stepper_right": -38,
           "foot_1": -70, "foot_2": -70, "foot_3": -70, "foot_4": -70}
WITH_COVER = ("bolt", "screen")
WHEEL_XY = (-25.5, -114.0)
ARM_PIVOT = Vector((0, 30.5 * MM, 37.1 * MM))


def explode(root, parts, amount):
    root.location.z = 74 * amount * MM          # lift the whole bot as it opens, so the feet and motors stay above the floor
    for g, obs in parts.items():
        for o in obs:
            if "z0" not in o:
                o["z0"] = o.location.z          # the marker's pieces are primitives with their own heights
            o.location.z = o["z0"] + EXPLODE.get(g, 0) * amount * MM
    for o in root.children:
        if o.name.startswith(WITH_COVER):
            o.location.z = o.get("z0", o.location.z)
            if "z0" not in o:
                o["z0"] = o.location.z
            o.location.z = o["z0"] + 110 * amount * MM
        if o.name.startswith("thumbscrew"):
            if "z0" not in o:
                o["z0"] = o.location.z
            o.location.z = o["z0"] + 75 * amount * MM


def pen(root, parts, lift):
    """lift 0 = down, 1 = up (6.8 mm), with the servo arm turning through 36 degrees"""
    for o in parts["pen_sleeve"]:
        o.location.z = lift * 6.8 * MM
    for o in parts["marker"]:
        if "z0" not in o:
            o["z0"] = o.location.z
        o.location.z = o["z0"] + lift * 6.8 * MM
    for o in root.children:
        if o.name.startswith("thumbscrew"):
            if "z0" not in o:
                o["z0"] = o.location.z
            o.location.z = o["z0"] + lift * 6.8 * MM
    rot = Matrix.Translation(ARM_PIVOT) @ Matrix.Rotation(-lift * math.radians(36), 4, "X") @ Matrix.Translation(-ARM_PIVOT)
    for o in parts["lift_arm"]:
        o.matrix_basis = rot


def spin_wheel(parts, deg):
    c = Vector((WHEEL_XY[0] * MM, WHEEL_XY[1] * MM, 0))
    rot = Matrix.Translation(c) @ Matrix.Rotation(math.radians(deg), 4, "Z") @ Matrix.Translation(-c)
    for o in parts["wheel"]:
        o.matrix_basis = rot


def ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- the wall
def ridge_lines():
    """the same ridgeline drawing the simulator makes, in drawing-area mm (x right, y down)"""
    W, n, x0, x1, step = 900, 22, 80, 820, 5
    horizon, lines = {}, []
    for i in range(n - 1, -1, -1):
        base = 150 + i * 23
        run, runs = [], []
        x = x0
        while x <= x1:
            u = (x - W / 2) / 190
            env = math.exp(-u * u)
            h = env * (38 + 26 * math.sin(x * .031 + i * 1.7) + 20 * math.sin(x * .074 - i * .9) + 12 * math.sin(x * .13 + i * 2.3)) + 2.2 * math.sin(x * .05 + i)
            y = base - max(h, -4)
            if x not in horizon or y < horizon[x] - 1.5:
                run.append((x, y)); horizon[x] = y
            else:
                if len(run) > 1:
                    runs.append(run)
                run = []
            x += step
        if len(run) > 1:
            runs.append(run)
        lines.append(runs)
    return lines            # front line first; each a list of runs


def curve(name, pts, parent=None, radius=1.1):
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radius * MM; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (*v, 1)
    o = bpy.data.objects.new(name, cu); C_ROOM.objects.link(o); cu.materials.append(M["ink"])
    return o


PIN_D, AREA_TOP = 1500.0, 375.0


def wall_pt(dx, dy, z=0.0):
    """drawing-area mm -> world metres on a wall in the XZ plane (the wall faces -Y)"""
    return Vector(((dx - 450) * MM, -z * MM, -(AREA_TOP + dy) * MM))


def build_wall():
    world("#eceae6", 0.28)
    box("wall", (-4, 0.0, -4), (4, 0.02, 2.5), mat("wall", "#dedcd6", 0.9))
    box("floor", (-4, -4, -1.60), (4, 0.02, -1.575), mat("floor", "#c9c6bf", 0.6))
    box("skirting", (-4, -0.012, -1.575), (4, 0.0, -1.49), mat("skirting", "#f1f0ec", 0.5))
    box("paper", (-0.45, -0.0006, -(AREA_TOP + 700) * MM), (0.45, 0.0002, -AREA_TOP * MM), mat("paper", "#f4f3ee", 0.8))
    for s in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.004, depth=0.014, location=(s * PIN_D / 2 * MM, -0.007, 0), rotation=(math.pi / 2, 0, 0))
        p = bpy.context.object; p.data.materials.append(M["steel"]); to_coll(p, C_ROOM)
    area("key", (-1.2, -2.2, 0.6), (0, 0, -0.75), 1.6, 62)
    area("fill", (1.6, -1.6, -1.2), (0, 0, -0.75), 1.2, 14)
    belts = [box(f"belt{i}", (0, 0, 0), (1, 1, 1), M["belt"]) for i in range(4)]
    return belts


def hang(root, belts, dx, dy):
    """stand the bot on the wall with its pen at a drawing-area point, and run the belts to the pins"""
    root.rotation_euler = (math.radians(90), 0, 0)        # bot z (out of the wall) -> world -Y, bot y -> world +Z
    p = wall_pt(dx, dy)
    root.location = p
    zb = 38.5
    for k, s in enumerate((-1, 1)):
        c = Vector((p.x + s * 45 * MM, -zb * MM, p.z))
        pin = Vector((s * PIN_D / 2 * MM, -0.009, 0))
        d = Vector((pin.x - c.x, 0, pin.z - c.z)).normalized()
        n = Vector((d.z, 0, -d.x)) if s < 0 else Vector((-d.z, 0, d.x))
        t = c + n * 5.1 * MM
        strip(belts[k], pin, t)
        top = Vector((c.x + s * 9.5 * MM, c.y, c.z - 6 * MM))
        tail = max(0.04, 1.4 - (pin - t).length - 0.02)
        strip(belts[k + 2], top, top - Vector((0, 0, tail)))


def strip(o, a, b):
    d = b - a
    o.location = (a + b) / 2
    o.scale = (d.length, 0.006, 0.0014)
    o.rotation_euler = d.to_track_quat("X", "Y").to_euler()


# ---------------------------------------------------------------- shots
MARKER_COLOURS = ["#e2231a", "#f58220", "#ffd200", "#7ac143", "#00a651", "#00a9a5", "#0072ce", "#3f3f9c", "#8e3a97",
                  "#e6007e", "#f49ac1", "#8b5a2b", "#111214", "#7d8084", "#00b7eb", "#b5121b", "#c1d82f", "#5c2d91",
                  "#ff6f61", "#007a53", "#f2a900", "#1d4f91", "#d0006f", "#4a4a4a"]
INKED = ("nib_holder", "band1", "band2", "end1", "end2", "nib")


def clones(root, n_x, n_y, dx, dy):
    """a grid of bots, each with a different colour of marker"""
    k = 0
    for ix in range(n_x):
        for iy in range(n_y):
            if ix == 0 and iy == 0:
                group = list(root.children)
            else:
                e = bpy.data.objects.new("bot_copy", None); C_PROD.objects.link(e)
                e.location = (ix * dx, iy * dy, 0)
                group = []
                for o in root.children:
                    c = o.copy(); C_PROD.objects.link(c); c.parent = e; group.append(c)
            ink = mat(f"ink{k}", MARKER_COLOURS[k % len(MARKER_COLOURS)], 0.3, coat=0.3)
            for o in group:
                if o.name.split(".")[0] in INKED:
                    o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(ink)
            k += 1
    root.location = (0, 0, 0)


FILM = (1920, 1080)
STILL = (2560, 1440)
anim = None          # (frames, fn(i, u)) for film shots


def build():
    global anim
    root, parts = load_bot()
    extra = dress(root, parts)
    centre = Vector((0, -0.045, 0.035))

    if SHOT == "hero":
        light_studio(); setup(STILL, 0.0)
        root.rotation_euler = (0, 0, math.radians(-28))
        aim((0.40, -0.66, 0.40), (-0.045, -0.02, 0.058), 85, fstop=13)
    elif SHOT == "front":
        light_studio(); setup(STILL, 0.0)
        aim((0.0, -0.05, 1.45), (0.0, -0.045, 0.03), 135, fstop=16)
    elif SHOT == "detail":
        light_studio(); setup(STILL, 0.0)
        aim((-0.20, -0.33, 0.17), (-0.010, -0.100, 0.066), 100, fstop=11)
    elif SHOT == "pen":
        light_studio(); setup(STILL, 0.0)
        aim((0.30, -0.26, 0.16), (0.0, 0.0, 0.075), 100, fstop=11)
    elif SHOT == "exploded":
        light_studio(); setup((2000, 2500), 0.0)
        explode(root, parts, 1.0)
        root.rotation_euler = (0, 0, math.radians(-32))
        aim((0.70, -1.08, 0.67), (0.0, -0.03, 0.195), 90, fstop=16)
    elif SHOT == "array":
        light_studio(); setup(STILL, 0.0)
        clones(root, 5, 3, 0.19, 0.26)
        aim((0.38 + 0.9, -0.9, 1.25), (0.38, 0.2, 0.0), 70, fstop=8, focus=(0.38, 0.1, 0.03))
    elif SHOT == "dark":
        light_dark(); setup(STILL, 0.0)
        aim((-0.20, -0.40, 0.11), (-0.012, -0.105, 0.070), 110, fstop=11)
    elif SHOT == "wall":
        belts = build_wall(); setup(STILL, 0.0)
        lines = ridge_lines()
        for i, runs in enumerate(lines[:15]):
            for j, r in enumerate(runs):
                curve(f"line{i}_{j}", [wall_pt(x, y, 0.4) for x, y in r])
        last = lines[15][0]
        k = int(len(last) * 0.62)
        curve("drawing", [wall_pt(x, y, 0.4) for x, y in last[:k]])
        hang(root, belts, *last[k - 1])
        t = wall_pt(*last[k - 1])
        aim((t.x + 0.42, -0.95, t.z + 0.04), (t.x - 0.03, 0, t.z - 0.055), 50, fstop=8, focus=t)
    elif SHOT in ("wall_wide", "wall_pen", "wall_low"):
        belts = build_wall(); setup(STILL, 0.0)
        lines = ridge_lines()
        upto = 21 if SHOT == "wall_wide" else 15
        for i, runs in enumerate(lines[:upto]):
            for j, r in enumerate(runs):
                curve(f"line{i}_{j}", [wall_pt(x, y, 0.4) for x, y in r])
        last = lines[upto][0]
        k = int(len(last) * (0.7 if SHOT == "wall_wide" else 0.55))
        curve("drawing", [wall_pt(x, y, 0.4) for x, y in last[:k]])
        hang(root, belts, *last[k - 1])
        t = wall_pt(*last[k - 1])
        if SHOT == "wall_wide":
            aim((0.55, -3.3, -0.55), (0.0, 0, -0.68), 50, fstop=11, focus=t)
        elif SHOT == "wall_pen":
            aim((t.x + 0.19, -0.22, t.z - 0.17), (t.x + 0.005, -0.014, t.z - 0.004), 70, fstop=11, focus=(t.x, -0.062, t.z))
        else:
            aim((t.x - 0.50, -0.55, t.z - 0.42), (t.x + 0.06, 0, t.z + 0.20), 35, fstop=8, focus=t)
    # ---- film shots
    elif SHOT == "f_wheel":
        light_dark(); setup(FILM, 0.0)
        extra["screen_em"].inputs["Strength"].default_value = 0.0
        def fn(i, u):
            spin_wheel(parts, 70 * ease(u))
            aim((-0.17 + 0.03 * u, -0.42, 0.105), (-0.0255, -0.112, 0.072), 120, fstop=9)
        anim = (72, fn)
    elif SHOT == "f_screen":
        light_dark(); setup(FILM, 0.0)
        imgs = [bpy.data.images.load(os.path.join(HERE, "screen", f"list_{k}.png")) for k in range(3)]
        def fn(i, u):
            extra["screen_em"].inputs["Strength"].default_value = 0.0 if i < 8 else 3.2
            k = 0 if i < 24 else 1 if i < 38 else 2
            extra["screen_tex"].image = imgs[k]
            spin_wheel(parts, 70 + (0 if i < 20 else 15 if i < 34 else 30))
            aim((0.04, -0.33 - 0.02 * u, 0.26), (0.002, -0.094, 0.066), 110, fstop=9)
        anim = (60, fn)
    elif SHOT == "f_slide":
        light_studio(); setup(FILM, 0.0)
        def fn(i, u):
            e = ease(u)
            tx = -0.03 + 0.03 * e; ty = -0.055 + 0.05 * e
            aim((tx - 0.15, ty - 0.30, 0.15), (tx, ty, 0.066), 100, fstop=8)
        anim = (84, fn)
    elif SHOT == "f_pen":
        light_studio(); setup(FILM, 0.0)
        root.rotation_euler = (math.radians(90), 0, 0)                 # stood up, as it hangs
        root.location = (0, 0, 0.19)
        box("wallbit", (-3, 0.0, -1), (3, 0.01, 3), mat("wall2", "#f3f2ee", 0.85))
        def fn(i, u):
            t = i / FPS
            lift = 1 - ease((t - 0.5) / 0.25) + ease((t - 1.5) / 0.25) - ease((t - 2.1) / 0.25)
            pen(root, parts, max(0, min(1, lift)))
            aim((0.36, -0.20, 0.235 - 0.01 * u), (0.0, -0.032, 0.185), 85, fstop=9)
        anim = (72, fn)
    elif SHOT == "f_wall":
        belts = build_wall(); setup(FILM, 0.0)
        lines = ridge_lines()
        for i, runs in enumerate(lines[:15]):
            for j, r in enumerate(runs):
                curve(f"line{i}_{j}", [wall_pt(x, y, 0.4) for x, y in r])
        last = lines[15][0]
        c = curve("drawing", [wall_pt(x, y, 0.4) for x, y in last])
        mid = wall_pt(450, last[len(last) // 2][1])
        def fn(i, u):
            f = 0.08 + 0.84 * u
            c.data.bevel_factor_end = f
            x = f * (len(last) - 1); k = int(x); r = x - k
            a, b = last[k], last[min(k + 1, len(last) - 1)]
            hang(root, belts, a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)
            aim((0.40 - 0.06 * u, -1.25 + 0.08 * u, mid.z + 0.06), (0.0, 0, mid.z - 0.05), 50, fstop=8, focus=mid)
        anim = (132, fn)
    elif SHOT == "f_wallpen":
        belts = build_wall(); setup(FILM, 0.0)
        lines = ridge_lines()
        for i, runs in enumerate(lines[:15]):
            for j, r in enumerate(runs):
                curve(f"line{i}_{j}", [wall_pt(x, y, 0.4) for x, y in r])
        last = lines[15][0]
        c = curve("drawing", [wall_pt(x, y, 0.4) for x, y in last])
        def fn(i, u):
            f = 0.30 + 0.22 * u
            c.data.bevel_factor_end = f
            x = f * (len(last) - 1); k = int(x); r = x - k
            a, b = last[k], last[min(k + 1, len(last) - 1)]
            p = (a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)
            hang(root, belts, *p)
            t = wall_pt(*p)
            aim((t.x + 0.19, -0.22, t.z - 0.17), (t.x + 0.005, -0.014, t.z - 0.004), 70, fstop=11, focus=(t.x, -0.062, t.z))
        anim = (60, fn)
    elif SHOT in ("f_phone", "phone"):
        belts = build_wall(); setup(FILM if SHOT == "f_phone" else STILL, 0.0)
        lines = ridge_lines()
        for i, runs in enumerate(lines[:12]):
            for j, r in enumerate(runs):
                curve(f"line{i}_{j}", [wall_pt(x, y, 0.4) for x, y in r])
        last = lines[12][0]
        c = curve("drawing", [wall_pt(x, y, 0.4) for x, y in last])
        start = last[int(len(last) * 0.30)]
        t0 = wall_pt(*start)
        # a phone held in front of the wall, showing the remote page
        bpy.ops.mesh.primitive_cube_add(size=1)
        ph = bpy.context.object; ph.name = "phone"; ph.scale = (0.0715, 0.0080, 0.1470); ph.data.materials.append(M["phone"])
        bev = ph.modifiers.new("bevel", "BEVEL"); bev.width = 0.0085; bev.segments = 10; bev.limit_method = "ANGLE"
        to_coll(ph, C_ROOM)
        bpy.ops.mesh.primitive_plane_add(size=1)
        sc = bpy.context.object; sc.name = "phone_screen"; sc.scale = (0.0655, 0.1418, 1); to_coll(sc, C_ROOM)
        pm = bpy.data.materials.new("phone screen"); pm.use_nodes = True
        nt = pm.node_tree; nt.nodes.clear()
        po = nt.nodes.new("ShaderNodeOutputMaterial"); pe = nt.nodes.new("ShaderNodeEmission"); pt = nt.nodes.new("ShaderNodeTexImage")
        shots = [bpy.data.images.load(os.path.join(HERE, "screen", f"remote_{k}.png")) for k in range(2)]
        pt.image = shots[0]; pt.extension = "EXTEND"
        nt.links.new(pt.outputs["Color"], pe.inputs["Color"]); nt.links.new(pe.outputs["Emission"], po.inputs["Surface"])
        pe.inputs["Strength"].default_value = 1.25
        sc.data.materials.append(pm)
        centre = Vector((t0.x - 0.205, -0.42, t0.z - 0.085))
        rot = Euler((math.radians(-4), 0, math.radians(-16)))
        ph.location = centre; ph.rotation_euler = rot
        sc.rotation_euler = (math.radians(90 - 4), 0, math.radians(-16))
        sc.location = centre + rot.to_matrix() @ Vector((0, -0.00415, 0))
        def fn(i, u):
            go = max(0.0, (i - 26) / 34)
            pt.image = shots[1 if i >= 20 else 0]
            f = 0.30 + 0.16 * ease(go)
            c.data.bevel_factor_end = f
            x = f * (len(last) - 1); k = int(x); r = x - k
            a, b = last[k], last[min(k + 1, len(last) - 1)]
            hang(root, belts, a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)
            pen(root, parts, 1 - ease((i - 20) / 6))
            aim((t0.x - 0.19, -0.98, t0.z - 0.06), (t0.x - 0.075, 0, t0.z - 0.075), 50, fstop=5.6, focus=centre)
        if SHOT == "phone":
            fn(44, 0.7)
        else:
            anim = (60, fn)
    elif SHOT == "f_explode":
        light_studio(); setup(FILM, 0.0)
        root.rotation_euler = (0, 0, math.radians(-32))
        def fn(i, u):
            explode(root, parts, ease(u * 1.15))
            aim((0.70, -1.05, 0.50 + 0.07 * ease(u * 1.15)), (0.0, -0.03, 0.03 + 0.14 * ease(u * 1.15)), 60, fstop=16)
        anim = (60, fn)
    elif SHOT == "f_hero":
        light_studio(); setup(FILM, 0.0)
        def fn(i, u):
            root.rotation_euler = (0, 0, math.radians(-40 + 24 * u))
            aim((0.36, -0.52, 0.30 - 0.03 * u), (0.0, -0.035, 0.04), 85, fstop=8)
        anim = (72, fn)
    elif SHOT == "f_array":
        light_studio(); setup(FILM, 0.0)
        clones(root, 6, 4, 0.19, 0.26)
        def fn(i, u):
            aim((0.2 + 0.25 * u + 0.8, -0.8, 1.05), (0.2 + 0.25 * u, 0.25, 0.0), 70, fstop=6.3, focus=(0.3, 0.2, 0.03))
        anim = (60, fn)
    elif SHOT == "f_orbit":
        # one continuous move: all the way round, dipping in on each feature
        light_studio(); setup(FILM, 0.0)
        C0 = (0.0, -0.045, 0.045)
        KEYS = [  # azimuth, elevation, distance, look-at
            (-200, 28, 0.80, C0),
            (-130, 30, 0.30, (-0.0255, -0.114, 0.070)),     # wheel
            (-88, 13, 0.30, (-0.002, -0.149, 0.048)),       # usb, sd, power
            (-18, 10, 0.31, (0.040, -0.118, 0.036)),        # signature
            (42, 38, 0.31, (0.0, 0.0, 0.082)),              # pen
            (104, 58, 0.33, (0.008, -0.085, 0.066)),        # screen
            (160, 28, 0.80, C0),
        ]
        def cr(p0, p1, p2, p3, t):
            return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
        def path(u):
            x = u * (len(KEYS) - 1); i = min(int(x), len(KEYS) - 2); t = x - i
            ks = [KEYS[max(0, i - 1)], KEYS[i], KEYS[i + 1], KEYS[min(len(KEYS) - 1, i + 2)]]
            az, el, r = (cr(*[k[j] for k in ks], t) for j in range(3))
            tg = [cr(*[k[3][j] for k in ks], t) for j in range(3)]
            return az, el, r, tg
        def fn(i, u):
            az, el, r, tg = path(ease(u) * 0.5 + u * 0.5)
            a, e = math.radians(az), math.radians(max(6, el))
            loc = (tg[0] + r * math.cos(e) * math.cos(a), tg[1] + r * math.cos(e) * math.sin(a), tg[2] + r * math.sin(e))
            aim(loc, tg, 70, fstop=7, focus=tg)
        anim = (264, fn)
    else:
        raise SystemExit("unknown shot " + SHOT)


build()
os.makedirs(OUT, exist_ok=True)
if anim and WHAT in ("anim", "preview"):
    n, fn = anim
    first, last = (int(ARGS[2]), int(ARGS[3])) if len(ARGS) > 3 else (1, n)
    scene.cycles.samples = 12 if WHAT == "preview" else 18
    scene.cycles.use_adaptive_sampling = True; scene.cycles.adaptive_threshold = 0.05
    if WHAT == "preview":
        scene.render.resolution_percentage = 40
    d = os.path.join(OUT, SHOT + ("_preview" if WHAT == "preview" else "")); os.makedirs(d, exist_ok=True)
    frames = range(first, last + 1) if WHAT == "anim" else [1 + round(k * (n - 1) / 6) for k in range(7)]
    if os.environ.get("WP_REVERSE"):
        frames = reversed(list(frames))
    for i in frames:
        fp = os.path.join(d, f"{i:04d}.png")
        if WHAT == "anim" and os.path.exists(fp):
            continue
        fn(i, (i - 1) / max(1, n - 1))
        scene.render.filepath = fp
        bpy.ops.render.render(write_still=True)
    print("done", SHOT, WHAT)
else:
    if anim:
        anim[1](1, 0.0)
    if WHAT == "preview":
        scene.cycles.samples = 24; scene.render.resolution_percentage = 40
        scene.render.filepath = os.path.join(OUT, SHOT + "_preview.png")
        bpy.ops.render.render(write_still=True)
    else:
        scene.cycles.samples = 220
        if WHAT == "still":
            scene.render.filepath = os.path.join(OUT, SHOT + ".png")
            bpy.ops.render.render(write_still=True)
        scene.render.film_transparent = True
        for o in list(C_ROOM.all_objects):
            if o.type in ("MESH", "CURVE"):
                o.is_holdout = True
        scene.render.image_settings.color_mode = "RGBA"
        scene.render.filepath = os.path.join(OUT, SHOT + "_product.png")
        bpy.ops.render.render(write_still=True)
    print("done", SHOT, WHAT)
