"""Cranmore landaulette: side-photo proportions, open-sided driver under canopy."""
from pathlib import Path
exec(compile((Path(__file__).parent/"daimler_fifteen_mesh.py").read_text(),"daimler_fifteen_mesh.py","exec"))
P="DaimlerTE30"
REF=OUT.parent/"references/daimler-te30"
FRONT=-1.7145
REAR=1.7145
GLASS_CHECKS={}
base_wheel=wheel

def te_wheel(label,x,y,z,sign):
    base_wheel(label,x,y,z,sign)
    f=.42/.39
    for suffix in ("_Tyre","_Wheel"):
        o=bpy.data.objects[P+suffix+label]
        for v in o.data.vertices:
            v.co.y=y+(v.co.y-y)*f;v.co.z=z+(v.co.z-z)*f

def upper_x(z):
    return .68+.05*(z-1.23)/.83

def glazing():
    for s,h in ((1,"L"),(-1,"R")):
        for label,a,b in (("Door",.60,1.10),("Quarter",1.18,1.70)):
            yz=[(a,1.29),(b,1.29),(b,1.98),(a,1.98)]
            panel("_Glass"+label+h,[(s*upper_x(z),y,z) for y,z in yz],(s,0,-.05/.83))
    panel("_GlassRear",[(x,2.20+.04*(z-1.23)/.83,z) for x,z in
                         [(-.245,1.58),(.245,1.58),(.245,1.85),(-.245,1.85)]],(0,1,-.04/.83))
    panel("_GlassPartition",[(x,.52,z) for x,z in
                             [(-.60,1.29),(.60,1.29),(.60,1.97),(-.60,1.97)]],(0,-1,0))
    glass=bpy.data.materials[P+"Glass"]
    for label,a,b in (("Lower",1.215,1.555),("Upper",1.59,1.985)):
        # Frame radius .014 m; panel is .015 m beyond its forward tangent plane.
        mesh("_GlassDriver"+label,[(x,-.539,z) for x,z in
                                   [(-.635,a),(.635,a),(.635,b),(-.635,b)]],[(0,1,2,3)],glass)

def wing(suffix,s,profile):
    rings=[]
    for y,z in profile:
        rings.append([(s*x,y,z+dz) for x,dz in
                     ((.56,-.015),(.60,0),(.72,.012),(.84,0),(.875,-.020),
                      (.875,-.040),(.84,-.020),(.72,-.008),(.60,-.020),(.56,-.035))])
    return loft(suffix,rings,bpy.data.materials[P+"WingBlack"])

def build():
    sc=bpy.data.scenes.new("DaimlerTE30 Stage A");bpy.context.window.scene=sc
    sc.world=bpy.data.worlds.new("DaimlerTE30World")
    paint=mat("Paint",(.04,.12,.06),.15)
    black=mat("WingBlack",(.018,.021,.025),.18)
    canvas=mat("LandauCanvas",(.025,.025,.023))
    wood=mat("CanopyWood",(.15,.060,.022))
    steel=mat("Steel",(.065,.070,.070),.15)
    bright=mat("Brightwork",(.75,.76,.72),.65)
    mat("WheelMetal",(.65,.43,.10),.25);mat("Tyre",(.018,.018,.018))
    leather=mat("Leather",(.025,.025,.022));tread=mat("BoardTread",(.06,.055,.045))
    lens=mat("LampLens",(.90,.90,.80));red=mat("TailLens",(.36,.012,.007))
    glass=mat("Glass",(0.,0.,0.))
    for m in (glass,canvas,tread):
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs["Roughness"].default_value=1.;b.inputs["Specular IOR Level"].default_value=0.
    names=[]
    for s,h in ((1,"L"),(-1,"R")):
        box("_Chassis"+h,(s*.47,.05,.34),(.08,4.40,.12),steel,.012);names.append("_Chassis"+h)
        p=Parts()
        pts=[(s*.47,y,z) for y,z in ((-2.29,.27),(-2.08,.34),(-1.71,.42),(-1.30,.35))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.027)
        p.make("_ChassisTip"+h,steel);names.append("_ChassisTip"+h)
        box("_Board"+h,(s*.70,.37,.38),(.35,2.83,.055),black,.012)
        box("_BoardTread"+h,(s*.70,.37,.418),(.31,2.78,.02),tread,.006)
    # Long low bonnet and higher driver scuttle, measured against A's wheelbase.
    rings=[]
    for y,w,h in ((-2.10,.365,1.10),(-1.39,.39,1.125),(-.73,.43,1.15)):
        rings.append([(-w,y,.55),(-w,y,h-.065),(-w*.60,y,h-.008),(0,y,h+.015),
                      (w*.60,y,h-.008),(w,y,h-.065),(w,y,.55)])
    loft("_Bonnet",rings,paint);names.append("_Bonnet")
    box("_Scuttle",(0,-.64,.89),(1.20,.23,.58),paint,.05);names.append("_Scuttle")
    box("_DriverFloor",(0,.02,.62),(1.17,1.25,.11),steel,.02);names.append("_DriverFloor")
    for s,h in ((1,"L"),(-1,"R")):
        # No upper side wall or side glass in the driver's compartment.
        box("_DriverSide"+h,(s*.605,.01,.88),(.065,1.12,.55),paint,.035);names.append("_DriverSide"+h)
    rings=[]
    for y,w,bz,tz in ((.50,.64,.55,1.23),(1.20,.68,.54,1.23),(1.78,.67,.63,1.23),(2.10,.60,.80,1.23),(2.20,.53,.90,1.23)):
        rings.append([(-w+.06,y,bz),(-w,y,bz+.12),(-w,y,tz),(w,y,tz),(w,y,bz+.12),(w-.06,y,bz)])
    loft("_RearLower",rings,paint);names.append("_RearLower")
    # Raised rear compartment; slight outward flare of the upper body.
    rings=[]
    for y in (.52,1.75,2.20):
        yt=y+.04 if y==2.20 else y
        rings.append([(-.68,y,1.23),(-.73,yt,2.06),(.73,yt,2.06),(.68,y,1.23)])
    o=loft("_RearUpper",rings,paint)
    o.data.materials.append(canvas)
    for p in o.data.polygons:
        if p.center.y>1.76:p.material_index=1
    names.append("_RearUpper")
    # Rear canvas covering is distinct, while flat side window surfaces remain intact.
    box("_RearCanvas",(0,2.211,1.66),(1.44,.025,.82),canvas,.012)
    # Sloping rear plane will replace the flat canvas back below, for exact glazing support.
    o=bpy.data.objects[P+"_RearCanvas"];bpy.data.objects.remove(o,do_unlink=True)
    verts=[(x,2.20+.04*(z-1.23)/.87,z) for x,z in [(-.68,1.23),(.68,1.23),(.73,2.06),(-.73,2.06)]]
    mesh("_RearCanvas",verts,[(0,1,2,3)],canvas);names.append("_RearCanvas")
    # Continuous thin canopy over the open driver and enclosed rear, with a rising rear roof.
    rings=[]
    for y,h in ((-.92,2.015),(-.84,2.035),(.52,2.075),(1.75,2.090),(2.25,2.100)):
        rings.append([(-.76,y,h-.045),(-.775,y,h-.020),(-.70,y,h-.005),(0,y,h),
                      (.70,y,h-.005),(.775,y,h-.020),(.76,y,h-.045)])
    roofobj=loft("_Canopy",rings,canvas);roofobj.data.materials.append(wood)
    for p in roofobj.data.polygons:
        if p.normal.z<-.5:p.material_index=1
    names.append("_Canopy")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.75,y,.42),(.75,y,.42),.034);p.make("_Axle"+label,steel);names.append("_Axle"+label)
        for s,h in ((1,"L"),(-1,"R")):te_wheel(label+h,s*.72,y,.42,s)
    join("_Hull",names)
    # Canopy posts and the driver's upright, horizontally divided windscreen.
    p=Parts()
    for s in (-1,1):p.rod((s*.66,-.51,1.16),(s*.66,-.51,2.00),.014)
    for z in (1.19,1.5725,2.005):p.rod((-.66,-.51,z),(.66,-.51,z),.014)
    p.make("_DriverScreenFrame",black)
    glazing()
    box("_DriverSeat",(0,.19,.87),(1.11,.54,.16),leather,.05)
    box("_DriverSeatBack",(0,.43,1.10),(1.13,.13,.40),leather,.05)
    # Single side spare visible in D.
    box("_SpareMount",(-.66,-.57,.69),(.24,.12,.10),steel,.01)
    te_wheel("Spare",-.77,-.57,.72,-1)
    front=[(-2.30,.77),(-2.17,.86),(-1.96,.945),(-1.72,.97),(-1.49,.91),(-1.25,.72),(-1.06,.44),(-.91,.42)]
    rearprofile=[(1.04,.43),(1.20,.72),(1.43,.99),(1.68,1.055),(1.92,.99),(2.16,.74),(2.35,.53)]
    for s,h in ((1,"L"),(-1,"R")):
        wing("_WingFront"+h,s,front);wing("_WingRear"+h,s,rearprofile)
    # Broad early Daimler radiator: fluted curved top and one dark opening.
    outline=[(-.39,.43),(-.42,.48),(-.42,1.025),(-.37,1.13),(-.23,1.185),(0,1.205),
             (.23,1.185),(.37,1.13),(.42,1.025),(.42,.48),(.39,.43)]
    def prism(suffix,pts,y0,y1,m):
        N=len(pts);v=[(x,y,z) for y in (y0,y1) for x,z in pts]
        fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
        fs.extend((i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N))
        return mesh(suffix,v,fs,m)
    prism("_RadiatorShell",outline,-2.155,-2.045,bright)
    prism("_RadiatorCore",[(-.365,.47),(.365,.47),(.365,1.025),(.33,1.055),(-.33,1.055),(-.365,1.025)],-2.164,-2.156,steel)
    p=Parts()
    for i in range(-11,12):
        x=i*.033;z=1.20-.43*x*x
        p.rod((x,-2.16,1.055),(x,-2.155,z-.005),.006,6)
    p.make("_RadiatorFlutes",bright)
    p=Parts();p.rod((0,-2.10,1.20),(0,-2.10,1.28),.030,12);p.make("_RadiatorCap",steel)
    p=Parts();p.rod((-.61,-2.19,.66),(.61,-2.19,.66),.022)
    for s in (-1,1):p.rod((s*.53,-2.19,.36),(s*.53,-2.19,.77),.018)
    p.make("_LampSupports",steel)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.54,-2.10,.82),(s*.54,-2.29,.82),.155,24);p.make("_Headlamp"+h,bright)
        p=Parts();p.rod((s*.54,-2.291,.82),(s*.54,-2.30,.82),.136,24);p.make("_HeadlampLens"+h,lens)
        p=Parts();p.rod((s*.69,-.47,1.33),(s*.69,-.60,1.33),.063,16)
        p.rod((s*.61,-.54,1.18),(s*.69,-.52,1.33),.011);p.make("_Sidelamp"+h,bright)
        p=Parts();p.rod((s*.69,-.601,1.33),(s*.69,-.608,1.33),.050,16);p.make("_SidelampLens"+h,lens)
    # Visible transverse rear fuel tank and modest rear lamps.
    p=Parts();p.rod((-.53,2.26,.34),(.53,2.26,.34),.13,24);p.make("_RearTank",black)
    p=Parts()
    for s in (-1,1):
        p.rod((s*.47,1.85,.29),(s*.47,2.40,.29),.020)
        p.rod((s*.55,2.38,.27),(s*.55,2.38,.47),.014)
    p.make("_RearSupports",steel)
    for s,h in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.55,2.38,.45),(s*.55,2.42,.45),.035,16);p.make("_TailLamp"+h,red)
    # Restrained waist moulding and handles communicate the two-part coachwork.
    p=Parts()
    for s in (-1,1):
        p.rod((s*.689,.55,1.22),(s*.689,2.19,1.22),.008)
        for y,z in ((.02,1.00),(.60,1.20)):
            p.rod((s*.69,y,z),(s*.69,y+.09,z),.009)
    p.make("_CoachworkTrim",bright)
    sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
    print("All dimensions estimated; wheelbase",REAR-FRONT,"open-sided driver beneath canopy")

def camera(label):
    configs={"a":((13,-.6,2.00),(0,.05,1.05),65),
             "b":((2.3,-7.4,2.6),(0,-.10,1.05),41),
             "c":((.20,7.5,2.2),(0,.25,1.05),43),
             "d":((-4.0,6.8,3.0),(0,.25,1.05),43)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4;eye=(9*math.sin(a),-9*math.cos(a),3.25);target=(0,.05,1.05);lens=43
    else:eye,target,lens=configs[label]
    o=bpy.context.scene.objects.get("TE30ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("TE30ComparisonCamera",bpy.data.cameras.new("TE30ComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.lens=lens;bpy.context.scene.camera=o

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"daimler-te30.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"daimler-te30.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres restored")
