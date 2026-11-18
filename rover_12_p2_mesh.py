"""Rover 12 P2 saloon from inspected A-D photographs, live Blender 4.5 Stage A."""
from pathlib import Path
exec(compile((Path(__file__).parent/"rolls_royce_25_30_mesh.py").read_text(),
             "rolls_royce_25_30_mesh.py","exec"))
P="Rover12P2"
REF=OUT.parent/"references/rover-12-p2"
FRONT=-1.480
REAR=1.136
BODY=[(-.35,.54),(.10,.58),(.75,.595),(1.30,.585),(1.60,.545),(1.80,.50)]
CAB=[(-.25,1.075,.56),(-.10,1.58,.53),(.15,1.625,.545),
     (.60,1.636,.55),(1.10,1.636,.55),(1.45,1.59,.53),(1.81,1.04,.46)]

def side(y,z,s):
    h,w=interp(y,CAB)
    loww=min(.60,interp(y,BODY)[0]*.98)
    t=max(0,min(1,(z-1.025)/(h-1.025)))
    return (s*(loww*(1-t)+w*t),y,z)

def road_wheel(label,s,y):
    x=s*.635;z=.345;N=24
    tyre=bpy.data.materials[P+"Tyre"];steel=bpy.data.materials[P+"WheelSteel"]
    chrome=bpy.data.materials[P+"Brightwork"]
    rim("_Tyre"+label,x,y,z,[(-.060,.24),(-.060,.302),(-.035,.345),
                            (.035,.345),(.060,.302),(.060,.24)],tyre,N)
    p=Parts();p.rod((x-.064,y,z),(x+.064,y,z),.255,N)
    p.make("_Wheel"+label,steel)
    # Convex chrome cap, rather than a flat silver disc or wire wheel.
    profile=[(.061,.170),(.080,.156),(.101,.104),(.113,.040)]
    vs=[];fs=[]
    for dx,r in profile:
        vs.extend((x+s*dx,y+r*math.sin(i*2*math.pi/N),
                   z+r*math.cos(i*2*math.pi/N)) for i in range(N))
    apex=len(vs);vs.append((x+s*.116,y,z))
    fs.append(tuple(reversed(range(N))))
    for j in range(len(profile)-1):
        for i in range(N):
            fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    for i in range(N):fs.append(((len(profile)-1)*N+i,(len(profile)-1)*N+(i+1)%N,apex))
    mesh("_Hubcap"+label,vs,fs,chrome)

def build_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.04,.12,.06),.12)
    steel=mat("Steel",(.07,.075,.08),.2)
    bright=mat("Brightwork",(.67,.69,.70),.55)
    mat("Tyre",(.018,.018,.018));mat("WheelSteel",(.025,.027,.029),.15)
    rubber=mat("Rubber",(.055,.055,.05))
    glass=mat("Glass",(0.,0.,0.))
    glass.roughness=1.0
    if hasattr(glass,"specular_intensity"):glass.specular_intensity=0.0
    shader=next(node for node in glass.node_tree.nodes if node.type=='BSDF_PRINCIPLED')
    shader.inputs["Roughness"].default_value=1.0
    if shader.inputs.get("Specular IOR Level"):
        shader.inputs["Specular IOR Level"].default_value=0.0
    mat("LampLens",(.94,.94,.88))
    parts=[]
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Chassis"+hand,(s*.43,.04,.28),(.065,3.62,.09),steel,.012)
        parts.append("_Chassis"+hand)
        p=Parts()
        pts=[(s*.43,y,z) for y,z in ((-1.99,.26),(-1.77,.30),(-1.46,.34),(-1.04,.28))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.024,8)
        p.make("_ChassisFront"+hand,steel);parts.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.63,.40,.335),(.315,1.60,.05),rubber,.016)
        box("_BoardBrightEdge"+hand,(s*.778,.40,.350),(.016,1.56,.016),bright,.005)
    box("_Floor",(0,.72,.40),(1.00,2.24,.10),paint,.02);parts.append("_Floor")
    for label,y in (("Front",.05),("Rear",1.18)):
        box("_FloorSupport"+label,(0,y,.355),(1.00,.09,.10),steel,.008)
        parts.append("_FloorSupport"+label)
    # Compact bonnet, all body-coloured as in green primary A.
    vs=[];fs=[]
    for y,w,h in ((-1.40,.285,.985),(-.87,.34,1.005),(-.31,.425,1.045)):
        vs.extend([(-w,y,.49),(-w,y,h),(-w*.55,y,h+.018),
                   (0,y,h+.025),(w*.55,y,h+.018),(w,y,h),(w,y,.49)])
    for j in range(2):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(14+k for k in range(7))])
    mesh("_Bonnet",vs,fs,paint);parts.append("_Bonnet")
    vs=[];fs=[]
    for y,w in BODY:
        vs.extend([(-w*.80,y,.35),(-w*.94,y,.78),(-w,y,1.055),
                   (-w*.94,y,1.075),(w*.94,y,1.075),(w,y,1.055),
                   (w*.94,y,.78),(w*.80,y,.35)])
    for j in range(len(BODY)-1):
        for k in range(8):
            fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(BODY)-1)*8+k for k in range(8))])
    mesh("_LowerBody",vs,fs,paint);parts.append("_LowerBody")
    # D establishes the sloping rear luggage/spare panel.
    vs=[(-.47,1.67,.35),(.47,1.67,.35),(.47,1.67,1.075),(-.47,1.67,1.075),
        (-.47,2.01,.35),(.47,2.01,.35),(.47,1.82,1.075),(-.47,1.82,1.075)]
    mesh("_Boot",vs,[(0,3,2,1),(4,5,6,7),(0,1,5,4),
                     (1,2,6,5),(2,3,7,6),(3,0,4,7)],paint);parts.append("_Boot")
    # Unlike the preceding Rolls-Royce, roof and wings share the body paint.
    vs=[];fs=[]
    for y,h,w in CAB:
        loww=min(.60,interp(y,BODY)[0]*.98)
        vs.extend([(-loww,y,1.025),(-w,y,h),(-w*.5,y,h+.0075),
                   (0,y,h+.015),(w*.5,y,h+.0075),(w,y,h),(loww,y,1.025)])
    for j in range(len(CAB)-1):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple((len(CAB)-1)*7+k for k in range(7))])
    mesh("_UpperBody",vs,fs,paint);parts.append("_UpperBody")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.66,y,.345),(.66,y,.345),.030,10)
        p.make("_Axle"+label,steel);parts.append("_Axle"+label)
        for s,hand in ((1,"L"),(-1,"R")):road_wheel(label+hand,s,y)
    join("_Hull",parts)
    p=Parts()
    for s in (-1,1):
        for y in (.05,.95):p.rod((s*.43,y,.30),(s*.58,y,.335),.016,8)
    p.make("_BoardSupports",steel)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("P2 saloon core: wheelbase",REAR-FRONT,"m; roof 1.651 m; four domed hubcaps.")

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    border=[(-.87,-.235),(-.94,-.225),(-.94,-.128),(-.86,-.115),
            (.86,-.115),(.94,-.128),(.94,-.225),(.87,-.235)]
    fitted_panel("_Windscreen",[roof(y,u) for u,y in border],glass)
    panes=[
      ("Front",[(.0,1.13),(.0,1.49),(.06,1.54),(.55,1.55),
                 (.63,1.49),(.63,1.13),(.59,1.11),(.04,1.11)]),
      ("Rear",[(.72,1.11),(.72,1.55),(1.17,1.54),(1.30,1.48),
                (1.32,1.17),(1.28,1.11)]),
      ("Quarter",[(1.41,1.11),(1.41,1.49),(1.48,1.44),
                   (1.60,1.29),(1.69,1.16),(1.65,1.11)])]
    for s,hand in ((1,"L"),(-1,"R")):
        for label,points in panes:
            fitted_panel("_Glass"+label+hand,[side(y,z,s) for y,z in points],glass)
    # D supplies the rear view; keep the pane wholly on one roof-back section.
    pts=[roof(1.50,u) for u in (-.68,-.5,0,.5,.68)]
    pts += [roof(1.68,u) for u in (.68,.5,0,-.5,-.68)]
    fitted_panel("_RearWindow",pts,glass)
    tree=BVHTree.FromObject(bpy.data.objects[P+"_Hull"],bpy.context.evaluated_depsgraph_get())
    p=Parts();pts=[];mounts=[]
    for u,y in border:
        co,no,idx,d=tree.find_nearest(Vector(roof(y,u)))
        pts.append(co+no*.024);mounts.append((co-no*.005,co+no*.024))
    for a,b in zip(pts,pts[1:]+pts[:1]):p.rod(a,b,.008,8)
    for a,b in mounts:p.rod(a,b,.007,6)
    p.make("_WindscreenSurround",bpy.data.materials[P+"Brightwork"])
    print("Eight separate black panes, single rounded windscreen and photographed rear glass.")

def rover_wing(suffix,s,profile):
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
    for thickness in (0,-.022):
        for j,(y,z) in enumerate(profile):
            cross=[(.36,z-.085),(.46,z-.018),(.635,z),(.75,z-.03),
                   (.7875,z-.10),(.7875,max(.24,z-.22))]
            for k,(x,zz) in enumerate(cross):
                shift=0
                if j==0 and "Front" in suffix:shift=.035*abs(k-2)/3
                if j==len(profile)-1 and "Rear" in suffix:shift=-.025*abs(k-2)/3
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
    mesh(suffix,vs,fs,bpy.data.materials[P+"Paint"])

def spare_cover():
    paint=bpy.data.materials[P+"Paint"];bright=bpy.data.materials[P+"Brightwork"]
    normal=Vector((0,1,.19/.725)).normalized()
    up=Vector((0,-normal.z,normal.y));right=Vector((1,0,0))
    z=.69;y=2.01-(z-.35)*.19/.725
    centre=Vector((0,y,z));N=32
    profile=[(-.008,.300),(.016,.300),(.045,.275),(.066,.18),(.073,.08)]
    vs=[];fs=[]
    for d,r in profile:
        vs.extend(tuple(centre+normal*d+r*(right*math.cos(i*2*math.pi/N)+up*math.sin(i*2*math.pi/N)))
                  for i in range(N))
    apex=len(vs);vs.append(tuple(centre+normal*.075))
    fs.append(tuple(reversed(range(N))))
    for j in range(len(profile)-1):
        for i in range(N):
            fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    for i in range(N):fs.append(((len(profile)-1)*N+i,(len(profile)-1)*N+(i+1)%N,apex))
    mesh("_SpareCover",vs,fs,paint)
    p=Parts();p.rod(centre+normal*.072,centre+normal*.092,.022,12)
    p.make("_SpareCoverLock",bright)

def details():
    paint=bpy.data.materials[P+"Paint"];bright=bpy.data.materials[P+"Brightwork"]
    steel=bpy.data.materials[P+"Steel"];lens=bpy.data.materials[P+"LampLens"]
    front=[(-2.00,.36),(-1.91,.56),(-1.73,.81),(-1.52,.92),
           (-1.32,.91),(-1.10,.77),(-.80,.48),(-.36,.355)]
    rear=[(.50,.355),(.67,.58),(.89,.85),(1.12,.93),
          (1.34,.90),(1.54,.75),(1.72,.49),(1.85,.35)]
    for s,hand in ((1,"L"),(-1,"R")):
        rover_wing("_WingFront"+hand,s,front);rover_wing("_WingRear"+hand,s,rear)
    vs=[]
    for dz in (0,-.03):
        vs.extend([(-.46,-2.04,.345+dz),(.46,-2.04,.345+dz),
                   (.46,-1.37,.40+dz),(-.46,-1.37,.40+dz)])
    mesh("_FrontApron",vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),
                          (1,5,6,2),(2,6,7,3),(3,7,4,0)],paint)
    # Narrow Rover surround and paired grille openings, not a Rolls-Royce pediment.
    outline=[(-.265,.30),(-.28,.99),(-.24,1.055),(-.12,1.10),(0,1.12),
             (.12,1.10),(.24,1.055),(.28,.99),(.265,.30),(0,.285)]
    vs=[(x,y,z) for y in (-1.46,-1.36) for x,z in outline]
    fs=[tuple(reversed(range(10))),tuple(range(10,20))]
    fs += [(i,(i+1)%10,10+(i+1)%10,10+i) for i in range(10)]
    mesh("_GrilleSurround",vs,fs,bright)
    opening=[(.022,.345),(.235,.345),(.240,.985),(.205,1.040),
             (.12,1.075),(.060,1.060),(.022,1.005)]
    for s,hand in ((1,"L"),(-1,"R")):
        mesh("_GrilleCore"+hand,[(s*x,-1.469,z) for x,z in opening],
             [tuple(range(len(opening)))],steel)
    bars=[]
    for s,hand in ((1,"L"),(-1,"R")):
        for i,x in enumerate((.055,.105,.155,.205)):
            top=1.045 if i in (0,3) else 1.060
            name="_GrilleBar"+hand+str(i)
            box(name,(s*x,-1.472,(.35+top)/2),(.013,.025,top-.35),bright,.003)
            bars.append(name)
    join("_GrilleBars",bars)
    p=Parts();p.rod((0,-1.478,.33),(0,-1.478,1.008),.0105,8)
    for s in (-1,1):p.rod((0,-1.478,1.008),(s*.055,-1.478,1.075),.0105,8)
    for z in (.34,1.07):p.rod((0,-1.455,z),(0,-1.478,z),.010,8)
    p.make("_GrilleCentre",bright)
    p=Parts();p.rod((0,-1.40,1.105),(0,-1.40,1.145),.025,12)
    p.make("_Cap",bright)
    p=Parts();p.rod((-.47,-1.71,.66),(.47,-1.71,.66),.020,10)
    for s in (-1,1):
        p.rod((s*.38,-1.71,.30),(s*.38,-1.71,.86),.016,8)
        p.rod((s*.29,-1.71,.66),(s*.29,-1.78,.49),.012,8)
    p.make("_LampSupports",steel)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.38,-1.66,.86),(s*.38,-1.81,.86),.120,20)
        p.make("_Headlamp"+hand,bright)
        p=Parts();p.rod((s*.38,-1.811,.86),(s*.38,-1.819,.86),.104,20)
        p.make("_HeadlampLens"+hand,lens)
        p=Parts();p.rod((s*.29,-1.75,.49),(s*.29,-1.84,.49),.055,16)
        p.make("_AuxLamp"+hand,bright)
        p=Parts();p.rod((s*.29,-1.841,.49),(s*.29,-1.848,.49),.045,16)
        p.make("_AuxFace"+hand,steel if hand=="L" else lens)
    # Front bumper is clear in A-C; D also supplies the rear bumper.
    box("_BumperFront",(0,-2.035,.295),(1.46,.045,.065),bright,.018)
    box("_BumperRear",(0,2.035,.34),(1.40,.045,.055),bright,.016)
    p=Parts()
    for s in (-1,1):
        p.rod((s*.43,-1.83,.29),(s*.43,-2.02,.30),.020,8)
        p.rod((s*.43,1.70,.30),(s*.43,2.02,.34),.020,8)
    p.make("_BumperSupports",steel)
    spare_cover()
    print("Painted wings, narrow divided grille, paired lamps, bumpers and photographed rear spare cover.")

def camera(label):
    configs={
      "a":((-4.2,-6.0,2.65),(0,-.1,.79),35),
      "b":((5,-7,2.9),(0,-.1,.79),39),
      "c":((5.6,-7.2,2.8),(0,-.1,.79),40),
      "d":((8.0,5.6,2.1),(0,.30,.79),43)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(9*math.sin(a),-9*math.cos(a),3.3);target=(0,0,.79);lens=46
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
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"rover-12-p2.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"rover-12-p2.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
