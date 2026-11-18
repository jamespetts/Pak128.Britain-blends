"""Photo-referenced Simplex museum limousine, edited in the live Blender 4.5 session."""
from pathlib import Path
exec(compile((Path(__file__).parent/"rolls_royce_silver_ghost_mesh.py").read_text(),
             "rolls_royce_silver_ghost_mesh.py","exec"))
P="MercedesSimplex60"
REF=OUT.parent/"references/mercedes-simplex-60"
FRONT=-1.40
REAR=1.55
BODY=[(-.35,.645),(-.15,.68),(.50,.69),(1.30,.69),(1.95,.67),(2.16,.58)]

def side_width(y,z):
    w=interp(y,BODY)[0]
    if z<.90:return w*(.75+.15*(z-.58)/.32)
    if z<1.20:return w*(.90+.10*(z-.90)/.30)
    return w

def wooden_wheel(label,x,y):
    tyre=bpy.data.materials[P+"Tyre"];red=bpy.data.materials[P+"WheelRim"]
    wood=bpy.data.materials[P+"WheelWood"]
    rim("_Tyre"+label,x,y,.47,
        [(-.065,.365),(-.065,.425),(-.04,.47),(.04,.47),(.065,.425),(.065,.365)],tyre)
    rim("_Rim"+label,x,y,.47,[(-.05,.345),(-.05,.37),(.05,.37),(.05,.345)],red)
    p=Parts();p.rod((x-.085,y,.47),(x+.085,y,.47),.075,12)
    p.make("_Hub"+label,red)
    join("_Wheel"+label,["_Rim"+label,"_Hub"+label])
    p=Parts()
    for i in range(12):
        a=i*math.pi/6
        p.rod((x,y+.065*math.sin(a),.47+.065*math.cos(a)),
              (x,y+.35*math.sin(a),.47+.35*math.cos(a)),.024,6)
    p.make("_WoodSpokes"+label,wood)

def build_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.20,.03,.05),.10)
    roof=mat("Roof",(.020,.020,.018))
    brass=mat("Brass",(.65,.43,.14),.55)
    steel=mat("Steel",(.095,.095,.09),.15)
    mat("Tyre",(.018,.018,.018))
    mat("WheelRim",(.32,.040,.032),.1)
    mat("WheelWood",(.62,.39,.13))
    mat("Glass",(0.,0.,0.))
    mat("LampLens",(.86,.84,.69))
    pieces=[]
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Chassis"+hand,(s*.46,.15,.39),(.075,4.10,.10),paint,.015)
        pieces.append("_Chassis"+hand)
        p=Parts()
        points=[(s*.46,y,z) for y,z in
                ((-2.18,.34),(-1.95,.42),(-1.50,.46),(-1.10,.40))]
        for a,b in zip(points,points[1:]):p.rod(a,b,.027,8)
        p.make("_ChassisFront"+hand,paint);pieces.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.685,.43,.51),(.33,2.16,.07),paint,.018)
    # Rounded narrow bonnet, not a closed passenger body from the open reference.
    vs=[];fs=[]
    for y,w,h in ((-1.58,.385,1.155),(-.98,.40,1.175),(-.35,.44,1.19)):
        vs.extend([(-w,y,.60),(-w,y,h-.18),(-w*.82,y,h-.075),
                   (-w*.45,y,h-.018),(0,y,h),(w*.45,y,h-.018),
                   (w*.82,y,h-.075),(w,y,h-.18),(w,y,.60)])
    for j in range(2):
        for k in range(9):
            fs.append((j*9+k,j*9+(k+1)%9,(j+1)*9+(k+1)%9,(j+1)*9+k))
    fs.extend([tuple(reversed(range(9))),tuple(18+k for k in range(9))])
    mesh("_Bonnet",vs,fs,paint);pieces.append("_Bonnet")
    # Tall closed coach body from A/B. Published 1.65 m is not used to flatten it.
    vs=[];fs=[]
    for y,w in BODY:
        vs.extend([(-w*.75,y,.58),(-w*.90,y,.90),(-w,y,1.20),
                   (-w,y,2.09),(w,y,2.09),(w,y,1.20),
                   (w*.90,y,.90),(w*.75,y,.58)])
    for j in range(len(BODY)-1):
        for k in range(8):
            fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(BODY)-1)*8+k for k in range(8))])
    mesh("_ClosedBody",vs,fs,paint);pieces.append("_ClosedBody")
    # Broad projecting dark canopy, plus the low roof load visible in A/B.
    box("_Roof",(0,.84,2.115),(1.60,2.72,.07),roof,.033);pieces.append("_Roof")
    box("_RoofLoad",(0,.87,2.215),(1.06,1.35,.17),roof,.075)
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.73,y,.47),(.73,y,.47),.037,10)
        p.make("_Axle"+label,paint);pieces.append("_Axle"+label)
        for s,hand in ((1,"L"),(-1,"R")):wooden_wheel(label+hand,s*.71,y)
    join("_Hull",pieces)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Closed limousine core: wheelbase",REAR-FRONT,
          "height 2.300 m follows the photographed closed body, not the generic 1.650 m figure.")

def glazing_and_doors():
    glass=bpy.data.materials[P+"Glass"];paint=bpy.data.materials[P+"Paint"]
    # Flat front support cap: both panes are exactly 15 mm forward of it.
    for label,z0,z1 in (("Lower",1.26,1.635),("Upper",1.665,2.035)):
        mesh("_Windscreen"+label,[(-.575,-.365,z0),(.575,-.365,z0),
                                (.575,-.365,z1),(-.575,-.365,z1)],[(0,1,2,3)],glass)
    # Vertical side support surfaces. Sample all body stations inside each pane.
    for s,hand in ((1,"L"),(-1,"R")):
        for label,y0,y1 in (("Front",-.23,.46),("Middle",.58,1.23),("Rear",1.35,1.98)):
            ys=sorted(set([y0,y1]+[y for y,w in BODY if y0<y<y1]))
            vs=[];fs=[]
            for y in ys:
                w=side_width(y,1.5)
                vs.extend([(s*(w+.015),y,1.285),(s*(w+.015),y,2.025)])
            for j in range(len(ys)-1):fs.append((j*2,j*2+1,j*2+3,j*2+2))
            mesh("_Glass"+label+hand,vs,fs,glass)
        # Separate doors follow the lower coach-body taper, without interior geometry.
        vs=[];fs=[]
        for z in (.66,.90,1.19):
            for y in (.57,1.27):
                vs.append((s*(side_width(y,z)+.007),y,z))
        fs=[(0,1,3,2),(2,3,5,4)]
        mesh("_Door"+hand,vs,fs,paint)
    mesh("_RearWindow",[(-.36,2.175,1.42),(.36,2.175,1.42),
                        (.36,2.175,1.94),(-.36,2.175,1.94)],[(0,1,2,3)],glass)
    print("Nine separate pure-black glazing panels; simple rear pane is an explicit unphotographed choice.")

def black_wing(suffix,s,profile):
    vs=[];fs=[]
    for dz in (0,-.024):
        for j,(y,z) in enumerate(profile):
            xs=(.61,.73,.85)
            cap=("Front" in suffix and j==0) or ("Rear" in suffix and j==len(profile)-1)
            if cap:xs=(.66,.73,.80)
            for k,x in enumerate(xs):
                yy=y+(.035 if cap and k!=1 and "Front" in suffix else 0)
                vs.append((s*x,yy,z+dz-(.018 if k==2 else 0)))
    n=len(profile)*3
    for j in range(len(profile)-1):
        for k in range(2):
            a=j*3+k
            fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),
                   (j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,n,n+1,1),(1,n+1,n+2,2),
               (n-3,n-2,2*n-2,2*n-3),(n-2,n-1,2*n-1,2*n-2)])
    mesh(suffix,vs,fs,bpy.data.materials[P+"Roof"])

def details():
    brass=bpy.data.materials[P+"Brass"];paint=bpy.data.materials[P+"Paint"]
    dark=bpy.data.materials[P+"Steel"];lens=bpy.data.materials[P+"LampLens"]
    front=[(-1.99,.83),(-1.90,.95),(-1.75,1.045),(-1.58,1.075),
           (-1.34,1.06),(-1.10,.93),(-.86,.65),(-.62,.54)]
    rear=[(.95,.54),(1.10,.75),(1.30,1.00),(1.54,1.06),
          (1.77,1.00),(1.98,.77),(2.16,.58)]
    for s,hand in ((1,"L"),(-1,"R")):
        black_wing("_WingFront"+hand,s,front)
        black_wing("_WingRear"+hand,s,rear)
    outline=[(-.40,.53),(-.40,.985),(-.32,1.09),(-.16,1.16),
             (0,1.18),(.16,1.16),(.32,1.09),(.40,.985),(.40,.53)]
    vs=[(x,y,z) for y in (-1.65,-1.53) for x,z in outline]
    fs=[tuple(reversed(range(9))),tuple(range(9,18))]
    fs += [(i,(i+1)%9,9+(i+1)%9,9+i) for i in range(9)]
    mesh("_RadiatorShell",vs,fs,brass)
    inner=[(x*.91,-1.658,.82+(z-.82)*.91) for x,z in outline]
    mesh("_RadiatorCore",inner,[tuple(range(9))],dark)
    p=Parts();p.rod((0,-1.59,1.16),(0,-1.59,1.235),.030,12)
    p.rod((0,-1.59,1.22),(0,-1.59,1.24),.043,12)
    p.make("_RadiatorCap",brass)
    p=Parts()
    p.rod((-.53,-1.74,.75),(.53,-1.74,.75),.024,10)
    for s in (-1,1):p.rod((s*.425,-1.74,.74),(s*.425,-1.74,1.04),.022,8)
    p.make("_LampSupports",paint)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.425,-1.65,1.04),(s*.425,-1.83,1.04),.170,24)
        p.make("_Headlamp"+hand,brass)
        p=Parts();p.rod((s*.425,-1.831,1.04),(s*.425,-1.84,1.04),.148,24)
        p.make("_HeadlampLens"+hand,lens)
    p=Parts()
    for s in (-1,1):
        points=[(s*.46,y,z) for y,z in
                ((-2.18,.34),(-1.95,.30),(-1.58,.285),(-1.20,.33),(-.95,.40))]
        for a,b in zip(points,points[1:]):p.rod(a,b,.019,6)
        p.rod((s*.46,FRONT,.31),(s*.46,FRONT,.47),.020,8)
    p.make("_FrontSprings",paint)
    print("Separate black wings, rounded brass radiator, large lamps and front springs built.")

def camera(label):
    configs={
      "a":((.17,-3.9,1.28),(0,-.35,1.14),24.5),
      "b":((5,-7,2.9),(0,0,1.05),43),
      "c":((5,-7,2.0),(0,-.25,.90),43)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(9*math.sin(a),-9*math.cos(a),4.3);target=(0,0,1.08);lens=46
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
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=900 if label=="a" else 1000
    sc.render.resolution_y=1100 if label=="a" else 720
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL'
    sh.show_cavity=False;sh.show_shadows=True;sh.background_type='WORLD'
    sc.world.color=(.24,.24,.24);sc.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True)
    print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"mercedes-simplex-60.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"mercedes-simplex-60.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
