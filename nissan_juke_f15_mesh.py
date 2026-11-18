"""Independent pre-facelift F15 shell, measured against the four local photographs.

Metres calibration supplied in the brief: Wikipedia F15 4.135/1.765/1.565,
wheelbase 2.530. Image 1 is oblique, not an orthographic dimension drawing.
"""
import os
import math
import json
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'NissanJukeF15'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-juke-f15.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-juke-f15')
BODY = [(-2.0475,.655,.880),(-1.99,.755,.955),(-1.80,.825,1.015),
        (-1.45,.870,1.040),(-1.2175,.8825,1.055),(-.98,.866,1.065),
        (-.50,.854,1.070),(0,.855,1.090),(.65,.872,1.125),
        (1.05,.8825,1.160),(1.3125,.8825,1.175),(1.65,.856,1.155),
        (1.88,.805,1.105),(2.0475,.708,.990)]
ROOF = [(-1.03,1.080,.790),(-.85,1.245,.750),(-.59,1.465,.694),
        (-.40,1.525,.678),(-.13,1.540,.676),(.32,1.532,.675),
        (.72,1.509,.672),(.99,1.475,.675),(1.21,1.400,.696),
        (1.51,1.235,.747),(1.82,1.100,.770)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])

def panel(n,p,m,normal,proud=.015,depth=.030):
    configure()
    return h.panel(n,p,m,normal,proud,depth)

def tube(n,p,r,m):
    configure()
    return h.tube(n,p,r,m)

def interp(st,y,k):
    return h.interp(st,y,k)

def build_shell():
    configure()
    scene=bpy.data.scenes.get(P+'StageA')
    if scene is None:
        scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for ob in list(scene.objects):
        if ob.name.startswith(P+'_'):
            bpy.data.objects.remove(ob,do_unlink=True)
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral modelling placeholder, not a selected production colourway.
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.025,.025,.025)),
                     ('Chrome',(.64,.64,.64)),('Hub',(.42,.42,.42)),
                     ('Lamp',(.88,.88,.85)),('Tail',(.65,.008,.018)),
                     ('Plate',(.88,.88,.83)),('RearPlate',(.86,.64,.02))]:
        cb.material(P+name,(*rgb,1),roughness=.7)
    axles=(-1.2175,1.3125)
    ys=sorted(set([r[0] for r in BODY]+[cy+.359*math.cos(i*math.pi/32)
                  for cy in axles for i in range(33)]))
    verts=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.235
        for cy in axles:
            d=abs(y-cy)
            if d<.359:
                under=max(under,.333+math.sqrt(max(0,.359**2-d*d)))
        verts.extend([(-w*.965,y,under),(-w,y,max(under+.012,.43)),
                      (-w*.998,y,max(under+.03,z-.18)),(-w*.946,y,z),
                      (-w*.52,y,z+.018),(0,y,z+.025),(w*.52,y,z+.018),
                      (w*.946,y,z),(w*.998,y,max(under+.03,z-.18)),
                      (w,y,max(under+.012,.43)),(w*.965,y,under)])
    faces=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        faces.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    body=mesh('Hull',verts,faces,paint)
    mod=body.modifiers.new('Rounded pressed body panels','SUBSURF')
    mod.levels=2
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.modifier_apply(modifier=mod.name)
    # Restore body-only width after rounding; axle and roof dimensions unchanged.
    xmax=max(abs(v.co.x) for v in body.data.vertices)
    for v in body.data.vertices:
        v.co.x*=.8825/xmax
    for f in body.data.polygons:
        f.use_smooth=True
    verts=[]
    for y,z,w in ROOF:
        base=interp(BODY,y,2)-.035
        verts.extend([(-.807,y,base),(-w,y,z),(0,y,z+.025),(w,y,z),(.807,y,base)])
    faces=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    mesh('CabinClosedRoof',verts,faces,paint)
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',axles[0]),('R',axles[1])]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.8375,cy,.333,.333,.215,
                           [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
    save()

def side(y,z,sg):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    base=interp(BODY,y,2)-.035
    t=(z-base)/(top-base)
    return (sg*(.807*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.983,-.455,(0,-.72,.69)),
                             ('RearScreen',1.065,1.725,(0,.65,.76))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        verts=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                verts.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(verts)
        verts += [tuple(Vector(p)-n*.030) for p in verts]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.93,1.105),(-.79,1.242),(-.55,1.440),
                               (-.37,1.486),(-.13,1.497),(.12,1.490),(.12,1.112)]),
            ('RearDoorGlass',[(.20,1.116),(.20,1.484),(.32,1.490),(.70,1.468),
                              (.94,1.434),(1.02,1.373),(.99,1.164)]),
            ('QuarterGlass',[(1.045,1.190),(1.075,1.368),(1.17,1.352),
                             (1.23,1.316),(1.18,1.245)])]:
            panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.30))
    save()

def support_tree():
    verts=[]; faces=[]
    for stem in ['Hull','CabinClosedRoof']:
        o=bpy.data.objects[P+'_'+stem]; off=len(verts)
        verts.extend(v.co.copy() for v in o.data.vertices)
        faces.extend(tuple(off+i for i in f.vertices) for f in o.data.polygons)
    return BVHTree.FromPolygons(verts,faces)

def projected(n,coords,m,axis,sg,proud=.012):
    """Subdivided closed applique fitted to actual support, including corners."""
    pts=[(a,sg*2.05,b) if axis==1 else (a,b,2) for a,b in coords]
    normal=(0,sg,0) if axis==1 else (0,0,1)
    o=panel(n,pts,m,normal,0,.025)
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
    bm.to_mesh(o.data);bm.free()
    tree=support_tree()
    for v in o.data.vertices:
        origin=v.co.copy(); origin[axis]=sg*4 if axis==1 else 4
        direction=Vector((0,-sg,0) if axis==1 else (0,0,-1))
        loc,no,idx,dist=tree.ray_cast(origin,direction)
        if loc is None:
            raise RuntimeError('Unsupported defining detail '+n+str(tuple(v.co)))
        dep=(v.co[axis]-sg*2.05)*sg if axis==1 else v.co.z-2
        v.co=loc+no*(proud+dep)
    return o

def details():
    paint,dark,chrome,hub,lamp,red,white,yellow=[bpy.data.materials[P+n] for n in
                       ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',-1.2175),('R',1.3125)]:
            pts=[]
            for i in range(25):
                th=math.pi*i/24
                y=cy+.370*math.cos(th); z=.333+.370*math.sin(th)
                w=interp(BODY,y,1)
                pts.append((sg*min(.870,w-.009),y,z))
            tube('ArchTrim_'+ax+tag,pts,.0125,dark)
        tube('Sill_'+tag,[(sg*.851,-.84,.258),(sg*.854,.1,.252),(sg*.862,.94,.270)],.032,dark)
        box('FrontHandle_'+tag,(sg*.856,.025,.985),(.033,.165,.036),chrome)
        panel('RearHandle_'+tag,[side(y,z,sg) for y,z in [(1.075,1.210),(1.095,1.348),
              (1.145,1.350),(1.125,1.220)]],dark,(sg,0,.3),.018,.040)
        box('MirrorStem_'+tag,(sg*.805,-.82,1.10),(.12,.13,.065),dark)
        ob=box('Mirror_'+tag,(sg*.914,-.83,1.17),(.18,.22,.145),paint)
        mod=ob.modifiers.new('Mirror rounded edges','BEVEL');mod.width=.045;mod.segments=3
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        # Main round lamp sits below the grille; raised marker follows the bonnet.
        ring=[(sg*.590+.125*math.cos(i*math.tau/24),.765+.125*math.sin(i*math.tau/24)) for i in range(24)]
        projected('Headlamp_'+tag,ring,lamp,1,-1,.018)
        projected('UpperLamp_'+tag,[(sg*x,y) for x,y in
                  [(.57,-1.91),(.76,-1.81),(.76,-1.40),(.68,-1.49)]],lamp,2,1,.017)
        # Hook-shaped rear cluster, kept on the curved rear support.
        projected('Taillamp_'+tag,[(sg*x,z) for x,z in
                  [(.585,1.350),(.650,1.285),(.755,1.180),(.765,1.075),
                   (.535,1.075),(.510,1.145),(.650,1.195),(.565,1.300)]],red,1,1,.018)
        projected('Foglamp_'+tag,[(sg*.50+.045*math.cos(i*math.tau/16),.390+.045*math.sin(i*math.tau/16)) for i in range(16)],lamp,1,-1,.025)
        for j,y in enumerate([.18,1.06]):
            tube('DoorSeam_'+tag+str(j),[(sg*(interp(BODY,y,1)+.004),y,z) for z in [.98,.70,.30]],.0025,dark)
    projected('Grille',[(-.70,.990),(.70,.990),(.64,.900),(.33,.835),(-.33,.835),(-.64,.900)],dark,1,-1,.017)
    # Nissan's chrome U is small but visible between the round main lamps.
    ob=tube('GrilleChrome',[(-.19,-2.06,.985),(-.14,-2.06,.850),(.14,-2.06,.850),(.19,-2.06,.985)],.014,chrome)
    tree=support_tree()
    for v in ob.data.vertices:
        loc,no,idx,dist=tree.ray_cast(Vector((v.co.x,-4,v.co.z)),Vector((0,1,0)))
        if loc is not None: v.co.y=loc.y-.034
    for end,sg in [('F',-1),('R',1)]:
        # Rounded bumper strips overlap the body, do not create squared extensions.
        verts=[]
        for y,w in [(1.85,.81),(1.99,.75),(2.0575,.66)]:
            verts.extend([(-w*.95,sg*y,.255),(-w,sg*y,.33),(-w,sg*y,.48),
                          (-w*.97,sg*y,.53),(w*.97,sg*y,.53),(w,sg*y,.48),
                          (w,sg*y,.33),(w*.95,sg*y,.255)])
        faces=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            faces.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        mesh('Bumper_'+end,verts,faces,dark)
        projected('Plate_'+end,[(-.255,.54 if sg<0 else .78),(.255,.54 if sg<0 else .78),
                    (.255,.65 if sg<0 else .89),(-.255,.65 if sg<0 else .89)],white if sg<0 else yellow,1,sg,.025)
    projected('LowerIntake',[(-.40,.31),(.40,.31),(.48,.47),(-.48,.47)],dark,1,-1,.030)
    tree=support_tree()
    for ob in bpy.context.scene.objects:
        stem=ob.name[len(P)+1:]
        if not stem.startswith(('Sill_','DoorSeam_','FrontHandle_')):
            continue
        sg=1 if '_L' in stem else -1
        for v in ob.data.vertices:
            if stem.startswith('Sill_'):
                old=interp([(-.84,.851),(.1,.854),(.94,.862)],v.co.y,1)
                depth=sg*v.co.x-old
                v.co.z+=.070
            elif stem.startswith('FrontHandle_'):
                depth=sg*v.co.x-.856
            else:
                depth=sg*v.co.x-(interp(BODY,v.co.y,1)+.004)
            loc,no,idx,dist=tree.ray_cast(Vector((sg*4,v.co.y,v.co.z)),Vector((-sg,0,0)))
            if loc is not None:
                v.co.x=loc.x+sg*(.008+depth)
    # Fit total length only, preserving calibrated axle locations.
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for sg in [-1,1]:
        end=max(sg*v.co.y for o in objs for v in o.data.vertices)
        for o in objs:
            for v in o.data.vertices:
                a=sg*v.co.y
                if a>1.80: v.co.y=sg*(1.80+(a-1.80)*(.2675)/(end-1.80))
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.1,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)
