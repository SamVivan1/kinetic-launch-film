"""Any STL, one turn on black, lit in studio white with a rim light in the film's accent.

blender -b -P blender/spin.py -- part.stl frames 1080 128 [accent hex] [frames=150]
ffmpeg -framerate 30 -i frames/%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p -g 15 assets/video/part.mp4

Uses OptiX, CUDA, HIP, Metal or oneAPI when Blender finds one, else the CPU.
"""
import math, os, sys

import bpy
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
stl, out, px, samples = os.path.abspath(a[0]), os.path.abspath(a[1]), int(a[2]), int(a[3])
accent = tuple((int((a[4] if len(a) > 4 else "#c8102e").lstrip("#")[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
frames = int(a[5]) if len(a) > 5 else 150
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("OPTIX", "CUDA", "HIP", "METAL", "ONEAPI"):
    try: prefs.compute_device_type = kind
    except TypeError: continue
    prefs.get_devices()
    gpus = [d for d in prefs.devices if d.type == kind]
    if gpus:
        for d in prefs.devices: d.use = d.type == kind
        s.cycles.device = "GPU"
        print("GPU", kind, [d.name for d in gpus])
        break
else: print("No GPU found, rendering on the CPU")
s.cycles.samples, s.cycles.use_denoising = samples, True
s.render.resolution_x = s.render.resolution_y = px
s.render.fps, s.render.use_motion_blur = 30, True
s.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("w")
s.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)

bpy.ops.wm.stl_import(filepath=stl)
o = bpy.context.object
v = [p.co.copy() for p in o.data.vertices]
lo, hi = (Vector(f(p[i] for p in v) for i in range(3)) for f in (min, max))
mid, k = (lo + hi) / 2, 2.7 / max(hi - lo)
for p in o.data.vertices: p.co = (p.co - mid) * k              # centred, largest side 2.7
o.data.update()
m = bpy.data.materials.new("part")
m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.82, .80, .77, 1), .42
o.data.materials.clear()
o.data.materials.append(m)


def area(loc, color, power, size):
    l = bpy.data.lights.new("a", "AREA")
    l.energy, l.color, l.size = power, color, size
    q = bpy.data.objects.new("a", l)
    s.collection.objects.link(q)
    q.location, q.rotation_euler = loc, (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()


area((-4, -5, 4), (1, .97, .93), 420, 2.5)
area((4.5, 3, 1.5), accent, 1100, 2)
area((-4.5, 3.5, 0), accent, 550, 2)
c = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
s.collection.objects.link(c)
s.camera, c.data.lens, c.location = c, 62, (0, -8.6, 1.7)
c.rotation_euler = (-c.location).to_track_quat("-Z", "Y").to_euler()
for f in range(frames):
    for q in (f - 1, f, f + 1):                                # keys around the frame, so motion blur has something to read
        o.rotation_euler = (0, 0, math.radians(-32 + 360 * q / frames))
        o.keyframe_insert("rotation_euler", frame=q)
    s.frame_set(f)
    s.render.filepath = f"{out}/{f:04d}.png"
    bpy.ops.render.render(write_still=True)
