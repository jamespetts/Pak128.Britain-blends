"""Independent E46 saloon shell measured from the four supplied photographs."""
import os
import math
import bpy
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as helpers

P = 'BMW3E46'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-e46.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-e46')
# y, half width, shoulder/deck height; independent E46 stations.
BODY = [(-2.215,.725,.825),(-2.13,.810,.875),(-1.85,.852,.915),
        (-1.45,.8675,.960),(-.98,.8675,.985),(0,.862,.990),
        (.85,.8675,1.010),(1.42,.861,1.015),(1.88,.840,1.000),
        (2.13,.800,.980),(2.215,.755,.940)]
# y, roof edge height, roof edge half width. Centre crown is 25 mm.
ROOF = [(-.980,.985,.795),(-.78,1.145,.758),(-.49,1.340,.705),
        (-.29,1.380,.691),(0,1.390,.690),(.58,1.385,.696),
        (.84,1.350,.711),(1.05,1.245,.741),(1.42,1.015,.795)]
AXLES = (-1.455,1.270)

def configure():
    helpers.P=P
    helpers.MASTER=MASTER
    helpers.REF=REF

def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])

def panel(n,pts,m,normal,proud=.015,depth=.030):
    configure()
    return helpers.panel(n,pts,m,normal,proud,depth)

def tube(n,pts,r,m):
    configure()
    return helpers.tube(n,pts,r,m)

def interp(rows,y,k):
    return helpers.interp(rows,y,k)

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build():
    configure()
    sc=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=sc
    vals=[i.identifier for i in sc.unit_settings.bl_rna.properties['system'].enum_items]
    sc.unit_settings.system=next(v for v in vals if v=='METRIC')
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for n,c in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                ('Hub',(.50,.50,.50)),('Chrome',(.65,.65,.65)),
                ('Lamp',(.87,.89,.88)),('Tail',(.65,.008,.012)),
                ('Amber',(.95,.23,.012)),('Plate',(.9,.9,.88))]:
        cb.material(P+n,tuple(c)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+[a+.333*math.cos(i*math.pi/24)
                 for a in AXLES for i in range(25)]))
    v=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        u=.185
        for a in AXLES:
            d=abs(y-a)
            if d<.333:
                u=max(u,.310+math.sqrt(max(0,.333**2-d*d)))
        v.extend([(-w*.97,y,u),(-w,y,max(u+.012,.38)),
                  (-w,y,max(u+.025,z-.15)),(-w*.94,y,z-.012),
                  (-w*.55,y,z+.016),(0,y,z+.025),
                  (w*.55,y,z+.016),(w*.94,y,z-.012),
                  (w,y,max(u+.025,z-.15)),(w,y,max(u+.012,.38)),(w*.97,y,u)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        v.extend([(-.803,y,.975),(-w,y,z),(0,y,z+.025),(w,y,z),(.803,y,.975)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    mesh('Cabin',v,f,paint)
    save()

def side(y,z,s):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    t=max(0,min(1,(z-.975)/max(.001,top-.975)))
    return (s*(.803*(1-t)+w*t),y,z)

def details():
    configure()
    paint,glass,rubber,hub,chrome,lamp,tail,amber,plate=[
        bpy.data.materials[P+n] for n in ['Paint','Glass','Rubber','Hub','Chrome','Lamp','Tail','Amber','Plate']]
    for n,y0,y1,normal in [('Windscreen',-.93,-.335,(0,-.64,.77)),
                              ('RearScreen',.87,1.365,(0,.62,.78))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        v=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append((x,y,z+.025*(1-abs(x)/w)))
        # Separate closed strips follow every crown station.
        nn=Vector(normal).normalized()
        k=len(v)
        v=[tuple(Vector(p)+nn*.015) for p in v]+[tuple(Vector(p)-nn*.015) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(n,v,f,glass)
    for tag,s in [('L',1),('R',-1)]:
        for n,yz in [
            ('FrontDoorGlass',[(-.885,1.012),(-.72,1.145),(-.45,1.319),(-.25,1.350),(.17,1.352),(.19,1.013)]),
            ('RearDoorGlass',[(.26,1.014),(.24,1.352),(.56,1.350),(.79,1.316),(.96,1.235),(.99,1.023)]),
            ('QuarterGlass',[(1.045,1.025),(1.01,1.203),(1.18,1.103),(1.27,1.039),(1.22,1.023)])]:
            panel(n+'_'+tag,[side(y,z,s) for y,z in yz],glass,(s,0,.24))
        for tag2,a in [('F',AXLES[0]),('R',AXLES[1])]:
            cb.build_wheel(P+'_Wheel_'+tag2+tag,s*.8225,a,.310,.310,.195,[rubber,hub])
        tube('RubbingStrip_'+tag,[(s*.866,y,.535) for y in [-1.02,0,1.01]],.022,rubber)
        for t,y in [('F',.03),('R',.96)]:
            box('Handle_'+t+tag,(s*.857,y,.916),(.028,.195,.040),paint)
        tube('DoorSeam_'+tag,[(s*.858,.22,1.0),(s*.868,.25,.56),(s*.850,.24,.235)],.003,rubber)
        box('MirrorStem_'+tag,(s*.837,-.84,1.014),(.110,.10,.045),rubber)
        box('Mirror_'+tag,(s*.913,-.86,1.061),(.156,.190,.105),paint)
        box('SideIndicator_'+tag,(s*.869,-1.075,.77),(.012,.094,.030),amber)
        for n,mat,pts in [
            ('Headlamp',lamp,[(.285,.650),(.750,.650),(.775,.730),(.705,.805),(.355,.805)]),
            ('FrontIndicator',amber,[(.665,.663),(.752,.668),(.772,.730),(.709,.798),(.666,.794)])]:
            panel(n+'_'+tag,[(s*x,-2.195,z) for x,z in pts],mat,(0,-1,0),.015,.055)
        # Twin kidney outlines and black centres.
        pts=[(.035,.641),(.237,.650),(.265,.790),(.231,.832),(.050,.823),(.025,.788)]
        panel('KidneyChrome_'+tag,[(s*x,-2.207,z) for x,z in pts],chrome,(0,-1,0),.014,.045)
        panel('Kidney_'+tag,[(s*(.145+(x-.145)*.83),-2.222,.736+(z-.736)*.83) for x,z in pts],rubber,(0,-1,0),.007,.025)
        panel('Taillamp_'+tag,[(s*x,2.202,z) for x,z in
              [(.395,.655),(.755,.655),(.748,.807),(.660,.926),(.493,.935),(.475,.807),(.395,.800)]],tail,(0,1,0),.015,.06)
        panel('ReverseLamp_'+tag,[(s*x,2.218,z) for x,z in
              [(.410,.768),(.744,.768),(.716,.827),(.489,.829),(.476,.803),(.410,.801)]],lamp,(0,1,0),.008,.025)
    for t,s in [('F',-1),('R',1)]:
        box('Bumper_'+t,(0,s*2.166,.439),(1.55,.138,.310),paint)
        box('BumperRubbing_'+t,(0,s*2.224,.561),(1.49,.022,.049),rubber)
        box('Plate_'+t,(0,s*2.224,.478 if s<0 else .783),(.420,.022,.107),plate)
    box('LowerIntake',(0,-2.231,.327),(1.13,.008,.087),rubber)
    # Exact complete length; retain the axles.
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={s:max(s*v.co.y for o in objs for v in o.data.vertices) for s in [-1,1]}
    for o in objs:
        for v in o.data.vertices:
            s=-1 if v.co.y<0 else 1
            if abs(v.co.y)>1.8:
                v.co.y=s*(1.8+(abs(v.co.y)-1.8)*(.435)/(ends[s]-1.8))
    save()

def export():
    configure()
    helpers.export()

def fit_details():
    hull=bpy.data.objects[P+'_Hull']
    for ob in bpy.context.scene.objects:
        front=any(ob.name.startswith(P+'_'+n) for n in ['Headlamp','FrontIndicator'])
        rear=any(ob.name.startswith(P+'_'+n) for n in ['Taillamp','ReverseLamp'])
        if not (front or rear):
            continue
        sg=-1 if front else 1
        outer=max(sg*v.co.y for v in ob.data.vertices)
        for v in ob.data.vertices:
            depth=outer-sg*v.co.y
            hit,loc,normal,idx=hull.ray_cast(Vector((v.co.x,sg*4,v.co.z)),Vector((0,-sg,0)))
            if not hit:
                raise RuntimeError('Unsupported lamp '+ob.name)
            v.co.y=loc.y+sg*(.014-depth+(.008 if 'Reverse' in ob.name or 'Indicator' in ob.name else 0))
    for ob in bpy.context.scene.objects:
        if any(k in ob.name for k in ['BumperRubbing','Plate_','LowerIntake']):
            for v in ob.data.vertices:
                v.co.y+=math.copysign(.008,v.co.y)
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={s:max(s*v.co.y for o in objs for v in o.data.vertices) for s in [-1,1]}
    for ob in objs:
        for v in ob.data.vertices:
            s=-1 if v.co.y<0 else 1
            if abs(v.co.y)>1.8:
                v.co.y=s*(1.8+(abs(v.co.y)-1.8)*.435/(ends[s]-1.8))
    save()

def capture(stem,direction,scale=5.0,perspective=False):
    configure()
    helpers.capture(stem,direction,scale,perspective)

def bounds():
    return [{'name':o.name,'bounds':cb.world_bbox(o)} for o in bpy.context.scene.objects if o.type=='MESH']
