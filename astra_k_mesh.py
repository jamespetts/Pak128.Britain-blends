"""Fixed photograph-referenced low-poly Astra K mesh operations."""
import bpy
import math
import bmesh
from pathlib import Path

def build():
    ns = {}
    exec((Path(__file__).with_name("astra_j_mesh.py")).read_text(), ns)
    ns["P"] = "VauxhallAstraMk7"
    material, loft, patch, join = [ns[k] for k in ("material", "loft", "patch", "join")]
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint",(.64,.66,.67),.25)
    glass = material("Glass",(.045,.075,.095),.15)
    rubber = material("Rubber",(.022,.025,.028))
    chrome = material("Chrome",(.67,.70,.72),.6)
    dark = material("Intake",(.022,.026,.03))
    lamp = material("Lamp",(.78,.85,.89))
    red = material("Tail",(.65,.018,.025))
    white = material("Plate",(.85,.86,.77))
    # Front/rear reference landmarks: roof occupies approximately 0.38 length;
    # rear glass slopes to the lamp-height hatch shoulder, not to a separate boot.
    body = loft("Body",[
        (-2.185,.69,.23,.57,.65,.83),
        (-2.06,.83,.23,.72,.76,.91),
        (-1.65,.895,.24,.90,.78,.99),
        (-.96,.9045,.24,.99,.75,1.065),
        (-.31,.89,.25,1.035,.655,1.455),
        (.30,.885,.25,1.055,.67,1.485),
        (.98,.875,.25,1.09,.65,1.45),
        (1.35,.865,.25,1.115,.65,1.38),
        (1.85,.83,.25,1.075,.68,1.10),
        (2.08,.79,.25,.93,.70,.96),
        (2.185,.69,.28,.65,.63,.84)],paint)
    # Recalculate before booleans and surface-projected lamp/window patches.
    def normals(obj):
        bm=bmesh.new(); bm.from_mesh(obj.data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data); bm.free()
    normals(body)
    for y in (-1.295,1.367):
        for s in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.326,depth=.31,
                location=(s*.875,y,.315),rotation=(0,math.pi/2,0))
            cut=bpy.context.object
            bpy.context.view_layer.objects.active=body
            mod=body.modifiers.new("WheelArch",'BOOLEAN'); mod.object=cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
            bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.315,depth=.205,
                location=(s*.792,y,.315),rotation=(0,math.pi/2,0))
            w=bpy.context.object; w.data.materials.append(rubber)
            bpy.ops.mesh.primitive_cylinder_add(vertices=12,radius=.215,depth=.008,
                location=(s*.898,y,.315),rotation=(0,math.pi/2,0))
            hub=bpy.context.object; hub.data.materials.append(chrome)
            join([w,hub],"Wheel")
    gl=[patch("Windscreen",[(-.72,-.94,1.075),(.72,-.94,1.075),
        (.625,-.30,1.44),(-.625,-.30,1.44)],glass)]
    for s in (-1,1):
        gl.append(patch("SideGlass",[(s*.759,-.88,1.08),(s*.675,-.27,1.43),
            (s*.689,.30,1.46),(s*.67,.97,1.425),(s*.68,1.32,1.35),
            (s*.813,1.65,1.13),(s*.85,.60,1.09)],glass))
    gl.append(patch("RearGlass",[(-.62,1.38,1.365),(.62,1.38,1.365),
        (.65,1.84,1.105),(-.65,1.84,1.105)],glass))
    join(gl,"Glazing")
    heads=[]; tails=[]
    for s in (-1,1):
        heads.append(patch("Headlamp",[(s*.34,-2.15,.81),(s*.74,-2.09,.83),
            (s*.886,-1.73,.975),(s*.61,-1.99,.925)],lamp))
        tails.append(patch("TailLamp",[(s*.34,2.12,.94),(s*.71,2.11,.92),
            (s*.848,1.76,1.095),(s*.53,1.94,1.06)],red))
    join(heads,"Headlamps"); join(tails,"TailLamps")
    join([patch("LowerIntake",[(-.59,-2.16,.34),(.59,-2.16,.34),
        (.68,-2.12,.53),(-.68,-2.12,.53)],dark),
        patch("RearBumper",[(-.60,2.18,.29),(.60,2.18,.29),
        (.68,2.15,.39),(-.68,2.15,.39)],dark)],"Bumpers")
    join([patch("Grille",[(-.36,-2.185,.69),(.36,-2.185,.69),
        (.50,-2.15,.835),(-.50,-2.15,.835)],dark),
        patch("WingBar",[(-.48,-2.16,.81),(-.11,-2.19,.775),(0,-2.19,.81),
        (.11,-2.19,.775),(.48,-2.16,.81),(.47,-2.16,.834),
        (0,-2.19,.838),(-.47,-2.16,.834)],chrome)],"Grille")
    plates=[]
    for y in (-2.18,2.18):
        plates.append(patch("Plate",[(-.22,y,.48),(.22,y,.48),
            (.22,y,.59),(-.22,y,.59)],white))
    join(plates,"Plates")
    mirrors=[]
    for s in (-1,1):
        m=loft("Mirror",[(-.69,.015,1.08,1.12,.015,1.16),
            (-.56,.075,1.07,1.14,.065,1.18),(-.45,.045,1.09,1.14,.04,1.16)],paint)
        for v in m.data.vertices: v.co.x += s*.825
        mirrors.append(m)
    join(mirrors,"Mirrors")
    for o in bpy.context.scene.objects:
        if o.type=='MESH': normals(o)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1
    bpy.ops.object.select_all(action='SELECT')
    print("ASTRA_K_BUILT",len(bpy.context.scene.objects))
