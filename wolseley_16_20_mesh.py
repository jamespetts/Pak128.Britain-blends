"""Wolseley publicity-body tourer with 1913 front treatment; live Blender 4.5."""
from pathlib import Path
exec(compile((Path(__file__).parent/"vauxhall_30_98_mesh.py").read_text(),
             "vauxhall_30_98_mesh.py","exec"))
P="Wolseley1620"
REF=OUT.parent/"references/wolseley-16-20"
FRONT=-1.45
REAR=1.45
TUB=[(-.13,.57,1.16),(.10,.61,1.20),(.80,.63,1.20),
     (1.45,.62,1.20),(1.78,.59,1.22),(1.98,.53,1.26)]

def build_core():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.04,.12,.06),.12)
    bright=mat("Brightwork",(.78,.80,.80),.55)
    steel=mat("Steel",(.075,.080,.080),.15)
    mat("Tyre",(.018,.018,.018));mat("WheelMetal",(.055,.060,.065),.25)
    wood=mat("FrameWood",(.32,.13,.055))
    leather=mat("Leather",(.025,.045,.030))
    cloth=mat("FoldedCanvas",(.025,.025,.025))
    mat("LampLens",(.94,.94,.89))
    tread=mat("BoardTread",(.065,.065,.06))
    glass=mat("Glass",(0.,0.,0.))
    for m in (cloth,tread,glass):
        m.roughness=1.
        if hasattr(m,"specular_intensity"):m.specular_intensity=0.
        shader=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        shader.inputs["Roughness"].default_value=1.
        if shader.inputs.get("Specular IOR Level"):shader.inputs["Specular IOR Level"].default_value=0.
    parts=[]
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Chassis"+hand,(s*.46,.12,.35),(.075,3.86,.10),steel,.012)
        parts.append("_Chassis"+hand)
        p=Parts()
        pts=[(s*.46,y,z) for y,z in ((-2.03,.29),(-1.82,.35),(-1.46,.40),(-1.06,.35))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.025,8)
        p.make("_ChassisFront"+hand,steel);parts.append("_ChassisFront"+hand)
        box("_RunningBoard"+hand,(s*.68,.40,.325),(.32,2.10,.05),paint,.016)
        box("_BoardTread"+hand,(s*.68,.40,.355),(.28,2.04,.02),tread,.007)
        box("_BoardEdge"+hand,(s*.83,.40,.35),(.018,2.07,.018),bright,.005)
    p=Parts();p.rod((-.56,-2.032,.29),(.56,-2.032,.29),.018,8)
    p.make("_FrontCrossmember",steel);parts.append("_FrontCrossmember")
    box("_Floor",(0,.75,.63),(1.12,2.36,.12),tread,.02);parts.append("_Floor")
    for label,y in (("Front",.15),("Rear",1.20)):
        box("_FloorSupport"+label,(0,y,.49),(1.12,.10,.22),steel,.01)
        parts.append("_FloorSupport"+label)
    # Long pitched bonnet and high straight-sided four-door body from A.
    vs=[];fs=[]
    for y,w,h in ((-1.66,.35,1.085),(-.95,.39,1.11),(-.24,.49,1.145)):
        vs.extend([(-w,y,.60),(-w,y,h-.085),(-w*.56,y,h-.025),
                   (0,y,h),(w*.56,y,h-.025),(w,y,h-.085),(w,y,.60)])
    for j in range(2):
        for k in range(7):fs.append((j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k))
    fs.extend([tuple(reversed(range(7))),tuple(14+k for k in range(7))])
    mesh("_Bonnet",vs,fs,paint);parts.append("_Bonnet")
    vs=[];fs=[]
    for y in (-.32,-.05):
        vs.extend([(-.59,y,.59),(-.59,y,1.14),(-.30,y,1.16),
                   (0,y,1.19),(.30,y,1.16),(.59,y,1.14),(.59,y,.59)])
    for k in range(7):fs.append((k,(k+1)%7,7+(k+1)%7,7+k))
    fs.extend([tuple(reversed(range(7))),tuple(range(7,14))])
    mesh("_Scuttle",vs,fs,paint);parts.append("_Scuttle")
    vs=[];fs=[]
    for y,w,h in TUB:
        vs.extend([(-w,y,.59),(-w,y,h),(-w+.045,y,h),(-w+.045,y,.68),
                   (w-.045,y,.68),(w-.045,y,h),(w,y,h),(w,y,.59)])
    for j in range(len(TUB)-1):
        for k in range(8):fs.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    fs.extend([tuple(reversed(range(8))),tuple((len(TUB)-1)*8+k for k in range(8))])
    o=mesh("_OpenBody",vs,fs,paint);o.data.materials.append(tread)
    for j in range(len(TUB)-1):o.data.polygons[j*8+3].material_index=1
    parts.append("_OpenBody")
    box("_RearBody",(0,1.96,.92),(1.06,.16,.66),paint,.055);parts.append("_RearBody")
    for label,y in (("Front",FRONT),("Rear",REAR)):
        p=Parts();p.rod((-.73,y,.44),(.73,y,.44),.034,10)
        p.make("_Axle"+label,steel);parts.append("_Axle"+label)
        for s,hand in ((1,"L"),(-1,"R")):vauxhall_wheel(label+hand,s*.70,y,.44,.44)
    join("_Hull",parts)
    # Two full-width benches, with plain cushions and backs only.
    for label,y,width,backheight in (("Front",.40,1.10,.42),("Rear",1.30,1.08,.40)):
        box("_SeatBase"+label,(0,y,.77),(width,.52,.20),paint,.025)
        box("_Seat"+label,(0,y,.92),(width,.55,.13),leather,.045)
        box("_SeatBack"+label,(0,y+.27,1.15),(width,.13,backheight),leather,.05)
    # A shows a folded hood, not D's raised canvas roof.
    box("_FoldedLower",(0,1.80,1.29),(1.18,.50,.10),cloth,.04)
    vs=[];fs=[]
    folded=[(1.28,.56,1.30),(1.55,.59,1.45),(1.82,.60,1.52),(2.05,.58,1.50)]
    for dz in (0,-.05):
        for y,w,h in folded:
            vs.extend([(-w,y,h-.012+dz),(0,y,h+dz),(w,y,h-.012+dz)])
    n=12
    for j in range(3):
        for k in range(2):
            a=j*3+k
            fs.extend([(a,a+1,a+4,a+3),(n+a,n+a+3,n+a+4,n+a+1)])
        fs.extend([(j*3,(j+1)*3,n+(j+1)*3,n+j*3),
                   (j*3+2,n+j*3+2,n+(j+1)*3+2,(j+1)*3+2)])
    fs.extend([(0,12,13,1),(1,13,14,2),(9,10,22,21),(10,11,23,22)])
    mesh("_FoldedUpper",vs,fs,cloth)
    p=Parts()
    for s in (-1,1):
        p.rod((s*.55,1.68,1.21),(s*.55,1.86,1.49),.010,8)
    p.make("_FoldedFrame",bright)
    join("_FoldedHood",["_FoldedLower","_FoldedUpper","_FoldedFrame"])
    # A's visible doors remain clear. The spare seen in C/D is inferred on the far side.
    box("_SpareMount",(.66,.02,.79),(.24,.10,.10),steel,.010)
    vauxhall_wheel("Spare",.76,.02,.79,.44)
    p=Parts()
    for s in (-1,1):
        for y in (.0,1.10):p.rod((s*.46,y,.36),(s*.62,y,.325),.017,8)
    p.make("_BoardSupports",steel)
    # Long U-shaped exterior door seams are visible in the publicity profile.
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts()
        for a,b in ((.02,.62),(.80,1.55)):
            yz=[(a,1.195),(a,.75),(a+.04,.68),(a+.12,.645),
                (b-.10,.645),(b-.03,.68),(b,.75),(b,1.195)]
            pts=[(s*(interp(y,TUB)[0]+.003),y,z) for y,z in yz]
            for q,r in zip(pts,pts[1:]):p.rod(q,r,.0045,6)
        p.make("_DoorSeams"+hand,steel)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Publicity-body open tourer. All calibration figures are unverified estimates; wheelbase",REAR-FRONT)

def swept_wing(suffix,s,profile):
    vs=[];fs=[]
    for dz in (0,-.020):
        for j,(y,z) in enumerate(profile):
            xs=(.55,.70,.84)
            if ("Front" in suffix and j==0) or ("Rear" in suffix and j==len(profile)-1):
                xs=(.59,.70,.80)
            for k,x in enumerate(xs):
                shift=.025 if "Front" in suffix and j==0 and k!=1 else 0
                vs.append((s*x,y+shift,z+dz-(.025 if k==2 else 0)))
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
    bright=bpy.data.materials[P+"Brightwork"];steel=bpy.data.materials[P+"Steel"]
    wood=bpy.data.materials[P+"FrameWood"];lens=bpy.data.materials[P+"LampLens"]
    glass=bpy.data.materials[P+"Glass"]
    front=[(-1.99,.70),(-1.89,.84),(-1.68,.99),(-1.46,1.025),
           (-1.24,.98),(-1.06,.81),(-.84,.50),(-.60,.355)]
    rear=[(.84,.355),(1.00,.65),(1.23,.95),(1.45,1.01),
          (1.67,.95),(1.84,.70),(1.99,.40)]
    for s,hand in ((1,"L"),(-1,"R")):
        swept_wing("_WingFront"+hand,s,front);swept_wing("_WingRear"+hand,s,rear)
    # B's wide honeycomb opening and peaked polished shell. No individual cells/louvres.
    outline=[(-.38,.42),(-.38,.91),(-.32,1.00),(0,1.11),
             (.32,1.00),(.38,.91),(.38,.42)]
    vs=[(x,y,z) for y in (-1.72,-1.61) for x,z in outline]
    fs=[tuple(reversed(range(7))),tuple(range(7,14))]
    fs += [(i,(i+1)%7,7+(i+1)%7,7+i) for i in range(7)]
    mesh("_RadiatorShell",vs,fs,bright)
    opening=[(-.31,.46),(-.34,.50),(-.34,.89),(-.30,.94),
             (.30,.94),(.34,.89),(.34,.50),(.31,.46)]
    mesh("_RadiatorCore",[(x,-1.728,z) for x,z in opening],[tuple(range(8))],steel)
    p=Parts();p.rod((0,-1.665,1.095),(0,-1.665,1.165),.028,12)
    p.make("_RadiatorCap",bright)
    p=Parts();p.rod((-.64,-1.91,.56),(.64,-1.91,.56),.023,10)
    for s in (-1,1):
        p.rod((s*.50,-1.91,.55),(s*.50,-1.91,.71),.019,8)
        p.rod((s*.46,-1.91,.32),(s*.46,-1.91,.56),.018,8)
    p.make("_LampSupports",steel)
    for s,hand in ((1,"L"),(-1,"R")):
        p=Parts();p.rod((s*.50,-1.88,.71),(s*.50,-2.035,.71),.160,24)
        p.make("_Headlamp"+hand,bright)
        p=Parts();p.rod((s*.50,-2.036,.71),(s*.50,-2.044,.71),.140,24)
        p.make("_HeadlampLens"+hand,lens)
        p=Parts();p.rod((s*.63,-.14,1.13),(s*.63,-.25,1.13),.065,16)
        p.rod((s*.56,-.22,1.14),(s*.63,-.17,1.13),.012,8)
        p.make("_Sidelamp"+hand,bright)
        p=Parts();p.rod((s*.63,-.251,1.13),(s*.63,-.258,1.13),.052,16)
        p.make("_SidelampLens"+hand,lens)
    p=Parts()
    for s in (-1,1):
        pts=[(s*.46,y,z) for y,z in
             ((-2.03,.28),(-1.82,.25),(-1.48,.24),(-1.13,.29),(-.96,.35))]
        for a,b in zip(pts,pts[1:]):p.rod(a,b,.017,6)
        p.rod((s*.46,FRONT,.25),(s*.46,FRONT,.44),.018,8)
    p.make("_FrontSprings",steel)
    # B's divided upright wooden windscreen; both panes stand 15 mm forward of the frame.
    z0,z1=1.180,1.585;y0,y1=-.165,-.140;mid=1.390
    def py(z):return y0+(y1-y0)*(z-z0)/(z1-z0)
    p=Parts()
    for x in (-.61,.61):p.rod((x,y0,z0),(x,y1,z1),.015,8)
    p.rod((-.61,y0,z0),(.61,y0,z0),.015,8)
    p.rod((-.61,y1,z1),(.61,y1,z1),.015,8)
    p.make("_WindscreenWoodFrame",wood)
    p=Parts();p.rod((-.61,py(mid),mid),(.61,py(mid),mid),.015,8)
    for s in (-1,1):
        p.rod((s*.56,-.22,1.13),(s*.61,y0,1.20),.012,8)
    p.make("_WindscreenMetalwork",bright)
    normal=Vector((0,-1,(y1-y0)/(z1-z0))).normalized()
    for label,a,b in (("Lower",1.215,1.375),("Upper",1.405,1.565)):
        pts=[tuple(Vector((x,py(z),z))+normal*.030) for x,z in
             [(-.585,a),(.585,a),(.585,b),(-.585,b)]]
        mesh("_Windscreen"+label,pts,[(0,1,2,3)],glass)
    print("1913 front treatment, swept wings, nickel lamps, and two windscreen panes built; hood remains folded.")

def camera(label):
    configs={
      "a":((-25,-9.85,2.90),(0,0,.82),150),
      "b":((0,-6.2,1.65),(0,-.2,.85),37),
      "c":((-4.2,-5.7,2.65),(0,-.1,.85),36),
      "d":((-4.6,-6.0,2.8),(0,-.1,.85),38)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(9*math.sin(a),-9*math.cos(a),3.5);target=(0,0,.85);lens=45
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
    sc.render.resolution_x=1100;sc.render.resolution_y=750;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
    sh=sc.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL'
    sh.show_cavity=False;sh.show_shadows=True;sh.background_type='WORLD'
    sc.world.color=(.24,.24,.24);sc.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True);print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"wolseley-16-20.blend"))

def export_pak():
    before=bounds();backups=[]
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH" and o.name.startswith(P)]
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            old=o.data;mw=o.matrix_world.copy();temp=old.copy()
            temp.transform(Matrix.Diagonal((.70942,.56754,.70942,1))@mw)
            backups.append((o,old,mw,temp))
            o.data=temp;o.matrix_world=Matrix.Identity(4);o.select_set(True)
        bpy.context.view_layer.objects.active=meshes[0]
        bpy.ops.wm.collada_export(filepath=str(OUT/"wolseley-16-20.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
