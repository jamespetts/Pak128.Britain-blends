"""UK NHW11 Prius saloon, Stage A; shape referenced to supplied photographs 1-3.

Dimensions supplied by the commissioning session from Toyota GB 2003 comparison
table: 4.315 x 1.695 x 1.475 m, wheelbase 2.550 m. Photo 1 is oblique,
not an orthographic drawing. Neutral paint is a working material, not a livery.
"""
import os
import math
import json
import bpy
import bmesh
from mathutils import Vector
import car_builder as cb

P = 'ToyotaPriusXW10'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'toyota-prius-xw10.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'toyota-prius-xw10')
BODY = [(-2.135,.690,.725),(-2.060,.765,.790),(-1.850,.820,.865),
        (-1.500,.844,.935),(-1.290,.8475,.962),(-1.080,.8475,.990),
        (-.500,.8475,.998),(.450,.8475,1.010),(1.050,.844,1.025),
        (1.400,.830,1.030),(1.750,.805,1.020),(2.050,.760,.995),
        (2.135,.705,.950)]
ROOF = [(-1.110,.995,.780),(-.910,1.151,.744),(-.650,1.347,.699),
        (-.450,1.428,.675),(-.200,1.450,.670),(.250,1.450,.670),
        (.550,1.434,.679),(.790,1.375,.697),(1.050,1.235,.733),
        (1.420,1.030,.780)]
AXLES = (-1.290, 1.260)


def interp(st,y,k):
    for a,b in zip(st,st[1:]):
        if a[0]<=y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return a[k]*(1-t)+b[k]*t
    return st[0 if y<st[0][0] else -1][k]


def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))


def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])


def loft(n,rings,m):
    count=len(rings[0])
    f=[tuple(range(count-1,-1,-1)),
       tuple((len(rings)-1)*count+j for j in range(count))]
    for i in range(len(rings)-1):
        f.extend([(i*count+j,(i+1)*count+j,(i+1)*count+(j+1)%count,
                   i*count+(j+1)%count) for j in range(count)])
    return mesh(n,[p for r in rings for p in r],f,m)


def panel(n,pts,m,normal,proud=.015,depth=.030):
    normal=Vector(normal).normalized()
    v=[Vector(p)+normal*proud for p in pts]
    k=len(v)
    return mesh(n,[tuple(p) for p in v]+[tuple(p-normal*depth) for p in v],
                [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+
                [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)


def grid_panel(n,rows,m,normal):
    """Closed sampled panel; visible surface offset exactly 15 mm."""
    normal=Vector(normal).normalized()
    v=[Vector(p)+normal*.015 for r in rows for p in r]
    k=len(v); cols=len(rows[0]); count=len(rows)
    f=[]
    for i in range(count-1):
        for j in range(cols-1):
            q=(i*cols+j,i*cols+j+1,(i+1)*cols+j+1,(i+1)*cols+j)
            f.extend([q,tuple(a+k for a in reversed(q))])
    rim=list(range(cols))+[i*cols+cols-1 for i in range(1,count)]
    rim += [(count-1)*cols+j for j in range(cols-2,-1,-1)]
    rim += [i*cols for i in range(count-2,0,-1)]
    f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
    return mesh(n,[tuple(p) for p in v]+[tuple(p-normal*.030) for p in v],f,m)


def tube(n,pts,r,m):
    v=[]
    for i,p in enumerate(pts):
        t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
        a=t.cross(Vector((0,0,1)))
        if a.length<.01:
            a=t.cross(Vector((0,1,0)))
        a.normalize(); b=t.cross(a).normalized()
        v.extend([tuple(Vector(p)+r*(a*math.cos(j*math.tau/8)+
                                    b*math.sin(j*math.tau/8))) for j in range(8)])
    f=[tuple(range(7,-1,-1)),tuple((len(pts)-1)*8+j for j in range(8))]
    for i in range(len(pts)-1):
        f.extend([(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j)
                  for j in range(8)])
    return mesh(n,v,f,m)


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def shell():
    scene=bpy.data.scenes.get(P+'StageA') or bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for o in list(scene.objects):
        if o.name.startswith(P+'_'):
            bpy.data.objects.remove(o,do_unlink=True)
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                     ('Hub',(.56,.56,.56)),('Lamp',(.9,.9,.86)),
                     ('Tail',(.72,.008,.012)),('Amber',(.95,.29,.015)),
                     ('Plate',(.88,.88,.86)),('RearPlate',(.9,.67,.025))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    # Arch radius only 24 mm greater than tyre radius; no oversized openings.
    ys=sorted(set([r[0] for r in BODY]+[cy+.312*math.cos(i*math.pi/24)
                  for cy in AXLES for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.205
        for cy in AXLES:
            d=abs(y-cy)
            if d<.312:
                under=max(under,.288+math.sqrt(max(0,.312**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(.36,under+.010)),
                      (-w*.996,y,max(z-.115,under+.020)),(-w*.94,y,z-.008),
                      (-w*.55,y,z+.016),(0,y,z+.027),
                      (w*.55,y,z+.016),(w*.94,y,z-.008),
                      (w*.996,y,max(z-.115,under+.020)),(w,y,max(.36,under+.010)),
                      (w*.97,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.785,y,.982),(-w,y,z),(0,y,z+.025),
                            (w,y,z),(.785,y,.982)] for y,z,w in ROOF],paint)
    save()


def side(y,z,sg):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    t=(z-.982)/max(.001,top-.982)
    return (sg*(.785*(1-t)+w*t),y,z)


def glazing():
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-1.060,-.480,(0,-.67,.74)),
                              ('RearScreen',.850,1.360,(0,.55,.84))]:
        ys=sorted(set([y0,y1]+[r[0] for r in ROOF if y0<r[0]<y1]))
        rows=[]
        for y in ys:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            rows.append([(x,y,z+.025*(1-abs(x)/w))
                         for x in [-w+.05,0,w-.05]])
        grid_panel(name,rows,glass,normal)
    for sg,tag in [(1,'L'),(-1,'R')]:
        # Edges remain 5-7 cm below the local roof, including every slope break.
        for name,ys in [('FrontDoorGlass',[-1.035,-.910,-.650,-.450,-.200,.030]),
                        ('RearDoorGlass',[.105,.250,.550,.790,.880]),
                        ('QuarterGlass',[.925,1.050,1.180,1.250])]:
            rows=[]
            for y in ys:
                top=interp(ROOF,y,1)-.055
                bottom=1.015
                rows.append([side(y,z,sg) for z in [bottom,(top+bottom)/2,top]])
            grid_panel(name+'_'+tag,rows,glass,(sg,0,.23))
    save()


def projected(n,xz,m,sg):
    """Applique following the actual rounded front/rear supporting surface."""
    ob=panel(n,[(x,sg*2.135,z) for x,z in xz],m,(0,sg,0))
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=7,use_grid_fill=True)
    bm.to_mesh(ob.data);bm.free()
    hull=bpy.data.objects[P+'_Hull']
    for v in ob.data.vertices:
        x,y,z=v.co
        hit,loc,normal,index=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
        if not hit:
            raise RuntimeError('No lamp support: '+n+str((x,z)))
        layer=.007 if n.startswith('ReverseLamp') else 0.0
        v.co=loc+normal*(sg*(y-sg*2.135)+layer)
    return ob


def details():
    paint,glass,dark,hub,lamp,red,amber,white,yellow=[bpy.data.materials[P+n] for n in
        ['Paint','Glass','Rubber','Hub','Lamp','Tail','Amber','Plate','RearPlate']]
    for sg,tag in [(1,'L'),(-1,'R')]:
        for ax,cy in zip(['F','R'],AXLES):
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.8025,cy,.288,.288,.175,[dark,hub])
        # Large swept clear headlamps; rear triangles follow curved tail.
        projected('Headlamp_'+tag,[(sg*x,z) for x,z in
                  [(.295,.735),(.715,.735),(.752,.822),(.705,.914),(.570,.895)]],lamp,-1)
        projected('Taillamp_'+tag,[(sg*x,z) for x,z in
                  [(.435,.645),(.718,.653),(.757,.737),(.708,.884),(.628,.986)]],red,1)
        projected('ReverseLamp_'+tag,[(sg*x,z) for x,z in
                  [(.481,.755),(.725,.769),(.690,.839),(.571,.828)]],lamp,1)
        for i,y in enumerate([-.12,.84]):
            box('Handle_%s_%d'%(tag,i),(sg*.845,y,.918),(.024,.150,.039),paint)
        box('SideIndicator_'+tag,(sg*.846,-1.12,.820),(.022,.061,.035),amber)
        box('MirrorStem_'+tag,(sg*.807,-.93,1.055),(.100,.105,.050),dark)
        ob=box('Mirror_'+tag,(sg*.884,-.920,1.102),(.170,.170,.118),paint)
        mod=ob.modifiers.new('Mirror curvature','BEVEL');mod.width=.028;mod.segments=3
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        tube('DoorSeamFront_'+tag,[(sg*.849,.065,z) for z in [1.0,.65,.24]],.0025,dark)
        tube('DoorSeamRear_'+tag,[(sg*.838,1.30,1.01),(sg*.848,1.28,.72),
                                (sg*.844,1.02,.25)],.0025,dark)
        # The small triangular vent aft of the side glass appears in rear photo.
        panel('CabinVent_'+tag,[side(y,z,sg) for y,z in
              [(1.29,1.043),(1.38,1.043),(1.29,1.105)]],dark,(sg,0,.2),.012,.025)
    # Rounded body-colour bumper shells; no grey JDM bumper surfaces.
    for name,sg in [('F',-1),('R',1)]:
        rings=[]
        for a,w in [(1.780,.811),(2.050,.777),(2.1455,.700)]:
            y=sg*a
            rings.append([(-w*.95,y,.255),(-w,y,.36),(-w,y,.570),
                          (-w*.97,y,.650),(w*.97,y,.650),
                          (w,y,.570),(w,y,.36),(w*.95,y,.255)])
        loft('Bumper_'+name,rings,paint)
    panel('Grille_L',[(-.285,-2.140,.735),(-.050,-2.140,.726),
                     (-.075,-2.140,.779),(-.280,-2.140,.780)],dark,(0,-1,0),.009,.025)
    panel('Grille_R',[(.285,-2.140,.735),(.050,-2.140,.726),
                     (.075,-2.140,.779),(.280,-2.140,.780)],dark,(0,-1,0),.009,.025)
    panel('LowerIntake',[(-.560,-2.150,.305),(.560,-2.150,.305),
                        (.530,-2.150,.440),(-.530,-2.150,.440)],dark,(0,-1,0),.007,.030)
    box('Plate_F',(0,-2.148,.487),(.345,.019,.115),white)
    projected('Plate_R',[(-.190,.697),(.190,.697),(.190,.807),(-.190,.807)],yellow,1)
    # Calibrate only extremities; preserve the wheelbase and cabin stations.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            if abs(v.co.y)>1.75:
                v.co.y=sg*(1.75+(abs(v.co.y)-1.75)*(2.1575-1.75)/(ends[sg]-1.75))
    save()


def export():
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    snapshot={o.name:[v.co.copy() for v in o.data.vertices] for o in objects}
    bpy.ops.object.select_all(action='DESELECT')
    try:
        for o in objects:
            for v in o.data.vertices:
                v.co.x*=cb.FX;v.co.y*=cb.FY;v.co.z*=cb.FZ
            o.select_set(True)
        bpy.context.view_layer.objects.active=objects[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=MASTER[:-6]+'.dae',selected=True,check_existing=False)
        print('EXPORTED',len(objects))
    finally:
        for o in objects:
            for v,p in zip(o.data.vertices,snapshot[o.name]):
                v.co=p
        bpy.context.view_layer.update()


def bounds():
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o)}
          for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    path=os.path.join(REF,'toyota-prius-xw10-bounds.json')
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))


def capture(stem,direction,scale=5.2,perspective=False):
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
    for owner,prop,wanted in [(cam.data,'type','PERSP' if perspective else 'ORTHO'),
        (scene.render.image_settings,'file_format','PNG'),
        (scene.display.shading,'light','STUDIO'),(scene.display.shading,'color_type','MATERIAL'),
        (scene.display.shading,'background_type','WORLD')]:
        vals=[i.identifier for i in owner.bl_rna.properties[prop].enum_items]
        setattr(owner,prop,next(v for v in vals if v==wanted))
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.20,.20,.20)
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=False
    scene.display.shading.show_specular_highlight=False
    scene.render.resolution_x=1000;scene.render.resolution_y=650
    scene.render.resolution_percentage=100
    cam.data.ortho_scale=scale;cam.data.lens=48
    target=Vector((0,0,.73))
    cam.location=target+Vector(direction).normalized()*(6.6 if perspective else 12)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(REF,'model-'+stem+'.png')
    bpy.ops.render.render(write_still=True)
