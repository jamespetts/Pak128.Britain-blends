"""Independent E12 shell, photographs nissan-note-e12-1..4.

No profile exists in the pack. Oblique photo 1 projected axle centres roughly
(133,433)/(786,496), extremities x34..1244: not orthographic measurements.
Calibration supplied: Wikipedia E12 L4.100 W1.695 H1.535 WB2.600 metres.
Neutral paint is a modelling placeholder, not a production colour selection.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P='NissanNoteE12'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','nissan-note-e12.blend')
REF=os.path.join(ROOT,'citycars','references','nissan-note-e12')
BODY=[(-2.025,.665,.790),(-1.94,.760,.850),(-1.72,.815,.920),
      (-1.24,.8475,.978),(-.99,.8475,1.005),(0,.8475,1.055),
      (1.36,.840,1.135),(1.76,.806,1.150),(2.025,.715,1.080)]
ROOF=[(-1.025,1.020,.790),(-.80,1.207,.752),(-.53,1.423,.710),
      (-.32,1.495,.692),(0,1.510,.690),(.67,1.505,.692),
      (1.18,1.481,.700),(1.51,1.430,.713),(1.75,1.331,.738),
      (1.98,1.120,.775)]

def configure():
    h.P=P; h.MASTER=MASTER; h.REF=REF; h.BODY=BODY; h.ROOF=ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

def loft(n,rings,m):
    k=len(rings[0])
    f=[tuple(range(k-1,-1,-1)),tuple((len(rings)-1)*k+j for j in range(k))]
    for i in range(len(rings)-1):
        f.extend([(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for j in range(k)])
    return mesh(n,[p for r in rings for p in r],f,m)

def base(y):
    return h.interp(BODY,y,2)-.020

def build():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for n,c in [('Glass',(0,0,0)),('Rubber',(.02,.02,.02)),
                ('Hub',(.5,.5,.5)),('Chrome',(.65,.65,.65)),
                ('Lamp',(.9,.9,.88)),('Tail',(.65,.008,.014)),('Plate',(.88,.88,.88))]:
        cb.material(P+n,tuple(c)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+[cy+.310*math.cos(i*math.pi/24)
                  for cy in (-1.24,1.36) for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.19
        for cy in (-1.24,1.36):
            d=abs(y-cy)
            if d<.310:
                under=max(under,.29+math.sqrt(max(0,.310**2-d*d)))
        # Creased upper shoulder, gently concave lower flank.
        rings.append([(-w*.97,y,under),(-w*.98,y,max(.37,under+.012)),
                      (-w*.97,y,max(.59,under+.025)),(-w,y,z-.13),
                      (-w*.94,y,z),(-w*.55,y,z+.019),(0,y,z+.025),
                      (w*.55,y,z+.019),(w*.94,y,z),(w,y,z-.13),
                      (w*.97,y,max(.59,under+.025)),(w*.98,y,max(.37,under+.012)),
                      (w*.97,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.790,y,base(y)),(-w,y,z),(0,y,z+.025),
                           (w,y,z),(.790,y,base(y))] for y,z,w in ROOF],paint)
    for tag,sg in [('L',1),('R',-1)]:
        for ax,y in [('F',-1.24),('R',1.36)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.800,y,.290,.290,.175,
                           [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-base(y))/(top-base(y))
    return (sg*(.790*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,norm in [('Windscreen',-.970,-.390,(0,-.73,.68)),
                           ('RearScreen',1.535,1.930,(0,.81,.58))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        normal=Vector(norm).normalized(); v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.05,0,w-.05]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+normal*.015))
        k=len(v); v += [tuple(Vector(p)-normal*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontQuarterGlass',[(-.935,1.060),(-.735,1.226),(-.735,1.075)]),
            ('FrontDoorGlass',[(-.675,1.085),(-.675,1.259),(-.49,1.404),
                               (-.28,1.454),(.18,1.463),(.23,1.125)]),
            ('RearDoorGlass',[(.30,1.130),(.25,1.463),(.66,1.456),
                              (1.12,1.436),(1.16,1.185)]),
            ('QuarterGlass',[(1.23,1.198),(1.20,1.429),(1.47,1.390),
                             (1.64,1.327),(1.53,1.255)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.15))
    save()

def fitted(n,outline,mat,front=True):
    """Triangulated surface detail projected onto the actual support shell."""
    sg=-1 if front else 1
    me=mesh(n,[(x,sg*2.025,z) for x,z in outline],[tuple(range(len(outline)))],mat)
    bm=bmesh.new(); bm.from_mesh(me.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
    bm.to_mesh(me.data); bm.free()
    supports=[bpy.data.objects[P+'_Hull']]
    if not front:
        supports.append(bpy.data.objects[P+'_CabinClosedRoof'])
    for v in me.data.vertices:
        hits=[o.ray_cast(Vector((v.co.x,sg*4,v.co.z)),Vector((0,-sg,0))) for o in supports]
        hits=[a for a in hits if a[0]]
        if not hits:
            raise RuntimeError('Unsupported detail '+n+str(tuple(v.co)))
        hit,loc,normal,idx=max(hits,key=lambda a:sg*a[1].y)
        v.co=loc+normal*.016
    bm=bmesh.new(); bm.from_mesh(me.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.solidify(bm,geom=list(bm.faces),thickness=.022)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me.data); bm.free()
    return me

def details():
    configure()
    paint,dark,chrome,lamp,red,plate=[bpy.data.materials[P+n] for n in
                                  ['Paint','Rubber','Chrome','Lamp','Tail','Plate']]
    for tag,sg in [('L',1),('R',-1)]:
        fitted('Headlamp_'+tag,[(sg*x,z) for x,z in
                [(.345,.745),(.720,.812),(.736,.914),(.633,.970),(.480,.893)]],lamp)
        fitted('Taillamp_'+tag,[(sg*x,z) for x,z in
                [(.565,.925),(.730,.950),(.766,1.075),(.660,1.165),
                 (.666,1.365),(.599,1.271),(.576,1.155),(.456,1.105)]],red,False)
        fitted('ReverseLamp_'+tag,[(sg*x,z) for x,z in
                [(.618,.988),(.700,1.003),(.716,1.120),(.620,1.148)]],lamp,False)
        for j,y in enumerate([.08,1.06]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.839,y,h.interp(BODY,y,2)-.08),(.026,.16,.036),paint)
        h.box('MirrorStem_'+tag,(sg*.795,-.72,1.105),(.09,.13,.08),dark)
        ob=h.box('Mirror_'+tag,(sg*.866,-.72,1.184),(.17,.21,.12),paint)
        mod=ob.modifiers.new('Rounded','BEVEL'); mod.width=.03; mod.segments=2
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        for j,y in enumerate([.265,1.22]):
            h.tube('DoorSeam_%s_%d'%(tag,j),[(sg*(h.interp(BODY,y,1)*f+.003),y,z)
                   for z,f in [(h.interp(BODY,y,2)-.02,.95),(.83,1),(.59,.97),(.24,.98)]],.003,dark)
    fitted('Grille',[(-.46,.800),(0,.725),(.46,.800),(.51,.875),(-.51,.875)],dark)
    fitted('Badge',[(-.055,.770),(.055,.770),(.055,.865),(-.055,.865)],chrome)
    for end,sg in [('F',-1),('R',1)]:
        loft('Bumper_'+end,[[(-w*.96,sg*y,.22),(-w,sg*y,.34),(-w,sg*y,.55),
                            (-w*.97,sg*y,.66),(w*.97,sg*y,.66),(w,sg*y,.55),
                            (w,sg*y,.34),(w*.96,sg*y,.22)]
                           for y,w in [(1.79,.808),(1.97,.744),(2.035,.666)]],paint)
        h.box('Plate_'+end,(0,sg*2.040,.61 if sg<0 else .88),(.43,.016,.11),plate)
    h.panel('LowerIntake',[(-.53,-2.035,.30),(.53,-2.035,.30),
                          (.43,-2.035,.48),(-.43,-2.035,.48)],dark,(0,-1,0),.008,.03)
    h.box('HatchHandle',(0,2.027,1.025),(.37,.025,.045),paint)
    h.tube('RearWiper',[(.03,1.944,1.184),(-.32,1.866,1.232)],.009,dark)
    # Calibrate bumper extremities without changing the wheelbase.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for o in objects:
        for v in o.data.vertices:
            sg=1 if v.co.y>=0 else -1
            if abs(v.co.y)>1.79:
                v.co.y=sg*(1.79+(abs(v.co.y)-1.79)*.260/(ends[sg]-1.79))
    save()

def export():
    configure(); h.export()

def capture(stem,direction,scale=5,perspective=False):
    configure(); h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure(); h.bounds(path)
