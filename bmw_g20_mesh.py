"""G20 standard-wheelbase saloon, Stage A; shape from bmw-g20-1..4.jpg."""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb

ROOT = os.path.dirname(__file__)
P = 'BMW3G20'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-g20.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-g20')
# Image 1: approximate x extent 140..1780; axles 495,1518; roof 490.
# Its non-orthogonality gives WB/L .624 rather than published .605.
# Published metres calibrate scale; the profile stations follow the photographs.
BODY = [(-2.340,.745,.790),(-2.260,.825,.835),(-2.060,.880,.875),
        (-1.580,.9135,.945),(-1.05,.910,.990),(-.85,.904,1.005),
        (0,.905,1.015),(.80,.9135,1.035),(1.271,.912,1.045),
        (1.70,.889,1.050),(2.10,.855,1.035),(2.330,.780,.975)]
ROOF = [(-1.005,1.000,.827),(-.77,1.180,.792),(-.48,1.355,.737),
        (-.28,1.405,.718),(.05,1.417,.711),(.48,1.414,.710),
        (.76,1.398,.720),(.97,1.351,.741),(1.23,1.220,.780),
        (1.78,1.055,.828)]
AXLES = (-1.580,1.271)

def interp(rows,y,k):
    for a,b in zip(rows,rows[1:]):
        if a[0]<=y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return a[k]*(1-t)+b[k]*t
    return rows[0 if y<rows[0][0] else -1][k]

def mesh(name,v,f,mat):
    return cb.add_mesh(P+'_'+name,v,f,[mat],[0]*len(f))

def box(name,c,d,mat):
    return cb.add_boxes(P+'_'+name,[(tuple(c)+tuple(d),0)],[mat])

def panel(name,pts,mat,normal,proud=.015,depth=.030):
    n=Vector(normal).normalized()
    a=[Vector(p)+n*proud for p in pts]
    k=len(a)
    return mesh(name,[tuple(p) for p in a]+[tuple(p-n*depth) for p in a],
                [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+
                [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)

def tube(name,pts,r,mat):
    v=[]
    for i,p in enumerate(pts):
        t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
        a=t.cross(Vector((0,0,1)))
        if a.length<.01:
            a=t.cross(Vector((0,1,0)))
        a.normalize()
        b=t.cross(a).normalized()
        v.extend([tuple(Vector(p)+r*(a*math.cos(j*math.tau/8)+b*math.sin(j*math.tau/8))) for j in range(8)])
    f=[tuple(range(7,-1,-1)),tuple((len(pts)-1)*8+j for j in range(8))]
    for i in range(len(pts)-1):
        f.extend([(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for j in range(8)])
    return mesh(name,v,f,mat)

def enum(owner,prop,value):
    vals=[i.identifier for i in owner.bl_rna.properties[prop].enum_items]
    setattr(owner,prop,next(v for v in vals if v==value))

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build_shell():
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    enum(scene.unit_settings,'system','METRIC')
    scene.unit_settings.scale_length=1
    # Neutral unassigned paint placeholder, not a selected production colourway.
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                     ('Chrome',(.63,.63,.63)),('Hub',(.42,.42,.42)),
                     ('Lamp',(.90,.90,.90)),('Tail',(.65,.006,.012)),
                     ('Plate',(.88,.88,.85)),('RearPlate',(.85,.62,.012))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.65)
    ys=sorted(set([r[0] for r in BODY]+
                  [cy+.346*math.cos(i*math.pi/32) for cy in AXLES for i in range(33)]))
    v=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.180
        for cy in AXLES:
            d=abs(y-cy)
            if d<.346:
                under=max(under,.325+math.sqrt(max(0,.346**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.010,.34)),
                  (-w*.997,y,max(under+.018,z-.17)),(-w*.95,y,z-.018),
                  (-w*.57,y,z+.012),(0,y,z+.027),
                  (w*.57,y,z+.012),(w*.95,y,z-.018),
                  (w*.997,y,max(under+.018,z-.17)),(w,y,max(under+.010,.34)),
                  (w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        v.extend([(-.842,y,1.001),(-w,y,z),(0,y,z+.025),(w,y,z),(.842,y,1.001)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    mesh('Cabin',v,f,paint)
    for tag,y,sg in [('FL',AXLES[0],1),('FR',AXLES[0],-1),
                     ('RL',AXLES[1],1),('RR',AXLES[1],-1)]:
        wheel=cb.build_wheel(P+'_Wheel_'+tag,sg*.8685,y,.325,.325,.225,
                             [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
        for v in list(wheel.data.vertices)[32:]:
            v.co.y=y+(v.co.y-y)*(.78/.55)
            v.co.z=.325+(v.co.z-.325)*(.78/.55)
    save()

def side(y,z,sg):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    t=max(0,min(1,(z-1.001)/max(.001,top-1.001)))
    return (sg*(.842*(1-t)+w*t),y,z)

def glazing():
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,n in [('Windscreen',-.965,-.435,(0,-.65,.76)),
                          ('RearScreen',.995,1.715,(0,.60,.80))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(n).normalized()
        v=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v);v += [tuple(Vector(p)-n*.030) for p in v]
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
            ('FrontDoorGlass',[(-.90,1.037),(-.70,1.184),(-.438,1.333),
                               (-.24,1.363),(.13,1.367),(.19,1.038)]),
            ('RearDoorGlass',[(.25,1.039),(.20,1.368),(.47,1.364),
                              (.73,1.345),(.92,1.316),(.86,1.043)]),
            ('QuarterGlass',[(.92,1.043),(.98,1.310),(1.13,1.230),
                             (1.32,1.120),(1.36,1.083),(1.32,1.052),(1.25,1.042)])]:
            pts=[side(y,z,sg) for y,z in yz]
            panel(name+'_'+tag,pts,glass,(sg,0,.23))
    save()

def fit_end(name,points,mat,sg):
    """Project the applique onto the actual end surface, with closed back faces."""
    hull=bpy.data.objects[P+'_Hull']
    ob=panel(name,[(x,sg*2.33,z) for x,z in points],mat,(0,sg,0),.009,.035)
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
    bm.to_mesh(ob.data)
    bm.free()
    for v in ob.data.vertices:
        x,y,z=v.co
        offset=y-sg*2.33
        hit,loc,n,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
        if not hit:
            raise RuntimeError('No supporting surface: '+name)
        v.co.y=loc.y+offset
    return ob

def finish_dimensions():
    """Fit trim extremities to the calibration length without moving the axles."""
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    for sg in [-1,1]:
        end=max(sg*v.co.y for ob in obs for v in ob.data.vertices)
        for ob in obs:
            for v in ob.data.vertices:
                d=sg*v.co.y
                if d>2.0:
                    v.co.y=sg*(2.0+(d-2.0)*(.3545)/(end-2.0))
    save()

def details():
    paint,glass,dark,chrome,lamp,red,plate,yellow=[bpy.data.materials[P+s] for s in
                 ['Paint','Glass','Rubber','Chrome','Lamp','Tail','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        # G20 pre-facelift connected kidneys with separate dark openings.
        kidney=[(.022,.785),(.13,.815),(.355,.800),(.43,.745),
                (.402,.626),(.31,.592),(.095,.602),(.025,.655)]
        fit_end('KidneyRim_'+tag,[(sg*x,z) for x,z in kidney],chrome,-1)
        inner=[(.048,.772),(.135,.788),(.345,.775),(.400,.735),
               (.376,.645),(.30,.620),(.105,.627),(.050,.667)]
        ob=fit_end('Grille_'+tag,[(sg*x,z) for x,z in inner],dark,-1)
        for v in ob.data.vertices:
            v.co.y-=.008
        # Slim notched headlamp outline, rising towards the outer wing.
        fit_end('Headlamp_'+tag,[(sg*x,z) for x,z in
                [(.438,.780),(.770,.827),(.807,.803),(.775,.720),
                 (.652,.687),(.626,.710),(.548,.694),(.445,.688)]],lamp,-1)
        fit_end('Taillamp_'+tag,[(sg*x,z) for x,z in
                [(.27,.860),(.690,.928),(.767,.900),(.788,.828),
                 (.708,.774),(.34,.772),(.27,.795)]],dark,1)
        ob=fit_end('TailL_'+tag,[(sg*x,z) for x,z in
                [(.29,.812),(.65,.820),(.703,.896),(.758,.875),
                 (.739,.796),(.70,.780),(.30,.781)]],red,1)
        for v in ob.data.vertices:
            v.co.y+=.008
        tube('BeltTrim_'+tag,[side(y,z,sg) for y,z in
                             [(-.88,1.022),(.18,1.023),(.90,1.029),(1.23,1.031)]],.008,chrome)
        for suffix,y in [('F',-.02),('R',.99)]:
            w=interp(BODY,y,1)
            box('Handle_'+suffix+'_'+tag,(sg*(w*.965),y,.954),(.028,.18,.035),paint)
        box('MirrorStem_'+tag,(sg*.88,-.75,1.052),(.16,.075,.050),dark)
        box('Mirror_'+tag,(sg*.970,-.76,1.100),(.185,.24,.110),paint)
        # Bonnet creases are paint, not a contrasting graphic.
        tube('BonnetCrease_'+tag,[(sg*.32,-2.18,.875),(sg*.48,-1.63,.971),
                                 (sg*.56,-1.04,1.013)],.006,paint)
    for name,sg,z0,z1 in [('Bumper_F',-1,.205,.590),('Bumper_R',1,.205,.630)]:
        ys=[sg*2.16,sg*2.28,sg*2.3545]
        v=[]
        for y,w in zip(ys,[.852,.827,.735]):
            v.extend([(-w*.97,y,z0),(-w,y,z0+.07),(-w,y,z1),
                      (w,y,z1),(w,y,z0+.07),(w*.97,y,z0)])
        f=[tuple(range(5,-1,-1)),tuple(12+j for j in range(6))]
        for i in range(2):
            f.extend([(i*6+j,(i+1)*6+j,(i+1)*6+(j+1)%6,i*6+(j+1)%6) for j in range(6)])
        mesh(name,v,f,paint)
    box('LowerIntake',(0,-2.350,.323),(1.13,.025,.160),dark)
    box('Plate_F',(0,-2.346,.535),(.520,.022,.112),plate)
    fit_end('Plate_R',[(-.26,.704),(.26,.704),(.26,.827),(-.26,.827)],yellow,1)
    for tag,sg in [('L',1),('R',-1)]:
        panel('CornerIntake_'+tag,[(sg*.65,-2.335,.29),(sg*.77,-2.30,.29),
                                   (sg*.78,-2.30,.52),(sg*.74,-2.32,.50)],dark,(0,-1,0),.008,.03)
        panel('RearReflectorRecess_'+tag,[(sg*.57,2.354,.285),(sg*.735,2.354,.29),
                                        (sg*.73,2.354,.49),(sg*.69,2.354,.46)],
              dark,(0,1,0),.009,.035)
        panel('RearReflector_'+tag,[(sg*.57,2.366,.345),(sg*.72,2.366,.350),
                                  (sg*.72,2.366,.376),(sg*.59,2.366,.371)],
              red,(0,1,0),.009,.035)
    save()

def export():
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    snapshot={o.name:[v.co.copy() for v in o.data.vertices] for o in obs}
    bpy.ops.object.select_all(action=next(i.identifier for i in bpy.ops.object.select_all.get_rna_type().properties['action'].enum_items if i.identifier=='DESELECT'))
    try:
        for ob in obs:
            for v in ob.data.vertices:
                v.co.x*=cb.FX;v.co.y*=cb.FY;v.co.z*=cb.FZ
            ob.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=MASTER[:-6]+'.dae',selected=True,check_existing=False)
        print('EXPORTED',len(obs))
    finally:
        for ob in obs:
            for v,p in zip(ob.data.vertices,snapshot[ob.name]):
                v.co=p
        bpy.context.view_layer.update()

def capture(stem,direction,scale=5.3,perspective=False):
    scene=bpy.context.scene
    try:
        scene.render.engine='BLENDER_WORKBENCH'
    except TypeError as exc:
        raise RuntimeError(str(exc))
    name=P+'_ReviewCamera'
    cam=bpy.data.objects.get(name)
    if cam is None:
        cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        scene.collection.objects.link(cam)
    scene.camera=cam
    enum(cam.data,'type','PERSP' if perspective else 'ORTHO')
    enum(scene.render.image_settings,'file_format','PNG')
    enum(scene.display.shading,'light','STUDIO')
    enum(scene.display.shading,'color_type','MATERIAL')
    enum(scene.display.shading,'background_type','WORLD')
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.20,.20,.20)
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=False
    scene.display.shading.show_specular_highlight=False
    scene.render.resolution_x=1100;scene.render.resolution_y=700
    scene.render.resolution_percentage=100
    cam.data.ortho_scale=scale
    cam.data.lens=54
    target=Vector((0,0,.72))
    cam.location=target+Vector(direction).normalized()*(9 if perspective else 12)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(REF,'model-'+stem+'.png')
    bpy.ops.render.render(write_still=True)

def bounds():
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o)}
          for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    path=os.path.join(REF,'bmw-g20-bounds.json')
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))
