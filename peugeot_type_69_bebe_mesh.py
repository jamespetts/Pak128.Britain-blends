"""Type 69 Bébé from photographs A/B; photograph C is a different touring car."""
from pathlib import Path
exec(compile((Path(__file__).parent/"wolseley_16_20_mesh.py").read_text(),"wolseley_16_20_mesh.py","exec"))
P="PeugeotType69Bebe"
REF=OUT.parent/"references/peugeot-type-69-bebe"
FRONT=-.875
REAR=.875

def wheel(label,s,y):
    x=s*.54;z=.35;r=.35
    yellow=bpy.data.materials[P+"WheelYellow"];tyre=bpy.data.materials[P+"Tyre"]
    steel=bpy.data.materials[P+"Steel"]
    rim("_Tyre"+label,x,y,z,[(-.045,r-.065),(-.045,r-.020),(-.027,r),
                            (.027,r),(.045,r-.020),(.045,r-.065)],tyre,32)
    rim("_Rim"+label,x,y,z,[(-.032,r-.080),(-.032,r-.058),(.032,r-.058),(.032,r-.080)],yellow,32)
    p=Parts()
    for i in range(10):
        a=i*2*math.pi/10
        radial=Vector((0,math.sin(a),math.cos(a)));tangent=Vector((0,math.cos(a),-math.sin(a)))
        c=Vector((x,y,z));j=len(p.v)
        for radius,w in ((.045,.025),(r-.070,.013)):
            for dx,t in ((-.018,-1),(.018,-1),(.018,1),(-.018,1)):
                p.v.append(tuple(c+radial*radius+tangent*w*t+Vector((dx,0,0))))
        p.f.extend(tuple(j+k for k in face) for face in
                   [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    p.make("_Spokes"+label,yellow)
    p=Parts();p.rod((x-.045,y,z),(x+.060,y,z),.052,12);p.make("_Hub"+label,yellow)
    p=Parts();p.rod((x+s*.055,y,z),(x+s*.080,y,z),.028,12);p.make("_Cap"+label,steel)
    join("_Wheel"+label,["_Rim"+label,"_Spokes"+label,"_Hub"+label,"_Cap"+label])

def wing(suffix,s,profile):
    smooth=[]
    for j in range(len(profile)-1):
        p0=Vector(profile[max(0,j-1)]);p1=Vector(profile[j])
        p2=Vector(profile[j+1]);p3=Vector(profile[min(len(profile)-1,j+2)])
        for k in range(3):
            t=k/3
            smooth.append(tuple(.5*(2*p1+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)))
    smooth.append(profile[-1]);vs=[];fs=[]
    for dz in (0,-.018):
        for y,z in smooth:
            for k,x in enumerate((.43,.54,.65)):vs.append((s*x,y,z+dz-(.018 if k==2 else 0)))
    n=len(smooth)*3
    for j in range(len(smooth)-1):
        for k in range(2):
            a=j*3+k;fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),
                   (j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,n,n+1,1),(1,n+1,n+2,2),
               (n-3,n-2,2*n-2,2*n-3),(n-2,n-1,2*n-1,2*n-2)])
    mesh(suffix,vs,fs,bpy.data.materials[P+"WingBlack"])

def bucket(label,x):
    leather=bpy.data.materials[P+"SeatLeather"];brass=bpy.data.materials[P+"Brass"]
    box("_Cushion"+label,(x,.73,.865),(.45,.48,.15),leather,.050)
    outline=[(-.23,.88),(-.23,1.25),(-.21,1.38),(-.14,1.47),(0,1.50),
             (.14,1.47),(.21,1.38),(.23,1.25),(.23,.88)]
    N=len(outline);v=[(x+dx,y,z) for y in (.995,1.065) for dx,z in outline]
    f=[tuple(reversed(range(N))),tuple(range(N,2*N))]
    f.extend((i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N))
    mesh("_SeatBack"+label,v,f,leather)
    armnames=[]
    for s,h in ((1,"OuterA"),(-1,"OuterB")):
        v=[];f=[]
        stations=[(.45,1.02),(.58,1.10),(.78,1.20),(.995,1.29)]
        for y,z in stations:
            v.extend([(x+s*.21,y,.84),(x+s*.21,y,z),(x+s*.245,y,z),(x+s*.245,y,.84)])
        for j in range(len(stations)-1):
            for k in range(4):f.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
        f.extend([tuple(reversed(range(4))),tuple(range(12,16))])
        name="_SeatArm"+label+h;mesh(name,v,f,leather);armnames.append(name)
    join("_Seat"+label,["_Cushion"+label,"_SeatBack"+label]+armnames)
    o=bpy.data.objects[P+"_Seat"+label]
    mod=o.modifiers.new("Rounded plain upholstery",'BEVEL');mod.width=.020;mod.segments=2
    bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
    p=Parts()
    pts=[(x+dx,1.03,z+.002) for dx,z in outline[1:-1]]
    for a,b in zip(pts,pts[1:]):p.rod(a,b,.005,6)
    p.make("_SeatPiping"+label,brass)

def build():
    sc=bpy.data.scenes.new("PeugeotType69Bebe Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("PeugeotType69BebeWorld")
    paint=mat("Paint",(.40,.03,.04),.15)
    black=mat("ChassisBlack",(.025,.025,.027),.15)
    mat("WingBlack",(.018,.020,.023),.15)
    yellow=mat("WheelYellow",(.88,.64,.025),.15)
    brass=mat("Brass",(.67,.48,.17),.55)
    steel=mat("Steel",(.30,.32,.32),.4);mat("Tyre",(.018,.018,.018))
    mat("SeatLeather",(.025,.025,.025));wood=mat("SteeringWood",(.45,.25,.085))
    lens=mat("LampLens",(.88,.89,.80));dark=mat("RadiatorDark",(.025,.030,.030))
    names=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_Chassis"+h,(s*.33,-.02,.29),(.065,2.42,.08),black,.010);names.append("_Chassis"+h)
    box("_Floor",(0,.12,.405),(.91,.70,.065),black,.012);names.append("_Floor")
    box("_SeatBase",(0,.78,.615),(1.00,.79,.35),paint,.035);names.append("_SeatBase")
    box("_RearTail",(0,1.25,.53),(1.00,.20,.17),paint,.015);names.append("_RearTail")
    # Tall-sided rectangular bonnet with a flat red top and broad brass shoulders.
    vs=[];fs=[]
    for y,w,h in ((-1.16,.31,.955),(-.76,.32,.975),(-.27,.35,1.00)):
        vs.extend([(-w,y,.40),(-w,y,h-.07),(-w+.035,y,h),(0,y,h+.006),
                   (w-.035,y,h),(w,y,h-.07),(w,y,.40)])
    for j in range(2):
        for k in range(7):fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(range(14,21))])
    mesh("_Bonnet",vs,fs,paint);names.append("_Bonnet")
    box("_Dash",(0,-.235,.72),(1.00,.045,.58),paint,.012);names.append("_Dash")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.56,y,.35),(.56,y,.35),.025,10);p.make("_Axle"+label,yellow);names.append("_Axle"+label)
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s,y)
    join("_Hull",names)
    bucket("L",.245);bucket("R",-.245)
    front=[(-1.29,.52),(-1.20,.66),(-1.06,.775),(-.87,.81),(-.68,.77),(-.51,.64),(-.43,.47)]
    rear=[(.48,.48),(.60,.65),(.77,.80),(.96,.83),(1.14,.76),(1.28,.59),(1.31,.48)]
    for s,h in ((1,"L"),(-1,"R")):
        wing("_WingFront"+h,s,front);wing("_WingRear"+h,s,rear)
        box("_Step"+h,(s*.545,.13,.26),(.21,.25,.025),black,.010)
        p=Parts();p.rod((s*.33,.10,.31),(s*.56,.13,.26),.014,8);p.make("_StepSupport"+h,black)
    # Upright brass-framed radiator; no grille cell or louvre detail.
    box("_RadiatorShell",(0,-1.195,.665),(.68,.10,.61),brass,.035)
    box("_RadiatorCore",(0,-1.251,.66),(.59,.012,.48),dark,.008)
    p=Parts();p.rod((0,-1.19,.970),(0,-1.19,1.035),.028,12);p.make("_RadiatorCap",brass)
    vs=[];fs=[]
    for s in (-1,1):
        j=len(vs)
        vs.extend([(s*.27,-1.16,.956),(s*.31,-1.16,.890),
                   (s*.35,-.27,.930),(s*.31,-.27,1.001)])
        fs.append(tuple(j+k for k in range(4)))
    mesh("_BonnetBrass",vs,fs,brass)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts()
        p.rod((s*.46,-.235,.81),(s*.52,-.235,.95),.012,8)
        p.rod((s*.52,-.20,.98),(s*.52,-.32,.98),.078,20)
        p.rod((s*.52,-.26,1.015),(s*.52,-.26,1.125),.032,12)
        p.make("_Lamp"+h,brass)
        p=Parts();p.rod((s*.52,-.321,.98),(s*.52,-.328,.98),.064,20);p.make("_LampLens"+h,lens)
    centre=Vector((-.245,.40,1.19));axis=Vector((0,-.20,1)).normalized()
    p=Parts();p.rod((-.245,-.12,.43),centre,.016,12);p.make("_SteeringColumn",black)
    u=Vector((1,0,0));v=axis.cross(u).normalized();pts=[]
    p=Parts()
    for i in range(33):
        a=i*2*math.pi/32;pts.append(centre+.18*(u*math.cos(a)+v*math.sin(a)))
    for a,b in zip(pts,pts[1:]):p.rod(a,b,.013,8)
    p.make("_SteeringRim",wood)
    p=Parts()
    for i in range(4):
        a=i*math.pi/2;p.rod(centre,centre+.17*(u*math.cos(a)+v*math.sin(a)),.006,8)
    p.rod(centre-axis*.015,centre+axis*.015,.023,12);p.make("_SteeringSpokes",steel)
    join("_SteeringWheel",["_SteeringRim","_SteeringSpokes"])
    # The starting handle establishes the front extremity; the rear platform the rear.
    p=Parts()
    p.rod((-.33,-1.19,.29),(.33,-1.19,.29),.018,8)
    p.rod((0,-1.19,.29),(0,-1.245,.28),.014,10)
    p.rod((0,-1.245,.28),(0,-1.336,.28),.014,10)
    p.rod((0,-1.336,.28),(0,-1.336,.15),.014,10)
    p.rod((0,-1.336,.15),(.16,-1.336,.15),.014,10);p.make("_StartingHandle",black)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("All dimensions estimated. Wheelbase",REAR-FRONT,"m. Two individual seats; no glazing or hood; C excluded as wrong subject.")

def camera(label):
    configs={"a":((-3.9,-4.7,5.1),(0,0,.75),48),
             "b":((-3.6,-5.1,3.8),(0,0,.75),47),
             "c":((3.8,-4.5,1.6),(0,0,.75),47)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(6.3*math.sin(a),-6.3*math.cos(a),2.5);target=(0,0,.75);lens=46
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("BebeComparisonCamera")
    if not o:
        o=bpy.data.objects.new("BebeComparisonCamera",bpy.data.cameras.new("BebeComparisonCamera"));bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    versions=bpy.context.preferences.filepaths.save_version
    try:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"peugeot-type-69-bebe.blend"))
    finally:bpy.context.preferences.filepaths.save_version=versions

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"peugeot-type-69-bebe.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
