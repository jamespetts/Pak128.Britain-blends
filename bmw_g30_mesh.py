"""BMW G30 standard saloon, independently sampled from supplied photographs."""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P='BMW5G30'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','bmw-g30.blend')
REF=os.path.join(ROOT,'citycars','references','bmw-g30')
# Image 1: estimated bonnet/cabin/boot boundaries at .29/.84 of visible length.
# Obliquity means these are approximate, not orthographic measurements.
BODY=[(-2.448,.770,.940),(-2.35,.855,.965),(-2.08,.907,.978),
      (-1.53,.934,.989),(-1.06,.929,1.013),(-.20,.930,1.031),
      (.80,.932,1.064),(1.45,.930,1.084),(1.94,.904,1.069),
      (2.30,.858,1.015),(2.448,.790,.939)]
ROOF=[(-1.035,1.018,.835),(-.84,1.191,.794),(-.57,1.383,.742),
      (-.33,1.430,.723),(.05,1.441,.719),(.47,1.435,.722),
      (.76,1.400,.737),(.96,1.323,.765),(1.22,1.153,.805),
      (1.43,1.084,.837)]
FA=-1.586
RA=1.389

def setup():
    h.P=P; h.MASTER=MASTER; h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build():
    setup()
    if bpy.data.scenes.get(P+'StageA'):
        raise RuntimeError('Existing G30 scene: inspect before replacing')
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    scene.unit_settings.system=next(i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items if i.identifier=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral construction material, not a selected production colourway.
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for n,c in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),('Chrome',(.60,.60,.60)),
                ('Hub',(.45,.45,.45)),('Lamp',(.85,.85,.82)),('Tail',(.58,.006,.012)),
                ('Plate',(.83,.83,.80))]:
        cb.material(P+n,(*c,1),roughness=.65)
    ys=sorted(set([r[0] for r in BODY]+[cy+.351*math.cos(i*math.pi/30) for cy in (FA,RA) for i in range(31)]))
    v=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        u=.195
        for cy in (FA,RA):
            d=abs(y-cy)
            if d<.351:
                u=max(u,.330+math.sqrt(max(0,.351**2-d*d)))
        v.extend([(-w*.97,y,u),(-w,y,max(u+.012,.40)),(-w*.997,y,max(u+.025,z-.12)),
                  (-w*.935,y,z-.008),(-w*.55,y,z+.017),(0,y,z+.028),
                  (w*.55,y,z+.017),(w*.935,y,z-.008),(w*.997,y,max(u+.025,z-.12)),
                  (w,y,max(u+.012,.40)),(w*.97,y,u)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    h.mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        base=h.interp(BODY,y,2)-.02
        v.extend([(-.863,y,base),(-w,y,z),(0,y,z+.025),(w,y,z),(.863,y,base)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('Cabin',v,f,paint)
    for tag,sg in [('L',1),('R',-1)]:
        for ax,y in [('F',FA),('R',RA)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.889,y,.330,.330,.225,
                           [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    base=h.interp(BODY,y,2)-.02
    t=max(0,min(1,(z-base)/(top-base)))
    return (sg*(.863*(1-t)+w*t),y,z)

def details():
    setup()
    paint,glass,dark,chrome,lamp,red,plate=[bpy.data.materials[P+n] for n in
        ['Paint','Glass','Rubber','Chrome','Lamp','Tail','Plate']]
    for name,y0,y1,normal in [('Windscreen',-.990,-.365,(0,-.66,.75)),
                              ('RearScreen',.835,1.365,(0,.63,.78))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized(); v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v); v += [tuple(Vector(p)-n*.03) for p in v]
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
            ('FrontDoorGlass',[(-.95,1.065),(-.79,1.193),(-.54,1.359),(-.32,1.398),(.12,1.409),(.15,1.069)]),
            ('RearDoorGlass',[(.215,1.075),(.185,1.407),(.46,1.403),(.73,1.366),(.88,1.311),(.91,1.104)]),
            ('QuarterGlass',[(.975,1.119),(.95,1.267),(1.15,1.155),(1.08,1.103)])]:
            pts=[side(y,z,sg) for y,z in yz]
            h.panel(name+'_'+tag,pts,glass,(sg,0,.25))
            h.tube(name+'Trim_'+tag,pts+[pts[0]],.008,chrome)
        for i,y in enumerate([-.10,.91]):
            h.box('Handle_%s_%d'%(tag,i),(sg*.926,y,1.008),(.025,.17,.032),paint)
        h.box('MirrorStem_'+tag,(sg*.862,-.84,1.105),(.10,.12,.035),dark)
        h.box('Mirror_'+tag,(sg*.965,-.82,1.153),(.20,.23,.115),paint)
        h.tube('AirBreather_'+tag,[(sg*.929,-1.14,.35),(sg*.936,-1.02,.52)],.022,chrome)
        for i,y in enumerate([.18,1.13,-.91]):
            pts=[(sg*(h.interp(BODY,y,1)+.002),y,z) for z in [.27,.60,1.02]]
            h.tube('DoorSeam_%s_%d'%(tag,i),pts,.0025,dark)
        # Twin broad, rounded kidney openings, with chrome surrounding borders.
        pts=[(sg*x,-2.448,z) for x,z in [(.035,.903),(.10,.925),(.405,.916),(.435,.871),(.382,.731),(.102,.735),(.045,.772)]]
        h.panel('Kidney_'+tag,pts,dark,(0,-1,0),.015,.04)
        h.tube('KidneyRim_'+tag,[(x,y-.018,z) for x,y,z in pts+[pts[0]]],.012,chrome)
        for i in range(6):
            x=sg*(.095+i*.052)
            h.tube('GrilleSlat_%s_%d'%(tag,i),[(x,-2.475,.77),(x,-2.475,.899)],.005,chrome)
        pts=[(sg*x,-2.448,z) for x,z in [(.444,.756),(.735,.77),(.812,.833),(.77,.897),(.465,.906)]]
        h.panel('Headlamp_'+tag,pts,lamp,(0,-1,0),.016,.04)
        pts=[(sg*x,2.448,z) for x,z in [(.30,.756),(.68,.737),(.79,.791),(.81,.904),(.46,.921),(.30,.867)]]
        h.panel('Taillamp_'+tag,pts,red,(0,1,0),.016,.04)
        h.panel('TaillampWrap_'+tag,[(sg*.88,2.02,.79),(sg*.864,2.28,.76),(sg*.82,2.43,.80),
                                   (sg*.82,2.43,.90),(sg*.87,2.18,.965)],red,(sg,0,0),.012,.04)
    h.box('Bumper_F',(0,-2.355,.465),(1.67,.226,.42),paint)
    h.box('Bumper_R',(0,2.355,.455),(1.68,.226,.40),paint)
    h.box('LowerIntake',(0,-2.474,.40),(1.52,.025,.13),dark)
    h.tube('LowerChrome',[(-.73,-2.494,.46),(0,-2.494,.46),(.73,-2.494,.46)],.012,chrome)
    h.box('Plate_F',(0,-2.493,.605),(.47,.025,.11),plate)
    h.box('Plate_R',(0,2.471,.675),(.47,.025,.11),plate)
    # Fit nose and tail details to the hull, avoiding detached corner panels.
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        if any(k in ob.name for k in ['Headlamp','Kidney','GrilleSlat','Taillamp_']):
            bm=bmesh.new(); bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
            bm.to_mesh(ob.data); bm.free()
            sg=1 if 'Taillamp' in ob.name else -1
            for v in ob.data.vertices:
                x,y,z=v.co
                hit,loc,n,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
                if hit:
                    v.co.y=loc.y+(y-sg*2.448)
    # Preserve axles; fit only end extremities to published total length.
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in obs for v in o.data.vertices) for sg in [-1,1]}
    for o in obs:
        for v in o.data.vertices:
            sg=-1 if v.co.y<0 else 1
            if abs(v.co.y)>2.0:
                v.co.y=sg*(2+(abs(v.co.y)-2)*(.468)/(ends[sg]-2))
    save()

def export():
    setup(); h.export()

def capture(stem,direction,scale=5.8,perspective=False):
    setup(); h.capture(stem,direction,scale,perspective)
    if perspective:
        bpy.context.scene.camera.data.lens=32
        bpy.ops.render.render(write_still=True)

def bounds():
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o)} for o in bpy.context.scene.objects if o.type=='MESH']
    path=os.path.join(REF,'bmw-g30-bounds.json')
    with open(path,'w') as f: json.dump(rows,f,indent=2)
    print(json.dumps(rows))
