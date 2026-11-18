"""Lexus UCF10 geometry from the six inspected photographs; live Blender 4.5."""
from pathlib import Path
exec(compile((Path(__file__).parent/"audi_a8_d3_mesh.py").read_text(),
             "audi_a8_d3_mesh.py","exec"))
P="LexusLS400"
REF=OUT.parent/"references/lexus-ls400"
BODY=[(-2.482,.866,.99),(-2.36,.89,1.005),(-2.08,.907,1.015),
      (-1.425,.915,1.02),(-.95,.902,.985),(0,.902,.97),
      (1.425,.915,.985),(1.85,.91,.985),(2.20,.89,.97),(2.482,.84,.94)]
CAB=[(-1.01,.985,.85),(-.78,1.16,.80),(-.28,1.35,.715),
     (.08,1.38,.72),(.60,1.385,.725),(.98,1.37,.73),
     (1.22,1.31,.745),(1.48,1.14,.79),(1.80,.985,.85)]

def roof(y,u):
    h,w=interp(y,CAB)
    return (u*w,y,h+.025*(1-abs(u)))

def side(y,z,s):
    h,w=interp(y,CAB)
    t=max(0,min(1,(z-.96)/(h-.96)))
    return (s*(.871*(1-t)+w*t),y,z)

def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.72,.73,.74),.2)
    glass=mat("Glass",(0.,0.,0.))
    tyre=mat("Tyre",(.018,.018,.018))
    trim=mat("Trim",(.023,.023,.023))
    chrome=mat("Chrome",(.68,.69,.70),.6)
    mat("Headlamp",(1.,1.,1.))
    mat("TailLamp",(.65,.012,.016))
    mat("Amber",(.95,.24,.012))
    mat("Plate",(.86,.86,.82))
    ys=sorted(set([r[0] for r in BODY]+
       [a+.365*math.cos(math.pi*i/22) for a in (-1.425,1.425) for i in range(23)]))
    vs=[];fs=[]
    for y in ys:
        w,h=interp(y,BODY)
        arch=.235
        for a in (-1.425,1.425):
            if abs(y-a)<.365:
                arch=max(arch,.3275+math.sqrt(.365**2-(y-a)**2))
        bottom=.18+.105*max(0,(abs(y)-2.03)/.452)
        ring=[(0,bottom),(.63,bottom),(.77,arch),(w-.015,arch),
              (w,.73),(w-.012,h-.025),(.59,h+.005),(0,h+.015),
              (-.59,h+.005),(-w+.012,h-.025),(-w,.73),
              (-w+.015,arch),(-.77,arch),(-.63,bottom)]
        vs.extend((x,y,z) for x,z in ring)
    for j in range(len(ys)-1):
        for k in range(14):
            fs.append((j*14+k,j*14+(k+1)%14,(j+1)*14+(k+1)%14,(j+1)*14+k))
    fs.extend([tuple(reversed(range(14))),tuple((len(ys)-1)*14+k for k in range(14))])
    start=len(vs)
    for y,h,w in CAB:
        vs.extend([(-.871,y,.955),(-w,y,h),(-w*.5,y,h+.0125),
                   (0,y,h+.025),(w*.5,y,h+.0125),(w,y,h),(.871,y,.955)])
    for j in range(len(CAB)-1):
        for k in range(7):
            fs.append(tuple(start+i for i in
                (j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k)))
    fs.extend([tuple(start+k for k in reversed(range(7))),
               tuple(start+(len(CAB)-1)*7+k for k in range(7))])
    mesh("_Hull",vs,fs,paint)
    bpy.context.view_layer.update()
    # Display-scaled side image: roof near y=25, lower glass near y=210,
    # upper glass near y=50, ground near y=630. Visible glass is ~26% of height;
    # the roof-to-lower-glass interval (including the roof/frame) is ~30%.
    panels=[
      ("Front",[(-.94,.985),(-.71,1.16),(-.23,1.319),
                 (.13,1.346),(.13,.985)]),
      ("Rear",[(.23,.985),(.23,1.347),(.78,1.342),(.98,1.302),
                (1.17,1.215),(1.27,1.12),(1.28,1.055),
                (1.245,1.01),(1.18,.988)])]
    for s,hand in ((1,"L"),(-1,"R")):
        for label,points in panels:
            fit_surface("_Glass"+label+hand,
                [(x+s*.015,y,z) for x,y,z in (side(y,z,s) for y,z in points)],glass)
    for name,y0,y1 in (("Windscreen",-.98,-.31),("RearScreen",1.04,1.735)):
        points=[roof(y0,u) for u in (-.93,-.5,0,.5,.93)]
        points += [roof(y,.93) for y,h,w in CAB if y0<y<y1]
        points += [roof(y1,u) for u in (.93,.5,0,-.5,-.93)]
        points += [roof(y,-.93) for y,h,w in reversed(CAB) if y0<y<y1]
        fit_surface("_"+name,[(x,y,z+.015) for x,y,z in points],glass)
    for a,label in ((-1.425,"Front"),(1.425,"Rear")):
        for s,hand in ((1,"L"),(-1,"R")):
            cx=s*.766
            profile=[(-.11,.205),(-.11,.28),(-.085,.318),(-.055,.3275),
                     (.055,.3275),(.085,.318),(.11,.28),(.11,.205)]
            vs=[];fs=[];N=24
            for dx,r in profile:
                vs.extend((cx+dx,a+r*math.sin(i*2*math.pi/N),
                           .3275+r*math.cos(i*2*math.pi/N)) for i in range(N))
            for j in range(8):
                for i in range(N):
                    fs.append((j*N+i,j*N+(i+1)%N,((j+1)%8)*N+(i+1)%N,((j+1)%8)*N+i))
            mesh("_Tyre"+label+hand,vs,fs,tyre)
            vs=[];fs=[]
            for dx in (s*.085,s*.114):
                vs.extend((cx+dx,a+.217*math.sin(i*2*math.pi/N),
                           .3275+.217*math.cos(i*2*math.pi/N)) for i in range(N))
            fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
            fs += [(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
            mesh("_Wheel"+label+hand,vs,fs,chrome)
            # Small outer apertures leave the broad solid LS400 hubcap centre.
            vs=[];fs=[]
            for i in range(12):
                base=len(vs)
                for r,t in ((.175,.10),(.207,.10),(.207,.35),(.175,.35)):
                    ang=i*math.pi/6+t
                    vs.append((cx+s*.1155,a+r*math.sin(ang),.3275+r*math.cos(ang)))
                fs.append(tuple(range(base,base+4)))
            mesh("_WheelVents"+label+hand,vs,fs,trim)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("UCF10 core; published longitudinal dimensions, side-photo vertical shape.")

def details():
    paint=bpy.data.materials[P+"Paint"];chrome=bpy.data.materials[P+"Chrome"]
    trim=bpy.data.materials[P+"Trim"];head=bpy.data.materials[P+"Headlamp"]
    red=bpy.data.materials[P+"TailLamp"];amber=bpy.data.materials[P+"Amber"]
    plate=bpy.data.materials[P+"Plate"]
    box("_FrontBumper",(0,-2.35,.48),(1.74,.258,.30),paint,.055)
    box("_RearBumper",(0,2.36,.455),(1.73,.28,.31),paint,.055)
    box("_GrilleFrame",(0,-2.477,.87),(.88,.024,.265),chrome,.012)
    box("_Grille",(0,-2.492,.87),(.83,.012,.22),trim,.008)
    bars=[]
    for i in range(5):
        box("_GrilleBar"+str(i),(0,-2.497,.786+i*.041),(.79,.006,.008),chrome)
        bars.append("_GrilleBar"+str(i))
    join_parts("_GrilleBars",bars)
    box("_LowerIntake",(0,-2.485,.445),(1.48,.020,.16),trim,.009)
    bars=[]
    for i in range(2):
        box("_IntakeBar"+str(i),(0,-2.494,.415+i*.06),(1.46,.012,.016),paint,.004)
        bars.append("_IntakeBar"+str(i))
    join_parts("_IntakeBars",bars)
    box("_FrontPlate",(0,-2.494,.59),(.45,.012,.12),plate,.006)
    box("_RearPlateWell",(0,2.488,.765),(.66,.012,.23),trim,.008)
    box("_RearPlate",(0,2.497,.765),(.46,.006,.135),plate,.006)
    for s,hand in ((1,"L"),(-1,"R")):
        box("_HeadlampSeal"+hand,(s*.651,-2.482,.858),(.385,.020,.235),trim,.009)
        box("_Headlamp"+hand,(s*.651,-2.491,.858),(.36,.014,.21),head,.006)
        box("_CornerLamp"+hand,(s*.626,-2.493,.625),(.405,.012,.068),amber,.008)
        box("_MirrorMount"+hand,(s*.894,-.79,1.02),(.10,.12,.09),trim,.02)
        box("_Mirror"+hand,(s*.971,-.80,1.09),(.215,.24,.12),paint,.035)
        for name,y in (("Front",.04),("Rear",.97)):
            box("_Handle"+name+hand,(s*.907,y,.87),(.034,.15,.052),chrome,.008)
        box("_RubbingStrip"+hand,(s*.908,.02,.565),(.026,2.12,.022),chrome,.005)
        # Wide rear red blocks wrap over the corners; dark centre surrounds the plate.
        vs=[];fs=[]
        for y in (2.10,2.20,2.482):
            w,h=interp(y,BODY)
            vs.extend([(s*(w+.007),y,.665),(s*(w-.007),y,.89)])
        fs.extend([(0,1,3,2),(2,3,5,4)])
        vs.extend([(s*.35,2.495,.665),(s*.35,2.495,.885)])
        fs.append((4,5,7,6))
        mesh("_TailLamp"+hand,vs,fs,red)
        box("_RearAmber"+hand,(s*.726,2.495,.777),(.24,.008,.065),amber,.005)
        # Short exhaust tip: closed outer cylinder with a dark visible end.
        vs=[];fs=[];N=12
        for y,r in ((2.34,.041),(2.465,.041)):
            vs.extend((s*.59+r*math.cos(i*2*math.pi/N),y,
                       .265+r*math.sin(i*2*math.pi/N)) for i in range(N))
        fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
        fs += [(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
        mesh("_Exhaust"+hand,vs,fs,chrome)
    print("Upper grille, rectangular lamps, amber bumper lamps and broad rear lamps built.")

def camera(label):
    configs={
      "a":((10,6,2.10),(0,0,.705),48),
      "b":((6.5,9,3.35),(0,0,.705),48),
      "c":((1.1,7.5,1.17),(0,.5,.76),48),
      "d":((7,-9,3.5),(0,0,.705),48),
      "front-quarter":((10,-8,2.0),(0,0,.705),48),
      "side-profile":((12,-2.2,1.55),(0,0,.705),48)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(10*math.sin(a),-10*math.cos(a),2.7);target=(0,0,.705);lens=48
    else:eye,target,lens=configs[label]
    o=bpy.data.objects.get("ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("ComparisonCamera",bpy.data.cameras.new("ComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP';o.data.lens=lens
    bpy.context.scene.camera=o

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"lexus-ls400.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"lexus-ls400.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
