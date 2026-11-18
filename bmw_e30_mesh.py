"""BMW E30 two-door: photograph-derived Stage A shell, metres, front -Y."""
import os
import math
import json
import bpy
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as shared

P = 'BMW3E30'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-e30.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-e30')
# Stations estimated from e30-1 side photograph, checked against e30-2/3.
# Body table: longitudinal position, half-width, shoulder/deck height.
BODY = [(-2.115,.765,.860),(-2.02,.790,.865),(-1.65,.813,.870),
        (-1.2625,.8225,.893),(-.67,.8225,.925),(.35,.8225,.930),
        (1.05,.820,.935),(1.43,.815,.935),(1.95,.790,.915),
        (2.115,.750,.890)]
# Roof table: longitudinal position, side roof height, roof half-width.
ROOF = [(-.67,.925,.775),(-.18,1.320,.680),(-.08,1.355,.675),
        (.30,1.360,.675),(.80,1.350,.678),(.91,1.318,.687),
        (1.43,.935,.775)]
AXLES = (-1.2625, 1.3075)

def configure():
    shared.P=P
    shared.MASTER=MASTER
    shared.REF=REF

def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])

def panel(n,pts,m,normal,proud=.015,depth=.030):
    configure()
    return shared.panel(n,pts,m,normal,proud,depth)

def tube(n,pts,r,m):
    configure()
    return shared.tube(n,pts,r,m)

def interp(table,y,k):
    return shared.interp(table,y,k)

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(n,rings,mat):
    v=[p for ring in rings for p in ring]
    k=len(rings[0])
    f=[tuple(range(k-1,-1,-1)),tuple((len(rings)-1)*k+j for j in range(k))]
    for i in range(len(rings)-1):
        f.extend([(i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k) for j in range(k)])
    return mesh(n,v,f,mat)

def build_shell():
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral review placeholder only: colourways are supplied downstream.
    for name,rgb in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),
                     ('Rubber',(.018,.018,.018)),('Chrome',(.65,.65,.65)),
                     ('Hub',(.45,.45,.45)),('Lamp',(.9,.9,.84)),
                     ('Tail',(.65,.012,.015)),('Amber',(.95,.25,.01)),
                     ('Plate',(.9,.9,.85)),('RearPlate',(.85,.65,.015))]:
        cb.material(P+name,(*rgb,1),roughness=.7)
    paint=bpy.data.materials[P+'Paint']
    ys=sorted(set([r[0] for r in BODY]+[cy+.325*math.cos(i*math.pi/24) for cy in AXLES for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.205
        for cy in AXLES:
            if abs(y-cy)<.325:
                under=max(under,.300+math.sqrt(max(0,.325**2-(y-cy)**2)))
        rings.append([(-w*.97,y,under),(-w,y,max(under+.01,.39)),
                      (-w,y,max(under+.02,z-.11)),(-w*.945,y,z),
                      (0,y,z+.016),(w*.945,y,z),(w,y,max(under+.02,z-.11)),
                      (w,y,max(under+.01,.39)),(w*.97,y,under)])
    loft('Hull',rings,paint)
    rings=[]
    for y,z,w in ROOF:
        rings.append([(-.775,y,.918),(-w,y,z),(0,y,z+.020),(w,y,z),(.775,y,.918)])
    loft('Cabin',rings,paint)
    save()

def side(y,z,sg):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    t=max(0,min(1,(z-.918)/(top-.918)))
    return (sg*(.775*(1-t)+w*t),y,z)

def glazing():
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.625,-.175,(0,-.63,.78)),
                               ('RearScreen',.945,1.375,(0,.60,.80))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        normal=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append(tuple(Vector((x,y,z+.020*(1-abs(x)/w)))+normal*.015))
        k=len(v)
        v += [tuple(Vector(p)-normal*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('DoorGlass',[(-.605,.958),(-.13,1.310),(-.055,1.320),(.48,1.319),(.51,.958)]),
            ('QuarterGlass',[(.575,.958),(.545,1.318),(.78,1.310),(.865,1.285),
                             (1.245,1.002),(1.255,.958),(1.12,.958)])]:
            panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.25))
    save()

def details():
    paint,dark,chrome,hub,lamp,red,amber,white,yellow=[bpy.data.materials[P+n] for n in
        ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Amber','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in zip(['F','R'],AXLES):
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.7775,cy,.300,.300,.185,[dark,hub])
        tube('RubbingStrip_'+tag,[(sg*(interp(BODY,y,1)+.002),y,.515) for y in [-.88,.56,.95]],.018,dark)
        box('Handle_'+tag,(sg*.818,.435,.829),(.028,.145,.035),dark)
        tube('DoorSeam_'+tag,[(sg*.823,.555,.922),(sg*.825,.575,.52),
                             (sg*.802,.55,.235),(sg*.802,-.635,.235),
                             (sg*.824,-.665,.900)],.0025,dark)
        box('MirrorStem_'+tag,(sg*.782,-.52,.973),(.10,.09,.035),dark)
        box('Mirror_'+tag,(sg*.825,-.52,1.025),(.12,.19,.105),dark)
        box('SideIndicator_'+tag,(sg*.825,-.88,.630),(.012,.10,.035),amber)
        box('Sill_'+tag,(sg*.795,.02,.245),(.035,1.85,.090),dark)
        box('Taillamp_'+tag,(sg*.517,2.111,.739),(.445,.035,.205),red)
        box('RearIndicator_'+tag,(sg*.703,2.133,.739),(.073,.018,.195),amber)
        box('ReverseLamp_'+tag,(sg*.360,2.134,.735),(.105,.020,.065),lamp)
        box('FrontIndicator_'+tag,(sg*.60,-2.160,.491),(.20,.040,.065),amber)
        # Four separate round lamps, axes parallel to Y.
        for j,x in enumerate([.435,.645]):
            pts=[(sg*x+.092*math.cos(i*math.tau/20),-2.117,
                  .726+.092*math.sin(i*math.tau/20)) for i in range(20)]
            panel('Headlamp_%s_%d'%(tag,j),pts,lamp,(0,-1,0),.020,.040)
    box('Grille',(0,-2.109,.727),(1.49,.045,.235),dark)
    for tag,sg in [('L',1),('R',-1)]:
        pts=[(sg*x,-2.143,z) for x,z in [(.025,.626),(.155,.626),(.185,.830),(.025,.840)]]
        panel('Kidney_'+tag,pts,dark,(0,-1,0),.010,.020)
        tube('KidneySurround_'+tag,[(x,y-.013,z) for x,y,z in pts+[pts[0]]],.010,chrome)
    for end,sg in [('F',-1),('R',1)]:
        box('Bumper_'+end,(0,sg*2.1025,.49),(1.57,.12,.105),dark)
        for tag,sign in [('L',1),('R',-1)]:
            box('BumperReturn_'+end+'_'+tag,(sign*.79,sg*1.99,.49),(.045,.22,.105),dark)
        box('Plate_'+end,(0,-2.170 if sg<0 else 2.151,.48 if sg<0 else .735),(.40,.023,.105),white if sg<0 else yellow)
    box('RearPlateRecess',(0,2.122,.742),(.55,.026,.215),dark)
    box('LowerIntake',(0,-2.122,.320),(.75,.018,.080),dark)
    # Fit extremities to 4.325 m without altering axle locations.
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in obs for v in o.data.vertices) for sg in [-1,1]}
    for o in obs:
        for v in o.data.vertices:
            if abs(v.co.y)>1.75:
                sg=1 if v.co.y>0 else -1
                v.co.y=sg*(1.75+(abs(v.co.y)-1.75)*(.4125)/(ends[sg]-1.75))
    save()

def export():
    configure()
    shared.export()

def separate_front_appliques():
    """Correct first-build coplanar faces without changing the saved shell."""
    for stem,offset in [('Plate_F',-.014),('FrontIndicator_L',-.011),
                        ('FrontIndicator_R',-.011)]:
        ob=bpy.data.objects[P+'_'+stem]
        for v in ob.data.vertices:
            v.co.y+=offset
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    end=max(-v.co.y for o in obs for v in o.data.vertices)
    for o in obs:
        for v in o.data.vertices:
            if v.co.y < -1.75:
                v.co.y=-1.75-(-v.co.y-1.75)*.4125/(end-1.75)
    save()

def support_refinement():
    """Keep the grille below the bonnet and close the arch/sill transition."""
    hull=bpy.data.objects[P+'_Hull']
    for v in hull.data.vertices:
        x,y,z=v.co
        if y < -1.65:
            t=max(0,min(1,(-y-1.65)/(.4529205)))
            if z>.70:
                v.co.z += .045*t
            if abs(x)>.60:
                v.co.x += math.copysign(.030*t,x)
    for tag in ['L','R']:
        ob=bpy.data.objects[P+'_Sill_'+tag]
        for v in ob.data.vertices:
            v.co.z=.20+(v.co.z-.1975)*(.09/.055)
    save()

def bounds():
    rows=[dict(name=o.name,world_bounds_metres=list(cb.world_bbox(o))) for o in
          sorted(bpy.context.scene.objects,key=lambda o:o.name) if o.type=='MESH']
    with open(os.path.join(REF,'bmw-e30-bounds.json'),'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))

def capture(stem,direction,scale=5.0,perspective=False):
    configure()
    shared.capture(stem,direction,scale,perspective)
