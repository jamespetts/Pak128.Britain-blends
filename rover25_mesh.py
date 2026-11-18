"""Rover 25 five-door mesh, measured from the supplied r25 photographs.

Live Blender 4.5 only. No file opens, saves or renders.
Photo a: projected roof length about 0.46 overall length; long A-pillar,
rounded roof and short tail. Photos b/c establish the inclined hatch,
triangular wrapping lamps and spoiler. Brief dimensions calibrate metres.
"""
import bpy
import importlib.util
import math
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("r25_helpers", ROOT / "peugeot_205_build.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
h.P = "Rover25"
material, mesh, box, panel, loft = h.material, h.mesh, h.box, h.panel, h.loft


def select_action(action):
    items = bpy.ops.object.select_all.get_rna_type().properties["action"].enum_items
    bpy.ops.object.select_all(action=next(e.identifier for e in items if e.identifier == action))


def join(name, objects):
    select_action("DESELECT")
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = "Rover25" + name
    return objects[0]


def side_x(z):
    return .785 - .25*(z-.88)


def build_body():
    select_action("SELECT")
    bpy.ops.object.delete(use_global=False)
    global paint, black, rubber, glass, silver, lamp, red, white, yellow, gold
    paint = material("Paint", (.10, .19, .12))
    black = material("Plastic", (.024, .029, .033))
    rubber = material("Rubber", (.016, .019, .022))
    glass = material("Glass", (.065, .14, .20), .28)
    silver = material("Chrome", (.62, .65, .66))
    lamp = material("Headlamp", (.89, .91, .84))
    red = material("TailRed", (.64, .018, .022))
    white = material("PlateWhite", (.90, .91, .85))
    yellow = material("PlateYellow", (.95, .67, .035))
    gold = material("BadgeGold", (.73, .52, .16))
    stations = [(-1.970, .675, .850), (-1.84, .770, .860),
                (-1.52, .810, .870), (-1.22, .820, .875),
                (-.92, .815, .880), (-.35, .815, .910),
                (.50, .815, .940), (1.28, .800, .967),
                (1.75, .765, .950), (1.94, .690, .865)]
    rings = []
    for y,w,z in stations:
        rings.append([(-w*.88,y,.210),(w*.88,y,.210),(w,y,.47),
                      (w,y,z-.07),(w*.96,y,z),(-w*.96,y,z),
                      (-w,y,z-.07),(-w,y,.47)])
    lower = loft("LowerBody", rings, paint)
    for y in [-1.22, 1.28]:
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.313, depth=2,
                                           location=(0,y,.29), rotation=(0,math.pi/2,0))
        cutter = bpy.context.object
        bpy.context.view_layer.objects.active = lower
        mod = lower.modifiers.new("Wheel opening", "BOOLEAN")
        mod.operation = next(e.identifier for e in mod.bl_rna.properties["operation"].enum_items
                             if e.identifier == "DIFFERENCE")
        mod.object = cutter
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter, do_unlink=True)
    # Planar side support surfaces, curved silhouette in longitudinal sections.
    section = [(-.92,.88),(-.38,1.345),(-.20,1.395),(.15,1.415),
               (.92,1.415),(1.18,1.36),(1.78,.95)]
    verts = [(s*side_x(z),y,z) for s in [-1,1] for y,z in section]
    n = len(section)
    faces = [tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    cabin = mesh("Cabin",verts,faces,paint)
    spoiler = box("RoofSpoiler",(0,1.225,1.357),(1.30,.19,.055),paint)
    join("Body",[lower,cabin,spoiler])
    for side,s in [("L",-1),("R",1)]:
        for i,y in enumerate([-1.22,1.28]):
            rings=[]
            x=s*.728
            for xx,r in [(x-s*.087,.265),(x-s*.078,.29),
                         (x+s*.078,.29),(x+s*.087,.262),
                         (x+s*.089,.185)]:
                rings.append([(xx,y+math.sin(j*math.tau/20)*r,
                               .29+math.cos(j*math.tau/20)*r) for j in range(20)])
            ob=loft("Wheel"+side+str(i),rings,rubber)
            ob.data.materials.append(silver)
            for f in ob.data.polygons:
                if all(math.hypot(ob.data.vertices[k].co.y-y,
                                 ob.data.vertices[k].co.z-.29)<.186 for k in f.vertices):
                    f.material_index=1
    bpy.context.scene.unit_settings.scale_length=1
    print("ROVER25 body and four wheels built")


def finish():
    global paint, black, rubber, glass, silver, lamp, red, white, yellow, gold
    paint, black, rubber, glass, silver, lamp, red, white, yellow, gold = [
        bpy.data.materials["Rover25"+suffix] for suffix in
        ["Paint","Plastic","Rubber","Glass","Chrome","Headlamp","TailRed",
         "PlateWhite","PlateYellow","BadgeGold"]]
    # The gently rounded painted bumpers remain part of the main silhouette.
    bump=[]
    for name,s in [("Front",-1),("Rear",1)]:
        plan=[(-.665,s*1.9975),(.665,s*1.9975),(.755,s*1.900),
              (.778,s*1.800),(-.778,s*1.800),(-.755,s*1.900)]
        bump.append(loft(name+"Bumper",
                         [[(x,y,z) for x,y in plan] for z in [.26,.46]],paint))
        bump.append(box(name+"BumperStrip",(0,s*1.990,.47),
                        (1.34,.006,.045),black))
    for s in [-1,1]:
        bump.append(box("SideRubbingStrip",(s*.819,.15,.51),(.012,2.25,.045),black))
        for y,z in [(-.17,.846),(.78,.884)]:
            bump.append(box("DoorHandle",(s*.804,y,z),(.015,.14,.043),black))
        # Four visible door shut lines, below the side glazing.
        for y,z in [(.12,.883),(1.03,.912)]:
            bump.append(box("DoorSeam",(s*.818,y,z-.19),(.006,.009,.35),black))
    join("Bumpers",bump)
    heads=[]
    for s in [-1,1]:
        # Two rounded lamps in a swept bright housing, as in r25-a.
        pts=[(s*.345,-1.952,.664),(s*.740,-1.843,.681),
             (s*.752,-1.835,.765),(s*.697,-1.852,.827),
             (s*.390,-1.940,.818),(s*.338,-1.955,.766)]
        pts=[(x,-1.980+max(0,abs(x)-.675)*1.40,z) for x,y,z in pts]
        heads.append(panel("HeadlampHousing",pts,lamp,(s*.25,-1,.05),gap=.006))
        for x,z,r in [(.451,.743,.068),(.635,.748,.081)]:
            points=[(s*(x+math.cos(i*math.tau/16)*r),
                     -1.988+max(0,x+math.cos(i*math.tau/16)*r-.675)*1.40,
                     z+math.sin(i*math.tau/16)*r) for i in range(16)]
            heads.append(panel("LampLens",points,white,(0,-1,0),gap=.002))
    join("Headlamps",heads)
    tails=[]
    for s in [-1,1]:
        pts=[(s*.480,1.946,.615),(s*.702,1.923,.620),(s*.777,1.790,.690),
             (s*.768,1.742,.888),(s*.686,1.857,.960),(s*.590,1.930,.911)]
        tails.append(panel("TailWrap",pts,red,(s*.45,1,0),gap=.009))
        pts=[(s*.600,1.947,.802),(s*.730,1.870,.800),
             (s*.725,1.858,.882),(s*.680,1.906,.923),(s*.632,1.938,.905)]
        tails.append(panel("TailUpperLens",pts,lamp,(s*.45,1,0),gap=.009))
    join("Taillamps",tails)
    grille=[]
    # Oval, slightly shield-shaped chrome surround with inset vertical bars.
    outline=[(-.29,.812),(-.22,.838),(.22,.838),(.29,.812),
             (.27,.689),(.20,.660),(-.20,.660),(-.27,.689)]
    grille.append(panel("GrilleChrome",[(x,-1.975,z) for x,z in outline],
                        silver,(0,-1,0),gap=.003))
    grille.append(panel("GrilleInset",[(x*.90,-1.983,.75+(z-.75)*.83) for x,z in outline],
                        black,(0,-1,0),gap=.002))
    for i in range(-10,11):
        grille.append(box("GrilleBar",(i*.022,-1.990,.747),(.007,.003,.132),silver))
    grille.append(box("GrilleDivider",(0,-1.992,.750),(.017,.004,.165),silver))
    shield=[(-.037,.828),(.037,.828),(.029,.775),(0,.751),(-.029,.775)]
    grille.append(panel("ShieldBorder",[(x,-1.995,z) for x,z in shield],
                        gold,(0,-1,0),gap=.001))
    grille.append(panel("Shield",[(x*.77,-1.998,.795+(z-.795)*.77) for x,z in shield],
                        red,(0,-1,0),gap=.001))
    grille.append(box("ShieldShip",(0,-2.000,.796),(.010,.002,.034),gold))
    grille_ob=join("Grille",grille)
    for v in grille_ob.data.vertices:
        v.co.y += .008
    join("Plates",[box("FrontPlate",(0,-1.9945,.435),(.405,.005,.100),white),
                   box("RearPlate",(0,1.954,.533),(.405,.005,.100),yellow)])
    mirrors=[]
    for s in [-1,1]:
        mirrors.append(box("Mirror",(s*.799,-.71,.962),(.090,.151,.103),paint))
    join("Mirrors",mirrors)
    # GLAZING LAST: disconnected, closed panels. Each support is an exact body
    # plane and is displaced 15 mm along the outward normal, with 3 mm thickness.
    windows=[]
    def wind_y(z):
        return -.92+(z-.88)*.54/.465
    windows.append(panel("Windscreen",
                         [(-.716,wind_y(.923),.923),(.716,wind_y(.923),.923),
                          (.625,wind_y(1.311),1.311),(-.625,wind_y(1.311),1.311)],
                         glass,(0,-.465,.54)))
    for s in [-1,1]:
        def pts(yz):
            return [(s*side_x(z),y,z) for y,z in yz]
        windows.append(panel("FrontDoorGlass",pts(
            [(-.814,.928),(.064,.959),(.064,1.360),(-.310,1.326)]),
            glass,(s,0,.25)))
        windows.append(panel("RearDoorGlass",pts(
            [(.151,.962),(.930,.989),(.916,1.354),(.151,1.360)]),
            glass,(s,0,.25)))
        windows.append(panel("RearQuarterGlass",pts(
            [(.995,.992),(1.535,1.012),(1.117,1.303),(.995,1.335)]),
            glass,(s,0,.25)))
    def rear_y(z):
        return 1.78-(z-.95)*.60/.410
    windows.append(panel("HatchGlass",
                         [(-.680,rear_y(1.000),1.000),(.680,rear_y(1.000),1.000),
                          (.615,rear_y(1.315),1.315),(-.615,rear_y(1.315),1.315)],
                         glass,(0,.410,.60)))
    glazing=join("Glazing",windows)
    glazing["panel_gap_metres"]=.015
    glazing["panel_count"]=8
    # Limit the tiny plate/badge relief to the supplied overall length.
    for ob in bpy.context.scene.objects:
        if ob.type=="MESH":
            for v in ob.data.vertices:
                v.co.y=max(-1.9975,min(1.9975,v.co.y))
    bpy.context.view_layer.update()
    objs=[o for o in bpy.context.scene.objects if o.type=="MESH"]
    points=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
    print("ROVER25",len(objs),"bbox",
          [round(max(p[i] for p in points)-min(p[i] for p in points),6) for i in range(3)])
    return objs
