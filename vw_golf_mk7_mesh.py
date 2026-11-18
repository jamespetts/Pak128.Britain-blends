"""Fixed low-poly Golf VII five-door geometry, referenced to golf7-a through d."""
from pathlib import Path
import bpy
import bmesh
import math
from mathutils import Vector

_helpers = {}
exec(Path(__file__).with_name("vw_golf_mk5_mesh.py").read_text(), _helpers)
_helpers["P"] = "VWGolfMk7"
P = "VWGolfMk7"
mat, mesh, normals, join, panel, surface_panel = [
    _helpers[k] for k in ("mat", "mesh", "normals", "join", "panel", "surface_panel")]

# Photographic landmarks: almost horizontal roof, straight waist, short hatch
# overhang and broad C-pillar. Coordinates are metres; front is negative Y.
SECTIONS = [
    (-2.1275,.715,.31,.685,.665,.795),
    (-2.025,.840,.245,.79,.770,.845),
    (-1.65,.892,.23,.895,.789,.951),
    (-1.07,.8995,.23,.992,.772,1.041),
    (-.80,.894,.23,1.007,.723,1.222),
    (-.47,.886,.23,1.022,.674,1.429),
    (-.10,.884,.23,1.030,.687,1.452),
    (.55,.884,.23,1.040,.691,1.449),
    (1.15,.886,.23,1.050,.671,1.421),
    (1.43,.875,.23,1.047,.648,1.379),
    (1.87,.846,.24,1.008,.721,1.084),
    (2.045,.810,.265,.906,.735,.980),
    (2.1275,.713,.31,.704,.650,.850),
]

def build_base():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.64,.66,.67),.32,.12)
    black=mat("Black",(.018,.023,.027))
    rubber=mat("Rubber",(.022,.025,.029),.8)
    chrome=mat("Chrome",(.64,.68,.71),.3,.5)
    white=mat("Plate",(.89,.90,.83))
    head=mat("Headlamp",(.73,.83,.88),.25)
    red=mat("Tail",(.70,.015,.026),.3)
    vs=[]
    for y,w,b,wa,rw,ro in SECTIONS:
        # A narrow shoulder facet produces the photographed horizontal crease.
        vs.extend([(-w*.965,y,b),(-w,y,wa-.05),(-w,y,wa),
                   (-rw,y,ro-.028),(0,y,ro),(rw,y,ro-.028),
                   (w,y,wa),(w,y,wa-.05),(w*.965,y,b),(0,y,b)])
    fs=[tuple(reversed(range(10)))]
    for j in range(len(SECTIONS)-1):
        for k in range(10):
            fs.append((j*10+k,j*10+(k+1)%10,(j+1)*10+(k+1)%10,(j+1)*10+k))
    fs.append(tuple((len(SECTIONS)-1)*10+k for k in range(10)))
    body=mesh("Body",vs,fs,paint); normals(body)
    for i,(y,s) in enumerate((y,s) for y in (-1.32,1.317) for s in (-1,1)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.335,depth=.40,
            location=(s*.855,y,.316),rotation=(0,math.pi/2,0))
        cutter=bpy.context.object
        bpy.context.view_layer.objects.active=body
        mod=body.modifiers.new("WheelArch","BOOLEAN"); mod.object=cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.316,depth=.22,
            location=(s*.775,y,.316),rotation=(0,math.pi/2,0))
        tyre=bpy.context.object; tyre.data.materials.append(rubber)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.225,depth=.012,
            location=(s*.888,y,.316),rotation=(0,math.pi/2,0))
        hub=bpy.context.object; hub.data.materials.append(chrome)
        join([tyre,hub],"Wheel"+str(i+1))
    def skin(name,pts,material,axis=1,sign=-1,offset=.015):
        return surface_panel(name,pts,material,body,axis,sign,offset)
    heads=[]; tails=[]
    for s in (-1,1):
        heads.append(skin("Headlamp",[(s*.35,-3,.765),(s*.72,-3,.770),
            (s*.83,-3,.875),(s*.79,-3,.915),(s*.56,-3,.870),(s*.34,-3,.820)],head))
        tails.append(skin("TailLamp",[(s*.34,3,.855),(s*.75,3,.837),
            (s*.825,3,.905),(s*.78,3,1.015),(s*.43,3,.998)],red,1,1))
    join(heads,"Headlamps"); join(tails,"TailLamps")
    join([skin("LowerIntake",[(-.66,-3,.355),(.66,-3,.355),
            (.75,-3,.500),(-.75,-3,.500)],black),
          skin("RearValance",[(-.70,3,.31),(.70,3,.31),
            (.76,3,.420),(-.76,3,.420)],black,1,1)],"Bumpers")
    grille=[skin("Grille",[(-.38,-3,.758),(.38,-3,.758),
        (.37,-3,.836),(-.37,-3,.836)],black)]
    grille.append(skin("GrilleBar",[(-.38,-3,.783),(.38,-3,.783),
        (.38,-3,.800),(-.38,-3,.800)],chrome,offset=.018))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,
        location=(0,-2.132,.805))
    badge=bpy.context.object; badge.scale=(.062,.013,.062)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    badge.data.materials.append(chrome); grille.append(badge)
    join(grille,"Grille")
    join([skin("FrontPlate",[(-.24,-3,.525),(.24,-3,.525),
        (.24,-3,.63),(-.24,-3,.63)],white,offset=.020),
        skin("RearPlate",[(-.24,3,.48),(.24,3,.48),
        (.24,3,.59),(-.24,3,.59)],white,1,1,.020)],"Plates")
    mirrors=[]
    for s in (-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,
            radius=1,location=(s*.860,-.78,1.073))
        ob=bpy.context.object; ob.scale=(.0395,.112,.058)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.materials.append(paint); mirrors.append(ob)
    join(mirrors,"Mirrors")
    for ob in bpy.context.scene.objects: normals(ob)
    sc=bpy.context.scene; sc.unit_settings.scale_length=1
    try: sc.render.engine="BLENDER_WORKBENCH"
    except TypeError: pass
    sc.display.shading.color_type="MATERIAL"
    sc.display.shading.show_shadows=True
    sc.display.shading.show_cavity=True
    sc.world.color=(.15,.15,.15)
    print("BASE_OBJECTS",len(sc.objects))

def build_glazing():
    # Build only after every other component. Each window is a disconnected panel.
    glass=mat("Glass",(.031,.068,.096),.25,.12)
    body=bpy.data.objects[P+"Body"]
    gl=[]
    for name,ys,widths in [
        ("Windscreen",[-1.025,-.80,-.51],[.704,.667,.622]),
        ("HatchGlass",[1.475,1.67,1.835],[.594,.625,.662])]:
        vs=[]
        for y,width in zip(ys,widths):
            for x in (-width,0,width): vs.append((x,y,0))
        fs=[]
        for j in range(len(ys)-1):
            for k in range(2):
                a=j*3+k; fs.append((a,a+1,a+4,a+3))
        ob=mesh(name,vs,fs,glass)
        # Top-down projection guarantees screens follow the actual body faces.
        from mathutils.bvhtree import BVHTree
        bm=bmesh.new(); bm.from_mesh(body.data); tree=BVHTree.FromBMesh(bm)
        for v in ob.data.vertices:
            hit,n,idx,d=tree.ray_cast(Vector((v.co.x,v.co.y,3)),Vector((0,0,-1)))
            v.co=hit+n*.016
        bm.free()
        gl.append(ob)
    for s in (-1,1):
        for name,rows in [
            ("FrontDoorGlass",[(-1.005,1.046,1.058),(-.80,1.052,1.172),
                (-.47,1.067,1.375),(-.10,1.074,1.397),(.17,1.078,1.396)]),
            ("RearDoorGlass",[(.25,1.080,1.395),(.55,1.084,1.393),
                (1.15,1.093,1.365),(1.305,1.091,1.343)])]:
            pts=[(s*2,y,lo) for y,lo,hi in rows]
            pts += [(s*2,y,hi) for y,lo,hi in reversed(rows)]
            gl.append(surface_panel(name,pts,glass,body,0,s,.016))
    glazing=join(gl,"Glazing")
    # Enforce 16 mm normal spacing and refine triangles spanning a body crease.
    from mathutils.bvhtree import BVHTree
    src=bmesh.new(); src.from_mesh(body.data); tree=BVHTree.FromBMesh(src)
    bm=bmesh.new(); bm.from_mesh(glazing.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2,use_grid_fill=True)
    def space(v):
        for repeat in range(6):
            hit,n,idx,d=tree.find_nearest(v.co); v.co=hit+n*.016
            hit,n,idx,d=tree.find_nearest(v.co)
            if (v.co-hit).dot(n)>.012: break
    for v in bm.verts: space(v)
    for repeat in range(6):
        bad=[]
        for f in bm.faces:
            p=f.calc_center_median(); hit,n,idx,d=tree.find_nearest(p)
            if (p-hit).dot(n)<.0105: bad.append(f)
        if not bad: break
        bmesh.ops.subdivide_edges(bm,edges=list({e for f in bad for e in f.edges}),
            cuts=1,use_grid_fill=True)
        for v in bm.verts: space(v)
    distances=[]
    for f in bm.faces:
        p=f.calc_center_median(); hit,n,idx,d=tree.find_nearest(p)
        distances.append((p-hit).dot(n))
    bm.to_mesh(glazing.data); bm.free(); src.free(); normals(glazing)
    glazing["window_offset_metres"]=.016
    print("GLASS_FACE_CLEARANCE",min(distances),max(distances))
    print("COMPLETE_OBJECTS",len(bpy.context.scene.objects))

if __name__=="__main__":
    build_base()
