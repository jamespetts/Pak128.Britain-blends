"""Bentley R-Type standard steel saloon, photograph-referenced live Stage A."""
from pathlib import Path
exec(compile((Path(__file__).parent/"bentley_s1_mesh.py").read_text(),"bentley_s1_mesh.py","exec"))
P="BentleyRType"
REF=OUT.parent/"references/bentley-r-type"
FRONT=-1.500
REAR=1.548
# R-Type stations derived from the supplied photographs, not the S1 station table.
# y, half-width, centre deck height, wing crown height.
BODY=[(-2.51,.56,.72,.70),(-2.40,.73,1.08,.86),(-2.15,.83,1.15,.97),
      (-1.82,.884,1.16,1.055),(-1.50,.889,1.16,1.07),(-1.12,.86,1.15,1.02),
      (-.72,.80,1.14,.84),(-.42,.75,1.12,.64),(.05,.735,1.09,1.01),
      (.65,.75,1.09,1.04),(1.15,.83,1.115,1.065),(1.548,.87,1.10,1.10),
      (1.85,.86,1.055,1.045),(2.10,.81,.94,.95),(2.34,.70,.73,.77),(2.51,.56,.48,.55)]
# y, nominal eave height, roof half-width. The transverse crown adds .031 m.
CAB=[(-.50,1.105,.68),(-.255,1.525,.625),(-.10,1.590,.64),
     (.22,1.620,.66),(.86,1.620,.66),(1.15,1.59,.655),(1.35,1.48,.65),
     (1.62,1.12,.70),(1.72,1.06,.71)]

def roof(y,u):
    h,w=interp(y,CAB)
    a=abs(u)
    # Broad crown with rounded shoulders instead of a flat box roof.
    dz=interp(a,[(0,.031),(.55,.026),(.80,.012),(.93,-.017),(1,-.055)])[0]
    return (u*w,y,h+dz)

def side(y,z,s):
    h,w=interp(y,CAB);h-=.055
    loww=min(.735,interp(y,BODY)[0]*.94)
    t=max(0,min(1,(z-1.045)/(h-1.045)))
    return (s*(loww*(1-t)+w*t),y,z)

def split_body(o,material):
    groups={}
    for f in o.data.polygons:
        x,y,z=f.center;name="_BodyCentre"
        if abs(x)>.48 and y<-.43:name="_WingFront"+("L" if x>0 else "R")
        elif abs(x)>.48 and y>.86:
            name="_WingRear"+("L" if x>0 else "R")
            if abs(x)>.81 and 1.10<y<1.98:name="_RearArchSpat"+("L" if x>0 else "R")
        elif y>1.65 and f.normal.z>.20:name="_Boot"
        groups.setdefault(name,[]).append(tuple(f.vertices))
    for name,faces in groups.items():
        used=sorted({i for f in faces for i in f});ids={v:i for i,v in enumerate(used)}
        mesh(name,[tuple(o.data.vertices[i].co) for i in used],[tuple(ids[i] for i in f) for f in faces],material)
    bpy.data.objects.remove(o,do_unlink=True)

def body_tree():
    verts=[];faces=[]
    for o in bpy.context.scene.objects:
        if o.type!="MESH" or not (o.name==P+"_Hull" or o.name==P+"_Boot" or o.name.startswith(P+"_Wing") or o.name.startswith(P+"_RearArchSpat")):continue
        j=len(verts);verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(j+i for i in f.vertices) for f in o.data.polygons)
    return BVHTree.FromPolygons(verts,faces)

def build():
    sc=bpy.context.scene
    if sc.name!="BentleyRType Stage A":
        sc=bpy.data.scenes.new("BentleyRType Stage A");bpy.context.window.scene=sc
        sc.world=bpy.data.worlds.new("BentleyRTypeWorld")
    else:
        for o in list(sc.objects):
            if o.type=="MESH" and o.name.startswith(P):bpy.data.objects.remove(o,do_unlink=True)
    paint=mat("Paint",(.36,.37,.38),.18)
    bright=mat("Brightwork",(.78,.79,.80),.65)
    mat("Tyre",(.018,.018,.018));mat("WheelSteel",(.10,.105,.11),.15)
    mat("GrilleDark",(.018,.020,.022));mat("LampLens",(.92,.93,.89))
    mat("TailRed",(.45,.012,.009));mat("TailAmber",(.65,.12,.008))
    glass=mat("Glass",(0.,0.,0.));glass.roughness=1.
    b=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs["Roughness"].default_value=1.;b.inputs["Specular IOR Level"].default_value=0.
    ys=sorted(set([p[0] for p in BODY]+[a+.425*math.cos(math.pi*i/32) for a in (FRONT,REAR) for i in range(33)]))
    vs=[];fs=[]
    for y in ys:
        w,h,wh=interp(y,BODY);bottom=.255+.045*max(0,(abs(y)-1.95)/.56)
        if -.70<y<1.10:wh=max(wh,h-.035)
        arch=max(.28,bottom+.02)
        for a in (FRONT,REAR):
            if abs(y-a)<.425:arch=max(arch,.38+math.sqrt(.425**2-(y-a)**2))
        inner=min(.745,w-.045)
        separation=max(0,min(1,(-.45-y)/.35))
        valley=h-.035-.17*separation
        ring=[(0,bottom),(.60,bottom),(inner,arch),(w-.018,arch),
              (w,max(.65,arch+.03)),(w-.018,max(wh-.04,arch+.055)),(w*.80,wh),
              (w*.64,valley),(w*.56,valley),(w*.45,h-.015),(0,h),
              (-w*.45,h-.015),(-w*.56,valley),(-w*.64,valley),(-w*.80,wh),
              (-w+.018,max(wh-.04,arch+.055)),(-w,max(.65,arch+.03)),
              (-w+.018,arch),(-inner,arch),(-.60,bottom)]
        vs.extend((x,y,z) for x,z in ring)
    N=20
    for j in range(len(ys)-1):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple((len(ys)-1)*N+k for k in range(N))])
    shell=mesh("_BodyShell",vs,fs,paint);smooth_mesh(shell,1)
    mx=max(abs(v.co.x) for v in shell.data.vertices)
    shell.data.transform(Matrix.Diagonal((.889/mx,1,1,1)));shell.data.update()
    split_body(shell,paint)
    vs=[];fs=[];us=(-1,-.93,-.80,-.55,0,.55,.80,.93,1)
    for y,h,w in CAB:
        loww=min(.735,interp(y,BODY)[0]*.94)
        vs.append((-loww,y,1.045));vs.extend(roof(y,u) for u in us);vs.append((loww,y,1.045))
    N=len(us)+2
    for j in range(len(CAB)-1):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple((len(CAB)-1)*N+k for k in range(N))])
    mesh("_UpperBody",vs,fs,paint)
    join("_Hull",["_BodyCentre","_UpperBody"])
    for label,y in (("Front",FRONT),("Rear",REAR)):
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s,y)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("R-Type wheelbase",REAR-FRONT,"m; overall dimensions calibrated with bumpers and roof")

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    border=[(-.86,-.475),(-.92,-.465),(-.92,-.275),(-.85,-.267),
            (.85,-.267),(.92,-.275),(.92,-.465),(.86,-.475)]
    fitted_panel("_GlassWindscreen",[roof(y,u) for u,y in border],glass)
    shapes=[
        ("Vent",[(-.37,1.145),(-.22,1.47),(-.13,1.49),(-.13,1.145)]),
        ("Front",[(-.065,1.145),(-.065,1.50),(.15,1.53),(.49,1.53),(.49,1.145)]),
        ("Rear",[(.57,1.145),(.57,1.53),(.98,1.52),(1.16,1.45),(1.23,1.34),(1.23,1.145)])]
    for s,h in ((1,"L"),(-1,"R")):
        for label,pts in shapes:
            fitted_panel("_Glass"+label+h,[side(y,z,s) for y,z in pts],glass)
    pts=[roof(1.235,u) for u in (-.66,-.4,0,.4,.66)]
    pts+=[roof(1.27,.72),roof(1.46,.72)]
    pts+=[roof(1.49,u) for u in (.64,.4,0,-.4,-.64)]
    pts+=[roof(1.46,-.72),roof(1.27,-.72)]
    fitted_panel("_GlassRearScreen",pts,glass)
    # A narrow polished border is placed just outside the black screen edge.
    tree=body_tree();p=Parts();points=[]
    for u,y in border:
        co,no,idx,d=tree.find_nearest(Vector(roof(y,u)));points.append(co+no*.017)
    for a,b in zip(points,points[1:]+points[:1]):p.rod(a,b,.006,8)
    p.make("_WindscreenSurround",bpy.data.materials[P+"Brightwork"])

def details():
    paint=bpy.data.materials[P+"Paint"];bright=bpy.data.materials[P+"Brightwork"]
    dark=bpy.data.materials[P+"GrilleDark"];lens=bpy.data.materials[P+"LampLens"]
    outline=[(-.285,.34),(-.32,.38),(-.33,1.095),(-.29,1.17),(-.15,1.215),(0,1.23),
             (.15,1.215),(.29,1.17),(.33,1.095),(.32,.38),(.285,.34)]
    N=len(outline);vs=[(x,y,z) for y in (-2.53,-2.43) for x,z in outline]
    fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
    fs.extend((i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N))
    mesh("_GrilleShell",vs,fs,bright)
    mesh("_GrilleCore",[(x*.88,-2.540,.77+(z-.77)*.92) for x,z in outline],[tuple(range(N))],dark)
    p=Parts()
    for i in range(-9,10):
        x=i*.030;top=1.19-.26*abs(x)
        p.rod((x,-2.549,.385),(x,-2.549,top),.0045,6)
    p.make("_GrilleBars",bright)
    tree=body_tree()
    for s,h in ((1,"L"),(-1,"R")):
        # Freestanding headlamp pods beside the upright grille.
        p=Parts();p.rod((s*.49,-2.20,.94),(s*.49,-2.505,.94),.115,24);p.make("_Headlamp"+h,paint)
        p=Parts();p.rod((s*.49,-2.500,.94),(s*.49,-2.527,.94),.116,24);p.make("_HeadlampRim"+h,bright)
        p=Parts();p.rod((s*.49,-2.528,.94),(s*.49,-2.535,.94),.100,24);p.make("_HeadlampLens"+h,lens)
        p=Parts();p.rod((s*.63,-2.40,.43),(s*.63,-2.49,.43),.064,20);p.make("_AuxLamp"+h,bright)
        p=Parts();p.rod((s*.63,-2.491,.43),(s*.63,-2.498,.43),.053,20);p.make("_AuxLampLens"+h,lens)
    for label,y in (("Front",-2.545),("Rear",2.545)):
        box("_Bumper"+label,(0,y,.31),(1.70,.092,.105),bright,.035)
        for s,h in ((1,"L"),(-1,"R")):
            box("_Overrider"+label+h,(s*.49,y,.36),(.080,.092,.255),bright,.025)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.72,2.39,.49),(s*.72,2.47,.49),.043,16);p.make("_TailLamp"+h,bpy.data.materials[P+"TailRed"])
    # A modest sill strip and belt moulding, fitted to the photographed waist.
    p=Parts()
    for s in (-1,1):
        p.rod((s*.758,-.38,.31),(s*.758,1.05,.31),.012,8)
        for y in (.18,.92):p.rod((s*.738,y,1.05),(s*.738,y+.12,1.05),.008,8)
    p.make("_SillAndHandles",bright)
    # Flying-B represented as a small solid badge, not a texture.
    p=Parts();p.rod((0,-2.35,1.225),(0,-2.35,1.28),.012,8)
    p.rod((-.045,-2.35,1.28),(.045,-2.35,1.28),.009,6)
    p.make("_BonnetBadge",bright)

def camera(label):
    configs={"near":((5.8,-6.3,2.65),(0,0,.85),43),
             "off":((-4.6,-6.5,2.45),(0,0,.85),42),
             "rear":((-5.0,6.0,2.75),(0,.20,.85),42),
             "front":((2.8,-6.5,2.55),(0,-.15,.85),39)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(9.5*math.sin(a),-9.5*math.cos(a),3.05);target=(0,0,.85);lens=43
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("RTypeComparisonCamera")
    if not o:
        o=bpy.data.objects.new("RTypeComparisonCamera",bpy.data.cameras.new("RTypeComparisonCamera"));bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"bentley-r-type.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"bentley-r-type.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
