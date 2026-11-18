"""Independent F16 shell from local photographs 1-3; photograph 4 is interior.

Calibration supplied by brief: Wikipedia F16 4.210/1.800/1.595 m,
wheelbase 2.636 m. Neutral paint is a modelling placeholder, not a colourway.
"""
import os
import math
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import car_builder as cb
import rover_400_hhr_mesh as h

P='NissanJukeF16'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','nissan-juke-f16.blend')
REF=os.path.join(ROOT,'citycars','references','nissan-juke-f16')
AXLES=(-1.285,1.351)
BODY=[(-2.085,.695,.965),(-2.02,.790,1.025),(-1.82,.866,1.055),
      (-1.50,.894,1.070),(-1.285,.900,1.080),(-.93,.879,1.095),
      (-.45,.870,1.100),(.20,.874,1.105),(.80,.894,1.155),
      (1.351,.900,1.200),(1.72,.870,1.200),(1.98,.809,1.165),
      (2.085,.746,1.110)]
ROOF=[(-1.04,1.105,.807),(-.82,1.280,.760),(-.55,1.493,.709),
      (-.36,1.558,.697),(-.10,1.570,.692),(.40,1.565,.690),
      (.85,1.535,.691),(1.14,1.495,.703),(1.35,1.397,.730),
      (1.60,1.250,.775),(1.85,1.170,.790)]

def configure():
    h.P=P; h.MASTER=MASTER; h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

def panel(n,p,m,normal,proud=.015,depth=.030):
    configure()
    return h.panel(n,p,m,normal,proud,depth)

def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])

def tube(n,p,r,m):
    configure()
    return h.tube(n,p,r,m)

def interp(st,y,k):
    return h.interp(st,y,k)

def build_shell():
    configure()
    scene=bpy.data.scenes.get(P+'StageA') or bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for o in list(scene.objects):
        if o.name.startswith(P+'_'): bpy.data.objects.remove(o,do_unlink=True)
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    for name,rgb in [('Paint',(.5,.5,.5)),('Glass',(0,0,0)),
                     ('Rubber',(.025,.025,.025)),('Chrome',(.64,.64,.64)),
                     ('Hub',(.43,.43,.43)),('Lamp',(.9,.9,.86)),
                     ('Tail',(.65,.008,.018)),('Plate',(.88,.88,.83)),
                     ('RearPlate',(.86,.64,.02))]:
        cb.material(P+name,(*rgb,1),roughness=.7)
    paint=bpy.data.materials[P+'Paint']
    ys=sorted(set([r[0] for r in BODY]+[cy+.365*math.cos(i*math.pi/32)
                  for cy in AXLES for i in range(33)]))
    verts=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.245
        for cy in AXLES:
            d=abs(y-cy)
            if d<.365: under=max(under,.342+math.sqrt(max(0,.365**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(under+.012,.44)),
                      (-w*.998,y,max(under+.03,z-.18)),(-w*.947,y,z),
                      (-w*.52,y,z+.018),(0,y,z+.025),(w*.52,y,z+.018),
                      (w*.947,y,z),(w*.998,y,max(under+.03,z-.18)),
                      (w,y,max(under+.012,.44)),(w*.97,y,under)])
    faces=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        faces.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    body=mesh('Hull',verts,faces,paint)
    kind=next(i.identifier for i in bpy.types.Modifier.bl_rna.properties['type'].enum_items if i.identifier=='SUBSURF')
    mod=body.modifiers.new('Rounded panels',kind); mod.levels=2
    bpy.context.view_layer.objects.active=body
    bpy.ops.object.modifier_apply(modifier=mod.name)
    xmax=max(abs(v.co.x) for v in body.data.vertices)
    for v in body.data.vertices: v.co.x*=.900/xmax
    for f in body.data.polygons: f.use_smooth=True
    verts=[]
    for y,z,w in ROOF:
        base=interp(BODY,y,2)-.035
        verts.extend([(-.821,y,base),(-w,y,z),(0,y,z+.025),(w,y,z),(.821,y,base)])
    faces=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    mesh('CabinClosedRoof',verts,faces,paint)
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in zip(['F','R'],AXLES):
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.855,cy,.342,.342,.215,
                           [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
    save()

def side(y,z,sg):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    base=interp(BODY,y,2)-.035
    t=(z-base)/(top-base)
    return (sg*(.821*(1-t)+w*t),y,z)

def glazing():
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.992,-.415,(0,-.72,.69)),
                             ('RearScreen',1.245,1.790,(0,.70,.71))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized(); verts=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                verts.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(verts); verts += [tuple(Vector(p)-n*.030) for p in verts]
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
            ('FrontDoorGlass',[(-.94,1.135),(-.77,1.284),(-.51,1.475),
                               (-.32,1.518),(-.10,1.530),(.15,1.525),(.15,1.135)]),
            ('RearDoorGlass',[(.235,1.140),(.235,1.525),(.40,1.525),(.82,1.495),
                              (1.08,1.458),(1.20,1.395),(1.16,1.225),(.83,1.165)]),
            ('QuarterGlass',[(1.205,1.235),(1.250,1.385),(1.30,1.363),(1.38,1.310),(1.34,1.270)])]:
            panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.30))
    save()

def tree():
    vs=[]; fs=[]
    for stem in ['Hull','CabinClosedRoof']:
        o=bpy.data.objects[P+'_'+stem]; k=len(vs)
        vs.extend(v.co.copy() for v in o.data.vertices)
        fs.extend(tuple(k+i for i in f.vertices) for f in o.data.polygons)
    return BVHTree.FromPolygons(vs,fs)

def projected(n,coords,m,axis,sg,proud=.015):
    pts=[(a,sg*2.08,b) if axis==1 else (a,b,2) for a,b in coords]
    o=panel(n,pts,m,(0,sg,0) if axis==1 else (0,0,1),0,.030)
    bm=bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
    bm.to_mesh(o.data); bm.free(); support=tree()
    for v in o.data.vertices:
        origin=v.co.copy(); origin[axis]=sg*4 if axis==1 else 4
        loc,no,idx,dist=support.ray_cast(origin,Vector((0,-sg,0) if axis==1 else (0,0,-1)))
        if loc is None: raise RuntimeError('Unsupported detail '+n)
        dep=(v.co[axis]-sg*2.08)*sg if axis==1 else v.co.z-2
        v.co=loc+no*(proud+dep)
    return o

def details():
    paint,dark,chrome,lamp,red,white,yellow=[bpy.data.materials[P+n] for n in
                       ['Paint','Rubber','Chrome','Lamp','Tail','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in zip(['F','R'],AXLES):
            pts=[(sg*(interp(BODY,cy+.372*math.cos(i*math.pi/24),1)-.010),
                  cy+.372*math.cos(i*math.pi/24),.342+.372*math.sin(i*math.pi/24)) for i in range(25)]
            tube('ArchTrim_'+ax+tag,pts,.015,dark)
        tube('Sill_'+tag,[(sg*.871,-.87,.305),(sg*.874,.20,.300),(sg*.888,.94,.315)],.035,dark)
        box('FrontHandle_'+tag,(sg*.863,.03,1.015),(.035,.170,.035),paint)
        panel('RearHandle_'+tag,[side(y,z,sg) for y,z in [(1.24,1.26),(1.27,1.375),
              (1.32,1.35),(1.30,1.27)]],dark,(sg,0,.3),.018,.040)
        box('MirrorStem_'+tag,(sg*.815,-.83,1.14),(.12,.13,.065),dark)
        ob=box('Mirror_'+tag,(sg*.920,-.85,1.22),(.18,.23,.145),dark)
        kind=next(i.identifier for i in bpy.types.Modifier.bl_rna.properties['type'].enum_items if i.identifier=='BEVEL')
        mod=ob.modifiers.new('Mirror edges',kind);mod.width=.04;mod.segments=3
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
        projected('Headlamp_'+tag,[(sg*.602+.133*math.cos(i*math.tau/24),
                  .815+.128*math.sin(i*math.tau/24)) for i in range(24)],lamp,1,-1,.018)
        projected('UpperLamp_'+tag,[(sg*x,y) for x,y in
                  [(.39,-2.02),(.77,-1.92),(.80,-1.80),(.73,-1.84),(.44,-1.97)]],lamp,2,1,.017)
        projected('Taillamp_'+tag,[(sg*x,z) for x,z in
                  [(.39,1.130),(.72,1.145),(.735,1.060),(.64,1.005),(.40,1.025)]],red,1,1,.018)
        for j,y in enumerate([.20,1.15]):
            tube('DoorSeam_'+tag+str(j),[(sg*(interp(BODY,y,1)-.008),y,z)
                 for z in [1.07,.72,.33]],.0025,dark)
    projected('Grille',[(-.63,1.035),(.63,1.035),(.47,.685),(-.47,.685)],dark,1,-1,.022)
    ob=tube('GrilleChrome',[(-.57,-2.08,1.02),(-.34,-2.08,.72),(.34,-2.08,.72),(.57,-2.08,1.02)],.022,chrome)
    support=tree()
    for v in ob.data.vertices:
        loc,no,idx,dist=support.ray_cast(Vector((v.co.x,-4,v.co.z)),Vector((0,1,0)))
        if loc is not None: v.co.y=loc.y-.045
    for end,sg in [('F',-1),('R',1)]:
        verts=[]
        for y,w in [(1.86,.835),(2.02,.780),(2.090,.708)]:
            verts.extend([(-w*.95,sg*y,.265),(-w,sg*y,.34),(-w,sg*y,.47),
                          (-w*.96,sg*y,.515),(w*.96,sg*y,.515),(w,sg*y,.47),
                          (w,sg*y,.34),(w*.95,sg*y,.265)])
        faces=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            faces.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        mesh('Bumper_'+end,verts,faces,dark)
        z=.565 if sg<0 else .885
        projected('Plate_'+end,[(-.255,z),(.255,z),(.255,z+.11),(-.255,z+.11)],
                  white if sg<0 else yellow,1,sg,.025)
    projected('LowerIntake',[(-.55,.32),(.55,.32),(.65,.47),(-.65,.47)],dark,1,-1,.035)
    # Small roof-edge overhang visible in photographs 1 and 3, not an added block.
    verts=[]
    for y,z,w in [(1.10,1.501,.706),(1.36,1.480,.735),(1.43,1.435,.742)]:
        verts.extend([(-w,y,z-.027),(-w,y,z),(0,y,z+.018),(w,y,z),(w,y,z-.027)])
    fs=[tuple(range(4,-1,-1)),tuple(10+j for j in range(5))]
    for i in range(2):
        fs.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    mesh('RoofEdge',verts,fs,paint)
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for sg in [-1,1]:
        end=max(sg*v.co.y for o in objects for v in o.data.vertices)
        for o in objects:
            for v in o.data.vertices:
                a=sg*v.co.y
                if a>1.85: v.co.y=sg*(1.85+(a-1.85)*.255/(end-1.85))
    save()

def export():
    configure();h.export()

def bounds(path):
    configure();h.bounds(path)

def capture(stem,direction,scale=5.2,perspective=False):
    configure();h.capture(stem,direction,scale,perspective)
