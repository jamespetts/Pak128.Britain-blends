"""Phantom II formal saloon from inspected C/D photographs; live Blender 4.5."""
from pathlib import Path
exec(compile((Path(__file__).parent/"vauxhall_30_98_mesh.py").read_text(),
             "vauxhall_30_98_mesh.py","exec"))
import bmesh
from mathutils.bvhtree import BVHTree
P="RollsRoycePhantomII"
REF=OUT.parent/"references/rolls-royce-phantom-ii"
FRONT=-1.800
REAR=1.883
BODY=[(-.33,.64),(.10,.675),(.85,.69),(1.70,.69),(2.25,.645),(2.65,.54)]
CAB=[(-.18,1.24,.64),(-.10,1.69,.61),(.15,1.72,.62),
     (.70,1.735,.625),(1.60,1.735,.625),(2.10,1.70,.61),
     (2.40,1.54,.59),(2.58,1.19,.55)]

def roof(y,u):
    h,w=interp(y,CAB)
    return (u*w,y,h+.015*(1-abs(u)))

def side(y,z,s):
    h,w=interp(y,CAB)
    loww=min(.677,interp(y,BODY)[0]*.98)
    t=max(0,min(1,(z-1.17)/(h-1.17)))
    return (s*(loww*(1-t)+w*t),y,z)

def fitted_panel(suffix,points,material):
    tree=BVHTree.FromObject(bpy.data.objects[P+"_Hull"],bpy.context.evaluated_depsgraph_get())
    bm=bmesh.new()
    verts=[bm.verts.new(p) for p in points]
    centre=bm.verts.new(sum((Vector(p) for p in points),Vector())/len(points))
    for i in range(len(verts)):bm.faces.new((centre,verts[i],verts[(i+1)%len(verts)]))
    for step in range(4):
        edges=[e for e in bm.edges if e.calc_length()>.11]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    for v in bm.verts:
        co,no,idx,d=tree.find_nearest(v.co)
        v.co=co+no*.015
    bm.normal_update()
    for f in bm.faces:
        co,no,idx,d=tree.find_nearest(f.calc_center_median())
        if f.normal.dot(no)<0:f.normal_flip()
    bm.verts.ensure_lookup_table()
    ids={v:i for i,v in enumerate(bm.verts)}
    o=mesh(suffix,[tuple(v.co) for v in bm.verts],
           [tuple(ids[v] for v in f.verts) for f in bm.faces],material)
    bm.free()
    # Keep open glazing faces outward even though they have no enclosing volume.
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
    for f in bm.faces:
        co,no,idx,d=tree.find_nearest(f.calc_center_median())
        if f.normal.dot(no)<0:f.normal_flip()
    bm.to_mesh(o.data);bm.free();o.data.update()

def build_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.36,.37,.38),.15)
    black=mat("BlackCoachwork",(.020,.020,.020),.12)
    steel=mat("Steel",(.07,.075,.08),.2)
    bright=mat("Brightwork",(.68,.70,.71),.6)
    mat("Tyre",(.018,.018,.018))
    mat("WheelMetal",(.055,.060,.065),.25)
    mat("Glass",(0.,0.,0.))
    mat("LampLens",(.93,.93,.87))
    parts=[]
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Chassis"+hand,(s*.49,.25,.38),(.075,4.80,.10),steel,.015)
        parts.append("_Chassis"+hand)
        p=Parts()
        for a,b in zip([(-2.55,.32),(-2.30,.38),(-1.80,.43)],
                       [(-2.30,.38),(-1.80,.43),(-1.30,.38)]):
            p.rod((s*.49,a[0],a[1]),(s*.49,b[0],b[1]),.028,8)
        p.make("_ChassisFront"+hand,steel);parts.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.72,.66,.43),(.36,2.22,.05),black,.018)
    box("_Floor",(0,1.11,.53),(1.15,2.92,.12),paint,.025);parts.append("_Floor")
    for label,y in (("Front",.10),("Rear",1.70)):
        box("_FloorSupport"+label,(0,y,.455),(1.15,.10,.12),steel,.01)
        parts.append("_FloorSupport"+label)
    # Very long painted bonnet, with the shallow centre crown visible in C/D.
    vs=[];fs=[]
    for y,w,h in ((-1.92,.35,1.13),(-1.08,.405,1.16),(-.28,.49,1.20)):
        vs.extend([(-w,y,.57),(-w,y,h),(-w*.55,y,h+.018),
                   (0,y,h+.026),(w*.55,y,h+.018),(w,y,h),(w,y,.57)])
    for j in range(2):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(14+k for k in range(7))])
    mesh("_Bonnet",vs,fs,paint);parts.append("_Bonnet")
    # Lower coach body; no invented separate boot or external luggage.
    vs=[];fs=[]
    for y,w in BODY:
        vs.extend([(-w*.80,y,.47),(-w*.94,y,.88),(-w,y,1.20),
                   (-w*.94,y,1.22),(w*.94,y,1.22),(w,y,1.20),
                   (w*.94,y,.88),(w*.80,y,.47)])
    for j in range(len(BODY)-1):
        for k in range(8):
            fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(BODY)-1)*8+k for k in range(8))])
    mesh("_LowerBody",vs,fs,paint);parts.append("_LowerBody")
    # Formal black upper body and gently crowned roof. Maximum Z is 1.750 m.
    vs=[];fs=[]
    for y,h,w in CAB:
        loww=min(.677,interp(y,BODY)[0]*.98)
        vs.extend([(-loww,y,1.17),(-w,y,h),(-w*.5,y,h+.0075),
                   (0,y,h+.015),(w*.5,y,h+.0075),(w,y,h),(loww,y,1.17)])
    for j in range(len(CAB)-1):
        for k in range(7):
            fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple((len(CAB)-1)*7+k for k in range(7))])
    mesh("_UpperBody",vs,fs,black);parts.append("_UpperBody")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.73,y,.425),(.73,y,.425),.035,10)
        p.make("_Axle"+label,steel);parts.append("_Axle"+label)
        for s,hand in ((1,"L"),(-1,"R")):
            vauxhall_wheel(label+hand,s*.73,y,.425,.425)
    join("_Hull",parts)
    # C clearly shows a side-mounted spare on the photographed right-hand side.
    box("_SpareMount",(-.65,-.08,.83),(.25,.12,.10),steel,.012)
    vauxhall_wheel("Spare",-.735,-.08,.83,.40)
    p=Parts()
    for s in (-1,1):
        for y in (.10,1.40):
            p.rod((s*.49,y,.40),(s*.67,y,.43),.018,8)
    p.make("_BoardSupports",steel)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Formal closed saloon core. Short-chassis wheelbase",REAR-FRONT,"m; roof height 1.750 m.")

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    for label,u0,u1 in (("L",.035,.93),("R",-.93,-.035)):
        points=[roof(-.174,u0),roof(-.174,u1),roof(-.105,u1),roof(-.105,u0)]
        fitted_panel("_Windscreen"+label,points,glass)
    panes=[
      ("Front",[(.035,1.255),(.035,1.645),(.28,1.668),(1.03,1.668),(1.03,1.255)]),
      ("Rear",[(1.15,1.255),(1.15,1.668),(1.60,1.665),(1.94,1.625),(1.94,1.255)]),
      ("Quarter",[(2.035,1.255),(2.035,1.60),(2.15,1.57),
                   (2.30,1.48),(2.30,1.255)])]
    for s,hand in ((1,"L"),(-1,"R")):
        for label,points in panes:
            fitted_panel("_Glass"+label+hand,[side(y,z,s) for y,z in points],glass)
    # Unphotographed rear: a plain single pane fitted to the rounded back.
    # Keep this estimated pane on one back-panel section, not across its crease.
    points=[roof(2.425,u) for u in (-.70,-.5,0,.5,.70)]
    points += [roof(2.535,u) for u in (.70,.5,0,-.5,-.70)]
    fitted_panel("_RearWindow",points,glass)
    # Bright centre divider makes the split visible at sprite scale.
    normal=Vector((0,-.45,.08)).normalized()
    a=Vector(roof(-.174,0));b=Vector(roof(-.105,0))
    p=Parts();p.rod(a+normal*.023,b+normal*.023,.008,8)
    p.rod(a-normal*.005,a+normal*.023,.008,8)
    p.rod(b-normal*.005,b+normal*.023,.008,8)
    p.make("_WindscreenDivider",bpy.data.materials[P+"Brightwork"])
    print("Nine separately fitted pure-black panes and a visible centre divider.")

def broad_wing(suffix,s,profile):
    # More samples preserve the sweeping outline without a subdivision modifier.
    smooth=[]
    for j in range(len(profile)-1):
        p0=Vector(profile[max(0,j-1)]);p1=Vector(profile[j])
        p2=Vector(profile[j+1]);p3=Vector(profile[min(len(profile)-1,j+2)])
        for step in range(3):
            t=step/3
            q=.5*((2*p1)+(-p0+p2)*t+
                   (2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)
            smooth.append(tuple(q))
    smooth.append(profile[-1])
    profile=smooth
    cross=[(.45,-.10),(.57,-.025),(.73,0),(.86,-.03),(.90,-.10)]
    vs=[];fs=[]
    for dz in (0,-.025):
        for j,(y,z) in enumerate(profile):
            for k,(x,d) in enumerate(cross):
                cap_shift=0
                if j==0 and "Front" in suffix:cap_shift=.045*abs(k-2)/2
                if j==len(profile)-1 and "Rear" in suffix:cap_shift=-.035*abs(k-2)/2
                vs.append((s*x,y+cap_shift,z+d+dz))
    n=len(profile)*5
    for j in range(len(profile)-1):
        for k in range(4):
            a=j*5+k
            fs.extend([(a,a+1,a+6,a+5),(n+a,n+a+5,n+a+6,n+a+1)])
        fs.extend([(j*5,(j+1)*5,n+(j+1)*5,n+j*5),
                   (j*5+4,n+j*5+4,n+(j+1)*5+4,(j+1)*5+4)])
    for k in range(4):
        fs.extend([(k,n+k,n+k+1,k+1),
                   (n-5+k,n-4+k,2*n-4+k,2*n-5+k)])
    mesh(suffix,vs,fs,bpy.data.materials[P+"BlackCoachwork"])

def details():
    bright=bpy.data.materials[P+"Brightwork"];steel=bpy.data.materials[P+"Steel"]
    black=bpy.data.materials[P+"BlackCoachwork"];lens=bpy.data.materials[P+"LampLens"]
    front=[(-2.59,.43),(-2.48,.66),(-2.28,.87),(-2.08,1.04),
           (-1.85,1.08),(-1.63,1.06),(-1.40,.95),(-1.15,.72),(-.88,.48),(-.40,.445)]
    rear=[(1.15,.445),(1.30,.70),(1.52,.96),(1.78,1.04),
          (2.02,1.02),(2.25,.90),(2.46,.66),(2.60,.46)]
    for s,hand in ((1,"L"),(-1,"R")):
        broad_wing("_WingFront"+hand,s,front)
        broad_wing("_WingRear"+hand,s,rear)
    # The photographed black apron closes the area below the radiator.
    vs=[]
    for dz in (0,-.04):
        vs.extend([(-.55,-2.63,.41+dz),(.55,-2.63,.41+dz),
                   (.55,-1.90,.48+dz),(-.55,-1.90,.48+dz)])
    mesh("_FrontApron",vs,[(0,1,2,3),(7,6,5,4),(0,4,5,1),
                          (1,5,6,2),(2,6,7,3),(3,7,4,0)],black)
    # Classic upright radiator with pediment and vertical shutters; no mascot.
    outline=[(-.35,.45),(-.35,1.18),(0,1.305),(.35,1.18),(.35,.45)]
    vs=[(x,y,z) for y in (-1.97,-1.86) for x,z in outline]
    fs=[tuple(reversed(range(5))),tuple(range(5,10))]
    fs += [(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)]
    mesh("_RadiatorShell",vs,fs,bright)
    mesh("_RadiatorCore",[(-.304,-1.979,.49),(-.304,-1.979,1.16),
                          (.304,-1.979,1.16),(.304,-1.979,.49)],[(0,1,2,3)],black)
    bars=[]
    for i in range(7):
        name="_RadiatorBar"+str(i)
        box(name,((i-3)*.084,-1.976,.83),(.019,.025,.69),bright,.004)
        bars.append(name)
    join("_RadiatorBars",bars)
    p=Parts();p.rod((0,-1.91,1.29),(0,-1.91,1.345),.028,12)
    p.rod((0,-1.91,1.33),(0,-1.91,1.35),.043,12)
    p.make("_RadiatorCap",bright)
    p=Parts();p.rod((-.62,-2.14,.78),(.62,-2.14,.78),.025,10)
    for s in (-1,1):p.rod((s*.48,-2.14,.77),(s*.48,-2.14,1.09),.020,8)
    p.make("_LampSupports",steel)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.48,-2.07,1.09),(s*.48,-2.245,1.09),.170,24)
        p.make("_Headlamp"+hand,bright)
        p=Parts();p.rod((s*.48,-2.246,1.09),(s*.48,-2.254,1.09),.150,24)
        p.make("_HeadlampLens"+hand,lens)
    # Front bumper is visible in C/D. Rear bumper is not invented.
    box("_BumperFrontUpper",(0,-2.625,.425),(1.68,.05,.045),bright,.018)
    box("_BumperFrontLower",(0,-2.625,.365),(1.68,.05,.045),bright,.018)
    p=Parts()
    for s in (-1,1):p.rod((s*.49,-2.35,.37),(s*.49,-2.61,.395),.023,8)
    p.make("_BumperSupports",steel)
    p=Parts()
    for s in (-1,1):
        points=[(s*.49,y,z) for y,z in
                ((-2.53,.33),(-2.27,.295),(-1.90,.28),(-1.52,.32),(-1.18,.38))]
        for a,b in zip(points,points[1:]):p.rod(a,b,.020,6)
        p.rod((s*.49,FRONT,.29),(s*.49,FRONT,.425),.020,8)
    p.make("_FrontSprings",steel)
    print("Broad sweeping wings, upright vertically barred radiator, large lamps and photographed front bumper.")

def camera(label):
    configs={
      "c":((-3.6,-5.7,2.7),(0,-.40,.85),34),
      "d":((3.7,-5.8,2.55),(0,-.30,.85),34)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(10*math.sin(a),-10*math.cos(a),3.6);target=(0,0,.85);lens=46
    else:eye,target,lens=configs[label]
    o=bpy.data.objects.get("ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("ComparisonCamera",bpy.data.cameras.new("ComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP';o.data.lens=lens
    bpy.context.scene.camera=o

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
    bpy.ops.render.render(write_still=True)
    print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"rolls-royce-phantom-ii.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"rolls-royce-phantom-ii.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
