"""Argyll cape-hood tourer from the supplied single photograph; live Blender Stage A."""
from pathlib import Path
exec(compile((Path(__file__).parent/"rolls_royce_silver_ghost_mesh.py").read_text(),
             "rolls_royce_silver_ghost_mesh.py","exec"))
P="Argyll1530"
REF=OUT.parent/"references/argyll-15-30"
FRONT=-1.45
REAR=1.45
# These dimensions are estimates supplied in the brief, not verified published data.
TUB=[(-.15,.55,1.02),(.15,.59,.72),(.45,.61,.64),(.85,.61,.84),
     (1.12,.60,1.08),(1.55,.57,1.10),(1.82,.52,1.10)]
HOOD=[(-.10,.64,1.65),(.10,.65,1.68),(.60,.65,1.75),
      (.82,.644,1.72),(1.10,.63,1.70),(1.28,.61,1.715),
      (1.50,.59,1.68),(1.72,.575,1.675),(1.90,.56,1.63)]

def canopy(y,u):
    w,h=interp(y,HOOD)
    return Vector((u*w,y,h-.08*abs(u)**1.6))

def join_parts(suffix,names):
    join(suffix,names)

def artillery_wheel(label,centre,sign=1,rear_axis=False):
    tyre=bpy.data.materials[P+"Tyre"];wood=bpy.data.materials[P+"Wood"]
    steel=bpy.data.materials[P+"Steel"];brass=bpy.data.materials[P+"Brass"]
    rim("_Tyre"+label,0,0,0,[(-.055,.305),(-.055,.365),(-.032,.405),
                            (.032,.405),(.055,.365),(.055,.305)],tyre,32)
    rim("_Rim"+label,0,0,0,[(-.045,.28),(-.045,.315),(.045,.315),(.045,.28)],wood,32)
    p=Parts();p.rod((-.075,0,0),(.075,0,0),.068,12)
    p.make("_Hub"+label,steel)
    p=Parts();p.rod((sign*.060,0,0),(sign*.095,0,0),.038,12)
    p.make("_HubCap"+label,brass)
    join("_Wheel"+label,["_Rim"+label,"_Hub"+label,"_HubCap"+label])
    p=Parts()
    for i in range(12):
        a=i*math.pi/6
        p.rod((0,.060*math.sin(a),.060*math.cos(a)),
              (0,.292*math.sin(a),.292*math.cos(a)),.019,6)
    p.make("_WoodSpokes"+label,wood)
    rot=Matrix.Rotation(math.pi/2,4,'Z') if rear_axis else Matrix.Identity(4)
    transform=Matrix.Translation(Vector(centre))@rot
    for part in ("_Tyre","_Wheel","_WoodSpokes"):
        bpy.data.objects[P+part+label].data.transform(transform)

def build_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.03,.10,.05),.12)
    black=mat("WingBlack",(.020,.020,.020),.15)
    brass=mat("Brass",(.62,.43,.12),.55)
    wood=mat("Wood",(.60,.35,.10))
    steel=mat("Steel",(.075,.08,.075),.15)
    mat("Tyre",(.018,.018,.018))
    leather=mat("Leather",(.035,.15,.11))
    canvas=mat("Canvas",(.82,.75,.60))
    canvas.roughness=1.
    if hasattr(canvas,"specular_intensity"):canvas.specular_intensity=0.
    shader=next(n for n in canvas.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs["Roughness"].default_value=1.
    if shader.inputs.get("Specular IOR Level"):shader.inputs["Specular IOR Level"].default_value=0.
    glass=mat("Glass",(0.,0.,0.))
    glass.roughness=1.
    if hasattr(glass,"specular_intensity"):glass.specular_intensity=0.
    shader=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs["Roughness"].default_value=1.
    if shader.inputs.get("Specular IOR Level"):shader.inputs["Specular IOR Level"].default_value=0.
    mat("LampLens",(.90,.89,.76))
    tread=mat("BoardTread",(.08,.075,.06))
    tread.roughness=1.
    if hasattr(tread,"specular_intensity"):tread.specular_intensity=0.
    shader=next(n for n in tread.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs["Roughness"].default_value=1.
    if shader.inputs.get("Specular IOR Level"):shader.inputs["Specular IOR Level"].default_value=0.
    mat("StayLeather",(.18,.10,.04))
    parts=[]
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Chassis"+hand,(s*.46,.15,.32),(.070,3.70,.10),steel,.012)
        parts.append("_Chassis"+hand)
        p=Parts()
        pts=[(s*.46,y,z) for y,z in ((-2.03,.29),(-1.83,.34),(-1.48,.375),(-1.08,.32))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.025,8)
        p.make("_ChassisFront"+hand,steel);parts.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.67,.40,.405),(.31,2.10,.06),wood,.016)
        box("_BoardTread"+hand,(s*.67,.40,.440),(.27,2.04,.02),
            bpy.data.materials[P+"BoardTread"],.008)
    p=Parts();p.rod((-.55,-2.032,.29),(.55,-2.032,.29),.018,8)
    p.make("_FrontCrossmember",steel);parts.append("_FrontCrossmember")
    box("_Floor",(0,.75,.52),(.96,2.20,.10),tread,.02);parts.append("_Floor")
    for label,y in (("Front",.0),("Rear",1.20)):
        box("_FloorSupport"+label,(0,y,.42),(1.02,.10,.14),steel,.008)
        parts.append("_FloorSupport"+label)
    # Long narrow bonnet and a low scuttle, matching the photograph's construction.
    vs=[];fs=[]
    for y,w,h in ((-1.66,.315,.92),(-.95,.36,.96),(-.25,.42,1.005)):
        vs.extend([(-w,y,.51),(-w,y,h),(-w*.55,y,h+.022),
                   (0,y,h+.035),(w*.55,y,h+.022),(w,y,h),(w,y,.51)])
    for j in range(2):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(14+k for k in range(7))])
    mesh("_Bonnet",vs,fs,paint);parts.append("_Bonnet")
    box("_Scuttle",(0,-.21,.80),(1.08,.28,.47),paint,.035);parts.append("_Scuttle")
    # Open entry cut-outs expose the two cushions and seat base seen in the photo.
    vs=[];fs=[]
    for y,w,h in TUB:
        vs.extend([(-w,y,.48),(-w,y,h),(-w+.045,y,h),(-w+.045,y,.56),
                   (w-.045,y,.56),(w-.045,y,h),(w,y,h),(w,y,.48)])
    for j in range(len(TUB)-1):
        for k in range(8):
            fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(TUB)-1)*8+k for k in range(8))])
    o=mesh("_OpenBody",vs,fs,paint)
    o.data.materials.append(tread)
    for j in range(len(TUB)-1):o.data.polygons[j*8+3].material_index=1
    parts.append("_OpenBody")
    box("_RearBody",(0,1.82,.80),(1.04,.10,.64),paint,.04);parts.append("_RearBody")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.715,y,.405),(.715,y,.405),.033,10)
        p.make("_Axle"+label,steel);parts.append("_Axle"+label)
        for s,hand in ((1,"L"),(-1,"R")):
            artillery_wheel(label+hand,(s*.70,y,.405),s)
    join("_Hull",parts)
    # One bench, divided into two plain cushions/backrests. No buttoning or interior fittings.
    box("_SeatBase",(0,.64,.675),(1.02,.52,.23),wood,.025)
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Seat"+hand,(s*.265,.62,.84),(.50,.53,.14),leather,.05)
        box("_SeatBack"+hand,(s*.265,.90,1.075),(.50,.13,.42),leather,.05)
    box("_SpareMount",(0,1.91,.75),(.28,.20,.10),steel,.012)
    artillery_wheel("Spare",(0,1.955,.75),1,True)
    p=Parts()
    for s in (-1,1):
        for y in (-.25,.95):p.rod((s*.46,y,.33),(s*.61,y,.405),.016,8)
    p.make("_BoardSupports",steel)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Two-seat core. All calibration dimensions are supplied estimates; wheelbase",REAR-FRONT,"m.")

def wing(suffix,s,profile):
    vs=[];fs=[]
    for dz in (0,-.020):
        for j,(y,z) in enumerate(profile):
            xs=(.60,.715,.825)
            if j==0 and "Front" in suffix:xs=(.63,.715,.795)
            for k,x in enumerate(xs):
                yy=y+(.025 if j==0 and "Front" in suffix and k!=1 else 0)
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
    mesh(suffix,vs,fs,bpy.data.materials[P+"WingBlack"])

def hood():
    cloth=bpy.data.materials[P+"Canvas"];steel=bpy.data.materials[P+"Steel"]
    us=(-1,-.85,-.45,0,.45,.85,1)
    vs=[];fs=[]
    for dz in (0,-.015):
        for y,w,h in HOOD:
            vs.extend(tuple(canopy(y,u)+Vector((0,0,dz))) for u in us)
    n=len(HOOD)*len(us);M=len(us)
    for j in range(len(HOOD)-1):
        for k in range(M-1):
            a=j*M+k
            fs.extend([(a,a+1,a+M+1,a+M),(n+a,n+a+M,n+a+M+1,n+a+1)])
        fs.extend([(j*M,(j+1)*M,n+(j+1)*M,n+j*M),
                   (j*M+M-1,n+j*M+M-1,n+(j+1)*M+M-1,(j+1)*M+M-1)])
    for k in range(M-1):
        fs.extend([(k,n+k,n+k+1,k+1),(n-M+k,n-M+k+1,2*n-M+k+1,2*n-M+k)])
    mesh("_CapeHood",vs,fs,cloth)
    # Bows and side posts sit beneath, not above, the 1.750 m fabric crown.
    p=Parts()
    for y in (.70,1.60):
        points=[canopy(y,u)-Vector((0,0,.025)) for u in us]
        for a,b in zip(points,points[1:]):p.rod(a,b,.010,6)
        for s in (-1,1):
            w,h=interp(y,TUB)
            p.rod((s*(w-.02),y,h-.02),canopy(y,s)-Vector((0,0,.025)),.012,8)
    p.make("_HoodFrame",steel)
    # Canvas curtains with open insert apertures; these are not extra glazing.
    outer=[(1.14,1.055),(.88,canopy(.88,1).z-.008),
           (1.86,canopy(1.86,1).z-.008),(1.78,1.08)]
    inner=[(1.30,1.20),(1.22,1.46),(1.61,1.42),(1.57,1.20)]
    for s,hand in ((1,"L"),(-1,"R")):
        points=[]
        for y,z in outer+inner:
            bw,bh=interp(y,TUB);rw,rh=interp(y,HOOD)
            edge=canopy(y,1).z
            t=max(0,min(1,(z-bh)/(edge-bh)))
            x=s*((bw+.005)*(1-t)+rw*t)
            points.append((x,y,z))
        vs=points+[(x-s*.012,y,z) for x,y,z in points]
        strips=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
        fs=strips+[tuple(8+i for i in reversed(f)) for f in strips]
        for loop in ((0,1,2,3),(4,5,6,7)):
            for a,b in zip(loop,loop[1:]+loop[:1]):fs.append((a,b,b+8,a+8))
        mesh("_SideCurtain"+hand,vs,fs,cloth)
    # Plain rear cape panel: its unphotographed details are not invented.
    us=(-1,-.7,0,.7,1);vs=[];fs=[]
    for back in (0,.012):
        for u in us:
            vs.extend([(u*.515,1.84+back,1.075),tuple(canopy(1.90,u)+Vector((0,back,0)))])
    n=10
    for j in range(4):
        a=j*2
        fs.extend([(a,a+1,a+3,a+2),(n+a,n+a+2,n+a+3,n+a+1),
                   (a,a+2,n+a+2,n+a),(a+1,n+a+1,n+a+3,a+3)])
    fs.extend([(0,10,11,1),(8,9,19,18)])
    mesh("_RearCurtain",vs,fs,cloth)
    print("Raised cape hood and simplified canvas curtains with unglazed apertures built.")

def details():
    brass=bpy.data.materials[P+"Brass"];steel=bpy.data.materials[P+"Steel"]
    lens=bpy.data.materials[P+"LampLens"];glass=bpy.data.materials[P+"Glass"]
    front=[(-2.01,.65),(-1.89,.77),(-1.70,.89),(-1.48,.92),
           (-1.26,.89),(-1.05,.74),(-.82,.52),(-.60,.425)]
    rear=[(.90,.425),(1.05,.65),(1.25,.87),(1.46,.92),
          (1.66,.88),(1.84,.73),(1.98,.56)]
    for s,hand in ((1,"L"),(-1,"R")):
        wing("_WingFront"+hand,s,front);wing("_WingRear"+hand,s,rear)
    outline=[(-.315,.43),(-.315,.91),(-.25,.99),(0,1.025),
             (.25,.99),(.315,.91),(.315,.43)]
    vs=[(x,y,z) for y in (-1.73,-1.62) for x,z in outline]
    fs=[tuple(reversed(range(7))),tuple(range(7,14))]
    fs += [(i,(i+1)%7,7+(i+1)%7,7+i) for i in range(7)]
    mesh("_RadiatorShell",vs,fs,brass)
    inside=[(x*.88,-1.738,.72+(z-.72)*.88) for x,z in outline]
    mesh("_RadiatorCore",inside,[tuple(range(7))],steel)
    p=Parts();p.rod((0,-1.675,1.01),(0,-1.675,1.085),.028,12)
    p.make("_RadiatorCap",brass)
    p=Parts();p.rod((-.56,-1.88,.53),(.56,-1.88,.53),.020,10)
    for s in (-1,1):
        p.rod((s*.43,-1.88,.52),(s*.43,-1.88,.65),.017,8)
        p.rod((s*.46,-1.88,.31),(s*.46,-1.88,.53),.016,8)
    p.make("_LampSupports",steel)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.43,-1.79,.65),(s*.43,-1.98,.65),.140,20)
        p.make("_Headlamp"+hand,brass)
        p=Parts();p.rod((s*.43,-1.981,.65),(s*.43,-1.989,.65),.119,20)
        p.make("_HeadlampLens"+hand,lens)
        # Plain lantern form captures the visible high brass sidelamps.
        p=Parts();p.rod((s*.50,-.07,1.09),(s*.50,-.17,1.09),.060,16)
        p.rod((s*.50,-.10,1.13),(s*.50,-.10,1.225),.025,12)
        p.rod((s*.50,-.10,1.205),(s*.50,-.10,1.23),.037,12)
        p.rod((s*.50,-.10,.99),(s*.50,-.10,1.06),.030,10)
        p.make("_Sidelamp"+hand,brass)
        p=Parts();p.rod((s*.50,-.171,1.09),(s*.50,-.178,1.09),.046,16)
        p.make("_SidelampLens"+hand,lens)
    p=Parts()
    for s in (-1,1):
        pts=[(s*.46,y,z) for y,z in ((-2.03,.28),(-1.81,.25),(-1.47,.24),(-1.15,.28),(-.95,.34))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.017,6)
        p.rod((s*.46,FRONT,.26),(s*.46,FRONT,.405),.018,8)
    p.make("_FrontSprings",steel)
    # One windscreen plane: 15 mm forward of the 12 mm-radius frame's front plane.
    z0,z1=1.02,1.59;y0,y1=-.16,-.04
    def base_y(z):return y0+(y1-y0)*(z-z0)/(z1-z0)
    p=Parts()
    for x in (-.52,.52):p.rod((x,y0,z0),(x,y1,z1),.012,8)
    p.rod((-.52,y0,z0),(.52,y0,z0),.012,8)
    p.rod((-.52,y1,z1),(.52,y1,z1),.012,8)
    p.make("_WindscreenFrame",brass)
    normal=Vector((0,-1,(y1-y0)/(z1-z0))).normalized()
    points=[Vector((x,base_y(z),z))+normal*.027 for x,z in
            [(-.495,1.045),(.495,1.045),(.495,1.565),(-.495,1.565)]]
    mesh("_Windscreen",[tuple(p) for p in points],[(0,1,2,3)],glass)
    p=Parts()
    for s in (-1,1):p.rod((s*.62,-1.72,.87),(s*.52,-.04,1.59),.007,6)
    p.make("_HoodStays",bpy.data.materials[P+"StayLeather"])
    hood()
    print("Brass radiator, paired headlamps and sidelamps, windshield, wings and raised hood built.")

def camera(label):
    if label=="a":
        eye=(2.1,-2.05,2.45);target=(0,.10,.90);lens=20.5
    else:
        a=int(label[4:])*math.pi/4
        eye=(8.5*math.sin(a),-8.5*math.cos(a),3.5);target=(0,0,.85);lens=45
    o=bpy.data.objects.get("ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("ComparisonCamera",bpy.data.cameras.new("ComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP';o.data.lens=lens;bpy.context.scene.camera=o

def capture(label,tag="core"):
    camera(label)
    sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=1100;sc.render.resolution_y=825;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL'
    sh.show_cavity=False;sh.show_shadows=True;sh.background_type='WORLD'
    sc.world.color=(.24,.24,.24);sc.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True);print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"argyll-15-30.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"argyll-15-30.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
