"""Bentley S1 standard saloon, photo-referenced live Blender 4.5 Stage A."""
from pathlib import Path
exec(compile((Path(__file__).parent/"rolls_royce_phantom_ii_mesh.py").read_text(),
             "rolls_royce_phantom_ii_mesh.py","exec"))
P="BentleyS1"
REF=OUT.parent/"references/bentley-s1"
FRONT=-1.630
REAR=1.494
# y, half-width, centre deck height, raised wing/haunch height.
BODY=[(-2.61,.760,1.055,1.040),(-2.40,.855,1.090,1.100),
      (-1.90,.905,1.100,1.140),(-1.63,.9145,1.090,1.140),
      (-.70,.890,1.100,1.110),(0,.890,1.025,1.020),
      (.80,.895,1.035,1.050),(1.494,.9145,1.040,1.100),
      (1.90,.900,1.020,1.060),(2.35,.850,.910,.990),(2.61,.750,.800,.900)]
# y, roof-edge height, roof-edge half-width. Crown adds .015 m.
CAB=[(-.70,1.090,.820),(-.36,1.510,.720),(-.10,1.565,.708),
     (.35,1.585,.710),(.75,1.585,.714),(1.02,1.540,.727),(1.58,1.005,.835)]

def roof_parameters(y):
    h,w=interp(y,CAB)
    f=max(0,min(1,(y+.36)/.26))
    if y>1.02:f*=max(0,min(1,(1.58-y)/.56))
    return h-.05*f,w,.015+.05*f,f

def roof(y,u):
    h,w,crown,f=roof_parameters(y)
    a=abs(u)
    curved=max(0,1-a**3.2)
    g=(1-a)*(1-f)+curved*f
    return (u*w,y,h+crown*g)

def side(y,z,s):
    h,w,crown,f=roof_parameters(y)
    loww=min(.842,interp(y,BODY)[0]*.94)
    t=max(0,min(1,(z-.99)/(h-.99)))
    return (s*(loww*(1-t)+w*t),y,z)

def body_tree():
    verts=[];faces=[]
    for o in bpy.context.scene.objects:
        if o.type!="MESH" or not (o.name==P+"_Hull" or o.name==P+"_BootLid" or o.name.startswith(P+"_Wing")):
            continue
        start=len(verts)
        verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(start+i for i in f.vertices) for f in o.data.polygons)
    return BVHTree.FromPolygons(verts,faces,all_triangles=False)

def smooth_mesh(o,levels):
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True);bpy.context.view_layer.objects.active=o
    modifier=o.modifiers.new("Rounded standard steel body",'SUBSURF')
    modifier.subdivision_type='CATMULL_CLARK';modifier.levels=levels;modifier.render_levels=levels
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    o.select_set(False)

def end_surface(tree,x,z,rear=False):
    co,no,idx,d=tree.ray_cast(Vector((x,3.5 if rear else -3.5,z)),
                             Vector((0,-1 if rear else 1,0)),7.)
    if co is None:raise RuntimeError("No body support for end detail at "+str((x,z,rear)))
    return co,no

def end_applique(suffix,xz,material,tree,rear=False,offset=.020):
    bm=bmesh.new();verts=[bm.verts.new((x,0,z)) for x,z in xz]
    centre=bm.verts.new(sum((v.co for v in verts),Vector())/len(verts))
    for i in range(len(verts)):bm.faces.new((centre,verts[i],verts[(i+1)%len(verts)]))
    for step in range(5):
        edges=[e for e in bm.edges if e.calc_length()>.035]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=list(bm.faces));normals=[]
    bm.verts.ensure_lookup_table()
    for v in bm.verts:
        co,no=end_surface(tree,v.co.x,v.co.z,rear)
        v.co=co+no*offset;normals.append(no)
    bm.normal_update()
    for f in bm.faces:
        co,no=end_surface(tree,f.calc_center_median().x,f.calc_center_median().z,rear)
        if f.normal.dot(no)<0:f.normal_flip()
    ids={v:i for i,v in enumerate(bm.verts)}
    vs=[tuple(v.co) for v in bm.verts]
    fs=[tuple(ids[v] for v in f.verts) for f in bm.faces]
    boundary=[tuple(ids[v] for v in e.verts) for e in bm.edges if e.is_boundary]
    count=len(vs)
    vs += [tuple(Vector(v)-no*(offset+.015)) for v,no in zip(vs.copy(),normals)]
    fs += [tuple(count+i for i in reversed(face)) for face in fs.copy()]
    fs += [(a,b,count+b,count+a) for a,b in boundary]
    bm.free()
    return mesh(suffix,vs,fs,material)

def fitted_panel(suffix,points,material,offset=.015,closed=False):
    tree=body_tree();bm=bmesh.new()
    verts=[bm.verts.new(p) for p in points]
    c=bm.verts.new(sum((Vector(p) for p in points),Vector())/len(points))
    for i in range(len(verts)):bm.faces.new((c,verts[i],verts[(i+1)%len(verts)]))
    for step in range(5):
        edges=[e for e in bm.edges if e.calc_length()>.075]
        if not edges:break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    for v in bm.verts:
        co,no,idx,d=tree.find_nearest(v.co);v.co=co+no*offset
    bm.normal_update()
    for f in bm.faces:
        co,no,idx,d=tree.find_nearest(f.calc_center_median())
        if f.normal.dot(no)<0:f.normal_flip()
    bm.verts.ensure_lookup_table();ids={v:i for i,v in enumerate(bm.verts)}
    o=mesh(suffix,[tuple(v.co) for v in bm.verts],
           [tuple(ids[v] for v in f.verts) for f in bm.faces],material)
    bm.free()
    bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update()
    for f in bm.faces:
        co,no,idx,d=tree.find_nearest(f.calc_center_median())
        if f.normal.dot(no)<0:f.normal_flip()
    bm.to_mesh(o.data);bm.free();o.data.update()
    return o

def split_body_panels(o,material):
    groups={}
    for f in o.data.polygons:
        x,y,z=f.center
        name="_BodyCentre"
        if abs(x)>.48 and y<-.50:name="_WingFront"+("L" if x>0 else "R")
        elif abs(x)>.48 and y>.80:name="_WingRear"+("L" if x>0 else "R")
        elif y>1.68 and f.normal.z>.25:name="_BootLid"
        groups.setdefault(name,[]).append(tuple(f.vertices))
    for name,faces in groups.items():
        used=sorted({i for face in faces for i in face});ids={v:i for i,v in enumerate(used)}
        data=bpy.data.meshes.new(P+name)
        data.from_pydata([tuple(o.data.vertices[i].co) for i in used],[],
                         [tuple(ids[i] for i in f) for f in faces])
        data.materials.append(material);data.update()
        part=bpy.data.objects.new(P+name,data);bpy.context.collection.objects.link(part)
    bpy.data.objects.remove(o,do_unlink=True)

def wheel(label,s,y):
    x=s*.72;z=.38;N=24
    tyre=bpy.data.materials[P+"Tyre"];steel=bpy.data.materials[P+"WheelSteel"]
    bright=bpy.data.materials[P+"Brightwork"]
    rim("_Tyre"+label,x,y,z,[(-.095,.255),(-.095,.330),(-.065,.375),
                            (-.035,.380),(.035,.380),(.065,.375),
                            (.095,.330),(.095,.255)],tyre,N)
    p=Parts();p.rod((x-.080,y,z),(x+.096,y,z),.278,N)
    p.make("_Wheel"+label,steel)
    rim("_RimTrim"+label,x,y,z,[(s*.092,.257),(s*.092,.279),
                               (s*.101,.279),(s*.101,.257)],bright,N)
    vs=[];fs=[]
    for dx,r in ((.094,.190),(.108,.176),(.132,.105),(.139,.035)):
        vs.extend((x+s*dx,y+r*math.sin(i*2*math.pi/N),
                   z+r*math.cos(i*2*math.pi/N)) for i in range(N))
    apex=len(vs);vs.append((x+s*.141,y,z))
    fs=[tuple(reversed(range(N)))]
    for j in range(3):
        for i in range(N):fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
    for i in range(N):fs.append((72+i,72+(i+1)%N,apex))
    mesh("_Cap"+label,vs,fs,bright)
    join("_Hubcap"+label,["_RimTrim"+label,"_Cap"+label])

def build_core():
    bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.70,.71,.72),.15)
    bright=mat("Brightwork",(.88,.89,.90),.6)
    mat("Tyre",(.018,.018,.018));mat("WheelSteel",(.040,.045,.050),.15)
    mat("GrilleDark",(.018,.020,.022));mat("LampLens",(.98,.98,.95))
    mat("TailAmber",(.90,.17,.008));mat("TailRed",(.65,.008,.014))
    glass=mat("Glass",(0.,0.,0.));glass.roughness=1.
    if hasattr(glass,"specular_intensity"):glass.specular_intensity=0.
    shader=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    shader.inputs["Roughness"].default_value=1.
    if shader.inputs.get("Specular IOR Level"):shader.inputs["Specular IOR Level"].default_value=0.
    ys=sorted(set([p[0] for p in BODY]+
        [a+.435*math.cos(math.pi*i/24) for a in (FRONT,REAR) for i in range(25)]))
    vs=[];fs=[]
    for y in ys:
        w,h,wing=interp(y,BODY)
        bottom=.225+.055*max(0,(abs(y)-1.9)/.71)
        arch=max(.28,bottom+.02)
        for a in (FRONT,REAR):
            if abs(y-a)<.435:arch=max(arch,.38+math.sqrt(.435**2-(y-a)**2))
        inner=min(.76,w-.045)
        ring=[(0,bottom),(.62,bottom),(inner,arch),(w-.018,arch),
              (w,max(.68,arch+.03)),(w-.020,wing-.045),(w*.78,wing),
              (w*.50,h-.015),(0,h),(-w*.50,h-.015),(-w*.78,wing),
              (-w+.020,wing-.045),(-w,max(.68,arch+.03)),
              (-w+.018,arch),(-inner,arch),(-.62,bottom)]
        vs.extend((x,y,z) for x,z in ring)
    N=16
    for j in range(len(ys)-1):
        for k in range(N):
            fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
    fs.extend([tuple(reversed(range(N))),tuple((len(ys)-1)*N+k for k in range(N))])
    shell=mesh("_BodyShell",vs,fs,paint)
    smooth_mesh(shell,1)
    max_x=max(abs(v.co.x) for v in shell.data.vertices)
    shell.data.transform(Matrix.Diagonal((.9145/max_x,1,1,1)))
    shell.data.update()
    split_body_panels(shell,paint)
    # Cabin and roof end before a full-length separate boot volume.
    vs=[];fs=[]
    roof_ys=sorted(set([r[0] for r in CAB]+[1.30]))
    us=(-1,-.85,-.60,-.30,0,.30,.60,.85,1)
    for y in roof_ys:
        loww=min(.842,interp(y,BODY)[0]*.94)
        vs.append((-loww,y,.99))
        vs.extend(roof(y,u) for u in us)
        vs.append((loww,y,.99))
    n=len(us)+2
    for j in range(len(roof_ys)-1):
        for k in range(n):
            fs.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    fs.extend([tuple(reversed(range(n))),tuple((len(roof_ys)-1)*n+k for k in range(n))])
    mesh("_UpperBody",vs,fs,paint)
    join("_Hull",["_BodyCentre","_UpperBody"])
    for label,y in (("Front",FRONT),("Rear",REAR)):
        for s,hand in ((1,"L"),(-1,"R")):wheel(label+hand,s,y)
    bpy.context.scene.unit_settings.system='METRIC';bpy.context.scene.unit_settings.scale_length=1.
    print("S1 three-box core: wheelbase",REAR-FRONT,"m, roof 1.600 m. Integrated wing panels are separate meshes.")

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    border=[(-.86,-.682),(-.93,-.670),(-.93,-.399),(-.86,-.379),
            (.86,-.379),(.93,-.399),(.93,-.670),(.86,-.682)]
    fitted_panel("_Windscreen",[roof(y,u) for u,y in border],glass)
    panes=[
      ("Vent",[(-.615,1.115),(-.385,1.455),(-.305,1.485),(-.305,1.115)]),
      ("Front",[(-.235,1.115),(-.235,1.485),(.10,1.525),(.43,1.52),(.43,1.115)]),
      ("Rear",[(.55,1.115),(.55,1.525),(.87,1.50),(1.07,1.40),(1.07,1.115)]),
      ("Quarter",[(1.13,1.115),(1.13,1.385),(1.25,1.28),(1.36,1.115)])]
    for s,hand in ((1,"L"),(-1,"R")):
        for label,points in panes:
            points=[(y,min(z,roof_parameters(y)[0]-.035)) for y,z in points]
            fitted_panel("_Glass"+label+hand,[side(y,z,s) for y,z in points],glass)
    # The rear screen spans one continuous roof-back section.
    pts=[roof(1.065,u) for u in (-.80,-.5,0,.5,.80)]
    pts += [roof(1.085,.88),roof(1.415,.88)]
    pts += [roof(1.445,u) for u in (.80,.5,0,-.5,-.80)]
    pts += [roof(1.415,-.88),roof(1.085,-.88)]
    fitted_panel("_RearWindow",pts,glass)
    tree=body_tree();p=Parts();pts=[];mounts=[]
    for u,y in border:
        co,no,idx,d=tree.find_nearest(Vector(roof(y,u)))
        pts.append(co+no*.024);mounts.append((co-no*.004,co+no*.024))
    for a,b in zip(pts,pts[1:]+pts[:1]):p.rod(a,b,.008,8)
    for a,b in mounts:p.rod(a,b,.007,6)
    p.make("_WindscreenSurround",bpy.data.materials[P+"Brightwork"])
    print("Ten separately fitted pure-black glazing panels, including front vents and rear quarters.")

def details():
    paint=bpy.data.materials[P+"Paint"];bright=bpy.data.materials[P+"Brightwork"]
    dark=bpy.data.materials[P+"GrilleDark"];lens=bpy.data.materials[P+"LampLens"]
    outline=[(-.27,.355),(-.30,.39),(-.305,1.010),(-.27,1.065),
             (-.15,1.105),(0,1.115),(.15,1.105),(.27,1.065),
             (.305,1.010),(.30,.39),(.27,.355)]
    vs=[(x,y,z) for y in (-2.642,-2.572) for x,z in outline]
    N=len(outline);fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
    fs += [(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
    mesh("_GrilleSurround",vs,fs,bright)
    inner=[(x*.89,-2.650,.735+(z-.735)*.93) for x,z in outline]
    mesh("_GrilleCore",inner,[tuple(range(N))],dark)
    bars=[]
    for i in range(9):
        name="_GrilleBar"+str(i)
        box(name,((i-4)*.055,-2.646,.72),(.014,.025,.66),bright,.003)
        bars.append(name)
    join("_GrilleBars",bars)
    tree=body_tree()
    for s,hand in ((1,"L"),(-1,"R")):
        vs=[];fs=[];N=24
        for radius,offset in ((.115,.018),(.102,.022),(.102,-.015),(.115,-.015)):
            for i in range(N):
                a=i*2*math.pi/N
                x=s*.635+radius*math.cos(a);z=.850+radius*math.sin(a)
                co,no=end_surface(tree,x,z)
                vs.append(tuple(co+no*offset))
        for j in range(4):
            for i in range(N):
                fs.append((j*N+i,j*N+(i+1)%N,((j+1)%4)*N+(i+1)%N,((j+1)%4)*N+i))
        mesh("_Headlamp"+hand,vs,fs,bright)
        outline=[(s*.635+.101*math.cos(i*2*math.pi/N),.850+.101*math.sin(i*2*math.pi/N))
                 for i in range(N)]
        end_applique("_HeadlampLens"+hand,outline,lens,tree,offset=.025)
        p=Parts();p.rod((s*.59,-2.59,.430),(s*.59,-2.655,.430),.066,20)
        p.make("_FogLamp"+hand,bright)
        p=Parts();p.rod((s*.59,-2.656,.430),(s*.59,-2.663,.430),.056,20)
        p.make("_FogLampLens"+hand,lens)
    box("_BumperFront",(0,-2.628,.300),(1.75,.104,.15),bright,.045)
    box("_BumperRear",(0,2.628,.290),(1.75,.104,.15),bright,.045)
    for s,hand in ((1,"L"),(-1,"R")):
        box("_OverriderFront"+hand,(s*.405,-2.637,.380),(.115,.110,.34),bright,.040)
        box("_OverriderRear"+hand,(s*.520,2.637,.360),(.120,.110,.34),bright,.040)
    # Small vertical rear clusters: amber upper lens and red lower round lens.
    amber=bpy.data.materials[P+"TailAmber"];red=bpy.data.materials[P+"TailRed"]
    for s,hand in ((1,"L"),(-1,"R")):
        edge=[(.680,.860),(.724,.845),(.738,.665),(.710,.600),(.670,.625),(.657,.80)]
        end_applique("_TailHousing"+hand,[(s*x,z) for x,z in edge],bright,tree,True,.013)
        a=[(.684,.847),(.715,.834),(.727,.704),(.682,.687),(.670,.788)]
        end_applique("_TailAmber"+hand,[(s*x,z) for x,z in a],amber,tree,True,.022)
        co,no=end_surface(tree,s*.700,.646,True)
        p=Parts();p.rod(co-no*.008,co+no*.026,.032,16)
        p.make("_TailRed"+hand,red)
        join("_TailLamp"+hand,["_TailHousing"+hand,"_TailAmber"+hand,"_TailRed"+hand])
    print("Upright grille, two headlamps, two fog lamps, bumpers/overriders and rear clusters. No mascot.")

def camera(label):
    configs={
      "front":((-3.3,-5.0,1.9),(0,-.15,.78),31),
      "quarter":((3.4,-5.2,2.0),(0,-.15,.78),32),
      "rear":((-3.4,5.1,2.0),(0,.2,.78),32),
      "nose":((2.7,-5.3,1.65),(0,-.3,.78),31)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(10*math.sin(a),-10*math.cos(a),3.4);target=(0,0,.78);lens=46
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
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"bentley-s1.blend"))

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
        bpy.ops.wm.collada_export(filepath=str(OUT/"bentley-s1.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres meshes and transforms restored.")
