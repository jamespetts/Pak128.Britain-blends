"""Star two-seater: LC3578 body, AF3870 coil radiator; four-seat rear image excluded."""
from pathlib import Path
import bmesh
exec(compile((Path(__file__).parent/"wolseley_16_20_mesh.py").read_text(),"wolseley_16_20_mesh.py","exec"))
P="Star7hp"
REF=OUT.parent/"references/star-7hp"
FRONT=-.850
REAR=.850

def wheel(label,s,y):
    x=s*.55;z=.35;r=.35
    tyre=bpy.data.materials[P+"Tyre"];wood=bpy.data.materials[P+"WheelWood"]
    brass=bpy.data.materials[P+"Brass"]
    rim("_Tyre"+label,x,y,z,[(-.045,r-.065),(-.045,r-.020),(-.027,r),
                            (.027,r),(.045,r-.020),(.045,r-.065)],tyre,32)
    rim("_Rim"+label,x,y,z,[(-.033,r-.080),(-.033,r-.058),(.033,r-.058),(.033,r-.080)],wood,32)
    p=Parts()
    for i in range(12):
        a=i*math.pi/6
        p.rod((x,y+.05*math.sin(a),z+.05*math.cos(a)),
              (x,y+(r-.07)*math.sin(a),z+(r-.07)*math.cos(a)),.014,6)
    p.rod((x-.05,y,z),(x+.05,y,z),.05,12)
    p.make("_SpokesHub"+label,wood)
    p=Parts();p.rod((x+s*.045,y,z),(x+s*.080,y,z),.029,12);p.make("_Cap"+label,brass)
    join("_Wheel"+label,["_Rim"+label,"_SpokesHub"+label,"_Cap"+label])

def wing(suffix,s,profile):
    smooth=[]
    for j in range(len(profile)-1):
        p0=Vector(profile[max(0,j-1)]);p1=Vector(profile[j]);p2=Vector(profile[j+1]);p3=Vector(profile[min(len(profile)-1,j+2)])
        for k in range(3):
            t=k/3
            smooth.append(tuple(.5*(2*p1+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)))
    smooth.append(profile[-1]);vs=[];fs=[]
    for dz in (0,-.018):
        for y,z in smooth:
            for k,x in enumerate((.44,.55,.65)):vs.append((s*x,y,z+dz-(.018 if k==2 else 0)))
    n=len(smooth)*3
    for j in range(len(smooth)-1):
        for k in range(2):
            a=j*3+k;fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),(j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,n,n+1,1),(1,n+1,n+2,2),(n-3,n-2,2*n-2,2*n-3),(n-2,n-1,2*n-1,2*n-2)])
    o=mesh(suffix,vs,fs,bpy.data.materials[P+"Paint"])
    o.data.materials.append(bpy.data.materials[P+"ChassisBlack"])
    for f in o.data.polygons:
        if f.normal.z<-.3:f.material_index=1

def build():
    sc=bpy.data.scenes.new("Star7hp Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("Star7hpWorld")
    paint=mat("Paint",(.04,.06,.14),.15)
    black=mat("ChassisBlack",(.025,.027,.030),.15)
    mat("WheelWood",(.045,.055,.080),.10);mat("Tyre",(.018,.018,.018))
    brass=mat("Brass",(.65,.46,.16),.55)
    steel=mat("Steel",(.55,.57,.57),.55)
    leather=mat("SeatLeather",(.025,.024,.024));dark=mat("RadiatorBlack",(.020,.025,.025))
    lens=mat("LampLens",(.86,.87,.76))
    names=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_Chassis"+h,(s*.34,-.015,.28),(.065,2.37,.08),black,.010);names.append("_Chassis"+h)
    box("_Floor",(0,.13,.39),(.92,.73,.065),black,.012);names.append("_Floor")
    # Long low bonnet and short vertical dashboard from the two-seat photographs.
    vs=[];fs=[]
    for y,w,h in ((-1.045,.29,.86),(-.60,.32,.89),(-.13,.37,.91)):
        vs.extend([(-w,y,.38),(-w,y,h-.055),(-w*.65,y,h),(0,y,h+.014),
                   (w*.65,y,h),(w,y,h-.055),(w,y,.38)])
    for j in range(2):
        for k in range(7):fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(range(14,21))])
    mesh("_Bonnet",vs,fs,paint);names.append("_Bonnet")
    box("_Dash",(0,-.10,.64),(1.00,.045,.54),paint,.015);names.append("_Dash")
    # Low entry cut-outs rising into a compact, rounded two-seat coach body.
    stations=[(-.08,.46,.81),(.08,.47,.43),(.28,.48,.48),(.41,.49,.77),
              (.76,.49,1.12),(1.10,.46,1.27)]
    vs=[];fs=[]
    for y,w,h in stations:
        vs.extend([(-w,y,.39),(-w,y,h),(-w+.035,y,h),(-w+.035,y,.43),
                   (w-.035,y,.43),(w-.035,y,h),(w,y,h),(w,y,.39)])
    for j in range(len(stations)-1):
        for k in range(8):fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple(range(40,48))])
    o=mesh("_OpenBody",vs,fs,paint)
    bm=bmesh.new();bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(o.data);bm.free();names.append("_OpenBody")
    box("_RearBody",(0,1.13,.87),(.92,.16,.79),paint,.06);names.append("_RearBody")
    box("_RearPlatform",(0,1.18,.46),(.94,.14,.075),paint,.012);names.append("_RearPlatform")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.58,y,.35),(.58,y,.35),.025,10)
        p.make("_Axle"+label,black);names.append("_Axle"+label)
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s,y)
    join("_Hull",names)
    # Two plain cushion/back assemblies within the common coach shell.
    for s,h in ((1,"L"),(-1,"R")):
        box("_Cushion"+h,(s*.225,.65,.79),(.435,.46,.14),leather,.040)
        box("_Backrest"+h,(s*.225,.91,1.045),(.44,.13,.55),leather,.055)
        join("_Seat"+h,["_Cushion"+h,"_Backrest"+h])
    front=[(-1.20,.63),(-1.07,.70),(-.85,.755),(-.65,.70),(-.50,.53),(-.38,.30)]
    rear=[(.40,.31),(.59,.57),(.77,.76),(.96,.79),(1.12,.69),(1.25,.52)]
    for s,h in ((1,"L"),(-1,"R")):
        wing("_WingFront"+h,s,front);wing("_WingRear"+h,s,rear)
        box("_Step"+h,(s*.545,.20,.265),(.21,.25,.025),black,.010)
        p=Parts();p.rod((s*.34,.16,.28),(s*.56,.20,.265),.013,8);p.make("_StepSupport"+h,black)
    # Seven horizontal rounded cooling elements, with the two polished retaining straps.
    p=Parts()
    for i in range(7):
        z=.44+i*.070;p.rod((-.29,-1.08,z),(.29,-1.08,z),.033,20)
    p.make("_CoilRadiator",dark)
    straps=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_RadiatorStrap"+h,(s*.195,-1.116,.65),(.028,.016,.515),brass,.005);straps.append("_RadiatorStrap"+h)
    join("_RadiatorStraps",straps)
    star=[]
    for i in range(10):
        a=math.pi/2+i*math.pi/5;r=.029 if i%2==0 else .012
        star.append((r*math.cos(a),-1.135,.65+r*math.sin(a)))
    mesh("_RadiatorStar",star,[tuple(range(10))],steel)
    p=Parts();p.rod((0,-.57,.90),(0,-.57,.94),.024,12);p.make("_BonnetCap",steel)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts()
        p.rod((s*.45,-.10,.79),(s*.51,-.10,.99),.011,8)
        p.rod((s*.51,-.065,1.00),(s*.51,-.18,1.00),.069,20)
        p.rod((s*.51,-.12,1.035),(s*.51,-.12,1.125),.033,12)
        p.make("_Lamp"+h,brass)
        p=Parts();p.rod((s*.51,-.181,1.00),(s*.51,-.188,1.00),.056,20);p.make("_LampLens"+h,lens)
    # Large circular steering wheel, not a tiller. Occupants are deliberately omitted.
    centre=Vector((-.23,.47,1.285));axis=Vector((0,-.35,1)).normalized()
    p=Parts();p.rod((-.23,-.05,.40),centre,.016,12);p.make("_SteeringColumn",steel)
    u=Vector((1,0,0));v=axis.cross(u).normalized();pts=[];p=Parts()
    for i in range(33):
        a=i*2*math.pi/32;pts.append(centre+.18*(u*math.cos(a)+v*math.sin(a)))
    for a,b in zip(pts,pts[1:]):p.rod(a,b,.013,8)
    p.make("_SteeringRim",leather)
    p=Parts()
    for i in range(4):
        a=i*math.pi/2;p.rod(centre,centre+.17*(u*math.cos(a)+v*math.sin(a)),.006,8)
    p.rod(centre-axis*.015,centre+axis*.015,.024,12);p.make("_SteeringSpokes",steel)
    join("_SteeringWheel",["_SteeringRim","_SteeringSpokes"])
    p=Parts();p.rod((-.34,-1.18,.27),(.34,-1.18,.27),.017,8)
    p.rod((0,-1.18,.27),(0,-1.237,.27),.013,10)
    p.rod((0,-1.237,.27),(0,-1.237,.15),.013,10)
    p.rod((0,-1.237,.15),(.12,-1.237,.15),.013,10)
    p.make("_StartingHandle",black)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("Estimated wheelbase",REAR-FRONT,"m; LC3578 two-seat body and AF3870 front. Rear 4470 excluded. No glazing or hood.")

def camera(label):
    configs={"side":((-4.0,-5.4,2.0),(0,0,.69),47),
             "front":((-3.8,-5.5,2.05),(0,0,.69),47),
             "rear":((-3.6,4.8,4.0),(0,.1,.69),47),
             "quarter":((-4.2,-5.2,2.0),(0,0,.69),47)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(6.2*math.sin(a),-6.2*math.cos(a),2.40);target=(0,0,.69);lens=46
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("StarComparisonCamera")
    if not o:
        o=bpy.data.objects.new("StarComparisonCamera",bpy.data.cameras.new("StarComparisonCamera"));bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    versions=bpy.context.preferences.filepaths.save_version
    try:
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"star-7hp.blend"))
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
        bpy.ops.wm.collada_export(filepath=str(OUT/"star-7hp.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
