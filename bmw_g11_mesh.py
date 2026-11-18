"""Independent G11 LCI Stage A mesh, measured from bmw-g11-1..4 photographs.

Calibration supplied by the commissioning session: 5.098 x 1.902 x 1.478 m,
3.070 m wheelbase (2015 UK specification). Photographs show the 2019 LCI.
The side photograph's approximate WB/L=.634 disagrees with calibration .602.
No G12 extension or unphotographed launch grille is included.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as shared

P = 'BMW7G11'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-g11.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-g11')
# y, body half width, shoulder height; new shell, no BMW source geometry.
BODY = [(-2.523,.825,.965),(-2.43,.889,1.010),(-2.17,.935,1.040),
        (-1.70,.951,1.065),(-1.16,.951,1.085),(-.85,.949,1.090),
        (0,.949,1.085),(.85,.949,1.090),(1.37,.945,1.100),
        (1.87,.933,1.095),(2.25,.906,1.080),(2.46,.861,1.040),
        (2.523,.825,.995)]
# y, roof edge height, roof half width. Multi-section roof and curved C pillar.
ROOF = [(-1.035,1.105,.865),(-.84,1.230,.828),(-.60,1.375,.775),
        (-.38,1.430,.747),(-.10,1.450,.735),(.40,1.453,.735),
        (.74,1.440,.750),(.99,1.390,.778),(1.20,1.300,.810),
        (1.43,1.165,.850),(1.60,1.110,.870)]
FA, RA = -1.610, 1.460
BASE = 1.075

def configure():
    shared.P=P
    shared.MASTER=MASTER
    shared.REF=REF

def mesh(n,v,f,m):
    configure()
    return shared.mesh(n,v,f,m)

def box(n,c,d,m):
    configure()
    return shared.box(n,c,d,m)

def tube(n,p,r,m):
    configure()
    return shared.tube(n,p,r,m)

def panel(n,p,m,normal,proud=.015,depth=.030):
    configure()
    return shared.panel(n,p,m,normal,proud,depth)

def ip(st,y,k):
    return shared.interp(st,y,k)

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(n,rings,m):
    count=len(rings[0])
    verts=[p for r in rings for p in r]
    faces=[tuple(range(count-1,-1,-1)),
           tuple((len(rings)-1)*count+j for j in range(count))]
    for i in range(len(rings)-1):
        faces.extend([(i*count+j,(i+1)*count+j,(i+1)*count+(j+1)%count,
                       i*count+(j+1)%count) for j in range(count)])
    return mesh(n,verts,faces,m)

def build_shell():
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral construction paint, one material only; no colourway selection.
    paint=cb.material(P+'Paint',(.50,.50,.50,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                     ('Chrome',(.65,.65,.65)),('Hub',(.40,.40,.40)),
                     ('Lamp',(.92,.94,.96)),('Tail',(.65,.008,.016)),
                     ('Plate',(.85,.85,.85))]:
        cb.material(P+name,(*rgb,1),roughness=.65)
    ys=sorted(set([r[0] for r in BODY]+[c+.365*math.cos(i*math.pi/32)
              for c in [FA,RA] for i in range(33)]))
    rings=[]
    for y in ys:
        w,z=ip(BODY,y,1),ip(BODY,y,2)
        under=.215
        for c in [FA,RA]:
            d=abs(y-c)
            if d<.365:
                under=max(under,.345+math.sqrt(max(0,.365**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(under+.012,.43)),
                      (-w,y,max(under+.020,z-.18)),(-w*.975,y,z-.035),
                      (-w*.65,y,z+.013),(0,y,z+.025),(w*.65,y,z+.013),
                      (w*.975,y,z-.035),(w,y,max(under+.020,z-.18)),
                      (w,y,max(under+.012,.43)),(w*.97,y,under)])
    loft('Hull',rings,paint)
    rings=[]
    for y,z,w in ROOF:
        rings.append([(-.875,y,BASE-.018),(-w,y,z),(-w*.55,y,z+.018),
                      (0,y,z+.025),(w*.55,y,z+.018),(w,y,z),(.875,y,BASE-.018)])
    loft('Cabin',rings,paint)
    save()

def side(y,z,sign):
    t=max(0,min(1,(z-BASE)/(ip(ROOF,y,1)-BASE)))
    return (sign*(.875*(1-t)+ip(ROOF,y,2)*t),y,z)

def glazing():
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.99,-.43,(0,-.61,.79)),
                             ('RearScreen',1.00,1.52,(0,.60,.80))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        rings=[]
        # A separate closed sampled screen with its front surface 15 mm proud.
        vv=[]
        for y in rows:
            w,z=ip(ROOF,y,2),ip(ROOF,y,1)
            for f in [-.94,-.55,0,.55,.94]:
                crown=.025 if f==0 else .018 if abs(f)==.55 else .0024
                vv.append(tuple(Vector((w*f,y,z+crown))+n*.015))
        k=len(vv)
        vv += [tuple(Vector(v)-n*.030) for v in vv]
        ff=[]
        for i in range(len(rows)-1):
            for j in range(4):
                q=(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j)
                ff.extend([q,tuple(a+k for a in reversed(q))])
        rim=list(range(5))+[i*5+4 for i in range(1,len(rows))]
        rim+=list(range((len(rows)-1)*5+3,(len(rows)-1)*5-1,-1))
        rim+=[i*5 for i in range(len(rows)-2,0,-1)]
        ff += [(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])]
        mesh(name,vv,ff,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,coords in [
            ('FrontDoorGlass',[(-.94,1.105),(-.79,1.218),(-.57,1.350),
              (-.36,1.402),(-.12,1.420),(.19,1.422),(.22,1.105)]),
            ('RearDoorGlass',[(.29,1.105),(.26,1.422),(.41,1.422),
              (.72,1.407),(.95,1.361),(1.06,1.318),(1.08,1.105)]),
            ('QuarterGlass',[(1.14,1.111),(1.12,1.285),(1.29,1.214),
              (1.40,1.157),(1.34,1.115)])]:
            panel(name+'_'+tag,[side(y,z,sg) for y,z in coords],glass,(sg,0,.25))
        pts=[(-.94,1.095),(-.79,1.225),(-.57,1.361),(-.36,1.414),
             (-.10,1.433),(.40,1.435),(.74,1.422),(.98,1.368),
             (1.20,1.272),(1.43,1.150),(1.34,1.095),(-.94,1.095)]
        tube('WindowSurround_'+tag,[tuple(Vector(side(y,z,sg))+Vector((sg*.018,0,0)))
                                  for y,z in pts],.010,bpy.data.materials[P+'Chrome'])
    save()

def details():
    paint,dark,chrome,hub,lamp,red,plate=[bpy.data.materials[P+n] for n in
                    ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Plate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,c in [('F',FA),('R',RA)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.906,c,.345,.345,.235,[dark,hub])
        for j,y in enumerate([.05,1.00]):
            box('Handle_%s_%d'%(tag,j),(sg*.950,y,1.025),(.022,.21,.025),chrome)
        for j,y in enumerate([.27,1.29]):
            tube('DoorSeam_%s_%d'%(tag,j),[(sg*.953,y,1.050),(sg*.954,y,.65),
                 (sg*.927,y-.045,.240)],.0025,dark)
        box('MirrorStem_'+tag,(sg*.87,-.88,1.105),(.13,.12,.035),dark)
        box('Mirror_'+tag,(sg*.977,-.87,1.160),(.18,.23,.105),paint)
        tube('SillChrome_'+tag,[(sg*.95,1.07,.295),(sg*.955,-.77,.295),
              (sg*.955,-1.00,.325),(sg*.955,-1.08,.56)],.012,chrome)
        # Thin LCI headlamps wrap back along the front wing.
        panel('Headlamp_'+tag,[(sg*.52,-2.523,.862),(sg*.80,-2.523,.864),
              (sg*.90,-2.37,.922),(sg*.90,-2.32,.996),(sg*.80,-2.523,.990),
              (sg*.52,-2.523,.965)],lamp,(0,-1,0),.012,.040)
        tube('HeadlampBrow_'+tag,[(sg*.53,-2.540,.969),(sg*.80,-2.540,.991),
                                  (sg*.90,-2.34,1.000)],.009,lamp)
        panel('Taillamp_'+tag,[(sg*.32,2.523,.865),(sg*.78,2.523,.869),
              (sg*.88,2.37,.915),(sg*.88,2.32,1.020),(sg*.78,2.523,.997),
              (sg*.70,2.523,.925),(sg*.32,2.523,.911)],red,(0,1,0),.012,.04)
        tube('RearChrome_'+tag,[(sg*.03,2.542,.958),(sg*.76,2.542,.958),
                               (sg*.87,2.39,.981)],.009,chrome)
        box('FrontIntake_'+tag,(sg*.70,-2.530,.418),(.27,.025,.21),dark)
        tube('IntakeTrim_'+tag,[(sg*.83,-2.551,.31),(sg*.85,-2.551,.52),
                               (sg*.64,-2.551,.56)],.014,chrome)
        box('RearExhaust_'+tag,(sg*.65,2.531,.285),(.29,.032,.085),dark)
    # Enlarged adjoining LCI kidneys, broad at top and narrowed at bottom.
    for tag,sg in [('L',1),('R',-1)]:
        outline=[(sg*.018,-2.523,.980),(sg*.105,-2.523,1.010),
                 (sg*.425,-2.523,1.000),(sg*.520,-2.523,.950),
                 (sg*.480,-2.523,.695),(sg*.365,-2.523,.665),
                 (sg*.060,-2.523,.690),(sg*.018,-2.523,.730)]
        panel('Kidney_'+tag,outline,dark,(0,-1,0),.015,.05)
        tube('KidneySurround_'+tag,[(x,y-.026,z) for x,y,z in outline+[outline[0]]],
             .014,chrome)
        for i in range(7):
            x=sg*(.075+i*.059)
            tube('GrilleSlat_%s_%d'%(tag,i),[(x,-2.554,.714),(x,-2.554,.976)],
                 .006,chrome)
    box('Bumper_F',(0,-2.490,.558),(1.67,.095,.16),paint)
    box('Bumper_R',(0,2.490,.515),(1.67,.095,.29),paint)
    box('LowerIntake',(0,-2.533,.365),(.94,.023,.13),dark)
    box('Plate_F',(0,-2.539,.585),(.51,.018,.102),plate)
    box('Plate_R',(0,2.539,.805),(.51,.018,.108),plate)
    tube('RearLightBar',[(-.32,2.541,.924),(0,2.541,.924),(.32,2.541,.924)],.008,red)
    # Fit extremity trim to L=5.098 without moving the axles.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for sg in [-1,1]:
        end=max(sg*v.co.y for o in objects for v in o.data.vertices)
        for ob in objects:
            for v in ob.data.vertices:
                a=sg*v.co.y
                if a>2.2:
                    v.co.y=sg*(2.2+(a-2.2)*(.349)/(end-2.2))
    save()

def export():
    configure()
    shared.export()

def fit_details():
    """Fit appliques to actual caps instead of allowing corner burial."""
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        if not any(ob.name.startswith(P+'_'+n) for n in ['Headlamp_','Taillamp_']):
            continue
        sign=-1 if 'Headlamp' in ob.name else 1
        half=len(ob.data.vertices)//2
        for i,v in enumerate(ob.data.vertices):
            x,y,z=v.co
            hit,loc,normal,idx=hull.ray_cast(Vector((x,sign*4,z)),Vector((0,-sign,0)))
            if hit:
                v.co.y=loc.y+sign*(.015 if i<half else -.025)
    # Keep the bowed bonnet and boot, with subtle lower-end tumble-under.
    for v in hull.data.vertices:
        a=abs(v.co.y)
        if a>2.18 and v.co.z<.80:
            f=(a-2.18)/(.35)
            v.co.y-=math.copysign(.045*f*(.80-v.co.z)/.585,v.co.y)
    # Narrow the screen edges so they stay inside the painted roof perimeter.
    for name in ['Windscreen','RearScreen']:
        ob=bpy.data.objects[P+'_'+name]
        for v in ob.data.vertices:
            v.co.x*=.96
    save()

def capture(stem,direction,scale=6.0,perspective=False):
    configure()
    shared.capture(stem,direction,scale,perspective)

def bounds():
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o)}
          for o in bpy.context.scene.objects if o.type=='MESH']
    path=os.path.join(REF,'bmw-g11-bounds.json')
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))

def isolate_master():
    """Keep only the new car scene in its master; prior source files are untouched."""
    scene=bpy.context.scene
    keep=set(scene.objects)
    for other in list(bpy.data.scenes):
        if other!=scene:
            bpy.data.scenes.remove(other)
    for ob in list(bpy.data.objects):
        if ob not in keep:
            bpy.data.objects.remove(ob,do_unlink=True)
    save()
