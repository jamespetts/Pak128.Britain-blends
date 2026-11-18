"""Vauxhall 30-98 low open tourer, photo-referenced Stage A live Blender geometry."""
from pathlib import Path
exec(compile((Path(__file__).parent/"rolls_royce_silver_ghost_mesh.py").read_text(),
             "rolls_royce_silver_ghost_mesh.py","exec"))
P="Vauxhall3098"
REF=OUT.parent/"references/vauxhall-30-98"
FRONT=-1.420
REAR=1.552

def vauxhall_wheel(label,x,y,z,radius=.43):
    tyre=bpy.data.materials[P+"Tyre"];wheel=bpy.data.materials[P+"WheelMetal"]
    bright=bpy.data.materials[P+"Brightwork"]
    f=radius/.43
    rim("_Tyre"+label,x,y,z,[(a*f,b*f) for a,b in
        [(-.060,.33),(-.060,.392),(-.035,.43),(.035,.43),(.060,.392),(.060,.33)]],tyre)
    rim("_Rim"+label,x,y,z,[(a*f,b*f) for a,b in
        [(-.042,.31),(-.042,.339),(.042,.339),(.042,.31)]],wheel)
    p=Parts();p.rod((x-.077*f,y,z),(x+.077*f,y,z),.061*f,12)
    p.make("_Hub"+label,bright)
    join("_Wheel"+label,["_Rim"+label,"_Hub"+label])
    p=Parts()
    for i in range(20):
        a=i*2*math.pi/20
        for s in (-1,1):
            t=a+s*.34
            p.rod((x+s*.05*f,y+.050*f*math.sin(t),z+.050*f*math.cos(t)),
                  (x,y+.318*f*math.sin(a),z+.318*f*math.cos(a)),.004*f,5)
    p.make("_Spokes"+label,wheel)

def build_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.20,.03,.05),.12)
    bright=mat("Brightwork",(.67,.69,.70),.55)
    bonnet=mat("PolishedBonnet",(.59,.62,.64),.5)
    steel=mat("Steel",(.07,.075,.08),.2)
    mat("Tyre",(.018,.018,.018))
    mat("WheelMetal",(.065,.070,.075),.3)
    mat("Glass",(0.,0.,0.))
    leather=mat("Leather",(.025,.025,.020))
    mat("WingBlack",(.018,.018,.020),.15)
    mat("LampLens",(.90,.90,.84))
    pieces=[]
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Chassis"+hand,(s*.455,.2795,.355),(.07,3.759,.09),steel,.015)
        pieces.append("_Chassis"+hand)
        p=Parts()
        points=[(s*.455,y,z) for y,z in
                ((-2.145,.30),(-1.92,.37),(-1.52,.425),(-1.08,.355))]
        for a,b in zip(points,points[1:]):p.rod(a,b,.025,8)
        p.make("_ChassisFront"+hand,steel);pieces.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.690,.39,.47),(.347,2.08,.05),bright,.018)
    box("_Floor",(0,1.0,.565),(1.04,2.22,.11),paint,.025);pieces.append("_Floor")
    for label,y in (("Front",.10),("Rear",1.35)):
        box("_FloorSupport"+label,(0,y,.455),(1.05,.09,.16),steel,.01)
        pieces.append("_FloorSupport"+label)
    # D supplies the polished bonnet; its low crown remains below the scuttle.
    vs=[];fs=[]
    for y,w,h in ((-1.56,.335,1.12),(-.88,.38,1.145),(-.23,.42,1.17)):
        vs.extend([(-w,y,.57),(-w,y,h-.14),(-w*.75,y,h-.035),
                   (-w*.36,y,h-.008),(0,y,h),(w*.36,y,h-.008),
                   (w*.75,y,h-.035),(w,y,h-.14),(w,y,.57)])
    for j in range(2):
        for k in range(9):
            fs.append((j*9+k,j*9+(k+1)%9,(j+1)*9+(k+1)%9,(j+1)*9+k))
    fs.extend([tuple(reversed(range(9))),tuple(18+k for k in range(9))])
    mesh("_Bonnet",vs,fs,bonnet);pieces.append("_Bonnet")
    box("_Scuttle",(0,-.15,.86),(1.10,.36,.64),paint,.045);pieces.append("_Scuttle")
    # Low open touring tub, with a modest taper and rounded unphotographed tail.
    stations=[(-.02,.55,1.105),(.24,.58,1.01),(.85,.60,1.02),
              (1.40,.60,1.055),(1.83,.565,1.10),(2.12,.48,1.105)]
    vs=[];fs=[]
    for y,w,h in stations:
        vs.extend([(-w,y,.54),(-w,y,h),(-w+.045,y,h),(-w+.045,y,.62),
                   (w-.045,y,.62),(w-.045,y,h),(w,y,h),(w,y,.54)])
    for j in range(len(stations)-1):
        for k in range(8):
            fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(stations)-1)*8+k for k in range(8))])
    mesh("_OpenBody",vs,fs,paint);pieces.append("_OpenBody")
    box("_RearBody",(0,2.0795,.81),(.96,.159, .59),paint,.055);pieces.append("_RearBody")
    join("_Hull",pieces)
    for label,y,width in (("Front",.39,.93),("Rear",1.40,.94)):
        box("_Seat"+label,(0,y,.765),(width,.43,.11),leather,.045)
        box("_SeatBase"+label,(0,y,.665),(width-.05,.40,.12),leather,.012)
        join("_Seat"+label,["_Seat"+label,"_SeatBase"+label])
        box("_SeatBack"+label,(0,y+.22,.935),(width,.11,.36),leather,.04)
    # C shows a low rear cover, not a raised overhead hood.
    box("_FoldedHood",(0,1.94,1.105),(.96,.22,.10),leather,.04)
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.73,y,.43),(.73,y,.43),.034,10)
        p.make("_Axle"+label,steel)
        for s,hand in ((1,"L"),(-1,"R")):vauxhall_wheel(label+hand,s*.715,y,.43)
    join("_Hull",["_Hull","_AxleFront","_AxleRear"])
    # One left-side spare, following the visible spare placement in D/A.
    box("_SpareMount",(.59,.08,.82),(.25,.09,.09),steel,.01)
    vauxhall_wheel("Spare",.70,.08,.83,.395)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Low open tourer core; axle spacing",REAR-FRONT,"m. Published height cap 1.524 m.")

def cycle_wing(suffix,s,profile):
    vs=[];fs=[]
    for dz in (0,-.023):
        for j,(y,z) in enumerate(profile):
            cap=("Front" in suffix and j==0) or ("Rear" in suffix and j==len(profile)-1)
            xs=(.65,.737,.825) if cap else (.61,.737,.8635)
            for k,x in enumerate(xs):
                yy=y+(.025 if cap and k!=1 and "Front" in suffix else 0)
                vs.append((s*x,yy,z+dz-(.014 if k==2 else 0)))
    n=len(profile)*3
    for j in range(len(profile)-1):
        for k in range(2):
            a=j*3+k
            fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),
                   (j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,n,n+1,1),(1,n+1,n+2,2),
               (n-3,n-2,2*n-2,2*n-3),(n-2,n-1,2*n-1,2*n-2)])
    mesh(suffix,vs,fs,bpy.data.materials[P+"WingBlack"])

def screen_point(x,z):
    return Vector((x,-.15+.40*(z-1.15)+.09*abs(x),z))

def details():
    paint=bpy.data.materials[P+"Paint"];bright=bpy.data.materials[P+"Brightwork"]
    steel=bpy.data.materials[P+"Steel"];lens=bpy.data.materials[P+"LampLens"]
    glass=bpy.data.materials[P+"Glass"]
    front=[(-1.99,.72),(-1.88,.83),(-1.68,.965),(-1.46,.99),
           (-1.24,.96),(-1.04,.82),(-.84,.61),(-.61,.49)]
    rear=[(.95,.49),(1.11,.70),(1.32,.94),(1.55,.99),
          (1.76,.94),(1.97,.76),(2.13,.58)]
    for s,hand in ((1,"L"),(-1,"R")):
        cycle_wing("_WingFront"+hand,s,front)
        cycle_wing("_WingRear"+hand,s,rear)
    p=Parts()
    for s in (-1,1):
        for y in (-.40,.95):
            p.rod((s*.455,y,.37),(s*.61,y,.47),.016,8)
    p.make("_BoardSupports",steel)
    # Upright radiator with rounded top corners and its polished surround.
    outline=[(-.35,.45),(-.35,.99),(-.31,1.07),(-.22,1.115),
             (0,1.135),(.22,1.115),(.31,1.07),(.35,.99),(.35,.45)]
    vs=[(x,y,z) for y in (-1.625,-1.52) for x,z in outline]
    fs=[tuple(reversed(range(9))),tuple(range(9,18))]
    fs += [(i,(i+1)%9,9+(i+1)%9,9+i) for i in range(9)]
    mesh("_RadiatorShell",vs,fs,bright)
    mesh("_RadiatorCore",[(x*.91,-1.633,.79+(z-.79)*.91) for x,z in outline],
         [tuple(range(9))],steel)
    p=Parts();p.rod((0,-1.57,1.12),(0,-1.57,1.195),.027,12)
    p.rod((0,-1.57,1.18),(0,-1.57,1.20),.042,12)
    p.make("_RadiatorCap",bright)
    p=Parts();p.rod((-.56,-1.72,.55),(.56,-1.72,.55),.023,10)
    for s in (-1,1):p.rod((s*.44,-1.72,.54),(s*.44,-1.72,.735),.018,8)
    p.make("_LampSupports",steel)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.44,-1.67,.735),(s*.44,-1.82,.735),.135,20)
        p.make("_Headlamp"+hand,bright)
        p=Parts();p.rod((s*.44,-1.821,.735),(s*.44,-1.829,.735),.117,20)
        p.make("_HeadlampLens"+hand,lens)
    p=Parts()
    for s in (-1,1):
        points=[(s*.455,y,z) for y,z in
                ((-2.145,.30),(-1.93,.27),(-1.58,.25),(-1.24,.29),(-.99,.355))]
        for a,b in zip(points,points[1:]):p.rod(a,b,.018,6)
        p.rod((s*.455,FRONT,.27),(s*.455,FRONT,.43),.018,8)
    p.make("_FrontSprings",steel)
    # D's low curved split screen. Each half is planar with a curved top boundary.
    outline=[(0,1.15),(.54,1.15),(.54,1.37),(.50,1.42),
             (.40,1.47),(.20,1.50),(0,1.509)]
    p=Parts()
    p.rod(screen_point(0,1.15),screen_point(0,1.509),.015,8)
    for s in (-1,1):
        pts=[screen_point(s*x,z) for x,z in outline]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.015,8)
    p.make("_WindscreenFrame",bright)
    inner=[(.018,1.19),(.518,1.19),(.518,1.367),(.48,1.407),
           (.385,1.45),(.19,1.48),(.018,1.488)]
    for s,hand in ((1,"L"),(-1,"R")):
        normal=Vector((s*.09,-1,.40)).normalized()
        points=[tuple(screen_point(s*x,z)+normal*.030) for x,z in inner]
        face=tuple(range(len(points)))
        if s<0:face=face[::-1]
        mesh("_Windscreen"+hand,points,[face],glass)
    print("Polished upright radiator, low lamps, separate cycle wings and low split windscreen built.")

def camera(label):
    configs={
      "a":((6,-8,3.25),(0,0,.72),43),
      "b":((-3.1,-4.6,2.4),(0,-.1,.72),30),
      "c":((-3.8,-5.5,2.5),(0,-.1,.72),34),
      "d":((3.8,-5.4,2.3),(0,-.1,.72),33)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(9*math.sin(a),-9*math.cos(a),3.4);target=(0,0,.73);lens=46
    else:eye,target,lens=configs[label]
    o=bpy.data.objects.get("ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("ComparisonCamera",bpy.data.cameras.new("ComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP';o.data.lens=lens
    bpy.context.scene.camera=o

def capture(label,tag="core"):
    camera(label)
    sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=1000;sc.render.resolution_y=650;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL'
    sh.show_cavity=False;sh.show_shadows=True;sh.background_type='WORLD'
    sc.world.color=(.24,.24,.24);sc.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True)
    print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"vauxhall-30-98.blend"))

def export_pak():
    before=bounds();backups=[]
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P)]
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            old=o.data;mw=o.matrix_world.copy();temp=old.copy()
            temp.transform(Matrix.Diagonal((.70942,.56754,.70942,1))@mw)
            backups.append((o,old,mw,temp))
            o.data=temp;o.matrix_world=Matrix.Identity(4);o.select_set(True)
        bpy.context.view_layer.objects.active=meshes[0]
        bpy.ops.wm.collada_export(filepath=str(OUT/"vauxhall-30-98.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
