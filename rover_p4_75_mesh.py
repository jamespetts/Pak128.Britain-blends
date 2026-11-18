"""Fixed low-poly Rover P4 75 geometry, measured from the supplied photographs."""
import bpy
import bmesh
import math
from mathutils import Vector

P = "RoverP475"

def material(suffix, rgb, metallic=0):
    name = P + suffix
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    n = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    n.inputs["Base Color"].default_value = (*rgb, 1)
    n.inputs["Metallic"].default_value = metallic
    n.inputs["Roughness"].default_value = .32
    m.diffuse_color = (*rgb, 1)
    return m

def mesh(name, vertices, faces, mat):
    d = bpy.data.meshes.new(P + name)
    d.from_pydata(vertices, [], faces)
    d.update()
    o = bpy.data.objects.new(P + name, d)
    bpy.context.collection.objects.link(o)
    d.materials.append(mat)
    return o

def normals(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()

def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    o = obs[0]
    o.name = P + name
    return o

def loft(name, stations, mat):
    # Stations are y, bottom half-width, bottom z, shoulder z, top half-width, top z.
    verts = []
    for y, w, b, shoulder, t, z in stations:
        verts.extend([(-w,y,b),(w,y,b),(w,y,shoulder),(t,y,z-.045),
                      (.78*t,y,z-.008),(0,y,z),(-.78*t,y,z-.008),
                      (-t,y,z-.045),(-w,y,shoulder)])
    n = 9
    faces = [tuple(range(n-1,-1,-1))]
    for j in range(len(stations)-1):
        for i in range(n):
            faces.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    faces.append(tuple(range((len(stations)-1)*n,len(stations)*n)))
    o = mesh(name,verts,faces,mat)
    normals(o)
    return o

def box(name, loc, size, mat, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object
    o.name=P+name
    o.dimensions=size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        mod=o.modifiers.new("RoundedEdges",'BEVEL')
        mod.width=bevel
        mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return o

def disc(name, loc, radius, depth, mat, axis):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=depth,
        location=loc, rotation=axis)
    o=bpy.context.object
    o.name=P+name
    o.data.materials.append(mat)
    return o

def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=material("Paint",(.10,.19,.12))
    chrome=material("Chrome",(.65,.69,.70),.7)
    dark=material("Dark",(.018,.022,.023))
    rubber=material("Rubber",(.025,.027,.029))
    lamp=material("Lamp",(.83,.88,.82))
    tail=material("Tail",(.48,.018,.016))
    badge=material("Badge",(.55,.025,.018))
    material("Glass",(.095,.16,.20))
    # Photo proportions: bonnet about 0.32 length; roof about 0.40;
    # glazing begins behind the front axle, rear window is short and upright.
    lower=loft("Body",[
        (-2.16,.64,.31,.75,.47,.91),
        (-2.04,.77,.28,.86,.55,.99),
        (-1.70,.827,.27,.97,.57,1.07),
        (-1.30,.832,.27,1.00,.60,1.10),
        (-.80,.81,.27,1.02,.69,1.105),
        (-.40,.79,.27,1.02,.70,1.10),
        (.60,.79,.27,1.02,.70,1.10),
        (1.18,.832,.27,1.015,.67,1.075),
        (1.53,.832,.28,.96,.63,1.04),
        (1.88,.79,.30,.86,.58,.95),
        (2.16,.64,.34,.64,.45,.75)],paint)
    cabin=loft("Cabin",[
        (-.80,.74,1.00,1.035,.72,1.09),
        (-.48,.74,1.00,1.06,.65,1.50),
        (-.25,.74,1.00,1.06,.65,1.58),
        (.25,.74,1.00,1.06,.65,1.60),
        (.72,.74,1.00,1.06,.65,1.565),
        (1.02,.74,1.00,1.055,.67,1.43),
        (1.32,.73,1.00,1.045,.70,1.075)],paint)
    body=lower
    # Wheelbase is 2.819 m. Tyre centres sit inside the wing envelope.
    for y in (-1.4095,1.4095):
        for s in (-1,1):
            cut=disc("Cut",(s*.79,y,.365),.405,.28,dark,(0,math.pi/2,0))
            bpy.context.view_layer.objects.active=body
            mod=body.modifiers.new("WheelArch",'BOOLEAN')
            mod.object=cut
            bpy.ops.object.modifier_apply(modifier=mod.name)
            bpy.data.objects.remove(cut,do_unlink=True)
            tyre=disc("Tyre",(s*.727,y,.365),.365,.19,rubber,(0,math.pi/2,0))
            rim=disc("Rim",(s*.825,y,.365),.245,.01,paint,(0,math.pi/2,0))
            cap=disc("Hub",(s*.832,y,.365),.155,.012,chrome,(0,math.pi/2,0))
            join([tyre,rim,cap],"Wheel"+str(len([o for o in bpy.context.scene.objects if o.name.startswith(P+"Wheel")])+1))
    body=join([lower,cabin],"Body")
    bumpers=[]
    for y in (-2.183,2.183):
        bumpers.append(box("Bumper",(0,y,.42),(1.56,.10,.105),chrome,.042))
        for x in (-.47,.47):
            bumpers.append(box("Overrider",(x,y,.46),(.055,.13,.29),chrome,.02))
    join(bumpers,"Bumpers")
    heads=[]
    for x in (-.604,.604):
        heads.append(disc("HeadRim",(x,-2.115,.833),.155,.075,chrome,(math.pi/2,0,0)))
        heads.append(disc("HeadGlass",(x,-2.157,.833),.132,.012,lamp,(math.pi/2,0,0)))
    join(heads,"Headlamps")
    tails=[]
    for x in (-.55,.55):
        tails.append(box("TailRim",(x,2.115,.655),(.22,.05,.10),chrome,.025))
        tails.append(box("TailGlass",(x,2.145,.655),(.177,.015,.061),tail,.018))
    join(tails,"Taillamps")
    grille=[box("GrilleFrame",(0,-2.17,.752),(.78,.045,.53),chrome,.055),
            box("GrilleDark",(0,-2.198,.752),(.718,.015,.464),dark,.035)]
    for i in range(19):
        grille.append(box("GrilleSlat",(-.324+i*.036,-2.211,.75),(.012,.012,.423),chrome))
    grille.append(disc("CyclopsRim",(0,-2.225,.68),.12,.045,chrome,(math.pi/2,0,0)))
    grille.append(disc("CyclopsGlass",(0,-2.242,.68),.099,.012,lamp,(math.pi/2,0,0)))
    grille.append(mesh("Shield",[(-.047,-2.225,.985),(.047,-2.225,.985),(0,-2.23,.875)],[(0,1,2)],badge))
    join(grille,"Grille")
    join([box("FrontPlate",(0,-2.239,.40),(.43,.015,.145),dark,.01),
          box("RearPlate",(0,2.175,.62),(.30,.018,.22),dark,.015)],"Plates")
    bpy.context.scene.unit_settings.scale_length=1
    for o in bpy.context.scene.objects:
        if o.type=='MESH':
            normals(o)
    print("ROVER_BASE",len(bpy.context.scene.objects))

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    chrome=bpy.data.materials[P+"Chrome"]
    panels=[]
    def panel(name, points):
        # Each pane is an independent mesh island, 15 mm outside its supporting surface.
        center=sum((Vector(v) for v in points),Vector())/len(points)
        inner=[center+(Vector(p)-center)*.962 for p in points]
        n=len(points)
        verts=[tuple(p) for p in points]+[tuple(p) for p in inner]
        trim=mesh(name+"Trim",verts,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],chrome)
        pane=mesh(name,[tuple(p) for p in inner],[tuple(range(n))],glass)
        panels.extend([trim,pane])
    # Windscreen follows the bonnet-to-roof loft, offset towards -Y by .015 m.
    def roof(y,x):
        t=(y+.80)/.32
        w=.72+(.65-.72)*t
        z=1.09+.41*t
        a=abs(x)/w
        drop=.008*a/.78 if a<=.78 else .008+.037*(a-.78)/.22
        return z-drop
    # A surface grid, rather than a nonplanar ngon, prevents triangles cutting
    # behind the curved supporting roof surface.
    xs=[-1,-.977,-.83,0,.83,.977,1]
    ys=[-.75,-.744,-.521,-.515]
    verts=[]
    for y in ys:
        width=.62+(y+.75)/.235*(.585-.62)
        for a in xs:
            x=a*width
            verts.append((x,y-.012,roof(y,x)+.009))
    faces=[]
    for j in range(3):
        for i in range(6):
            faces.append((j*7+i,j*7+i+1,(j+1)*7+i+1,(j+1)*7+i))
    wind=mesh("Windscreen",verts,faces,glass)
    wind.data.materials.append(chrome)
    for j in range(3):
        for i in range(6):
            wind.data.polygons[j*6+i].material_index=int(j in (0,2) or i in (0,5))
    panels.append(wind)
    for s in (-1,1):
        def sx(y,z):
            stations=[(-.80,.74,1.035,.72,1.09),(-.48,.74,1.06,.65,1.50),
                      (-.25,.74,1.06,.65,1.58),(.25,.74,1.06,.65,1.60),
                      (.72,.74,1.06,.65,1.565),(1.02,.74,1.055,.67,1.43),
                      (1.32,.73,1.045,.70,1.075)]
            for a,b in zip(stations,stations[1:]):
                if a[0]<=y<=b[0]:
                    t=(y-a[0])/(b[0]-a[0])
                    w,sh,top,zt=[a[i]+t*(b[i]-a[i]) for i in range(1,5)]
                    return s*(w+(top-w)*(z-sh)/(zt-.045-sh)+.015)
        # Two separate doors, wide B pillar retained in body paint.
        panel("FrontSide",[(sx(-.665,1.105),-.665,1.105),(sx(-.419,1.45),-.419,1.45),
                          (sx(.14,1.50),.14,1.50),(sx(.14,1.105),.14,1.105)])
        panel("RearSide",[(sx(.225,1.105),.225,1.105),(sx(.225,1.50),.225,1.50),
                         (sx(.69,1.47),.69,1.47),(sx(.955,1.36),.955,1.36),
                         (sx(1.095,1.105),1.095,1.105)])
    # Rear glazing uses the same surface-grid construction and a 15 mm
    # outward normal offset; no pane is embedded in its support.
    verts=[]
    ys=[1.075,1.081,1.239,1.245]
    for y in ys:
        t=(y-1.02)/.30
        w=.67+.03*t
        z=1.43-.355*t
        width=.47+(y-1.075)/.17*.03
        for a in xs:
            x=a*width
            frac=abs(x)/w
            drop=.008*frac/.78
            verts.append((x,y+.0115,z-drop+.0097))
    rear=mesh("RearWindow",verts,faces,glass)
    rear.data.materials.append(chrome)
    for j in range(3):
        for i in range(6):
            rear.data.polygons[j*6+i].material_index=int(j in (0,2) or i in (0,5))
    panels.append(rear)
    o=join(panels,"Glazing")
    normals(o)
    # Contracting the side-pane outlines can change their surface clearance
    # at loft transitions. Keep every glass vertex within the 10--20 mm band.
    from mathutils.bvhtree import BVHTree
    body=bpy.data.objects[P+"Body"]
    tree=BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
        [list(p.vertices) for p in body.data.polygons])
    ids={i for p in o.data.polygons if o.data.materials[p.material_index]==glass for i in p.vertices}
    inv=o.matrix_world.inverted()
    for i in ids:
        q=o.matrix_world @ o.data.vertices[i].co
        near,n,idx,d=tree.find_nearest(q)
        signed=(q-near).dot(n)
        if signed<.011 or signed>.019:
            o.data.vertices[i].co=inv @ (near+n*.015)
    o.data.update()
    print("ROVER_GLAZING",len(bpy.context.scene.objects))

def export_check(filepath):
    """Export scaled copies; re-import into a temporary scene, then restore master."""
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    import json
    source=bpy.context.scene
    originals=[o for o in source.objects if o.type=='MESH' and o.name.startswith(P)]
    temp=bpy.data.scenes.new(P+"ExportCheck")
    bpy.context.window.scene=temp
    scale=Matrix.Diagonal((.70942,.56754,.70942,1))
    copies=[]
    for o in originals:
        n=bpy.data.objects.new(o.name+"Export",o.data.copy())
        temp.collection.objects.link(n)
        n.data.transform(scale @ o.matrix_world)
        n.select_set(True)
        copies.append(n)
    bpy.context.view_layer.objects.active=copies[0]
    bpy.context.view_layer.update()
    bpy.ops.wm.collada_export(filepath=str(filepath),check_existing=False,selected=True)
    for o in copies:
        data=o.data
        bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.meshes.remove(data)
    bpy.ops.wm.collada_import(filepath=str(filepath))
    bpy.context.view_layer.update()
    imported=[o for o in temp.objects if o.type=='MESH']
    points=[o.matrix_world @ Vector(c) for o in imported for c in o.bound_box]
    lo=[min(p[i] for p in points) for i in range(3)]
    hi=[max(p[i] for p in points) for i in range(3)]
    def tree(o):
        return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices],
            [list(p.vertices) for p in o.data.polygons],all_triangles=False)
    body=next(o for o in imported if "Body" in o.name)
    bt=tree(body)
    wheels={o.name:len(bt.overlap(tree(o))) for o in imported if "Wheel" in o.name}
    result={"objects":len(imported),"bbox":[round(hi[i]-lo[i],6) for i in range(3)],
            "lo":lo,"hi":hi,"wheel_body_triangle_overlaps":wheels}
    for o in list(temp.objects):
        data=o.data if o.type=='MESH' else None
        bpy.data.objects.remove(o,do_unlink=True)
        if data:
            bpy.data.meshes.remove(data)
    bpy.context.window.scene=source
    bpy.data.scenes.remove(temp)
    print("ROVER_ROUNDTRIP",json.dumps(result))
    return result
