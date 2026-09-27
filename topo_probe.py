# topo_probe.py -- read-only topology inspector for the see-act loop.
#
# Blender 2.79 headless. NEVER saves. Settles shape questions by data where
# renders cannot: per matching mesh it prints vert/face counts, per-face
# vertex counts, world normals, world z extents, and the closed-mesh
# (edge-manifold) test. A silhouette argument cannot distinguish an annular
# shell from a disc-capped shell; this can.
#
# Invocation (output path absolute, .txt only):
#   blender.exe -b <file.blend> -P topo_probe.py -- <out.txt> [namefilter]
import bmesh
import bpy
import mathutils
import os
import sys

seps = [i for i, a in enumerate(sys.argv) if a == "--"]
if not seps:
    raise SystemExit("missing -- separator")
args = sys.argv[seps[-1] + 1:]
if len(args) < 1 or not args[0].lower().endswith(".txt"):
    raise SystemExit("usage: -- <out.txt> [namefilter]")
out = args[0]
flt = args[1] if len(args) > 1 else "Splasher"

if not bpy.data.filepath:
    raise SystemExit("run with -b <file.blend>")
scn = bpy.context.scene
scn.layers = [True] * len(scn.layers)
scn.update()

L = ["FILE " + bpy.data.filepath, "FILTER " + flt]
L.append("ALL MESH OBJECTS: " + ", ".join(
    sorted(o.name for o in scn.objects if o.type == "MESH")))
L.append("NON-MESH OBJECTS: " + (", ".join(
    sorted("%s:%s" % (o.name, o.type) for o in scn.objects
           if o.type != "MESH")) or "none"))
for o in sorted(scn.objects, key=lambda o: o.name):
    if o.type == "FONT" and o.data is not None:
        try:
            body = o.data.body.replace("\n", "/")
        except Exception:
            body = "?"
        L.append("  FONT %s body=%s loc=(%.2f,%.2f,%.2f)" % (
            o.name, body, o.location.x, o.location.y, o.location.z))
L.append("SMOOTH VIOLATIONS: " + (", ".join(
    sorted(o.name for o in scn.objects if o.type == "MESH"
           and any(p.use_smooth for p in o.data.polygons))) or "none"))
L.append("EMPTY MESHES: " + (", ".join(
    sorted(o.name for o in scn.objects if o.type == "MESH"
           and len(o.data.vertices) == 0)) or "none"))

for ob in sorted(scn.objects, key=lambda o: o.name):
    if ob.type != "MESH" or flt not in ob.name:
        continue
    me = ob.data
    rot = ob.matrix_world.to_3x3()
    loc = ob.matrix_world.to_translation()
    ws = [ob.matrix_world * mathutils.Vector(v) for v in ob.bound_box]
    lo = [min(v[i] for v in ws) for i in range(3)]
    hi = [max(v[i] for v in ws) for i in range(3)]
    L.append("")
    L.append("OBJECT %s verts=%d polys=%d bbox=(%.3f,%.3f,%.3f)->(%.3f,%.3f,%.3f)"
             % (ob.name, len(me.vertices), len(me.polygons),
                lo[0], lo[1], lo[2], hi[0], hi[1], hi[2]))
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    open_edges = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    boundary_edges = sum(1 for e in bm.edges if len(e.link_faces) == 1)
    nonmanifold = sum(1 for e in bm.edges if len(e.link_faces) > 2)
    L.append("  edges=%d open(boundary)=%d nonmanifold=%d CLOSED=%s"
             % (len(bm.edges), boundary_edges, nonmanifold,
                "YES" if open_edges == 0 else "NO"))
    zc = (lo[2] + hi[2]) * 0.5
    for f in bm.faces:
        wc = rot * f.calc_center_median() + loc
        wn = (rot * f.normal).normalized()
        vz = [ (rot * v.co).z + loc.z for v in f.verts ]
        L.append("  face verts=%d n=(%.2f,%.2f,%.2f) c=(%.2f,%.2f,%.2f) z[%.2f,%.2f] belowcentre=%s"
                 % (len(f.verts), wn.x, wn.y, wn.z, wc.x, wc.y, wc.z,
                    min(vz), max(vz), "YES" if max(vz) < zc else "no"))
    bm.free()

open(out, "w").write("\n".join(L) + "\n")
print("TOPO_PROBE_OK " + out)
