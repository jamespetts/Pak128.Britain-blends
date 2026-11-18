"""Early Rover Twelve four-seat tourer: A silhouette, B early front treatment."""
from pathlib import Path
exec(compile((Path(__file__).parent/"sunbeam_12_16_mesh.py").read_text(),"sunbeam_12_16_mesh.py","exec"))
P="RoverTwelve"
REF=OUT.parent/"references/rover-twelve"
FRONT=-1.435
REAR=1.435

def rover_wheel(label,x,y,z,sign):
    wheel(label,x,y,z,sign)
    # Reuse wheel construction only, with Rover-specific tyre diameter.
    centre=Vector((x,y,z));f=.46/.435
    for suffix in ("_Tyre","_Wheel"):
        o=bpy.data.objects[P+suffix+label]
        for v in o.data.vertices:
            v.co.y=centre.y+(v.co.y-centre.y)*f
            v.co.z=centre.z+(v.co.z-centre.z)*f

def prism(suffix,outline,y0,y1,material):
    N=len(outline)
    vs=[(x,y,z) for y in (y0,y1) for x,z in outline]
    fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
    fs.extend((i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N))
    return mesh(suffix,vs,fs,material)

def radiator():
    bright=bpy.data.materials[P+"Brightwork"];steel=bpy.data.materials[P+"Steel"]
    outline=[(-.345,.42),(-.365,.48),(-.365,1.035),(-.33,1.105),(-.12,1.24),(.12,1.24),(.33,1.105),(.365,1.035),(.365,.48),(.345,.42)]
    prism("_RadiatorShell",outline,-1.745,-1.625,bright)
    # Early Rover opening: short raised central top, curved shoulders below shell peak.
    opening=[(-.295,.465),(-.320,.49),(-.320,.985),(-.30,1.02),(-.17,1.035),
             (-.115,1.055),(-.10,1.095),(.10,1.095),(.115,1.055),(.17,1.035),
             (.30,1.02),(.32,.985),(.32,.49),(.295,.465)]
    prism("_RadiatorCore",opening,-1.753,-1.746,steel)
    p=Parts();p.rod((0,-1.685,1.235),(0,-1.685,1.325),.030,12)
    p.make("_RadiatorCap",bright)

def wing(suffix,s,profile):
    vs=[];fs=[]
    for dz in (0,-.018):
        for j,(y,z) in enumerate(profile):
            for k,x in enumerate((.49,.65,.8255)):
                vs.append((s*x,y,z+dz-(.022 if k==2 else 0)))
    n=len(profile)*3
    for j in range(len(profile)-1):
        for k in range(2):
            a=j*3+k
            fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),(j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,n,n+1,1),(1,n+1,n+2,2),(n-3,n-2,2*n-2,2*n-3),(n-2,n-1,2*n-1,2*n-2)])
    return mesh(suffix,vs,fs,bpy.data.materials[P+"Paint"])

def build():
    sc=bpy.data.scenes.new("RoverTwelve Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("RoverTwelveWorld")
    paint=mat("Paint",(.04,.12,.06),.15)
    bright=mat("Brightwork",(.66,.46,.16),.65)
    steel=mat("Steel",(.055,.060,.050),.15)
    wood=mat("WheelWood",(.23,.12,.045))
    framewood=mat("FrameWood",(.24,.09,.03))
    leather=mat("Leather",(.055,.035,.022))
    canvas=mat("Canvas",(.035,.030,.025))
    tread=mat("BoardTread",(.13,.075,.035))
    mat("Tyre",(.018,.018,.018));lens=mat("LampLens",(.88,.88,.77))
    glass=mat("Glass",(0.,0.,0.))
    for m in (canvas,tread,glass):
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs["Roughness"].default_value=1.;b.inputs["Specular IOR Level"].default_value=0.
    names=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_Chassis"+h,(s*.42,.03,.36),(.075,3.89,.10),steel,.012);names.append("_Chassis"+h)
        p=Parts()
        pts=[(s*.42,y,z) for y,z in ((-2.02,.28),(-1.85,.32),(-1.45,.405),(-1.04,.36))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.025)
        p.make("_ChassisTip"+h,steel);names.append("_ChassisTip"+h)
        box("_Board"+h,(s*.657,.40,.355),(.337,2.30,.05),paint,.012)
        box("_BoardTread"+h,(s*.657,.40,.387),(.30,2.25,.014),tread,.004)
    box("_Floor",(0,.73,.57),(1.12,2.45,.12),steel,.015);names.append("_Floor")
    # A: short bonnet, long four-seat tub; scuttle rises above bonnet.
    longitudinal("_Bonnet",[(-1.64,.335,1.20),(-1.15,.36,1.21),(-.69,.405,1.22)],.59,paint);names.append("_Bonnet")
    longitudinal("_Scuttle",[(-.70,.41,1.22),(-.46,.53,1.34),(-.23,.575,1.34)],.59,paint);names.append("_Scuttle")
    stations=[(-.23,.575,.59,1.20),(.35,.60,.58,1.18),(1.10,.61,.58,1.21),(1.63,.59,.65,1.25),(1.91,.53,.78,1.27)]
    vs=[];fs=[]
    for y,w,b,h in stations:
        vs.extend([(-w+.075,y,b),(-w,y,b+.10),(-w,y,h),(-w+.045,y,h),(-w+.045,y,b+.14),
                   (w-.045,y,b+.14),(w-.045,y,h),(w,y,h),(w,y,b+.10),(w-.075,y,b)])
    for j in range(len(stations)-1):
        for k in range(10):fs.append((j*10+k,j*10+(k+1)%10,(j+1)*10+(k+1)%10,(j+1)*10+k))
    fs.extend([tuple(reversed(range(10))),tuple(range(40,50))])
    mesh("_Tub",vs,fs,paint);names.append("_Tub")
    box("_Tail",(0,1.87,1.035),(1.06,.16,.47),paint,.07);names.append("_Tail")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.675,y,.46),(.675,y,.46),.034);p.make("_Axle"+label,steel);names.append("_Axle"+label)
        for s,h in ((1,"L"),(-1,"R")):rover_wheel(label+h,s*.635,y,.46,s)
    join("_Hull",names)
    for label,y in (("Front",.25),("Rear",1.19)):
        box("_Seat"+label,(0,y,.91),(1.08,.53,.16),leather,.05)
        box("_SeatBack"+label,(0,y+.26,1.15),(1.10,.14,.42),leather,.055)
        p=Parts()
        for s in (-1,1):
            p.rod((s*.52,y-.18,1.15),(s*.52,y+.26,1.29),.045,10)
        p.make("_SeatArms"+label,leather)
    box("_SpareMount",(-.64,-.11,.78),(.22,.13,.10),steel,.01)
    rover_wheel("Spare",-.72,-.11,.81,-1)
    # A: folded hood extends behind the rear body, not above the screen.
    for i in range(3):
        box("_HoodFold"+str(i),(0,1.78+i*.08,1.33+i*.055),(1.20,.397,.065),canvas,.03)
    p=Parts()
    for s in (-1,1):
        for z in (1.24,1.31,1.38):p.rod((s*.60,1.48,z),(s*.60,2.09,z+.02),.012)
    p.make("_HoodBows",framewood)
    front=[(-2.065,.82),(-1.96,.88),(-1.79,.96),(-1.62,1.005),(-1.44,1.02),(-1.24,.975),
           (-1.08,.86),(-.94,.64),(-.80,.43),(-.64,.385)]
    rear=[(.80,.40),(.95,.66),(1.10,.91),(1.28,1.015),(1.46,1.025),(1.65,.96),(1.82,.80),(1.97,.58)]
    for s,h in ((1,"L"),(-1,"R")):
        wing("_WingFront"+h,s,front);wing("_WingRear"+h,s,rear)
    radiator()
    p=Parts()
    p.rod((-.55,-1.91,.58),(.55,-1.91,.58),.020)
    for s in (-1,1):p.rod((s*.48,-1.91,.37),(s*.48,-1.91,.67),.018)
    p.make("_LampSupports",steel)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.49,-1.85,.69),(s*.49,-2.00,.69),.138,24);p.make("_Headlamp"+h,bright)
        p=Parts();p.rod((s*.49,-2.001,.69),(s*.49,-2.009,.69),.119,24);p.make("_HeadlampLens"+h,lens)
        p=Parts();p.rod((s*.605,-.35,1.245),(s*.605,-.46,1.245),.060,16)
        p.rod((s*.55,-.27,1.20),(s*.605,-.39,1.245),.011);p.make("_Sidelamp"+h,bright)
        p=Parts();p.rod((s*.605,-.461,1.245),(s*.605,-.468,1.245),.048,16);p.make("_SidelampLens"+h,lens)
    box("_ScreenSill",(0,-.28,1.325),(1.16,.045,.075),framewood,.008)
    # Straight wooden frame with glass 15 mm outside its forward surface.
    p=Parts()
    for x in (-.58,.58):p.rod((x,-.28,1.34),(x,-.255,1.72),.016)
    for z,y in ((1.34,-.28),(1.72,-.255)):p.rod((-.58,y,z),(.58,y,z),.016)
    p.make("_ScreenFrame",framewood)
    normal=Vector((0,-1,.025/.38)).normalized()
    pts=[tuple(Vector((x,-.28+(z-1.34)*.025/.38,z))+normal*.031) for x,z in [(-.56,1.36),(.56,1.36),(.56,1.70),(-.56,1.70)]]
    mesh("_Windscreen",pts,[(0,1,2,3)],glass)
    p=Parts()
    for s in (-1,1):
        pts=[(s*(.603 if y<1.1 else .605),y,z) for y,z in [(.40,1.19),(.40,.77),(.47,.69),(1.03,.69),(1.10,.80),(1.10,1.21)]]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.004,6)
    p.make("_DoorJoints",steel)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("CALIBRATION mean length 4.2035; mean wheelbase",REAR-FRONT,"track 1.270; width 1.651; height inferred")

def camera(label):
    configs={"a":((-12,-3.0,2.0),(0,0,.85),70),
             "b":((4.3,-5.8,3.0),(0,-.10,.85),43),
             "c":((4.5,-6.5,3.25),(0,-.1,.85),45),
             "d":((6.7,-4.5,2.75),(0,0,.85),45)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(8*math.sin(a),-8*math.cos(a),3.1);target=(0,0,.85);lens=43
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("RoverComparisonCamera")
    if not o:
        o=bpy.data.objects.new("RoverComparisonCamera",bpy.data.cameras.new("RoverComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"rover-twelve.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"rover-twelve.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
