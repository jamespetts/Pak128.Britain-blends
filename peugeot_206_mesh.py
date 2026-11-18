"""Peugeot 206 five-door hatchback, live Stage A from the supplied photographs."""
from pathlib import Path
exec(compile((Path(__file__).parent/"bentley_s1_mesh.py").read_text(),"bentley_s1_mesh.py","exec"))
P="Peugeot206"
REF=OUT.parent/"references/peugeot-206"
FRONT=-1.160
REAR=1.282
BODY=[(-1.88,.54,.62,.64),(-1.77,.71,.73,.77),(-1.48,.79,.85,.88),
      (-1.16,.826,.92,.96),(-.65,.81,.98,1.00),(0,.80,.95,.98),
      (.75,.81,.99,1.02),(1.282,.826,1.00,1.025),(1.60,.79,.98,1.0),
      (1.79,.72,.90,.94),(1.88,.59,.79,.84)]
CAB=[(-.74,.97,.73),(-.45,1.17,.67),(-.10,1.36,.615),
     (.10,1.395,.61),(.65,1.395,.61),(1.02,1.35,.625),
     (1.35,1.13,.69),(1.66,.95,.73),(1.77,.90,.70)]

def roof(y,u):
    h,w=interp(y,CAB);a=abs(u)
    dz=interp(a,[(0,.031),(.5,.025),(.8,.006),(.94,-.018),(1,-.045)])[0]
    return (u*w,y,h+dz)

def side(y,z,s):
    h,w=interp(y,CAB);h-=.045
    loww=min(.77,interp(y,BODY)[0]*.96)
    t=max(0,min(1,(z-.91)/(h-.91)))
    return (s*(loww*(1-t)+w*t),y,z)

def body_tree():
    vs=[];fs=[]
    for o in bpy.context.scene.objects:
        if o.type!="MESH" or not (o.name==P+"_Hull" or o.name==P+"_Tailgate" or o.name.startswith(P+"_Wing")):continue
        j=len(vs);vs.extend(o.matrix_world@v.co for v in o.data.vertices)
        fs.extend(tuple(j+i for i in f.vertices) for f in o.data.polygons)
    return BVHTree.FromPolygons(vs,fs)

def end_surface(tree,x,z,rear=False):
    direction=Vector((0,-1 if rear else 1,0))
    co,no,idx,d=tree.ray_cast(Vector((x,3.5 if rear else -3.5,z)),direction,7.)
    if co is None:raise RuntimeError("No body support for end detail "+str((x,z,rear)))
    # Open split wing panels can have reversed normals; use the visible outer surface.
    if no.dot(direction)>0:no=-no
    return co,no

def wheel(label,s,y):
    x=s*.69;z=.285
    tyre=bpy.data.materials[P+"Tyre"];metal=bpy.data.materials[P+"WheelMetal"];dark=bpy.data.materials[P+"Rubber"]
    rim("_Tyre"+label,x,y,z,[(-.072,.205),(-.072,.25),(-.045,.285),(.045,.285),(.072,.25),(.072,.205)],tyre,32)
    p=Parts();p.rod((x-s*.05,y,z),(x+s*.077,y,z),.212,24);p.make("_WheelDisc"+label,metal)
    p=Parts()
    for i in range(8):
        a=i*math.pi/4
        p.rod((x+s*.078,y+.165*math.sin(a),z+.165*math.cos(a)),
              (x+s*.081,y+.165*math.sin(a),z+.165*math.cos(a)),.027,10)
    p.make("_WheelSlots"+label,dark)
    p=Parts();p.rod((x+s*.075,y,z),(x+s*.087,y,z),.055,16);p.make("_WheelHub"+label,metal)
    join("_Wheel"+label,["_WheelDisc"+label,"_WheelSlots"+label,"_WheelHub"+label])

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    border=[(-.84,-.685),(-.92,-.66),(-.92,-.12),(-.84,-.105),
            (.84,-.105),(.92,-.12),(.92,-.66),(.84,-.685)]
    fitted_panel("_GlassWindscreen",[roof(y,u) for u,y in border],glass)
    shapes=[
        ("Front",[(-.60,.98),(-.32,1.17),(-.07,1.325),(.27,1.325),(.35,.98)]),
        ("Rear",[(.43,.98),(.36,1.325),(.75,1.315),(.99,1.245),(1.20,1.05),(1.14,.98)])]
    for s,h in ((1,"L"),(-1,"R")):
        for label,pts in shapes:fitted_panel("_Glass"+label+h,[side(y,z,s) for y,z in pts],glass)
    pts=[roof(1.055,u) for u in (-.72,-.45,0,.45,.72)]
    pts+=[roof(1.09,.83),roof(1.53,.83)]
    pts+=[roof(1.57,u) for u in (.74,.45,0,-.45,-.74)]
    pts+=[roof(1.53,-.83),roof(1.09,-.83)]
    fitted_panel("_GlassRearScreen",pts,glass)

def build():
    sc=bpy.data.scenes.new("Peugeot206 Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("Peugeot206World")
    paint=mat("Paint",(.72,.73,.74),.18);bright=mat("Brightwork",(.68,.70,.72),.55)
    rubber=mat("Rubber",(.025,.027,.030));mat("Tyre",(.018,.018,.018))
    mat("WheelMetal",(.50,.51,.52),.25);mat("LampLens",(.90,.91,.85))
    mat("TailRed",(.48,.015,.008));glass=mat("Glass",(0.,0.,0.))
    b=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs["Roughness"].default_value=1.;b.inputs["Specular IOR Level"].default_value=0.
    ys=sorted(set([p[0] for p in BODY]+[a+.32*math.cos(math.pi*i/28) for a in (FRONT,REAR) for i in range(29)]))
    vs=[];fs=[]
    for y in ys:
        w,h,wh=interp(y,BODY);arch=.21
        for a in (FRONT,REAR):
            if abs(y-a)<.32:arch=max(arch,.285+math.sqrt(.32**2-(y-a)**2))
        inner=min(.70,w-.045)
        ring=[(0,.21),(.54,.21),(inner,arch),(w-.015,arch),
              (w,max(.64,arch+.025)),(w-.02,wh-.035),(w*.80,wh),(w*.5,h),
              (0,h+.012),(-w*.5,h),(-w*.80,wh),(-w+.02,wh-.035),
              (-w,max(.64,arch+.025)),(-w+.015,arch),(-inner,arch),(-.54,.21)]
        vs.extend((x,y,z) for x,z in ring)
    N=16
    for j in range(len(ys)-1):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple((len(ys)-1)*N+k for k in range(N))])
    shell=mesh("_BodyShell",vs,fs,paint);smooth_mesh(shell,1)
    mx=max(abs(v.co.x) for v in shell.data.vertices)
    shell.data.transform(Matrix.Diagonal((.826/mx,1,1,1)));shell.data.update()
    groups={}
    for f in shell.data.polygons:
        x,y,z=f.center;name="_BodyCentre"
        if abs(x)>.48 and y<-.50:name="_WingFront"+("L" if x>0 else "R")
        elif abs(x)>.48 and y>.82:name="_WingRear"+("L" if x>0 else "R")
        elif y>1.62:name="_Tailgate"
        groups.setdefault(name,[]).append(tuple(f.vertices))
    for name,faces in groups.items():
        used=sorted({i for f in faces for i in f});ids={v:i for i,v in enumerate(used)}
        mesh(name,[tuple(shell.data.vertices[i].co) for i in used],[tuple(ids[i] for i in f) for f in faces],paint)
    bpy.data.objects.remove(shell,do_unlink=True)
    vs=[];fs=[];us=(-1,-.94,-.8,-.5,0,.5,.8,.94,1)
    for y,h,w in CAB:
        loww=min(.77,interp(y,BODY)[0]*.96)
        vs.append((-loww,y,.91));vs.extend(roof(y,u) for u in us);vs.append((loww,y,.91))
    N=len(us)+2
    for j in range(len(CAB)-1):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple((len(CAB)-1)*N+k for k in range(N))])
    mesh("_UpperBody",vs,fs,paint);join("_Hull",["_BodyCentre","_UpperBody"])
    glazing()
    for label,y in (("Front",FRONT),("Rear",REAR)):
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s,y)
    details()
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("Five-door hatchback; wheelbase",REAR-FRONT,"m; the distant three-door was not used for door divisions")

def details():
    paint=bpy.data.materials[P+"Paint"];rubber=bpy.data.materials[P+"Rubber"]
    bright=bpy.data.materials[P+"Brightwork"];lens=bpy.data.materials[P+"LampLens"]
    tree=body_tree()
    # Swept, pointed headlights follow the bonnet/wing surfaces, not a rectangular block.
    lamp=[(.23,.665),(.44,.68),(.71,.87),(.77,.88),(.75,.73),(.62,.65),(.38,.635)]
    for s,h in ((1,"L"),(-1,"R")):
        end_applique("_Headlamp"+h,[(s*x,z) for x,z in lamp],lens,tree,offset=.025)
    end_applique("_UpperGrille",[(-.46,.685),(.46,.685),(.43,.645),(-.43,.645)],rubber,tree,offset=.014)
    end_applique("_BadgeBacking",[(-.065,.72),(.065,.72),(.045,.62),(-.045,.62)],rubber,tree,offset=.018)
    end_applique("_Badge",[(-.030,.70),(.025,.70),(.033,.665),(-.010,.635),(-.028,.645)],bright,tree,offset=.022)
    # Painted bumper lips establish the supplied overall length.
    for label,y in (("Front",-1.839),("Rear",1.839)):
        box("_Bumper"+label,(0,y,.300),(1.43,.160,.14),paint,.060)
    end_applique("_BumperStripFront",[(-.70,.605),(-.75,.565),(-.70,.495),(.70,.495),(.75,.565),(.70,.605)],rubber,tree,offset=.018)
    end_applique("_BumperStripRear",[(-.72,.555),(-.74,.52),(-.69,.45),(.69,.45),(.74,.52),(.72,.555)],rubber,tree,rear=True,offset=.018)
    end_applique("_LowerIntake",[(-.45,.43),(.45,.43),(.37,.345),(-.37,.345)],rubber,tree,offset=.019)
    # Rounded triangular rear lamps wrap from the rear face onto each rear quarter.
    tail=[(.43,.735),(.69,.75),(.765,.87),(.72,.965),(.54,.94),(.45,.83)]
    for s,h in ((1,"L"),(-1,"R")):
        end_applique("_TailLamp"+h,[(s*x,z) for x,z in tail],bpy.data.materials[P+"TailRed"],tree,rear=True,offset=.025)
    # Plate recess and pull handle are separate from the lamps.
    end_applique("_PlateRecess",[(-.31,.715),(.31,.715),(.29,.585),(-.29,.585)],rubber,tree,rear=True,offset=.016)
    end_applique("_TailgateHandle",[(-.30,.735),(.30,.735),(.29,.705),(-.29,.705)],paint,tree,rear=True,offset=.024)
    # A modest spoiler follows the top rear-screen edge; no raised racing wing.
    box("_Spoiler",(0,1.095,1.38),(1.34,.16,.040),paint,.016)
    box("_HighBrakeLamp",(0,1.181,1.375),(.28,.014,.020),bpy.data.materials[P+"TailRed"],.005)
    for s,h in ((1,"L"),(-1,"R")):
        box("_Mirror"+h,(s*.756,-.48,1.035),(.14,.18,.12),rubber,.035)
        p=Parts()
        pts=[]
        for y in (-.47,-.1,.35,.72,1.02):
            w=interp(y,BODY)[0];pts.append((s*(w-.012),y,.60+.02*(y+.47)))
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.020,10)
        p.make("_SideStrip"+h,rubber)
        p=Parts()
        for y,z in ((.20,.905),(1.02,.94)):
            x=s*(interp(y,BODY)[0]-.012)
            p.rod((x,y,z),(x,y+.075,z),.017,10)
        p.make("_DoorHandles"+h,paint)

def camera(label):
    configs={"front":((-4.1,-5.6,3.0),(0,-.1,.76),44),
             "quarter":((-4.6,5.7,2.65),(0,.1,.76),45),
             "rear":((.30,6.7,1.90),(0,.15,.76),45),
             "side":((5.7,-6.0,2.4),(0,0,.76),44)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(7.5*math.sin(a),-7.5*math.cos(a),2.65);target=(0,0,.76);lens=44
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("P206ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("P206ComparisonCamera",bpy.data.cameras.new("P206ComparisonCamera"));bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    versions=bpy.context.preferences.filepaths.save_version
    try:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"peugeot-206.blend"))
    finally:
        bpy.context.preferences.filepaths.save_version=versions

def export_pak():
    before=bounds();backups=[]
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in list(bpy.context.scene.objects):
            if o.type!="MESH" or not o.name.startswith(P):continue
            old=o.data;mw=o.matrix_world.copy();temp=old.copy()
            temp.transform(Matrix.Diagonal((.70942,.56754,.70942,1))@mw)
            backups.append((o,old,mw,temp));o.data=temp;o.matrix_world=Matrix.Identity(4);o.select_set(True)
        bpy.context.view_layer.objects.active=backups[0][0]
        bpy.ops.wm.collada_export(filepath=str(OUT/"peugeot-206.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
