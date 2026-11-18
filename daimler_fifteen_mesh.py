"""Daimler Fifteen six-light saloon, live Blender Stage A photographic geometry."""
from pathlib import Path
exec(compile((Path(__file__).parent/"wolseley_16_20_mesh.py").read_text(),"wolseley_16_20_mesh.py","exec"))
P="DaimlerFifteen"
REF=OUT.parent/"references/daimler-fifteen"
FRONT=-1.390
REAR=1.390
GLASS_CHECKS={}

def loft(suffix,rings,material):
    N=len(rings[0]);vs=[v for r in rings for v in r]
    fs=[tuple(reversed(range(N))),tuple((len(rings)-1)*N+i for i in range(N))]
    for j in range(len(rings)-1):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    return mesh(suffix,vs,fs,material)

def wheel(label,x,y,z,sign=1):
    tyre=bpy.data.materials[P+"Tyre"];metal=bpy.data.materials[P+"WheelMetal"];bright=bpy.data.materials[P+"Brightwork"]
    rim("_Tyre"+label,x,y,z,[(-.075,.285),(-.075,.345),(-.048,.39),(.048,.39),(.075,.345),(.075,.285)],tyre,40)
    rim("_Rim"+label,x,y,z,[(-.05,.265),(-.05,.295),(.05,.295),(.05,.265)],metal,40)
    p=Parts();p.rod((x-.065,y,z),(x+.065,y,z),.063,12)
    for i in range(24):
        a=i*2*math.pi/24
        for side in (-1,1):
            t=a+side*.29
            p.rod((x+side*.048,y+.052*math.sin(t),z+.052*math.cos(t)),
                  (x,y+.275*math.sin(a),z+.275*math.cos(a)),.0038,5)
    p.make("_Spokes"+label,metal)
    p=Parts();p.rod((x+sign*.062,y,z),(x+sign*.085,y,z),.068,20);p.make("_Hubcap"+label,bright)
    join("_Wheel"+label,["_Rim"+label,"_Spokes"+label,"_Hubcap"+label])

def wing(suffix,s,profile):
    rings=[]
    # Crown and rounded edges provide the wide, bulbous separate wings in A-D.
    for y,z in profile:
        rings.append([(s*x,y,z+dz) for x,dz in
                     ((.48,-.030),(.53,.005),(.65,.025),(.78,.005),(.85,-.050),
                      (.85,-.075),(.78,-.020),(.65,0),(.53,-.020),(.48,-.055))])
    return loft(suffix,rings,bpy.data.materials[P+"WingBlack"])

def chamfer(points,t=.06):
    out=[]
    for i,p in enumerate(points):
        p=Vector(p);a=Vector(points[i-1]);b=Vector(points[(i+1)%len(points)])
        out.extend([tuple(p+(a-p)*t),tuple(p+(b-p)*t)])
    return out

def panel(suffix,base,normal):
    normal=Vector(normal).normalized()
    pts=[tuple(Vector(p)+normal*.015) for p in base]
    mesh(suffix,pts,[tuple(range(len(pts)))],bpy.data.materials[P+"Glass"])
    GLASS_CHECKS[P+suffix]={"normal":list(normal),"base":[list(p) for p in base],"clearance":.015}

def glazing():
    # Side supporting surfaces: x = +/- (0.68 - 0.10*(z-1.12)).
    shapes={
        "Front":[(-.33,1.18),(.40,1.18),(.40,1.625),(-.145,1.625)],
        "Rear":[(.48,1.18),(1.105,1.18),(1.105,1.625),(.48,1.625)],
        "Quarter":[(1.185,1.18),(1.755,1.18),(1.675,1.625),(1.185,1.625)]}
    for s,h in ((1,"L"),(-1,"R")):
        for label,shape in shapes.items():
            yz=chamfer(shape,.055)
            base=[(s*(.68-.10*(z-1.12)),y,z) for y,z in yz]
            panel("_Glass"+label+h,base,(s,0,.10))
    # Full-width windscreen on the forward sloping body face; visible from the front.
    xz=chamfer([(-.565,1.19),(.565,1.19),(.53,1.625),(-.53,1.625)],.045)
    panel("_GlassWindscreen",[(x,-.45+(z-1.12)*.23/.56,z) for x,z in xz],(0,-1,.23/.56))
    xz=chamfer([(-.45,1.22),(.45,1.22),(.44,1.57),(-.44,1.57)],.09)
    panel("_GlassRearScreen",[(x,1.90-(z-1.12)*.10/.56,z) for x,z in xz],(0,1,.10/.56))

def build():
    sc=bpy.data.scenes.new("DaimlerFifteen Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("DaimlerFifteenWorld")
    paint=mat("Paint",(.36,.37,.38),.18)
    black=mat("WingBlack",(.023,.025,.030),.18)
    roof=mat("RoofBlack",(.025,.027,.032))
    steel=mat("Steel",(.055,.060,.065),.15)
    bright=mat("Brightwork",(.72,.74,.75),.7)
    mat("WheelMetal",(.035,.037,.040),.2);mat("Tyre",(.018,.018,.018))
    glass=mat("Glass",(0.,0.,0.))
    b=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs["Roughness"].default_value=1.;b.inputs["Specular IOR Level"].default_value=0.
    lens=mat("LampLens",(.88,.90,.86));rear=mat("TailLens",(.36,.012,.008))
    tread=mat("BoardTread",(.045,.045,.045));trunk=mat("LuggageLeather",(.035,.032,.028))
    names=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_Chassis"+h,(s*.43,.04,.29),(.075,3.87,.11),steel,.015);names.append("_Chassis"+h)
        box("_Board"+h,(s*.68,.40,.355),(.34,1.85,.065),black,.018)
        box("_BoardTread"+h,(s*.68,.40,.395),(.30,1.80,.018),tread,.006)
        box("_BoardEdge"+h,(s*.84,.40,.385),(.018,1.85,.035),bright,.006)
    # Lower body tapers below the belt, with rounded rear corners.
    rings=[]
    for y,w,bz,tz in ((-.48,.63,.40,1.12),(.30,.68,.39,1.12),(1.36,.68,.43,1.12),(1.80,.65,.46,1.12),(1.94,.57,.54,1.12)):
        rings.append([(-w+.06,y,bz),(-w,y,bz+.10),(-w,y,tz),(w,y,tz),(w,y,bz+.10),(w-.06,y,bz)])
    loft("_LowerBody",rings,paint);names.append("_LowerBody")
    # Long gently crowned bonnet; no louvres.
    rings=[]
    for y,w,h in ((-1.84,.36,1.205),(-1.18,.405,1.225),(-.48,.575,1.17)):
        rings.append([(-w,y,.52),(-w,y,h-.065),(-w*.65,y,h-.010),(0,y,h+.012),
                      (w*.65,y,h-.010),(w,y,h-.065),(w,y,.52)])
    loft("_Bonnet",rings,paint);names.append("_Bonnet")
    # Cabin surfaces are planar below the eaves for exact panel clearance.
    bottom=[(-.68,-.45,1.12),(.68,-.45,1.12),(.68,1.90,1.12),(-.68,1.90,1.12)]
    top=[(-.624,-.22,1.68),(.624,-.22,1.68),(.624,1.80,1.68),(-.624,1.80,1.68)]
    vs=bottom+top
    fs=[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
    o=mesh("_Cabin",vs,fs,roof)
    mod=o.modifiers.new("Rounded coachwork corners",'BEVEL');mod.width=.055;mod.segments=3
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    names.append("_Cabin")
    # Rounded roof cap: curved across the car and around its fore/aft edges.
    rings=[]
    for y,shrink,rise in ((-.25,.015,-.005),(-.15,0,.075),(.04,0,.105),(1.53,0,.105),(1.75,.01,.070),(1.83,.035,-.005)):
        rings.append([(-.624+shrink,y,1.675),(-.60+shrink,y,1.71+rise*.15),
                      (-.50+shrink,y,1.715+rise*.65),(0,y,1.715+rise),
                      (.50-shrink,y,1.715+rise*.65),(.60-shrink,y,1.71+rise*.15),(.624-shrink,y,1.675)])
    loft("_Roof",rings,roof);names.append("_Roof")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.69,y,.39),(.69,y,.39),.035);p.make("_Axle"+label,steel);names.append("_Axle"+label)
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s*.65,y,.39,s)
    join("_Hull",names)
    glazing()
    box("_SpareMount",(-.64,-.56,.64),(.24,.11,.10),steel,.01)
    wheel("Spare",-.745,-.56,.65,-1)
    front=[(-2.04,.59),(-1.96,.70),(-1.82,.82),(-1.64,.885),(-1.43,.91),(-1.22,.89),
           (-1.04,.81),(-.88,.63),(-.73,.46),(-.57,.39)]
    rearprofile=[(.88,.39),(1.01,.58),(1.17,.79),(1.37,.87),(1.56,.83),(1.74,.68),(1.91,.43)]
    for s,h in ((1,"L"),(-1,"R")):
        wing("_WingFront"+h,s,front);wing("_WingRear"+h,s,rearprofile)
    # Tall Daimler shell and twin black cores with central polished division.
    outline=[(-.35,.35),(-.38,.40),(-.38,1.13),(-.33,1.205),(-.20,1.25),(0,1.265),
             (.20,1.25),(.33,1.205),(.38,1.13),(.38,.40),(.35,.35)]
    def prism(suffix,points,y0,y1,m):
        N=len(points);v=[(x,y,z) for y in (y0,y1) for x,z in points]
        f=[tuple(reversed(range(N))),tuple(range(N,2*N))]
        f.extend((i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N))
        return mesh(suffix,v,f,m)
    prism("_RadiatorShell",outline,-1.93,-1.81,bright)
    for s,h in ((1,"L"),(-1,"R")):
        opening=[(s*x,z) for x,z in ((.025,.395),(.325,.395),(.34,.43),(.34,1.10),(.30,1.145),(.025,1.16))]
        prism("_RadiatorCore"+h,opening,-1.939,-1.932,steel)
    # Actual raised grooves across the fluted top; deliberately coarse for the detail budget.
    p=Parts()
    for i in range(-10,11):
        x=i*.032;z=1.258-.23*x*x
        p.rod((x,-1.931,z-.105),(x,-1.928,z-.008),.0055,6)
    p.make("_RadiatorFlutes",bright)
    p=Parts();p.rod((0,-1.86,1.255),(0,-1.86,1.29),.033,16);p.make("_RadiatorCap",steel)
    p=Parts();p.rod((-.57,-1.82,.88),(.57,-1.82,.88),.018)
    for s in (-1,1):p.rod((s*.49,-1.82,.85),(s*.49,-1.82,1.015),.018)
    p.make("_LampSupports",bright)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.51,-1.77,1.015),(s*.51,-1.97,1.015),.155,24);p.make("_Headlamp"+h,bright)
        p=Parts();p.rod((s*.51,-1.971,1.015),(s*.51,-1.980,1.015),.137,24);p.make("_HeadlampLens"+h,lens)
        p=Parts();p.rod((s*.28,-1.96,.47),(s*.28,-2.055,.47),.085,20);p.make("_AuxLamp"+h,bright)
        p=Parts();p.rod((s*.28,-2.056,.47),(s*.28,-2.063,.47),.070,20);p.make("_AuxLampLens"+h,lens)
        p=Parts();p.rod((s*.65,-1.18,.91),(s*.65,-1.18,.985),.023)
        p.rod((s*.65,-1.15,.985),(s*.65,-1.24,.985),.041,16);p.make("_WingLamp"+h,bright)
    box("_FrontBumper",(0,-2.125,.30),(1.66,.065,.085),bright,.025)
    box("_BumperInset",(0,-2.162,.30),(1.56,.012,.045),black,.005)
    p=Parts()
    for s in (-1,1):p.rod((s*.45,-1.85,.28),(s*.56,-2.13,.30),.020)
    p.make("_BumperBrackets",steel)
    # C shows a separate rectangular luggage trunk, not a sloping integral boot.
    box("_LuggageTrunk",(0,2.085,.67),(1.12,.43,.55),trunk,.035)
    p=Parts()
    for x in (-.40,.40):
        p.rod((x,1.79,.39),(x,2.28,.39),.017)
        p.rod((x,2.28,.39),(x,2.28,.91),.009)
    p.make("_TrunkRack",steel)
    for s,h in ((1,"L"),(-1,"R")):
        box("_TrunkLatch"+h,(s*.39,2.306,.79),(.045,.012,.09),bright,.006)
        box("_RearBumper"+h,(s*.68,1.99,.32),(.30,.06,.075),bright,.018)
        p=Parts();p.rod((s*.72,1.84,.51),(s*.72,1.90,.51),.046,16);p.make("_TailLamp"+h,rear)
    # Door handles are visible landmarks but no upholstery or bonnet louvres.
    p=Parts()
    for s in (-1,1):
        for y in (.27,1.00):p.rod((s*.697,y,1.045),(s*.697,y+.11,1.045),.010)
    p.make("_DoorHandles",bright)
    p=Parts()
    for s in (-1,1):
        for y in (.445,1.15):
            p.rod((s*.684,y,.47),(s*.684,y,1.115),.0035,6)
    p.make("_DoorJoints",steel)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("Wheelbase",REAR-FRONT,"track 1.300; overall dimensions estimated")

def camera(label):
    configs={"a":((-4.8,-6.6,2.85),(0,0,.90),43),
             "b":((4.0,-6.6,2.30),(0,-.05,.90),44),
             "c":((4.9,6.0,2.65),(0,.25,.95),44),
             "d":((-5.0,-6.3,3.1),(0,0,.90),43)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(8.5*math.sin(a),-8.5*math.cos(a),3.15);target=(0,0,.90);lens=43
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("DaimlerComparisonCamera")
    if not o:
        o=bpy.data.objects.new("DaimlerComparisonCamera",bpy.data.cameras.new("DaimlerComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"daimler-fifteen.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"daimler-fifteen.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
