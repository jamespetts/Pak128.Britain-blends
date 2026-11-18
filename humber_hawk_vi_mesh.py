"""Fixed Humber Hawk VI saloon mesh, from the three local reference photographs.

The estate photographs supply lamp and wing details, not the saloon roof profile.
Uses the established fixed-mesh primitive and Collada round-trip operations.
"""
import bpy
import bmesh
import math
import rover_p4_75_mesh as primitives
from mathutils import Vector

P = "HumberHawkVI"
primitives.P = P
material = primitives.material
mesh = primitives.mesh
normals = primitives.normals
join = primitives.join
loft = primitives.loft
box = primitives.box
disc = primitives.disc
export_check = primitives.export_check

# y, lower half-width, lower z, shoulder z, upper half-width, crown z.
CABIN = [
    (-.83,.785,1.025,1.075,.755,1.115),
    (-.48,.785,1.025,1.085,.690,1.550),
    (-.25,.785,1.025,1.085,.690,1.611),
    (.35,.785,1.025,1.085,.690,1.626),
    (.80,.785,1.025,1.085,.690,1.602),
    (1.04,.780,1.025,1.080,.710,1.480),
    (1.40,.765,1.025,1.070,.730,1.110),
]

def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=material("Paint",(.10,.19,.12))
    chrome=material("Chrome",(.67,.70,.72),.7)
    dark=material("Dark",(.016,.019,.022))
    rubber=material("Rubber",(.022,.024,.026))
    lamp=material("Lamp",(.87,.89,.78))
    tail=material("Tail",(.55,.025,.018))
    material("Glass",(.10,.19,.25))
    # hawk-a: long, near-level bonnet; tall roof with rounded corners;
    # the roof occupies about .36 of overall length in the perspective view.
    lower=loft("Body",[
        (-2.255,.70,.34,.77,.53,.965),
        (-2.12,.835,.29,.94,.59,1.045),
        (-1.78,.885,.285,1.025,.65,1.100),
        (-1.30,.889,.285,1.045,.69,1.120),
        (-.83,.858,.285,1.050,.75,1.125),
        (-.25,.842,.285,1.055,.76,1.125),
        (.55,.842,.285,1.055,.76,1.125),
        (1.13,.885,.285,1.065,.755,1.135),
        (1.54,.889,.295,1.040,.74,1.110),
        (1.97,.85,.32,.985,.68,1.060),
        (2.255,.765,.36,.87,.60,.980)],paint)
    cabin=loft("Cabin",CABIN,paint)
    # Four wheel centres are 2.794 m apart longitudinally.
    for i,(y,s) in enumerate((y,s) for y in (-1.397,1.397) for s in (-1,1)):
        cut=disc("ArchCut",(s*.902,y,.374),.405,.18,dark,(0,math.pi/2,0))
        bpy.context.view_layer.objects.active=lower
        mod=lower.modifiers.new("WheelArch",'BOOLEAN')
        mod.object=cut
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut,do_unlink=True)
        tyre=disc("Tyre",(s*.775,y,.374),.374,.21,rubber,(0,math.pi/2,0))
        rim=disc("Rim",(s*.881,y,.374),.255,.010,paint,(0,math.pi/2,0))
        cap=disc("Hub",(s*.884,y,.374),.177,.010,chrome,(0,math.pi/2,0))
        join([tyre,rim,cap],"Wheel"+str(i+1))
    parts=[lower,cabin]
    # Small rear-wing ridges, not tall later-American-style fins.
    for s in (-1,1):
        parts.append(mesh("Fin",[(s*.77,1.45,1.095),(s*.82,2.16,1.10),
            (s*.76,2.255,.93),(s*.87,2.13,.87),
            (s*.83,1.48,1.04)],[(0,1,2,3,4)],paint))
        # Chrome waist and two door handles make the four-door layout readable.
        parts.append(box("Waist",(s*.857,.20,.99),(.018,2.88,.025),chrome,.008))
        for y in (.13,.99):
            parts.append(box("Handle",(s*.803,y,1.075),(.028,.16,.028),chrome,.009))
    join(parts,"Body")
    bumpers=[]
    for y in (-2.274,2.274):
        bumpers.append(box("Bumper",(0,y,.43),(1.68,.10,.105),chrome,.035))
        for x in (-.49,.49):
            bumpers.append(box("Overrider",(x,y,.48),(.065,.10,.255),chrome,.020))
    join(bumpers,"Bumpers")
    heads=[]
    for x in (-.635,.635):
        heads.append(disc("HeadRim",(x,-2.220,.91),.157,.10,chrome,(math.pi/2,0,0)))
        heads.append(disc("HeadGlass",(x,-2.276,.91),.132,.014,lamp,(math.pi/2,0,0)))
    join(heads,"Headlamps")
    tails=[]
    for x in (-.735,.735):
        tails.append(box("TailRim",(x,2.246,.76),(.118,.048,.33),chrome,.035))
        tails.append(box("TailGlass",(x,2.275,.795),(.077,.016,.22),tail,.025))
        tails.append(box("TailLower",(x,2.275,.655),(.077,.016,.058),lamp,.015))
    join(tails,"Taillamps")
    # Tall centre grille and lower lateral grilles visible in hawk-a.
    grille=[box("GrilleRim",(0,-2.263,.79),(.45,.042,.58),chrome,.04),
            box("GrilleDark",(0,-2.289,.79),(.397,.014,.51),dark,.025)]
    for i in range(11):
        grille.append(box("VerticalBar",(-.173+i*.0346,-2.302,.79),(.014,.012,.47),chrome))
    for s in (-1,1):
        grille.append(box("LowerRim",(s*.46,-2.261,.605),(.40,.045,.17),chrome,.05))
        grille.append(box("LowerDark",(s*.46,-2.289,.605),(.34,.018,.118),dark,.03))
        for i in range(8):
            grille.append(box("LowerBar",(s*.46-.145+i*.0414,-2.303,.605),
                              (.012,.012,.11),chrome))
    join(grille,"Grille")
    join([box("FrontPlate",(0,-2.313,.39),(.43,.022,.13),dark,.01),
          box("RearPlate",(0,2.29,.65),(.40,.02,.15),dark,.01)],"Plates")
    bpy.context.scene.unit_settings.scale_length=1
    for o in bpy.context.scene.objects:
        normals(o)
    print("HUMBER_BASE",len(bpy.context.scene.objects))

def interp(y):
    for a,b in zip(CABIN,CABIN[1:]):
        if a[0]-.0001 <= y <= b[0]+.0001:
            t=(y-a[0])/(b[0]-a[0])
            return [a[i]+t*(b[i]-a[i]) for i in range(1,6)]
    raise ValueError(y)

def upper(y,x):
    w,b,sh,t,z=interp(y)
    f=abs(x)/t
    drop=.008*f/.78 if f<=.78 else .008+.037*(f-.78)/.22
    return z-drop

def side(y,z):
    w,b,sh,t,zt=interp(y)
    return w+(t-w)*(z-sh)/(zt-.045-sh)

def glazing():
    """All glass is separate face islands 10--20 mm outside its support."""
    glass=bpy.data.materials[P+"Glass"]
    chrome=bpy.data.materials[P+"Chrome"]
    panels=[]
    def panel(name,points):
        center=sum((Vector(p) for p in points),Vector())/len(points)
        inner=[center+(Vector(p)-center)*.96 for p in points]
        n=len(points)
        trim=mesh(name+"Trim",points+[tuple(p) for p in inner],
                  [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],chrome)
        pane=mesh(name,[tuple(p) for p in inner],[tuple(range(n))],glass)
        panels.extend([trim,pane])
    xs=[-1,-.975,-.80,0,.80,.975,1]
    def grid(name,ys,widths,offset):
        verts=[]
        for y,width in zip(ys,widths):
            for a in xs:
                x=a*width
                verts.append((x,y+offset[0],upper(y,x)+offset[1]))
        faces=[(j*7+i,j*7+i+1,(j+1)*7+i+1,(j+1)*7+i)
               for j in range(len(ys)-1) for i in range(6)]
        o=mesh(name,verts,faces,glass)
        o.data.materials.append(chrome)
        for j in range(len(ys)-1):
            for i in range(6):
                o.data.polygons[j*6+i].material_index=int(j in (0,len(ys)-2) or i in (0,5))
        panels.append(o)
    grid("Windscreen",[-.792,-.785,-.532,-.525],[.666,.665,.616,.615],(-.012,.009))
    for s in (-1,1):
        def points(yzs):
            return [(s*(side(y,z)+.015),y,z) for y,z in yzs]
        panel("FrontSide",points([(-.686,1.145),(-.430,1.485),
                                  (.205,1.505),(.205,1.145)]))
        panel("RearSide",points([(.285,1.145),(.285,1.505),
                                 (.775,1.490),(1.005,1.365),(1.17,1.145)]))
        # Separate corner panels extend the rear screen around the C-pillars.
        panel("RearCorner",points([(1.10,1.36),(1.28,1.16),
                                   (1.20,1.15),(1.035,1.37)]))
    grid("RearWindow",[1.078,1.085,1.316,1.323],[.60,.602,.657,.659],(.011,.010))
    o=join(panels,"Glazing")
    normals(o)
    # Surface support changes across cabin stations. Tessellate the panels
    # before projection so that their interiors remain outside the body too.
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
    bm.to_mesh(o.data)
    bm.free()
    from mathutils.bvhtree import BVHTree
    body=bpy.data.objects[P+"Body"]
    tree=BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
                             [list(p.vertices) for p in body.data.polygons])
    inv=o.matrix_world.inverted()
    for v in o.data.vertices:
        q=o.matrix_world @ v.co
        near,n,idx,d=tree.find_nearest(q)
        v.co=inv @ (near+n*.017)
    o.data.update()
    distances=[]
    for v in o.data.vertices:
        q=o.matrix_world @ v.co
        near,n,idx,d=tree.find_nearest(q)
        distances.append((q-near).dot(n))
    print("HUMBER_GLAZING_CLEARANCE",min(distances),max(distances))
