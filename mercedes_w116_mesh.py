"""W116 standard SE saloon, photograph-referenced live Blender Stage A."""
from pathlib import Path
exec(compile((Path(__file__).parent/"daimler_fifteen_mesh.py").read_text(),"daimler_fifteen_mesh.py","exec"))
P="MercedesW116"
REF=OUT.parent/"references/mercedes-w116"
FRONT=-1.250
REAR=1.484
BODY=[(-2.40,.88,.90),(-2.15,.91,.94),(-1.50,.915,.96),(-.40,.905,.97),
      (.50,.905,.97),(1.484,.915,.95),(2.15,.91,.93),(2.40,.88,.90)]
GLASS_CHECKS={}

def wheel(label,s,y):
    x=s*.76;z=.33
    tyre=bpy.data.materials[P+"Tyre"];metal=bpy.data.materials[P+"WheelMetal"]
    bright=bpy.data.materials[P+"Brightwork"];dark=bpy.data.materials[P+"Rubber"]
    rim("_Tyre"+label,x,y,z,[(-.080,.235),(-.080,.29),(-.05,.33),(.05,.33),(.080,.29),(.080,.235)],tyre,32)
    p=Parts();p.rod((x-.065,y,z),(x+s*.083,y,z),.239,32);p.make("_WheelDisc"+label,metal)
    rim("_WheelRim"+label,x,y,z,[(s*.080,.216),(s*.080,.245),(s*.090,.245),(s*.090,.216)],bright,32)
    p=Parts()
    for i in range(14):
        a=i*2*math.pi/14
        cy=y+.194*math.sin(a);cz=z+.194*math.cos(a)
        p.rod((x+s*.085,cy,cz),(x+s*.088,cy,cz),.020,8)
    p.make("_WheelSlots"+label,dark)
    p=Parts();p.rod((x+s*.081,y,z),(x+s*.105,y,z),.068,20);p.make("_WheelHub"+label,bright)
    join("_Wheel"+label,["_WheelDisc"+label,"_WheelRim"+label,"_WheelSlots"+label,"_WheelHub"+label])

def side_x(z):
    return .855-.135*(z-.97)/.415

def glazing():
    shapes={
        "Front":[(-.275,1.005),(.67,1.005),(.67,1.34),(.115,1.34)],
        "Rear":[(.75,1.005),(1.22,1.005),(1.095,1.34),(.75,1.34)],
        "Quarter":[(1.285,1.005),(1.555,1.005),(1.16,1.315)]}
    for s,h in ((1,"L"),(-1,"R")):
        for label,shape in shapes.items():
            shape=chamfer(shape,.035)
            panel("_Glass"+label+h,[(s*side_x(z),y,z) for y,z in shape],(s,0,.135/.415))
    points=chamfer([(-.755,1.015),(.755,1.015),(.655,1.34),(-.655,1.34)],.035)
    panel("_GlassWindscreen",[(x,-.36+(z-.97)*.46/.415,z) for x,z in points],(0,-1,.46/.415))
    points=chamfer([(-.70,1.015),(.70,1.015),(.635,1.33),(-.635,1.33)],.045)
    panel("_GlassRearScreen",[(x,1.66-(z-.97)*.54/.415,z) for x,z in points],(0,1,.54/.415))
    p=Parts()
    for o in bpy.context.scene.objects:
        if not o.name.startswith(P+"_Glass"):continue
        pts=[o.matrix_world@v.co for v in o.data.vertices]
        for a,b in zip(pts,pts[1:]+pts[:1]):p.rod(a,b,.0045,6)
    p.make("_WindowSurrounds",bpy.data.materials[P+"Brightwork"])

def build():
    sc=bpy.data.scenes.new("MercedesW116 Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("MercedesW116World")
    paint=mat("Paint",(.36,.37,.38),.18)
    bright=mat("Brightwork",(.77,.79,.80),.65)
    rubber=mat("Rubber",(.022,.024,.026))
    mat("Tyre",(.018,.018,.018));mat("WheelMetal",(.48,.50,.51),.4)
    lens=mat("LampLens",(.87,.88,.79));amber=mat("AmberLens",(.75,.17,.008))
    mat("TailRed",(.43,.010,.007));glass=mat("Glass",(0.,0.,0.))
    b=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs["Roughness"].default_value=1.;b.inputs["Specular IOR Level"].default_value=0.
    ys=sorted(set([p[0] for p in BODY]+[a+.365*math.cos(math.pi*i/28) for a in (FRONT,REAR) for i in range(29)]))
    vs=[];fs=[]
    for y in ys:
        w,h=interp(y,BODY);arch=.235
        for a in (FRONT,REAR):
            if abs(y-a)<.365:arch=max(arch,.33+math.sqrt(.365**2-(y-a)**2))
        # Crisp shoulder and slightly tucked sill, with real wheel openings.
        flare=.020*max(max(0,1-abs(y-a)/.50) for a in (FRONT,REAR))
        ring=[(0,.225),(.67,.225),(w-.08,arch),(w+flare,arch),
              (w+flare,max(.72,arch+.025)),(w,.89),(w-.035,h),(w*.50,h+.008),
              (0,h+.013),(-w*.50,h+.008),(-w+.035,h),(-w,.89),
              (-w-flare,max(.72,arch+.025)),(-w-flare,arch),(-w+.08,arch),(-.67,.225)]
        vs.extend((x,y,z) for x,z in ring)
    N=16
    for j in range(len(ys)-1):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple((len(ys)-1)*N+k for k in range(N))])
    shell=mesh("_BodyShell",vs,fs,paint)
    # Separate wing meshes without moving the continuous shell's vertices.
    groups={}
    for f in shell.data.polygons:
        x,y,z=f.center;name="_BodyCentre"
        if abs(x)>.62 and y<-.40:name="_WingFront"+("L" if x>0 else "R")
        elif abs(x)>.62 and y>1.05:name="_WingRear"+("L" if x>0 else "R")
        elif y>1.66 and f.normal.z>.4:name="_Boot"
        groups.setdefault(name,[]).append(tuple(f.vertices))
    for name,faces in groups.items():
        used=sorted({i for f in faces for i in f});ids={v:i for i,v in enumerate(used)}
        mesh(name,[tuple(shell.data.vertices[i].co) for i in used],[tuple(ids[i] for i in f) for f in faces],paint)
    bpy.data.objects.remove(shell,do_unlink=True)
    bottom=[(-.855,-.36,.97),(.855,-.36,.97),(.855,1.66,.97),(-.855,1.66,.97)]
    top=[(-.72,.10,1.385),(.72,.10,1.385),(.72,1.12,1.385),(-.72,1.12,1.385)]
    mesh("_Cabin",bottom+top,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],paint)
    rings=[]
    for y,rise in ((.08,0),(.19,.035),(.40,.045),(.90,.045),(1.09,.030),(1.14,0)):
        rings.append([(-.72,y,1.38),(-.68,y,1.39+rise*.4),(0,y,1.385+rise),
                      (.68,y,1.39+rise*.4),(.72,y,1.38)])
    loft("_Roof",rings,paint)
    join("_Hull",["_BodyCentre","_Cabin","_Roof"])
    glazing()
    for label,y in (("Front",FRONT),("Rear",REAR)):
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s,y)
    # Chrome grille with horizontal slats and central vertical divider.
    box("_GrilleShell",(0,-2.405,.72),(.80,.040,.53),bright,.035)
    box("_GrilleCore",(0,-2.430,.72),(.722,.012,.45),rubber,.012)
    p=Parts()
    for i in range(9):
        z=.52+i*.050;p.rod((-.349,-2.439,z),(.349,-2.439,z),.0055,6)
    p.rod((0,-2.441,.50),(0,-2.441,.94),.008,8)
    p.make("_GrilleSlats",bright)
    for s,h in ((1,"L"),(-1,"R")):
        box("_HeadlampSurround"+h,(s*.615,-2.406,.745),(.405,.030,.265),bright,.012)
        box("_Headlamp"+h,(s*.607,-2.425,.745),(.355,.012,.230),lens,.006)
        box("_FrontIndicator"+h,(s*.851,-2.408,.745),(.115,.025,.255),amber,.012)
    for label,y in (("Front",-2.424),("Rear",2.424)):
        box("_Bumper"+label,(0,y,.405),(1.80,.100,.145),bright,.025)
        box("_BumperRubber"+label,(0,y+(-.051 if y<0 else .051),.405),(1.75,.010,.060),rubber,.012)
        box("_BumperUpper"+label,(0,y,.505),(1.79,.090,.035),bright,.012)
    # Central rubbing strips terminate at the wheel openings.
    p=Parts();q=Parts()
    for s in (-1,1):
        for a,b in ((-.86,1.10),(-2.26,-1.64),(1.88,2.31)):
            stations=[a+(b-a)*i/10 for i in range(11)]
            pts=[(s*(interp(y,BODY)[0]+.009),y,.575) for y in stations]
            for A,B in zip(pts,pts[1:]):p.rod(A,B,.011,8)
            pts=[(s*(interp(y,BODY)[0]+.013),y,.575) for y in stations]
            for A,B in zip(pts,pts[1:]):q.rod(A,B,.006,6)
        p.rod((s*.90,-.78,.255),(s*.90,1.09,.255),.010,8)
    p.make("_SideChrome",bright);q.make("_SideRubber",rubber)
    p=Parts()
    for s in (-1,1):
        for y in (.47,1.16):p.rod((s*.922,y,.865),(s*.922,y+.13,.865),.008,8)
    p.make("_DoorHandles",bright)
    # Rear details are inferred: the pack contains no rear-facing photograph.
    for s,h in ((1,"L"),(-1,"R")):
        box("_TailLamp"+h,(s*.615,2.412,.755),(.54,.025,.205),bpy.data.materials[P+"TailRed"],.008)
        box("_RearIndicator"+h,(s*.825,2.428,.755),(.12,.012,.195),amber,.004)
        p=Parts()
        for z in (.685,.725,.765,.805,.845):
            p.rod((s*.35,2.431,z),(s*.88,2.431,z),.0055,6)
        p.make("_TailRibs"+h,bpy.data.materials[P+"TailRed"])
    # Small mirror stays within the calibrated overall width.
    box("_MirrorL",(.865,-.20,1.015),(.14,.16,.095),bright,.018)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("Standard SE wheelbase",REAR-FRONT,"m; dimensions calibrated; rear details inferred")

def camera(label):
    configs={"quarter":((5.3,-6.7,2.5),(0,0,.72),43),
             "left":((12,-2.5,1.75),(0,0,.72),62),
             "right":((-12,-2.7,1.75),(0,0,.72),62),
             "front":((3.5,-6.5,2.0),(0,-.1,.72),41)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(9*math.sin(a),-9*math.cos(a),2.65);target=(0,0,.72);lens=43
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("W116ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("W116ComparisonCamera",bpy.data.cameras.new("W116ComparisonCamera"));bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"mercedes-w116.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"mercedes-w116.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
