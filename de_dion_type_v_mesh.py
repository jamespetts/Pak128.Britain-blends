"""Photographed Type V tonneau: wheel steering, wood coachwork, low radiator."""
from pathlib import Path
exec(compile((Path(__file__).parent/"wolseley_16_20_mesh.py").read_text(),"wolseley_16_20_mesh.py","exec"))
P="DeDionTypeV"
REF=OUT.parent/"references/de-dion-type-v"
FRONT=-.9525
REAR=.9525

def wheel(label,s,y,r):
    x=s*.59;z=r
    tyre=bpy.data.materials[P+"Tyre"];wood=bpy.data.materials[P+"WheelWood"]
    hub=bpy.data.materials[P+"HubDark"];brass=bpy.data.materials[P+"Brass"]
    rim("_Tyre"+label,x,y,z,[(-.045,r-.065),(-.045,r-.025),(-.026,r),
                            (.026,r),(.045,r-.025),(.045,r-.065)],tyre,32)
    rim("_Rim"+label,x,y,z,[(-.032,r-.080),(-.032,r-.058),(.032,r-.058),(.032,r-.080)],wood,32)
    p=Parts()
    for i in range(12):
        a=i*math.pi/6
        p.rod((x,y+.055*math.sin(a),z+.055*math.cos(a)),
              (x,y+(r-.070)*math.sin(a),z+(r-.070)*math.cos(a)),.014,6)
    p.make("_Spokes"+label,wood)
    p=Parts();p.rod((x-.055,y,z),(x+.055,y,z),.054,12);p.make("_Hub"+label,hub)
    p=Parts();p.rod((x+s*.05,y,z),(x+s*.095,y,z),.033,12);p.make("_Cap"+label,brass)
    join("_Wheel"+label,["_Rim"+label,"_Spokes"+label,"_Hub"+label,"_Cap"+label])

def wing(suffix,s,profile):
    smooth=[]
    for j in range(len(profile)-1):
        p0=Vector(profile[max(0,j-1)]);p1=Vector(profile[j])
        p2=Vector(profile[j+1]);p3=Vector(profile[min(len(profile)-1,j+2)])
        for k in range(3):
            t=k/3
            q=.5*(2*p1+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
            smooth.append(tuple(q))
    smooth.append(profile[-1]);profile=smooth
    vs=[];fs=[]
    for dz in (0,-.016):
        for j,(y,z) in enumerate(profile):
            for k,x in enumerate((.51,.60,.70)):
                shift=.025 if j==0 and "Front" in suffix and k!=1 else 0
                vs.append((s*x,y+shift,z+dz-(.012 if k==2 else 0)))
    n=len(profile)*3
    for j in range(len(profile)-1):
        for k in range(2):
            a=j*3+k;fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),
                   (j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,n,n+1,1),(1,n+1,n+2,2),
               (n-3,n-2,2*n-2,2*n-3),(n-2,n-1,2*n-1,2*n-2)])
    mesh(suffix,vs,fs,bpy.data.materials[P+"WingWood"])

def coach_body():
    paint=bpy.data.materials[P+"Paint"];veneer=bpy.data.materials[P+"Veneer"]
    names=[]
    box("_SeatPlatform",(0,.69,.53),(.96,1.48,.13),paint,.025);names.append("_SeatPlatform")
    # Open sides with rising wooden seat shells, rather than a later continuous door tub.
    for label,stations in (
        ("Front",[(.04,.47,.91),(.28,.49,1.03),(.51,.49,1.29),(.58,.49,1.31)]),
        ("Rear",[(.59,.49,1.02),(.82,.49,1.10),(1.10,.48,1.30),(1.36,.45,1.37)])):
        for s,h in ((1,"L"),(-1,"R")):
            vs=[];fs=[]
            for y,w,top in stations:
                vs.extend([(s*w,y,.57),(s*w,y,top),(s*(w-.035),y,top),(s*(w-.035),y,.57)])
            for j in range(len(stations)-1):
                for k in range(4):fs.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
            fs.extend([tuple(reversed(range(4))),tuple((len(stations)-1)*4+k for k in range(4))])
            suffix="_WoodShell"+label+h;mesh(suffix,vs,fs,veneer);names.append(suffix)
    box("_RearShell",(0,1.36,.95),(.90,.075,.76),veneer,.035);names.append("_RearShell")
    # Painted framing defines the coloured parts; veneer remains wood in every colourway.
    p=Parts()
    for s in (-1,1):
        for a,b in (((s*.49,.04,.58),(s*.45,1.39,.58)),
                    ((s*.495,.04,.93),(s*.495,.28,1.03)),
                    ((s*.495,.28,1.03),(s*.495,.51,1.30)),
                    ((s*.495,.59,1.03),(s*.495,.82,1.10)),
                    ((s*.495,.82,1.10),(s*.48,1.10,1.30)),
                    ((s*.48,1.10,1.30),(s*.45,1.37,1.38))):
            p.rod(a,b,.010,6)
        for y in (.06,.58,1.35):
            p.rod((s*.495,y,.58),(s*.495,y,1.01 if y<.1 else (1.30 if y<1 else 1.37)),.012,6)
    p.make("_CoachFrame",paint);names.append("_CoachFrame")
    return names

def build():
    sc=bpy.data.scenes.new("DeDionTypeV Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("DeDionTypeVWorld")
    paint=mat("Paint",(.78,.74,.62),.08)
    chassis=mat("ChassisMaroon",(.16,.025,.030),.15)
    mat("WheelWood",(.42,.22,.075));mat("WingWood",(.46,.27,.10))
    mat("Veneer",(.32,.16,.055));mat("HubDark",(.075,.025,.020),.15)
    brass=mat("Brass",(.65,.46,.16),.55);mat("Tyre",(.018,.018,.018))
    leather=mat("SeatLeather",(.22,.045,.035));dark=mat("RadiatorDark",(.025,.030,.030))
    steel=mat("Steel",(.11,.12,.12),.25);lens=mat("LampLens",(.88,.88,.76))
    names=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_Chassis"+h,(s*.375,-.01,.285),(.065,2.66,.085),chassis,.01);names.append("_Chassis"+h)
    p=Parts()
    for s in (-1,1):
        pts=[(s*.375,y,z) for y,z in ((-1.435,.22),(-1.34,.27),(-1.05,.30),(-.82,.285))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.015,8)
    p.rod((-.375,-1.435,.22),(.375,-1.435,.22),.015,8)
    p.make("_FrontChassis",chassis);names.append("_FrontChassis")
    box("_FootFloor",(0,-.03,.38),(.96,.47,.065),paint,.012);names.append("_FootFloor")
    box("_BonnetPlatform",(0,-.72,.425),(.98,1.20,.07),paint,.018);names.append("_BonnetPlatform")
    # The cream, brass-edged engine cover is not the radiator.
    vs=[];fs=[];stations=[(-1.27,.30,.47),(-1.13,.30,.63),(-.95,.31,.91),(-.73,.33,.98),(-.18,.37,1.00)]
    for y,w,h in stations:
        vs.extend([(-w,y,.46),(-w,y,h-.035),(-w*.72,y,h),(0,y,h+.015),
                   (w*.72,y,h),(w,y,h-.035),(w,y,.46)])
    for j in range(len(stations)-1):
        for k in range(7):fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(28+k for k in range(7))])
    mesh("_Bonnet",vs,fs,paint);names.append("_Bonnet")
    box("_Dash",(0,-.145,.77),(1.02,.055,.68),paint,.025);names.append("_Dash")
    names+=coach_body()
    for label,y,r in (("Front",FRONT,.35),("Rear",REAR,.38)):
        p=Parts();p.rod((-.61,y,r),(.61,y,r),.025,10);p.make("_Axle"+label,chassis);names.append("_Axle"+label)
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s,y,r)
    join("_Hull",names)
    # Plain cushions and backrests only; no buttoning.
    for label,y,z,w,top in (("Front",.25,.76,.88,1.35),("Rear",1.04,.82,.85,1.40)):
        box("_Seat"+label,(0,y,z),(w,.43,.13),leather,.045)
        box("_SeatBack"+label,(0,y+.22,(z+.065+top)/2),(w,.105,top-z-.065),leather,.045)
        p=Parts()
        for s in (-1,1):
            p.rod((s*(w/2),y-.18,z+.13),(s*(w/2),y+.20,top-.10),.027,10)
        p.make("_SeatArms"+label,leather)
    front=[(-1.39,.83),(-1.19,.86),(-.97,.85),(-.76,.75),(-.59,.49),(-.42,.29),(-.25,.28)]
    rear=[(.25,.28),(.42,.39),(.62,.70),(.82,.92),(1.07,.95),(1.29,.94),(1.45,.94)]
    for s,h in ((1,"L"),(-1,"R")):
        wing("_WingFront"+h,s,front);wing("_WingRear"+h,s,rear)
        box("_Step"+h,(s*.605,0,.273),(.19,.52,.018),bpy.data.materials[P+"WingWood"],.008)
    # Low black radiator below the engine platform, edged in brass.
    box("_Radiator",(0,-1.305,.275),(.72,.075,.34),dark,.018)
    p=Parts()
    pts=[(-.36,-1.348,.105),(-.36,-1.348,.445),(.36,-1.348,.445),(.36,-1.348,.105)]
    for a,b in zip(pts,pts[1:]+pts[:1]):p.rod(a,b,.0075,8)
    p.make("_RadiatorEdging",brass)
    p=Parts()
    for s in (-1,1):
        pts=[(s*w,y,h-.005) for y,w,h in stations]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.015,8)
    p.make("_BonnetBrass",brass)
    p=Parts();p.rod((0,-.43,1.01),(0,-.43,1.045),.022,12);p.make("_Cap",brass)
    # Two small brass lamps on the dash, not later freestanding large headlamps.
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts()
        p.rod((s*.49,-.145,.95),(s*.56,-.145,1.085),.011,8)
        p.rod((s*.56,-.13,1.10),(s*.56,-.24,1.10),.072,20)
        p.rod((s*.56,-.18,1.14),(s*.56,-.18,1.235),.036,12)
        p.make("_Lamp"+h,brass)
        p=Parts();p.rod((s*.56,-.241,1.10),(s*.56,-.247,1.10),.058,20);p.make("_LampLens"+h,lens)
    # Circular wheel and column explicitly follow the photographs, not the original tiller brief.
    centre=Vector((-.22,.095,1.36));axis=Vector((0,-.30,1)).normalized()
    p=Parts();p.rod((-.22,-.19,.55),centre,.017,12);p.make("_SteeringColumn",steel)
    u=Vector((1,0,0));v=axis.cross(u).normalized();p=Parts();pts=[]
    for i in range(33):
        a=i*2*math.pi/32;pts.append(centre+.18*(u*math.cos(a)+v*math.sin(a)))
    for a,b in zip(pts,pts[1:]):p.rod(a,b,.012,8)
    p.make("_SteeringRim",bpy.data.materials[P+"WheelWood"])
    p=Parts()
    for i in range(4):
        a=i*math.pi/2;p.rod(centre,centre+.17*(u*math.cos(a)+v*math.sin(a)),.007,8)
    p.rod(centre-axis*.025,centre+axis*.015,.026,12);p.make("_SteeringSpokes",brass)
    join("_SteeringWheel",["_SteeringRim","_SteeringSpokes"])
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("All dimensions are estimates; wheelbase",REAR-FRONT,"m. No glazing or hood. Wheel steering, natural-wood wheels, low radiator.")

def camera(label):
    configs={"a":((-4.5,-5.0,2.55),(0,0,.72),48),
             "b":((-4.7,-4.0,2.35),(0,0,.72),47),
             "c":((3.7,-4.8,2.40),(0,-.10,.72),46)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(6.7*math.sin(a),-6.7*math.cos(a),2.45);target=(0,0,.72);lens=46
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("DeDionComparisonCamera")
    if not o:
        o=bpy.data.objects.new("DeDionComparisonCamera",bpy.data.cameras.new("DeDionComparisonCamera"));bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    versions=bpy.context.preferences.filepaths.save_version
    try:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"de-dion-type-v.blend"))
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
        bpy.ops.wm.collada_export(filepath=str(OUT/"de-dion-type-v.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
