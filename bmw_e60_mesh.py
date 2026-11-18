"""BMW E60 standard-wheelbase saloon, independent photo-referenced metres mesh."""
import bpy
import bmesh
import os
import math
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P='BMW5E60'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','bmw-e60.blend')
REF=os.path.join(ROOT,'citycars','references','bmw-e60')
# Stations measured approximately from bmw-e60-1, reconciled at oblique angles
# against views 2-4. Dimensions supplied by the commissioning session.
BODY=[(-2.395,.735,.800),(-2.30,.840,.865),(-2.10,.895,.910),
      (-1.54,.925,.965),(-1.12,.925,1.000),(0,.925,1.025),
      (.85,.925,1.045),(1.35,.915,1.060),(1.65,.900,1.065),
      (2.14,.865,1.045),(2.36,.805,.980),(2.395,.770,.905)]
ROOF=[(-1.15,1.005,.842),(-.94,1.175,.795),(-.68,1.365,.748),
      (-.46,1.430,.726),(-.14,1.445,.720),(.35,1.443,.720),
      (.69,1.420,.735),(.89,1.365,.755),(1.16,1.195,.795),
      (1.52,1.065,.840)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build_shell():
    configure()
    scene=bpy.data.scenes.get(P+'StageA') or bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for ob in list(scene.objects):
        if ob.name.startswith(P+'_'):
            bpy.data.objects.remove(ob,do_unlink=True)
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # One neutral inspection paint, not a selected production colourway.
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for n,c in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                ('Chrome',(.65,.65,.65)),('Hub',(.48,.48,.48)),
                ('Lamp',(.9,.9,.86)),('Tail',(.65,.008,.012)),
                ('Plate',(.85,.85,.80))]:
        cb.material(P+n,tuple(c)+(1,),roughness=.65)
    ys=sorted(set([r[0] for r in BODY]+[cy+.350*math.cos(i*math.pi/24)
                  for cy in (-1.54,1.35) for i in range(25)]))
    v=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.190
        for cy in (-1.54,1.35):
            d=abs(y-cy)
            if d<.350:
                under=max(under,.328+math.sqrt(max(0,.350**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.012,.39)),
                  (-w*.995,y,max(under+.023,z-.115)),(-w*.94,y,z-.012),
                  (-w*.56,y,z+.018),(0,y,z+.030),(w*.56,y,z+.018),
                  (w*.94,y,z-.012),(w*.995,y,max(under+.023,z-.115)),
                  (w,y,max(under+.012,.39)),(w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    h.mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        v.extend([(-.842,y,.995),(-w,y,z),(0,y,z+.025),(w,y,z),(.842,y,.995)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('Cabin',v,f,paint)
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.995)/max(.001,top-.995)
    return (sg*(.842*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-1.105,-.505,(0,-.65,.76)),
                              ('RearScreen',.91,1.46,(0,.55,.83))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.048,0,w-.048]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-1.055,1.035),(-.88,1.175),(-.64,1.348),(-.43,1.398),
                               (-.14,1.412),(.06,1.412),(.09,1.035)]),
            ('RearDoorGlass',[(.155,1.035),(.125,1.411),(.35,1.411),(.66,1.388),
                              (.83,1.342),(.96,1.257),(.98,1.035)]),
            ('QuarterGlass',[(1.025,1.045),(1.01,1.225),(1.15,1.13),(1.24,1.065),(1.16,1.040)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.25))
    save()

def details():
    configure()
    paint,dark,chrome,hub,lamp,red,plate=[bpy.data.materials[P+n] for n in
                         ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Plate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',-1.54),('R',1.35)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.880,cy,.328,.328,.225,[dark,hub])
        for j,y in enumerate([-.03,.94]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.920,y,.945),(.025,.170,.035),chrome)
        h.box('MirrorStem_'+tag,(sg*.865,-.94,1.055),(.085,.125,.040),dark)
        ob=h.box('Mirror_'+tag,(sg*.952,-.93,1.100),(.165,.220,.115),paint)
        mod=ob.modifiers.new('Rounded mirror','BEVEL')
        mod.width=.030
        mod.segments=2
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        h.box('SideIndicator_'+tag,(sg*.923,-1.06,.795),(.018,.095,.025),lamp)
        for j,y in enumerate([.12,1.14]):
            h.tube('DoorSeam_%s_%d'%(tag,j),[(sg*.924,y,1.005),(sg*.929,y,.60),
                        (sg*.900,y-.04,.235)],.003,dark)
        # E60 upswept outboard upper edge and curved lower lamp outline.
        h.panel('Headlamp_'+tag,[(sg*.335,-2.395,.725),(sg*.600,-2.395,.725),
                 (sg*.770,-2.395,.790),(sg*.807,-2.395,.875),
                 (sg*.620,-2.395,.847),(sg*.410,-2.395,.820)],lamp,(0,-1,0),.015,.045)
        h.panel('Taillamp_'+tag,[(sg*.440,2.395,.710),(sg*.765,2.395,.730),
                (sg*.810,2.395,.940),(sg*.540,2.395,.940),(sg*.470,2.395,.885)],
                red,(0,1,0),.015,.045)
        h.panel('ReverseLamp_'+tag,[(sg*.490,2.399,.885),(sg*.802,2.399,.915),
                (sg*.810,2.399,.952),(sg*.540,2.399,.952)],
                lamp,(0,1,0),.015,.030)
    for sg,tag in [(1,'L'),(-1,'R')]:
        pts=[(sg*x,-2.395,z) for x,z in
             [(.035,.830),(.260,.830),(.285,.800),(.255,.650),(.065,.650),(.035,.685)]]
        h.panel('Grille_'+tag,pts,dark,(0,-1,0),.020,.050)
        h.tube('GrilleSurround_'+tag,[(x,y-.024,z) for x,y,z in pts+[pts[0]]],.012,chrome)
        for j in range(6):
            x=sg*(.075+j*.030)
            h.tube('GrilleSlat_%s_%d'%(tag,j),[(x,-2.429,.675),(x,-2.429,.812)],.003,chrome)
    # Project appliques onto the actual support surface, retaining solid depth.
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        front=any(ob.name.startswith(P+'_'+s) for s in ['Headlamp','Grille'])
        rear=any(ob.name.startswith(P+'_'+s) for s in ['Taillamp','ReverseLamp'])
        if not(front or rear):
            continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
        bm.to_mesh(ob.data)
        bm.free()
        sg=-1 if front else 1
        for v in ob.data.vertices:
            x,y,z=v.co
            hit,loc,n,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
            if not hit:
                raise RuntimeError('Detail outside hull: '+ob.name+str(tuple(v.co)))
            v.co.y=loc.y+(y-sg*2.395)
    for end,sg in [('F',-1),('R',1)]:
        v=[]
        for y,w in [(2.15,.875),(2.33,.825),(2.405,.745)]:
            v.extend([(-w*.96,sg*y,.205),(-w,sg*y,.300),(-w,sg*y,.555),
                      (-w*.98,sg*y,.615),(w*.98,sg*y,.615),(w,sg*y,.555),
                      (w,sg*y,.300),(w*.96,sg*y,.205)])
        f=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            f.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        h.mesh('Bumper_'+end,v,f,paint)
        h.box('Plate_'+end,(0,sg*2.413,.550 if sg<0 else .805),(.440,.017,.110),plate)
    h.box('LowerIntake',(0,-2.419,.350),(1.10,.018,.105),dark)
    # Calibrate extremities only; wheelbase remains unchanged.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            a=abs(v.co.y)
            if a>1.9:
                v.co.y=sg*(1.9+(a-1.9)*(2.4215-1.9)/(ends[sg]-1.9))
    save()

def capture(stem,direction,scale=5.7,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def export():
    configure()
    h.export()
