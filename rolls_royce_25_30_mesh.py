"""25/30 closed saloon from primary photo A, live Blender 4.5 Stage A geometry."""
from pathlib import Path
exec(compile((Path(__file__).parent/"rolls_royce_phantom_ii_mesh.py").read_text(),
             "rolls_royce_phantom_ii_mesh.py","exec"))
P="RollsRoyce2530"
REF=OUT.parent/"references/rolls-royce-25-30"
FRONT=-1.650
REAR=1.703
BODY=[(-.35,.635),(.10,.68),(.90,.70),(1.55,.70),(1.98,.66),(2.54,.54)]
CAB=[(-.23,1.12,.645),(-.10,1.63,.615),(.15,1.675,.625),
     (.65,1.685,.63),(1.45,1.685,.63),(1.85,1.65,.61),
     (2.15,1.50,.585),(2.38,1.12,.55)]

def side(y,z,s):
    h,w=interp(y,CAB)
    loww=min(.68,interp(y,BODY)[0]*.98)
    t=max(0,min(1,(z-1.085)/(h-1.085)))
    return (s*(loww*(1-t)+w*t),y,z)

def build_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.20,.03,.05),.15)
    black=mat("BlackCoachwork",(.020,.020,.020),.15)
    bright=mat("Brightwork",(.69,.70,.71),.6)
    steel=mat("Steel",(.07,.075,.08),.2)
    mat("Tyre",(.018,.018,.018));mat("WheelMetal",(.055,.060,.065),.25)
    mat("Glass",(0.,0.,0.));mat("LampLens",(.94,.94,.89))
    parts=[]
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Chassis"+hand,(s*.49,.25,.36),(.075,4.58,.10),steel,.015)
        parts.append("_Chassis"+hand)
        p=Parts()
        pts=[(s*.49,y,z) for y,z in ((-2.45,.30),(-2.20,.35),(-1.68,.40),(-1.15,.36))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.027,8)
        p.make("_ChassisFront"+hand,steel);parts.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.735,.64,.42),(.36,2.18,.05),black,.018)
        box("_BoardBrightEdge"+hand,(s*.902,.64,.438),(.018,2.15,.018),bright,.006)
    box("_Floor",(0,1.10,.515),(1.16,2.88,.12),paint,.025);parts.append("_Floor")
    for label,y in (("Front",.10),("Rear",1.60)):
        box("_FloorSupport"+label,(0,y,.435),(1.16,.10,.12),steel,.01)
        parts.append("_FloorSupport"+label)
    # Primary A has coloured bonnet sides and a fixed black upper surface.
    vs=[];fs=[]
    for y,w,h in ((-1.77,.33,1.065),(-1.02,.385,1.10),(-.31,.49,1.14)):
        vs.extend([(-w,y,.54),(-w,y,h),(-w*.55,y,h+.018),
                   (0,y,h+.025),(w*.55,y,h+.018),(w,y,h),(w,y,.54)])
    for j in range(2):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(14+k for k in range(7))])
    o=mesh("_Bonnet",vs,fs,paint);o.data.materials.append(black)
    for j in range(2):
        for k in (1,2,3,4):o.data.polygons[j*7+k].material_index=1
    parts.append("_Bonnet")
    # Rounded lower coach body and plain unphotographed tail.
    vs=[];fs=[]
    for y,w in BODY:
        vs.extend([(-w*.80,y,.455),(-w*.94,y,.85),(-w,y,1.13),
                   (-w*.94,y,1.15),(w*.94,y,1.15),(w,y,1.13),
                   (w*.94,y,.85),(w*.80,y,.455)])
    for j in range(len(BODY)-1):
        for k in range(8):
            fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(BODY)-1)*8+k for k in range(8))])
    mesh("_LowerBody",vs,fs,paint);parts.append("_LowerBody")
    # Black roof and window pillars stay black in every body colour.
    vs=[];fs=[]
    for y,h,w in CAB:
        loww=min(.68,interp(y,BODY)[0]*.98)
        vs.extend([(-loww,y,1.085),(-w,y,h),(-w*.5,y,h+.0075),
                   (0,y,h+.015),(w*.5,y,h+.0075),(w,y,h),(loww,y,1.085)])
    for j in range(len(CAB)-1):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple((len(CAB)-1)*7+k for k in range(7))])
    mesh("_UpperBody",vs,fs,black);parts.append("_UpperBody")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.74,y,.39),(.74,y,.39),.034,10)
        p.make("_Axle"+label,steel);parts.append("_Axle"+label)
        for s,hand in ((1,"L"),(-1,"R")):
            vauxhall_wheel(label+hand,s*.735,y,.39,.39)
    join("_Hull",parts)
    p=Parts()
    for s in (-1,1):
        for y in (.10,1.40):p.rod((s*.49,y,.38),(s*.68,y,.42),.018,8)
    p.make("_BoardSupports",steel)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Primary-A saloon core; wheelbase",REAR-FRONT,"m, height cap 1.700 m; no unreferenced spare.")

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    # One broad windscreen, with rounded corners, as in primary A (not a split screen).
    border=[(-.88,-.211),(-.93,-.205),(-.93,-.120),(-.88,-.112),
            (.88,-.112),(.93,-.120),(.93,-.205),(.88,-.211)]
    fitted_panel("_Windscreen",[roof(y,u) for u,y in border],glass)
    panes=[
      ("Front",[(.005,1.175),(.005,1.555),(.15,1.605),(.85,1.61),
                 (1.01,1.57),(1.01,1.175)]),
      ("Rear",[(1.13,1.175),(1.13,1.61),(1.53,1.60),(1.83,1.54),
                (2.025,1.40),(2.10,1.29),(2.10,1.19),(2.04,1.175)])]
    for s,hand in ((1,"L"),(-1,"R")):
        for label,points in panes:
            fitted_panel("_Glass"+label+hand,[side(y,z,s) for y,z in points],glass)
    # The rear is not photographed: fit one simple pane to a single back-panel section.
    points=[roof(2.19,u) for u in (-.70,-.5,0,.5,.70)]
    points += [roof(2.31,u) for u in (.70,.5,0,-.5,-.70)]
    fitted_panel("_RearWindow",points,glass)
    # Polished windscreen surround and a few concealed fixing points.
    tree=BVHTree.FromObject(bpy.data.objects[P+"_Hull"],bpy.context.evaluated_depsgraph_get())
    p=Parts();pts=[];supports=[]
    for u,y in border:
        co,no,idx,d=tree.find_nearest(Vector(roof(y,u)))
        pts.append(co+no*.024);supports.append((co-no*.005,co+no*.024))
    for a,b in zip(pts,pts[1:]+pts[:1]):p.rod(a,b,.008,8)
    for a,b in supports:p.rod(a,b,.007,6)
    p.make("_WindscreenSurround",bpy.data.materials[P+"Brightwork"])
    print("Six separately fitted pure-black panes; primary-A single windscreen.")

def swept_wing(suffix,s,profile):
    smooth=[]
    for j in range(len(profile)-1):
        p0=Vector(profile[max(0,j-1)]);p1=Vector(profile[j])
        p2=Vector(profile[j+1]);p3=Vector(profile[min(len(profile)-1,j+2)])
        for k in range(3):
            t=k/3
            q=.5*(2*p1+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+
                   (-p0+3*p1-3*p2+p3)*t*t*t)
            smooth.append(tuple(q))
    smooth.append(profile[-1]);profile=smooth
    vs=[];fs=[];M=6
    for thickness in (0,-.025):
        for j,(y,z) in enumerate(profile):
            cross=[(.46,z-.09),(.58,z-.02),(.735,z),(.875,z-.035),
                   (.915,z-.12),(.915,max(.28,z-.25))]
            for k,(x,zz) in enumerate(cross):
                shift=0
                if j==0 and "Front" in suffix:shift=.04*abs(k-2)/3
                if j==len(profile)-1 and "Rear" in suffix:shift=-.03*abs(k-2)/3
                vs.append((s*x,y+shift,zz+thickness))
    n=len(profile)*M
    for j in range(len(profile)-1):
        for k in range(M-1):
            a=j*M+k
            fs.extend([(a,a+1,a+M+1,a+M),(n+a,n+a+M,n+a+M+1,n+a+1)])
        fs.extend([(j*M,(j+1)*M,n+(j+1)*M,n+j*M),
                   (j*M+M-1,n+j*M+M-1,n+(j+1)*M+M-1,(j+1)*M+M-1)])
    for k in range(M-1):
        fs.extend([(k,n+k,n+k+1,k+1),
                   (n-M+k,n-M+k+1,2*n-M+k+1,2*n-M+k)])
    mesh(suffix,vs,fs,bpy.data.materials[P+"BlackCoachwork"])

def details():
    bright=bpy.data.materials[P+"Brightwork"];steel=bpy.data.materials[P+"Steel"]
    black=bpy.data.materials[P+"BlackCoachwork"];lens=bpy.data.materials[P+"LampLens"]
    front=[(-2.48,.41),(-2.32,.66),(-2.12,.88),(-1.92,.995),(-1.70,1.03),
           (-1.48,1.01),(-1.23,.89),(-1.00,.65),(-.73,.46),(-.40,.435)]
    rear=[(1.02,.435),(1.20,.70),(1.42,.95),(1.65,1.00),
          (1.88,.97),(2.10,.83),(2.32,.60),(2.48,.43)]
    for s,hand in ((1,"L"),(-1,"R")):
        swept_wing("_WingFront"+hand,s,front);swept_wing("_WingRear"+hand,s,rear)
    vs=[]
    for dz in (0,-.035):
        vs.extend([(-.55,-2.52,.39+dz),(.55,-2.52,.39+dz),
                   (.55,-1.73,.45+dz),(-.55,-1.73,.45+dz)])
    mesh("_FrontApron",vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),
                          (1,5,6,2),(2,6,7,3),(3,7,4,0)],black)
    outline=[(-.335,.40),(-.335,1.145),(0,1.255),(.335,1.145),(.335,.40)]
    vs=[(x,y,z) for y in (-1.82,-1.72) for x,z in outline]
    fs=[tuple(reversed(range(5))),tuple(range(5,10))]
    fs += [(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
    mesh("_RadiatorShell",vs,fs,bright)
    mesh("_RadiatorCore",[(-.292,-1.829,.44),(-.292,-1.829,1.125),
                          (.292,-1.829,1.125),(.292,-1.829,.44)],[(0,1,2,3)],black)
    bars=[]
    for i in range(9):
        name="_RadiatorBar"+str(i)
        box(name,((i-4)*.065,-1.826,.79),(.015,.025,.66),bright,.003)
        bars.append(name)
    join("_RadiatorBars",bars)
    p=Parts();p.rod((0,-1.77,1.24),(0,-1.77,1.285),.025,12)
    p.rod((0,-1.77,1.27),(0,-1.77,1.29),.040,12)
    p.make("_RadiatorCap",bright)
    p=Parts();p.rod((-.59,-2.08,.75),(.59,-2.08,.75),.023,10)
    for s in (-1,1):
        p.rod((s*.46,-2.08,.37),(s*.46,-2.08,1.03),.018,8)
        p.rod((s*.38,-2.08,.75),(s*.38,-2.14,.69),.013,8)
    p.make("_LampSupports",steel)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.46,-2.02,1.03),(s*.46,-2.195,1.03),.155,24)
        p.make("_Headlamp"+hand,bright)
        p=Parts();p.rod((s*.46,-2.196,1.03),(s*.46,-2.204,1.03),.138,24)
        p.make("_HeadlampLens"+hand,lens)
        p=Parts();p.rod((s*.38,-2.10,.69),(s*.38,-2.215,.69),.060,16)
        p.make("_AuxLamp"+hand,bright)
        p=Parts();p.rod((s*.38,-2.216,.69),(s*.38,-2.223,.69),.050,16)
        p.make("_AuxLampLens"+hand,lens)
    # Primary A's single broad polished front bumper.
    box("_BumperFront",(0,-2.515,.345),(1.72,.05,.075),bright,.022)
    p=Parts()
    for s in (-1,1):p.rod((s*.49,-2.28,.35),(s*.49,-2.50,.355),.023,8)
    p.make("_BumperSupports",steel)
    p=Parts()
    for s in (-1,1):
        pts=[(s*.49,y,z) for y,z in
             ((-2.43,.31),(-2.18,.275),(-1.82,.26),(-1.47,.30),(-1.12,.36))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.019,6)
        p.rod((s*.49,FRONT,.27),(s*.49,FRONT,.39),.019,8)
    p.make("_FrontSprings",steel)
    print("Black flowing wings, barred radiator, two headlamps, two small auxiliary lamps and primary-A bumper.")

def camera(label):
    configs={
      "a":((4.7,-6.7,2.7),(0,-.1,.82),38),
      "b":((4.8,-7.6,2.9),(0,-.2,.82),40),
      "c":((3.7,-6.8,2.8),(0,-.2,.82),36),
      "d":((4.5,-7.2,2.7),(0,-.2,.82),39)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(10*math.sin(a),-10*math.cos(a),3.5);target=(0,0,.82);lens=46
    else:eye,target,lens=configs[label]
    o=bpy.data.objects.get("ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("ComparisonCamera",bpy.data.cameras.new("ComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP';o.data.lens=lens;bpy.context.scene.camera=o

def capture(label,tag="core"):
    camera(label)
    sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=1000;sc.render.resolution_y=680;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL'
    sh.show_cavity=False;sh.show_shadows=True;sh.background_type='WORLD'
    sc.world.color=(.24,.24,.24);sc.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True);print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"rolls-royce-25-30.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"rolls-royce-25-30.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
