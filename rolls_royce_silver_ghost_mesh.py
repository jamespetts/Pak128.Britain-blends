"""Open Silver Ghost tourer, Stage A live Blender 4.5 MCP geometry."""
from pathlib import Path
exec(compile((Path(__file__).parent/"porsche_cayenne_mesh.py").read_text(),
             "porsche_cayenne_mesh.py","exec"))
P="RollsRoyceSilverGhost"
REF=OUT.parent/"references/rolls-royce-silver-ghost"
FRONT=-1.800
REAR=1.642

class Parts:
    def __init__(self): self.v=[];self.f=[]
    def face(self,points):
        i=len(self.v);self.v.extend(points);self.f.append(tuple(range(i,len(self.v))))
    def rod(self,a,b,r,N=8):
        a=Vector(a);b=Vector(b);axis=(b-a).normalized()
        u=axis.cross(Vector((0,0,1)))
        if u.length<.1:u=axis.cross(Vector((0,1,0)))
        u.normalize();v=axis.cross(u).normalized()
        rings=[[tuple(c+r*(u*math.cos(i*2*math.pi/N)+v*math.sin(i*2*math.pi/N)))
                for i in range(N)] for c in (a,b)]
        self.face(rings[0][::-1]);self.face(rings[1])
        for i in range(N):
            j=(i+1)%N
            self.face([rings[0][i],rings[0][j],rings[1][j],rings[1][i]])
    def make(self,suffix,material):return mesh(suffix,self.v,self.f,material)

def join(suffix,names):
    objects=[bpy.data.objects[P+n] for n in names]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    objects[0].name=P+suffix

def rim(suffix,x,y,z,profile,material,N=32):
    vs=[];fs=[]
    for dx,r in profile:
        vs.extend((x+dx,y+r*math.sin(i*2*math.pi/N),z+r*math.cos(i*2*math.pi/N))
                  for i in range(N))
    for j in range(len(profile)):
        for i in range(N):
            fs.append((j*N+i,j*N+(i+1)%N,((j+1)%len(profile))*N+(i+1)%N,
                       ((j+1)%len(profile))*N+i))
    return mesh(suffix,vs,fs,material)

def wire_wheel(label,x,y,z,radius=.47,spare=False):
    tyre=bpy.data.materials[P+"Tyre"];metal=bpy.data.materials[P+"Brightwork"]
    f=radius/.47
    rim("_Tyre"+label,x,y,z,[(dx*f,r*f) for dx,r in
        [(-.065,.365),(-.065,.425),(-.04,.47),(.04,.47),(.065,.425),(.065,.365)]],tyre)
    rim("_Rim"+label,x,y,z,[(dx*f,r*f) for dx,r in
        [(-.048,.345),(-.048,.37),(.048,.37),(.048,.345)]],metal)
    p=Parts()
    p.rod((x-.085*f,y,z),(x+.085*f,y,z),.07*f,12)
    for i in range(24):
        a=i*2*math.pi/24
        # Crossed wire spokes: each rim point connects to an offset hub point.
        for side in (-1,1):
            t=a+side*.32
            p.rod((x+side*.060*f,y+.056*f*math.sin(t),z+.056*f*math.cos(t)),
                  (x,y+.35*f*math.sin(a),z+.35*f*math.cos(a)),.0045*f,5)
    p.make("_Spokes"+label,metal)

def build_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.36,.37,.38),.15)
    bright=mat("Brightwork",(.67,.69,.70),.55)
    bonnet=mat("PolishedBonnet",(.58,.61,.63),.5)
    steel=mat("Steel",(.10,.105,.11),.2)
    mat("Tyre",(.018,.018,.018))
    mat("Glass",(0.,0.,0.))
    leather=mat("Leather",(.035,.035,.030))
    # The chassis fixes the approximate overall length; axle spacing is exact.
    rails=[]
    for s,hand in ((1,"L"),(-1,"R")):
        name="_Chassis"+hand
        box(name,(s*.48,.75,.395),(.075,3.3,.11),paint,.018)
        rails.append(name)
        p=Parts()
        points=[(s*.48,y,z) for y,z in
                ((-2.38,.35),(-2.16,.44),(-1.83,.49),(-1.45,.43),(-.88,.395))]
        for a,b in zip(points,points[1:]):p.rod(a,b,.035,8)
        p.make("_ChassisFront"+hand,paint)
        rails.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.685,.40,.475),(.33,2.50,.055),paint,.025)
    box("_Floor",(0,1.025,.60),(1.15,2.55,.12),paint,.03)
    # Long, narrow polished bonnet, with the visible central crown.
    vs=[];fs=[]
    for y,w,top in ((-1.83,.365,1.245),(-1.10,.405,1.255),(-.30,.455,1.265)):
        vs.extend([(-w,y,.66),(-w,y,top),(-w*.55,y,top+.025),
                   (0,y,top+.05),(w*.55,y,top+.025),(w,y,top),(w,y,.66)])
    for j in range(2):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(14+k for k in range(7))])
    mesh("_Bonnet",vs,fs,bonnet)
    box("_Scuttle",(0,-.15,.96),(1.20,.39,.72),paint,.045)
    # U-shaped open tub. No roof, no solid volume filling the passenger compartment.
    stations=[(-.03,.60,1.24),(.20,.625,1.15),(.85,.64,1.16),
              (1.55,.64,1.21),(2.12,.61,1.28),(2.35,.54,1.27)]
    vs=[];fs=[]
    for y,w,h in stations:
        vs.extend([(-w,y,.57),(-w,y,h),(-w+.055,y,h),(-w+.055,y,.66),
                   (w-.055,y,.66),(w-.055,y,h),(w,y,h),(w,y,.57)])
    for j in range(len(stations)-1):
        for k in range(8):
            fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(stations)-1)*8+k for k in range(8))])
    mesh("_OpenBody",vs,fs,paint)
    box("_RearBody",(0,2.31,.94),(1.08,.18,.66),paint,.075)
    join("_Hull",rails+["_Floor","_Bonnet","_Scuttle","_OpenBody","_RearBody"])
    # Low benches remain visible above the open sides.
    for label,y,z,width in (("Front",.42,.84,.99),("Rear",1.60,.88,1.02)):
        box("_Seat"+label,(0,y,z),(width,.51,.13),leather,.055)
        h=.40 if label=="Front" else .48
        box("_SeatBack"+label,(0,y+.25,z+.16),(width,.13,h),leather,.05)
    # Exposed axles and side springs connect the wheels to the chassis.
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.735,y,.47),(.735,y,.47),.037,10)
        p.make("_Axle"+label,steel)
        for s,hand in ((1,"L"),(-1,"R")):
            wire_wheel(label+hand,s*.72,y,.47)
    # One spare, on the vehicle's nearside (+X), as requested.
    box("_SpareMount",(.625,.02,.94),(.25,.10,.10),steel,.012)
    wire_wheel("Spare",.72,.02,.95,.44,True)
    # The Stage B attachment reference includes the axles supporting outboard wheels.
    join("_Hull",["_Hull","_AxleFront","_AxleRear"])
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Open tourer core built. Axles",FRONT,REAR,"wheelbase",REAR-FRONT)

def wing(suffix,s,profile):
    vs=[];fs=[]
    for dz in (0,-.024):
        for y,z in profile:
            for x in (.51,.68,.85):
                # Slight transverse crown; downturned outer lip.
                vs.append((s*x,y,z+dz-(.014 if x==.85 else 0)))
    n=len(profile)*3
    for j in range(len(profile)-1):
        for k in range(2):
            a=j*3+k
            fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),
                   (j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,n,n+1,1),(1,n+1,n+2,2),
               (n-3,n-2,2*n-2,2*n-3),(n-2,n-1,2*n-1,2*n-2)])
    mesh(suffix,vs,fs,bpy.data.materials[P+"Paint"])

def details():
    paint=bpy.data.materials[P+"Paint"];metal=bpy.data.materials[P+"Brightwork"]
    steel=bpy.data.materials[P+"Steel"];black=bpy.data.materials[P+"Leather"]
    lens=mat("LampLens",(.90,.90,.84))
    glass=bpy.data.materials[P+"Glass"]
    # Separate wings arch over each wheel and meet the running boards.
    front=[(-2.40,.77),(-2.30,.87),(-2.15,1.00),(-1.95,1.055),
           (-1.75,1.06),(-1.52,.99),(-1.30,.82),(-1.08,.56),(-.87,.49)]
    rear=[(.96,.49),(1.10,.70),(1.30,.98),(1.52,1.06),
          (1.72,1.05),(1.93,.94),(2.11,.76),(2.28,.58)]
    for s,hand in ((1,"L"),(-1,"R")):
        wing("_WingFront"+hand,s,front)
        wing("_WingRear"+hand,s,rear)
    # Tall radiator shell with the simple cap seen in A/C. No invented ornament.
    outline=[(-.365,.53),(-.365,1.245),(0,1.325),(.365,1.245),(.365,.53)]
    vs=[(x,y,z) for y in (-1.90,-1.79) for x,z in outline]
    fs=[tuple(reversed(range(5))),tuple(range(5,10))]
    fs += [(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
    mesh("_RadiatorShell",vs,fs,metal)
    mesh("_RadiatorCore",[(-.318,-1.908,.57),(-.318,-1.908,1.215),
                          (.318,-1.908,1.215),(.318,-1.908,.57)],[(0,1,2,3)],black)
    p=Parts();p.rod((0,-1.84,1.31),(0,-1.84,1.39),.033,12)
    p.rod((0,-1.84,1.375),(0,-1.84,1.397),.050,12)
    p.make("_RadiatorCap",metal)
    # Headlamp bridge and exposed front spring members are structurally connected.
    p=Parts();p.rod((-.61,-1.97,.72),(.61,-1.97,.72),.023,10)
    for s in (-1,1):
        p.rod((s*.505,-1.97,.71),(s*.505,-1.97,1.01),.018,8)
    p.make("_LampSupports",metal)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts()
        p.rod((s*.505,-1.89,1.035),(s*.505,-2.065,1.035),.142,20)
        p.make("_Headlamp"+hand,metal)
        p=Parts();p.rod((s*.505,-2.066,1.035),(s*.505,-2.074,1.035),.122,20)
        p.make("_HeadlampLens"+hand,lens)
    # Longitudinal leaf springs, as visible in D; no individual leaf objects.
    p=Parts()
    for s in (-1,1):
        points=[(s*.48,y,z) for y,z in
                ((-2.40,.35),(-2.20,.31),(-1.93,.28),(-1.65,.29),(-1.32,.36))]
        for a,b in zip(points,points[1:]):p.rod(a,b,.022,6)
        p.rod((s*.48,FRONT,.29),(s*.48,FRONT,.47),.02,6)
    p.make("_FrontSprings",steel)
    # Free-standing windscreen. Glass is 15 mm forward of the frame's front plane.
    z0,z1=1.32,1.785
    y0,y1=-.06,.03
    p=Parts()
    for x in (-.56,.56):
        p.rod((x,y0,z0),(x,y1,z1),.015,8)
    p.rod((-.56,y0,z0),(.56,y0,z0),.015,8)
    p.rod((-.56,y1,z1),(.56,y1,z1),.015,8)
    p.make("_WindscreenFrame",metal)
    def screen_y(z):return y0+(y1-y0)*(z-z0)/(z1-z0)-.03055
    mesh("_Windscreen",[(-.535,screen_y(1.345),1.345),
                       (.535,screen_y(1.345),1.345),
                       (.535,screen_y(1.76),1.76),
                       (-.535,screen_y(1.76),1.76)],[(0,1,2,3)],glass)
    # Steering wheel is visible in the photographed open cockpit.
    p=Parts()
    p.rod((.28,.28,.83),(.28,.04,1.23),.018,8)
    centre=Vector((.28,.04,1.23));u=Vector((1,0,0));v=Vector((0,.8,.6))
    points=[centre+.12*(u*math.cos(i*2*math.pi/16)+v*math.sin(i*2*math.pi/16))
            for i in range(16)]
    for i in range(16):p.rod(points[i],points[(i+1)%16],.009,5)
    for i in (0,5,10):p.rod(centre,points[i],.006,5)
    p.make("_SteeringWheel",black)
    print("Wings, upright radiator, lamps, springs and free-standing windscreen built.")

def camera(label):
    configs={
      "a":((3.8,-4.8,3.1),(0,-.15,.88),30),
      "b":((-4.5,-6.5,3.0),(0,-.15,.85),36),
      "c":((-3.8,-5,3.4),(0,-.10,.88),32),
      "d":((-2.8,-5,2.8),(0,-.15,.85),32)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(9*math.sin(a),-9*math.cos(a),3.8);target=(0,0,.85);lens=46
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
    sc.render.resolution_x=1000;sc.render.resolution_y=650;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=False
    sh=sc.display.shading
    sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_cavity=False
    sh.show_shadows=True;sh.background_type='WORLD'
    sc.world.color=(.24,.24,.24)
    sc.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True)
    print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"rolls-royce-silver-ghost.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"rolls-royce-silver-ghost.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
