"""Stage A E11 Note, photo pack 1-4; European pre-facelift nose (photo 2).

Dimensions supplied from English Wikipedia Nissan Note E11 dimension box.
Oblique photo 2: axle centres about (652,550)/(119,468), roof from
(496,81) to (195,75); these are perspective landmarks, not profile lengths.
Photo 3 supplies the upright hatch and high corner lamps. No strict profile.
"""
import bpy
import bmesh
import os
import math
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P='NissanNoteE11'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','nissan-note-e11.blend')
REF=os.path.join(ROOT,'citycars','references','nissan-note-e11')
BODY=[(-2.015,.665,.810),(-1.94,.765,.860),(-1.70,.825,.925),
      (-1.24,.845,.980),(-.93,.845,1.005),(0,.845,1.010),
      (1.36,.840,1.015),(1.82,.810,1.010),(2.015,.735,.980)]
ROOF=[(-.96,1.015,.790),(-.75,1.200,.754),(-.48,1.430,.710),
      (-.30,1.505,.700),(0,1.525,.700),(.65,1.525,.700),
      (1.18,1.510,.705),(1.54,1.475,.711),(1.78,1.390,.731),
      (1.965,1.060,.780)]

def configure():
    h.P=P; h.MASTER=MASTER; h.REF=REF; h.BODY=BODY; h.ROOF=ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

def loft(n,rings,m):
    k=len(rings[0]); v=[p for r in rings for p in r]
    f=[tuple(range(k-1,-1,-1)),tuple((len(rings)-1)*k+j for j in range(k))]
    for i in range(len(rings)-1):
        f.extend([(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for j in range(k)])
    return mesh(n,v,f,m)

def build():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral modelling material, not a selected production colourway.
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.022,.022,.022)),
                     ('Hub',(.50,.50,.50)),('Chrome',(.65,.65,.65)),
                     ('Lamp',(.9,.9,.88)),('Tail',(.65,.008,.014)),
                     ('Plate',(.88,.88,.88))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+[cy+.315*math.cos(i*math.pi/24)
                  for cy in (-1.24,1.36) for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.20
        for cy in (-1.24,1.36):
            d=abs(y-cy)
            if d<.315:
                under=max(under,.29+math.sqrt(max(0,.315**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(.36,under+.012)),
                      (-w*.995,y,z-.12),(-w*.94,y,z-.012),
                      (-w*.55,y,z+.018),(0,y,z+.03),(w*.55,y,z+.018),
                      (w*.94,y,z-.012),(w*.995,y,z-.12),
                      (w,y,max(.36,under+.012)),(w*.97,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.790,y,.995),(-w,y,z),(0,y,z+.025),
                           (w,y,z),(.790,y,.995)] for y,z,w in ROOF],paint)
    dark=bpy.data.materials[P+'Rubber']; hub=bpy.data.materials[P+'Hub']
    for tag,sg in [('L',1),('R',-1)]:
        for ax,y in [('F',-1.24),('R',1.36)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.800,y,.290,.290,.175,[dark,hub])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.995)/(top-.995)
    return (sg*(.790*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,norm in [('Windscreen',-.915,-.345,(0,-.72,.69)),
                              ('RearScreen',1.585,1.925,(0,.88,.48))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(norm).normalized(); v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v); v += [tuple(Vector(p)-n*.030) for p in v]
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
            ('FrontDoorGlass',[(-.84,1.045),(-.66,1.195),(-.43,1.401),(-.25,1.462),(.17,1.474),(.23,1.045)]),
            ('RearDoorGlass',[(.30,1.045),(.24,1.474),(.65,1.474),(1.13,1.459),(1.19,1.045)]),
            ('QuarterGlass',[(1.26,1.045),(1.20,1.453),(1.49,1.425),(1.68,1.360),(1.70,1.095),(1.61,1.055)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.18))
    save()

def project_front(ob):
    hull=bpy.data.objects[P+'_Hull']
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=6,use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
    for v in ob.data.vertices:
        x,y,z=v.co
        hit,loc,n,i=hull.ray_cast(Vector((x,-4,z)),Vector((0,1,0)))
        if not hit:
            raise RuntimeError('Unsupported front detail '+ob.name+str(tuple(v.co)))
        v.co=loc+n*(-(y+2.015))

def fit_rear(ob):
    supports=[bpy.data.objects[P+s] for s in ['_Hull','_CabinClosedRoof']]
    k=len(ob.data.vertices)//2
    pts=[tuple(v.co) for v in list(ob.data.vertices)[:k]]
    ob.data.clear_geometry()
    ob.data.from_pydata(pts,[],[tuple(range(k))])
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=6,use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
    for v in ob.data.vertices:
        x,y,z=v.co
        hits=[o.ray_cast(Vector((x,4,z)),Vector((0,-1,0))) for o in supports]
        hits=[a for a in hits if a[0]]
        if not hits:
            raise RuntimeError('Unsupported rear lamp '+str(tuple(v.co)))
        hit,loc,n,i=max(hits,key=lambda a:a[1].y)
        v.co=loc+n*.016
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # Solidify explicitly with bmesh after projection: front faces stay 16 mm proud.
    result=bmesh.ops.solidify(bm,geom=list(bm.faces),thickness=.020)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data); bm.free()

def details():
    configure()
    paint,dark,chrome,lamp,red,plate=[bpy.data.materials[P+n] for n in
                                   ['Paint','Rubber','Chrome','Lamp','Tail','Plate']]
    for tag,sg in [('L',1),('R',-1)]:
        ob=h.panel('Headlamp_'+tag,[(sg*x,-2.015,z) for x,z in
                   [(.355,.735),(.710,.775),(.735,.860),(.660,.940),(.570,.945),(.470,.860)]],
                   lamp,(0,-1,0),.015,.040)
        project_front(ob)
        for j,y in enumerate([.10,1.10]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.840,y,.947),(.025,.145,.038),paint)
        h.tube('RubbingStrip_'+tag,[(sg*(h.interp(BODY,y,1)+.003),y,.43) for y in [-.80,.3,1.03]],.022,paint)
        h.box('MirrorStem_'+tag,(sg*.790,-.77,1.08),(.105,.12,.060),dark)
        ob=h.box('Mirror_'+tag,(sg*.866,-.75,1.14),(.17,.21,.13),paint)
        mod=ob.modifiers.new('Rounded','BEVEL'); mod.width=.035; mod.segments=2
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        # Narrow vertical corner cluster follows the hatch edge, never crosses it.
        pts=[(sg*.650,2.015,.990),(sg*.746,2.015,1.015),
             (sg*.704,1.795,1.413),(sg*.648,1.710,1.481),
             (sg*.585,1.755,1.460),(sg*.610,1.870,1.245)]
        ob=h.panel('Taillamp_'+tag,pts,red,(sg*.20,1,.10),.012,.026)
        fit_rear(ob)
        ob=h.panel('ReverseLamp_'+tag,[(sg*.640,1.978,1.072),(sg*.722,1.978,1.080),
                   (sg*.700,1.922,1.170),(sg*.625,1.922,1.166)],lamp,(0,1,.2),.015,.025)
        fit_rear(ob)
        for v in ob.data.vertices:
            v.co.y+=.006
        for j,y in enumerate([.265,1.22]):
            h.tube('DoorSeam_%s_%d'%(tag,j),[(sg*(h.interp(BODY,y,1)+.004),y,z)
                    for z in [1.00,.70,.39,.235]],.003,dark)
    ob=h.panel('Grille',[(-.39,-2.015,.785),(.39,-2.015,.785),(.50,-2.015,.900),
                         (-.50,-2.015,.900)],dark,(0,-1,0),.016,.035)
    project_front(ob)
    for z in [.820,.865]:
        ob=h.tube('GrilleBar_'+str(z),[(-.43,-2.040,z),(0,-2.040,z),(.43,-2.040,z)],.009,chrome)
        project_front(ob)
    ob=h.box('Badge',(0,-2.045,.845),(.090,.015,.090),chrome); project_front(ob)
    for end,sg in [('F',-1),('R',1)]:
        rings=[]
        for y,w in [(1.80,.812),(1.96,.768),(2.025,.690)]:
            rings.append([(-w*.96,sg*y,.23),(-w,sg*y,.32),(-w,sg*y,.55),
                          (-w*.97,sg*y,.65),(w*.97,sg*y,.65),(w,sg*y,.55),
                          (w,sg*y,.32),(w*.96,sg*y,.23)])
        loft('Bumper_'+end,rings,paint)
        h.box('Plate_'+end,(0,sg*2.032,.61 if sg<0 else .83),(.43,.016,.11),plate)
    h.box('LowerIntake',(0,-2.032,.370),(.99,.016,.20),dark)
    h.box('HatchHandle',(0,2.020,.970),(.30,.025,.040),paint)
    h.tube('RearWiper',[(.03,1.946,1.103),(-.30,1.914,1.153)],.009,dark)
    # Keep exact calibrated bumper length, do not move axles.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for o in objects:
        for v in o.data.vertices:
            sg=1 if v.co.y>=0 else -1
            if abs(v.co.y)>1.80:
                v.co.y=sg*(1.80+(abs(v.co.y)-1.80)*(.240)/(ends[sg]-1.80))
    save()

def export():
    configure(); h.export()

def capture(stem,direction,scale=5.0,perspective=False):
    configure(); h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure(); h.bounds(path)
