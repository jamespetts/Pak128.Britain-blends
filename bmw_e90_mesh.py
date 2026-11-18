"""BMW E90 four-door saloon; independent photograph-referenced Stage A mesh.

References: citycars/references/bmw-e90/bmw-e90-[1-4].jpg.
Calibration supplied in the build brief: 4.520 x 1.817 x 1.421 m,
wheelbase 2.760 m. Image 1 is oblique, not an orthographic dimension drawing.
No geometry is taken from another BMW. Only common construction helpers are used.
"""
import os
import math
import json
import bpy
import bmesh
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as helpers

P = 'BMW3E90'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-e90.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-e90')
# (longitudinal station, half width, shoulder height); measured image proportions.
BODY = [(-2.240,.766,.805),(-2.175,.830,.858),(-1.970,.878,.889),
        (-1.510,.902,.936),(-1.050,.9085,.970),(-.70,.9085,.980),
        (.0,.9085,.994),(.70,.9085,1.010),(1.250,.900,1.025),
        (1.680,.885,1.045),(2.05,.858,1.033),(2.240,.795,.951)]
# (longitudinal station, roof edge height, roof edge half width).
# Several slope stations preserve the visibly rounded glasshouse.
ROOF = [(-1.00,.983,.821),(-.84,1.096,.789),(-.61,1.266,.749),
        (-.40,1.357,.720),(-.20,1.386,.708),(.15,1.396,.704),
        (.52,1.390,.706),(.78,1.366,.716),(.97,1.310,.738),
        (1.18,1.206,.767),(1.43,1.071,.808),(1.62,1.026,.829)]
AXLES = (-1.510, 1.250)

def configure():
    helpers.P=P
    helpers.MASTER=MASTER
    helpers.REF=REF

def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])

def interp(st,y,k):
    return helpers.interp(st,y,k)

def panel(n,pts,m,normal,proud=.015,depth=.030):
    configure()
    return helpers.panel(n,pts,m,normal,proud,depth)

def tube(n,pts,r,m):
    configure()
    return helpers.tube(n,pts,r,m)

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def mat(s):
    return bpy.data.materials[P+s]

def loft(n,rings,m):
    k=len(rings[0])
    v=[p for ring in rings for p in ring]
    f=[tuple(range(k-1,-1,-1)),tuple((len(rings)-1)*k+j for j in range(k))]
    for i in range(len(rings)-1):
        f.extend([(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for j in range(k)])
    return mesh(n,v,f,m)

def build_shell():
    scene=bpy.data.scenes.get(P+'StageA')
    if scene is None:
        scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for o in list(scene.objects):
        if o.name.startswith(P+'_'):
            bpy.data.objects.remove(o,do_unlink=True)
    values=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in values if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Single neutral paint placeholder, not a selected production colourway.
    cb.material(P+'Paint',(.55,.55,.55,1),roughness=.65)
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                     ('Chrome',(.66,.67,.68)),('Hub',(.46,.47,.48)),
                     ('Lamp',(.87,.90,.91)),('Tail',(.65,.008,.018)),
                     ('Plate',(.88,.88,.84)),('RearPlate',(.88,.66,.02))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+[cy+.337*math.cos(i*math.pi/32)
                    for cy in AXLES for i in range(33)]))
    rings=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.185
        for cy in AXLES:
            d=abs(y-cy)
            if d<.337:
                under=max(under,.316+math.sqrt(max(0,.337**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(under+.010,.40)),
                      (-w*.995,y,max(under+.022,z-.14)),(-w*.94,y,z-.010),
                      (-w*.55,y,z+.014),(0,y,z+.024),(w*.55,y,z+.014),
                      (w*.94,y,z-.010),(w*.995,y,max(under+.022,z-.14)),
                      (w,y,max(under+.010,.40)),(w*.97,y,under)])
    loft('Hull',rings,mat('Paint'))
    rings=[]
    for y,z,w in ROOF:
        base=interp(BODY,y,2)-.006
        bw=interp(BODY,y,1)*.91
        rings.append([(-bw,y,base),(-w,y,z),(0,y,z+.025),(w,y,z),(bw,y,base)])
    loft('Cabin',rings,mat('Paint'))
    for tag,cy,sg in [('FL',AXLES[0],1),('FR',AXLES[0],-1),
                      ('RL',AXLES[1],1),('RR',AXLES[1],-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.8635,cy,.316,.316,.205,
                       [mat('Rubber'),mat('Hub')])
    save()

def side(y,z,sg):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    base=interp(BODY,y,2)-.006
    bw=interp(BODY,y,1)*.91
    t=(z-base)/max(.001,top-base)
    return (sg*(bw*(1-t)+w*t),y,z)

def glazing():
    for name,y0,y1,normal in [('Windscreen',-.958,-.405,(0,-.65,.76)),
                              ('RearScreen',.993,1.535,(0,.58,.82))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.043,0,w-.043]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(name,v,f,mat('Glass'))
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
          ('FrontDoorGlass',[(-.89,1.021),(-.77,1.113),(-.55,1.272),
              (-.36,1.338),(-.18,1.354),(.17,1.363),(.20,1.030)]),
          ('RearDoorGlass',[(.275,1.032),(.245,1.361),(.51,1.357),
              (.75,1.332),(.87,1.301),(.90,1.045)]),
          ('QuarterGlass',[(.958,1.047),(.93,1.265),(1.08,1.191),
              (1.27,1.087),(1.30,1.056),(1.23,1.049)])]:
            # The boundary is sampled and triangulated before surface projection.
            ob=panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],
                     mat('Glass'),(sg,0,.24))
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
            bm.to_mesh(ob.data);bm.free()
            cabin=bpy.data.objects[P+'_Cabin']
            # Each front/back vertex gets the real sampled support X, preserving
            # the 15 mm proud face and 15 mm embedded closed backing.
            for v in ob.data.vertices:
                x,y,z=v.co
                hit,loc,n,idx=cabin.ray_cast(Vector((sg*2,y,z)),Vector((-sg,0,0)))
                if hit:
                    # Project the entire applique, keeping a closed thickness.
                    expected=side(y,z,sg)[0]
                    offset=sg*(x-expected)
                    v.co.x=loc.x+sg*max(-.015,min(.015,offset))
    save()

def fitted(n,xz,m,sg,proud=.014):
    """Closed front/rear appliques fitted to the actual local hull surface."""
    ob=panel(n,[(x,sg*2.24,z) for x,z in xz],m,(0,sg,0),proud,.035)
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
    bm.to_mesh(ob.data);bm.free()
    hull=bpy.data.objects[P+'_Hull']
    for v in ob.data.vertices:
        x,y,z=v.co
        hit,loc,norm,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
        if not hit:
            raise RuntimeError('No supporting surface: '+ob.name+str(tuple(v.co)))
        v.co.y=loc.y+(y-sg*2.24)
    return ob

def details():
    for tag,sg in [('L',1),('R',-1)]:
        fitted('Headlamp_'+tag,[(sg*.357,.701),(sg*.650,.684),
                (sg*.789,.724),(sg*.800,.794),(sg*.729,.840),
                (sg*.315,.824)],mat('Lamp'),-1)
        # Pre-facelift rear lamp outer portion and boot-lid inner portion.
        fitted('TaillampOuter_'+tag,[(sg*.534,.686),(sg*.787,.690),
                (sg*.803,.822),(sg*.755,.940),(sg*.665,.986),
                (sg*.560,.970)],mat('Tail'),1)
        fitted('TaillampInner_'+tag,[(sg*.339,.710),(sg*.511,.691),
                (sg*.542,.929),(sg*.344,.872)],mat('Tail'),1)
        fitted('ReverseLamp_'+tag,[(sg*.348,.824),(sg*.523,.841),
                (sg*.541,.925),(sg*.350,.870)],mat('Lamp'),1,.022)
        # Narrow rounded kidney outline and black inset, with visible vertical bars.
        outline=[(.045,.679),(.246,.673),(.302,.703),(.322,.836),
                 (.296,.858),(.049,.854),(.027,.823)]
        fitted('KidneyChrome_'+tag,[(sg*x,z) for x,z in outline],mat('Chrome'),-1,.019)
        inside=[(.066,.697),(.235,.692),(.282,.717),(.299,.825),
                (.282,.837),(.068,.835),(.050,.814)]
        fitted('KidneyInset_'+tag,[(sg*x,z) for x,z in inside],mat('Rubber'),-1,.027)
        for j in range(6):
            x=.081+j*.035
            fitted('KidneyBar_%s_%d'%(tag,j),[(sg*(x-.004),.708),
                    (sg*(x+.004),.708),(sg*(x+.004),.828),(sg*(x-.004),.828)],
                   mat('Chrome'),-1,.034)
        for j,y in enumerate([.03,.98]):
            x=sg*(interp(BODY,y,1)*.992)
            box('Handle_%s_%d'%(tag,j),(x,y,interp(BODY,y,2)-.13),
                (.031,.155,.035),mat('Paint'))
        for j,y in enumerate([-.94,.245,1.32]):
            pts=[]
            for z in [.245,.43,.70,interp(BODY,y,2)-.025]:
                w=interp(BODY,y,1)
                pts.append((sg*(w*.997+.002),y,z))
            tube('DoorSeam_%s_%d'%(tag,j),pts,.0025,mat('Rubber'))
        # The roof/window perimeter is black on the silver reference; no broad
        # chrome waist strip or E46 rubbing strip is introduced.
        pts=[side(y,z,sg) for y,z in [(-.94,1.007),(-.80,1.12),
             (-.59,1.28),(-.40,1.36),(-.20,1.387),(.15,1.394),
             (.52,1.389),(.78,1.365),(.97,1.309),(1.18,1.205),(1.39,1.082)]]
        tube('WindowTrim_'+tag,[(x+sg*.008,y,z) for x,y,z in pts],.009,mat('Rubber'))
        box('MirrorStem_'+tag,(sg*.833,-.835,1.043),(.15,.105,.045),mat('Rubber'))
        ob=box('Mirror_'+tag,(sg*.925,-.82,1.087),(.175,.195,.112),mat('Paint'))
        bevel=ob.modifiers.new('Mirror rounding','BEVEL')
        bevel.width=.037;bevel.segments=3
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=bevel.name)
        box('SideIndicator_'+tag,(sg*.908,-1.075,.746),(.018,.108,.026),mat('Lamp'))
    # Bumpers wrap into the main body rather than extending as rectangular bars.
    for end,sg in [('F',-1),('R',1)]:
        rings=[]
        for y,w in [(1.89,.879),(2.12,.849),(2.248,.773)]:
            y*=sg
            rings.append([(-w*.97,y,.205),(-w,y,.30),(-w,y,.54),
                          (-w*.98,y,.608),(w*.98,y,.608),(w,y,.54),
                          (w,y,.30),(w*.97,y,.205)])
        loft('Bumper_'+end,rings,mat('Paint'))
    fitted('LowerIntake',[(-.57,.278),(.57,.278),(.63,.424),(-.63,.424)],mat('Rubber'),-1,.022)
    for tag,sg in [('L',1),('R',-1)]:
        fitted('FogIntake_'+tag,[(sg*.65,.278),(sg*.746,.293),
                (sg*.750,.422),(sg*.668,.408)],mat('Rubber'),-1,.023)
    fitted('Plate_F',[(-.225,.458),(.225,.458),(.225,.558),(-.225,.558)],mat('Plate'),-1,.022)
    fitted('Plate_R',[(-.225,.703),(.225,.703),(.225,.819),(-.225,.819)],mat('RearPlate'),1,.023)
    # Keep the requested bumper-to-bumper length; axles are untouched.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            a=abs(v.co.y)
            if a>1.85:
                v.co.y=sg*(1.85+(a-1.85)*(2.260-1.85)/(ends[sg]-1.85))
    save()

def refine():
    """Resolve visible lamp/shoulder intersections and photographic wheel proportions."""
    for tag,cy in [('FL',AXLES[0]),('FR',AXLES[0]),
                   ('RL',AXLES[1]),('RR',AXLES[1])]:
        ob=bpy.data.objects[P+'_Wheel_'+tag]
        for v in list(ob.data.vertices)[32:]:
            dy,dz=v.co.y-cy,v.co.z-.316
            ratio=(.316*.74)/math.hypot(dy,dz)
            v.co.y=cy+dy*ratio
            v.co.z=.316+dz*ratio
    for tag,sg in [('L',1),('R',-1)]:
        for j,y in enumerate([-.94,.245]):
            old=bpy.data.objects[P+'_DoorSeam_'+tag+'_'+str(j)]
            bpy.data.objects.remove(old,do_unlink=True)
            tube('DoorSeam_%s_%d'%(tag,j),
                 [(sg*(interp(BODY,y,1)*.997+.002),y,z)
                  for z in [.245,.43,.70,interp(BODY,y,2)-.025]],
                 .0025,mat('Rubber'))
        old=bpy.data.objects[P+'_TaillampOuter_'+tag]
        bpy.data.objects.remove(old,do_unlink=True)
        fitted('TaillampOuter_'+tag,[(sg*.548,.686),(sg*.765,.694),
                (sg*.778,.810),(sg*.739,.910),(sg*.660,.932),
                (sg*.571,.925)],mat('Tail'),1)
        # The rear door's curved trailing cut avoids running through the tyre.
        old=bpy.data.objects[P+'_DoorSeam_'+tag+'_2']
        bpy.data.objects.remove(old,do_unlink=True)
        yz=[(.905,.245),(.93,.49),(1.035,.72),(1.18,.88),(1.28,.997)]
        tube('DoorSeam_'+tag+'_2',[(sg*(interp(BODY,y,1)+.003),y,z) for y,z in yz],
             .0025,mat('Rubber'))
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        if '_DoorSeam_' in ob.name:
            sg=1 if '_L_' in ob.name else -1
            for v in ob.data.vertices:
                x,y,z=v.co
                hit,loc,n,idx=hull.ray_cast(Vector((sg*2,y,z)),Vector((-sg,0,0)))
                if hit:
                    w=interp(BODY,y,1)
                    expected=w+.003 if ob.name.endswith('_2') else w*.997+.002
                    offset=max(-.0025,min(.0025,sg*x-expected))
                    v.co.x=loc.x+sg*(.0015+offset)
    save()

def capture(stem,direction,scale=5.3,perspective=False):
    configure()
    helpers.capture(stem,direction,scale,perspective)

def export():
    configure()
    helpers.export()

def bounds():
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o)}
          for o in sorted(bpy.context.scene.objects,key=lambda ob:ob.name) if o.type=='MESH']
    path=os.path.join(REF,'bmw-e90-bounds.json')
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))
