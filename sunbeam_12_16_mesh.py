"""Sunbeam LM-7339 open tourer, photographic Stage A; dimensions are estimates."""
from pathlib import Path
exec(compile((Path(__file__).parent/"wolseley_16_20_mesh.py").read_text(),"wolseley_16_20_mesh.py","exec"))
P="Sunbeam1216"
REF=OUT.parent/"references/sunbeam-12-16"
FRONT=-1.448
REAR=1.448

def wheel(label,x,y,z,sign=1):
    tyre=bpy.data.materials[P+"Tyre"];wood=bpy.data.materials[P+"WheelWood"]
    bright=bpy.data.materials[P+"Brightwork"]
    rim("_Tyre"+label,x,y,z,[(-.060,.325),(-.060,.385),(-.035,.435),(.035,.435),(.060,.385),(.060,.325)],tyre)
    rim("_Rim"+label,x,y,z,[(-.046,.305),(-.046,.335),(.046,.335),(.046,.305)],wood)
    p=Parts();p.rod((x-.075,y,z),(x+.075,y,z),.085,12);p.make("_Hub"+label,wood)
    p=Parts();p.rod((x+sign*.070,y,z),(x+sign*.100,y,z),.056,12);p.make("_Cap"+label,bright)
    p=Parts()
    for i in range(12):
        a=i*math.pi/6
        # Wooden spokes broaden at the hub; rectangular tapered section.
        radial=Vector((0,math.sin(a),math.cos(a)))
        tangent=Vector((0,math.cos(a),-math.sin(a)))
        c=Vector((x,y,z));v=[]
        for r,w in ((.072,.030),(.315,.018)):
            for dx,t in ((-.022,-1),(.022,-1),(.022,1),(-.022,1)):
                v.append(tuple(c+radial*r+tangent*w*t+Vector((dx,0,0))))
        j=len(p.v);p.v.extend(v)
        p.f.extend(tuple(j+k for k in face) for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    p.make("_WoodSpokes"+label,wood)
    join("_Wheel"+label,["_Rim"+label,"_Hub"+label,"_Cap"+label,"_WoodSpokes"+label])

def longitudinal(suffix,stations,base,material):
    vs=[];fs=[];N=11
    for y,w,h in stations:
        vs.append((-w,y,base))
        for i in range(9):
            a=math.pi-i*math.pi/8
            vs.append((w*math.cos(a),y,h-.105+.105*math.sin(a)))
        vs.append((w,y,base))
    for j in range(len(stations)-1):
        for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple((len(stations)-1)*N+k for k in range(N))])
    return mesh(suffix,vs,fs,material)

def rounded_radiator(suffix,w,h,yfront,yback,material,r):
    outline=[]
    for cx,cz,start in ((w-r,.79+h-r,0),(-w+r,.79+h-r,90),(-w+r,.79-h+r,180),(w-r,.79-h+r,270)):
        for i in range(5):
            a=math.radians(start+i*22.5)
            outline.append((cx+r*math.cos(a),cz+r*math.sin(a)))
    N=len(outline)
    vs=[(x,y,z) for y in (yfront,yback) for x,z in outline]
    fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
    fs.extend((i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N))
    return mesh(suffix,vs,fs,material)

def build():
    # Use a fresh scene; leave the previously saved car scene intact.
    sc=bpy.data.scenes.new("Sunbeam1216 Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("Sunbeam1216World")
    paint=mat("Paint",(.36,.37,.38),.15)
    bright=mat("Brightwork",(.72,.70,.60),.65)
    steel=mat("Steel",(.07,.075,.065),.1)
    wood=mat("WheelWood",(.40,.38,.22))
    framewood=mat("FrameWood",(.19,.065,.025))
    leather=mat("Leather",(.025,.065,.045))
    canvas=mat("Canvas",(.69,.60,.44));mat("Tyre",(.018,.018,.018))
    lens=mat("LampLens",(.88,.88,.80))
    glass=mat("Glass",(0.,0.,0.))
    for m in (canvas,glass):
        m.roughness=1.
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs["Roughness"].default_value=1.
        b.inputs["Specular IOR Level"].default_value=0.
    names=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_Chassis"+h,(s*.43,-.04,.33),(.075,3.88,.10),steel,.015);names.append("_Chassis"+h)
        box("_Board"+h,(s*.66,.24,.355),(.33,2.35,.055),paint,.012)
        box("_BoardEdge"+h,(s*.817,.24,.38),(.016,2.35,.018),bright,.004)
        box("_Toolbox"+h,(s*.68,-.59,.49),(.28,.48,.23),paint,.018)
    box("_Floor",(0,.65,.58),(1.13,2.42,.10),steel,.02);names.append("_Floor")
    longitudinal("_Bonnet",[(-1.61,.35,1.105),(-1.0,.38,1.13),(-.43,.415,1.16)],.57,paint);names.append("_Bonnet")
    longitudinal("_Scuttle",[(-.44,.42,1.16),(-.23,.53,1.29),(-.08,.57,1.30)],.58,paint);names.append("_Scuttle")
    # Open tub: high continuous side rails; curved lower rear body seen in D.
    stations=[(-.08,.57,.59,1.22),(.45,.60,.56,1.20),(1.15,.61,.55,1.22),(1.60,.59,.61,1.25),(1.82,.54,.71,1.27)]
    vs=[];fs=[]
    for y,w,b,h in stations:
        vs.extend([(-w+.08,y,b),(-w,y,b+.12),(-w,y,h),(-w+.045,y,h),(-w+.045,y,b+.16),
                   (w-.045,y,b+.16),(w-.045,y,h),(w,y,h),(w,y,b+.12),(w-.08,y,b)])
    for j in range(len(stations)-1):
        for k in range(10):fs.append((j*10+k,j*10+(k+1)%10,(j+1)*10+(k+1)%10,(j+1)*10+k))
    fs.extend([tuple(reversed(range(10))),tuple(40+k for k in range(10))])
    mesh("_Tub",vs,fs,paint);names.append("_Tub")
    box("_Tail",(0,1.78,.98),(1.06,.14,.55),paint,.065);names.append("_Tail")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.72,y,.435),(.72,y,.435),.034);p.make("_Axle"+label,steel);names.append("_Axle"+label)
        for s,h in ((1,"L"),(-1,"R")):wheel(label+h,s*.69,y,.435,s)
    join("_Hull",names)
    for label,y in (("Front",.32),("Rear",1.24)):
        box("_Seat"+label,(0,y,.88),(1.08,.50,.15),leather,.055)
        box("_SeatBack"+label,(0,y+.24,1.105),(1.10,.13,.39),leather,.05)
    # Two spares on one side, clearly visible together in A and C.
    box("_SpareMount",(-.66,-.02,.74),(.25,.12,.10),steel,.01)
    for i,x in enumerate((-.655,-.785)):wheel("Spare"+str(i+1),x,-.02,.80,-1)
    # Canvas folds around the upper tail; no raised roof.
    for i in range(3):
        box("_HoodFold"+str(i),(0,1.67+i*.07,1.29+i*.055),(1.22,.40,.07),canvas,.03)
    p=Parts()
    for s in (-1,1):
        for z in (1.17,1.25,1.33):p.rod((s*.61,1.05,z),(s*.61,1.85,z+.035),.014)
    p.make("_HoodBows",framewood)
    front=[(-1.97,.72),(-1.87,.85),(-1.68,.965),(-1.45,.985),(-1.22,.93),(-1.03,.71),(-.89,.385)]
    rear=[(.82,.385),(1.00,.69),(1.22,.96),(1.45,.985),(1.66,.91),(1.85,.65),(1.96,.43)]
    for s,h in ((1,"L"),(-1,"R")):
        swept_wing("_WingFront"+h,s,front);swept_wing("_WingRear"+h,s,rear)
    # Rounded rectangular radiator, unlike the previous Wolseley's pointed shell.
    rounded_radiator("_RadiatorShell",.385,.36,-1.715,-1.595,bright,.135)
    rounded_radiator("_RadiatorCore",.3375,.3075,-1.727,-1.715,steel,.115)
    p=Parts();p.rod((0,-1.65,1.14),(0,-1.65,1.235),.027,12);p.make("_RadiatorCap",bright)
    p=Parts()
    for s in (-1,1):p.rod((s*.46,-1.80,.36),(s*.49,-1.80,.71),.018)
    p.rod((-.52,-1.80,.58),(.52,-1.80,.58),.016)
    p.make("_LampSupports",steel)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.50,-1.77,.735),(s*.50,-1.94,.735),.145,24);p.make("_Headlamp"+h,bright)
        p=Parts();p.rod((s*.50,-1.941,.735),(s*.50,-1.950,.735),.126,24);p.make("_HeadlampLens"+h,lens)
        p=Parts();p.rod((s*.60,-.20,1.205),(s*.60,-.31,1.205),.060,16)
        p.rod((s*.55,-.13,1.14),(s*.60,-.24,1.205),.012);p.make("_Sidelamp"+h,bright)
        p=Parts();p.rod((s*.60,-.311,1.205),(s*.60,-.318,1.205),.048,16);p.make("_SidelampLens"+h,lens)
    box("_ScreenSill",(0,-.075,1.285),(1.15,.045,.08),framewood,.009)
    # Single windscreen at 15 mm outside the forward frame surface.
    p=Parts()
    for x in (-.575,.575):p.rod((x,-.075,1.30),(x,-.045,1.695),.012,8)
    p.rod((-.575,-.045,1.695),(.575,-.045,1.695),.012,8)
    p.rod((-.575,-.075,1.30),(.575,-.075,1.30),.012,8)
    p.make("_ScreenFrame",bright)
    normal=Vector((0,-1,.030/.395)).normalized()
    pts=[tuple(Vector((x,-.075+(z-1.30)*.030/.395,z))+normal*.027) for x,z in [(-.558,1.32),(.558,1.32),(.558,1.679),(-.558,1.679)]]
    mesh("_Windscreen",pts,[(0,1,2,3)],glass)
    p=Parts()
    for x in (-.46,.46):
        p.rod((x,1.78,.51),(x,1.97,.53),.015)
        p.rod((x,1.97,.53),(x,1.97,.94),.015)
    for z in (.57,.69,.81,.93):p.rod((-.46,1.97,z),(.46,1.97,z),.014)
    p.make("_LuggageRack",steel)
    p=Parts()
    for s in (-1,1):
        pts=[(s*.605,y,z) for y,z in [(.64,1.205),(.64,.73),(.59,.64),(.38,.61)]]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.004,6)
    p.make("_DoorJoints",steel)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("BUILD",len(sc.objects),"meshes; wheelbase",REAR-FRONT)

def camera(label):
    configs={"a":((-.45,-6.6,2.35),(0,-.15,.85),48),
             "b":((-8.0,-3.5,3.1),(0,0,.85),48),
             "c":((-3.8,-6.2,3.05),(0,-.1,.85),43),
             "d":((3.7,6.3,2.7),(0,.1,.85),45)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(8*math.sin(a),-8*math.cos(a),3.1);target=(0,0,.85);lens=44
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("SunbeamComparisonCamera")
    if not o:
        o=bpy.data.objects.new("SunbeamComparisonCamera",bpy.data.cameras.new("SunbeamComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"sunbeam-12-16.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"sunbeam-12-16.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
