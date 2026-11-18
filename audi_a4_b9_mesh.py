"""Photograph-referenced Audi A4 B9 saloon operations for live Blender 4.5."""
import bpy
import bmesh
import math
import importlib.util
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("a4_mesh_helpers", ROOT / "audi_a4_b7_mesh.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
h.P = P = "AudiA4B9"
# Perspective estimates from b9-a/b/c/d, calibrated to supplied dimensions.
# y, shoulder half-width, shoulder height, crown half-width, crown height.
h.STATIONS = [
    (-2.343,.790,.750,.728,.875),
    (-2.230,.878,.855,.790,.940),
    (-1.413,.921,.947,.800,1.005),
    (-1.020,.914,.977,.797,1.030),
    (-.650,.892,.991,.733,1.285),
    (-.300,.878,1.001,.690,1.410),
    (.230,.874,1.010,.694,1.427),
    (.770,.884,1.017,.687,1.402),
    (1.170,.903,1.024,.754,1.225),
    (1.600,.921,1.030,.820,1.065),
    (2.130,.874,1.010,.808,1.045),
    (2.343,.797,.907,.738,1.005),
]
mesh, box, join, mat = h.mesh, h.box, h.join, h.mat
side, top = h.side, h.top

def build_shell():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint = mat('Paint',(.64,.66,.67),.25)
    rubber = mat('Rubber',(.018,.021,.026))
    alloy = mat('Alloy',(.62,.65,.68),.65)
    dark = mat('Dark',(.018,.023,.030))
    white = mat('Headlamp',(.83,.90,.95))
    red = mat('Tail',(.65,.020,.025))
    plate = mat('Plate',(.89,.90,.85))
    yellow = mat('RearPlate',(.95,.70,.04))
    vertices=[]
    for y,w,shoulder,tw,z in h.STATIONS:
        vertices.extend([
            (-w*.97,y,.23),(-w,y,.44),
            (-w*.982,y,shoulder-.075),(-w,y,shoulder),
            (-tw,y,z-.022),(-tw*.60,y,z),
            (tw*.60,y,z),(tw,y,z-.022),
            (w,y,shoulder),(w*.982,y,shoulder-.075),
            (w,y,.44),(w*.97,y,.23)])
    faces=[tuple(reversed(range(12)))]
    for j in range(len(h.STATIONS)-1):
        for k in range(12):
            faces.append((j*12+k,j*12+(k+1)%12,(j+1)*12+(k+1)%12,(j+1)*12+k))
    faces.append(tuple(range(len(vertices)-12,len(vertices))))
    body=mesh('Body',vertices,faces,paint)
    wheels=[]
    for y in (-1.413,1.407):
        for s in (-1,1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=.355,depth=.180,
                location=(s*.922,y,.334),rotation=(0,math.pi/2,0))
            cutter=bpy.context.object
            bpy.context.view_layer.objects.active=body
            mod=body.modifiers.new('Arch','BOOLEAN')
            mod.object=cutter
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cutter,do_unlink=True)
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.334,depth=.210,
                location=(s*.780,y,.334),rotation=(0,math.pi/2,0))
            tyre=bpy.context.object
            tyre.data.materials.append(rubber)
            bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.242,depth=.012,
                location=(s*.886,y,.334),rotation=(0,math.pi/2,0))
            hub=bpy.context.object
            hub.data.materials.append(alloy)
            # Five paired dark spoke openings, kept as wheel-local geometry.
            parts=[tyre,hub]
            for i in range(5):
                a=math.tau*i/5
                pts=[(s*.893,y+math.sin(a+d)*r,.334+math.cos(a+d)*r)
                     for r,d in [(.09,-.16),(.215,-.19),(.215,.19),(.09,.16)]]
                parts.append(mesh('SpokeOpening',pts,[(0,1,2,3)],dark))
            wheels.append(join(parts,'Wheel'+str(len(wheels)+1)))
    bpy.context.view_layer.objects.active=body
    bevel=body.modifiers.new('SmallEdgeBevel','BEVEL')
    bevel.width=.009
    bevel.segments=1
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    bm=bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
    tree=h.body_tree()
    bumpers=[]
    for y in (-2.278,2.278):
        bumpers.append(box('Bumper',(0,y,.370),(1.64,.130,.19),paint,.035))
    for s in (-1,1):
        bumpers.append(box('LowerIntake',(s*.657,-2.350,.411),(.30,.018,.142),dark,.018))
    join(bumpers,'Bumpers')
    heads,tails=[],[]
    for s in (-1,1):
        heads.append(h.panel('Headlamp',[
            (s*.475,-2.344,.846),(s*.746,-2.344,.858),
            (s*.858,-2.245,.927),(s*.836,-2.245,.803),
            (s*.605,-2.344,.750),(s*.550,-2.344,.786)],white,tree,.014,.005))
        tails.append(h.panel('TailFace',[
            (s*.285,2.344,.907),(s*.750,2.344,.950),
            (s*.764,2.344,.843),(s*.440,2.344,.818)],red,tree,.014,.005))
        for a,b in [(2.030,2.130),(2.130,2.330)]:
            tails.append(h.panel('TailWrap',[
                (s*h.props(a)[0],a,.887),(s*h.props(b)[0],b,.842),
                (s*h.props(b)[0],b,.948),(s*h.props(a)[0],a,.987)],red,tree,.014,.005))
    join(heads,'Headlamps')
    join(tails,'Taillamps')
    # The broad, six-sided single frame is the dominant front identification.
    grille=[]
    outline=[(-.485,.852),(.485,.852),(.565,.735),(.465,.305),(-.465,.305),(-.565,.735)]
    for material,factor,y in [(alloy,1,-2.353),(dark,.935,-2.356)]:
        pts=[(x*factor,y,.58+(z-.58)*factor) for x,z in outline]
        grille.append(mesh('GrilleFace',pts,[tuple(range(6))],material))
    for z in (.37,.45,.53,.61,.69,.77):
        grille.append(box('GrilleBar',(0,-2.359,z),(.94,.006,.013),alloy))
    for x in (-.117,-.039,.039,.117):
        pts=[]
        for i in range(16):
            a=math.tau*i/16
            for r in (.050,.035):
                pts.append((x+r*math.cos(a),-2.366,.762+r*.76*math.sin(a)))
        grille.append(mesh('BadgeRing',pts,
            [(2*i,(2*i+2)%32,(2*i+3)%32,2*i+1) for i in range(16)],alloy))
    join(grille,'Grille')
    join([box('FrontPlate',(0,-2.373,.539),(.47,.010,.105),plate,.006),
          box('RearPlate',(0,2.350,.750),(.47,.010,.105),yellow,.006)],'Plates')
    mirrors=[]
    for s in (-1,1):
        mirrors.append(box('Mirror',(s*.856,-.824,1.079),(.13,.225,.108),paint,.025))
    join(mirrors,'Mirrors')
    bpy.context.scene.unit_settings.scale_length=1
    print('SHELL',len(bpy.context.scene.objects))

def glazing_panel(name,points,glass):
    """Clip window outlines to body triangles; every facet remains 16-18 mm proud."""
    axes=(0,1) if name in ('Windscreen','RearScreen') else (1,2)
    missing=next(i for i in range(3) if i not in axes)
    outline=[Vector((p[axes[0]],p[axes[1]])) for p in points]
    body=bpy.data.objects[P+'Body']
    panels=[]
    def cross(a,b):
        return a.x*b.y-a.y*b.x
    for face in body.data.polygons:
        if missing==2 and face.normal.z<.2:
            continue
        if missing==0 and face.normal.x*points[0][0]<.3:
            continue
        triangle=[body.data.vertices[i].co.copy() for i in face.vertices]
        normal=(triangle[1]-triangle[0]).cross(triangle[2]-triangle[0])
        if normal.length<1e-10:
            continue
        normal.normalize()
        if normal.dot(face.normal)<0:
            normal.negate()
        projected=[Vector((q[axes[0]],q[axes[1]])) for q in triangle]
        orientation=cross(projected[1]-projected[0],projected[2]-projected[0])
        if abs(orientation)<1e-10:
            continue
        sign=1 if orientation>0 else -1
        poly=list(outline)
        for i in range(3):
            if not poly:
                break
            a,b=projected[i],projected[(i+1)%3]
            result=[]
            previous=poly[-1]
            dp=cross(b-a,previous-a)*sign
            for current in poly:
                dc=cross(b-a,current-a)*sign
                if (dc>=0)!=(dp>=0):
                    result.append(previous+(current-previous)*(dp/(dp-dc)))
                if dc>=0:
                    result.append(current)
                previous,dp=current,dc
            poly=result
        if len(poly)<3 or abs(sum(cross(poly[i],poly[(i+1)%len(poly)]) for i in range(len(poly))))<1e-9:
            continue
        surface=[]
        for v in poly:
            q=Vector((0,0,0))
            q[axes[0]],q[axes[1]]=v
            q[missing]=(normal.dot(triangle[0])-sum(normal[k]*q[k] for k in axes))/normal[missing]
            surface.append(q)
        n=len(surface)
        vertices=[tuple(q+normal*.018) for q in surface]+[tuple(q+normal*.016) for q in surface]
        faces=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        panels.append(mesh(name,vertices,faces,glass))
    return panels

def build_glazing():
    glass=mat('Glass',(.045,.095,.135),.15)
    panels=[]
    # Subdivide at all longitudinal and transverse shell changes.
    for name,stations in [('Windscreen',[-.970,-.650,-.335]),
                          ('RearScreen',[.825,1.170,1.530])]:
        for a,b in zip(stations,stations[1:]):
            for fa,fb in [(-.92,-.60),(-.60,.60),(.60,.92)]:
                panels+=glazing_panel(name,[top(a,fa),top(a,fb),top(b,fb),top(b,fa)],glass)
    for s in (-1,1):
        for name,a,b,ta,tb in [
            ('FrontDoorWindow',-.945,-.650,.12,.91),
            ('FrontDoorWindow',-.650,-.300,.91,.94),
            ('FrontDoorWindow',-.300,.100,.94,.94),
            ('RearDoorWindow',.190,.770,.94,.94),
            ('RearDoorWindow',.770,1.115,.94,.65)]:
            panels+=glazing_panel(name,[side(s,a,.075),side(s,a,ta),side(s,b,tb),side(s,b,.075)],glass)
        panels+=glazing_panel('QuarterWindow',[
            side(s,1.170,.075),side(s,1.170,.61),side(s,1.490,.080)],glass)
    ob=join(panels,'Glazing')
    ob['panel_surface_offset_m']=[.016,.018]
    ob['glazing_facets']=len(panels)
    print('GLAZING',len(panels),'facets',len(bpy.context.scene.objects),'objects')

export_pak=h.export_pak
