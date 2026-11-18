"""Audi A8 D3 Stage A, photograph referenced in the live Blender 4.5 session."""
from pathlib import Path
exec(compile((Path(__file__).parent/"porsche_cayenne_mesh.py").read_text(),
             "porsche_cayenne_mesh.py","exec"))
import bmesh
from mathutils.bvhtree import BVHTree
P="AudiA8D3"
REF=OUT.parent/"references/audi-a8-d3"
BODY=[(-2.513,.875,.94),(-2.40,.907,.955),(-2.12,.935,.965),
      (-1.471,.947,.96),(-1.0,.935,.955),(0,.932,.955),
      (1.471,.947,.97),(1.92,.928,.955),(2.30,.88,.92),(2.513,.80,.89)]
CAB=[(-1.02,.96,.87),(-.78,1.16,.82),(-.28,1.375,.732),
     (.05,1.409,.735),(.45,1.419,.736),(.85,1.40,.735),
     (1.12,1.335,.75),(1.45,1.15,.80),(1.84,.97,.86)]

def roof(y,u):
    h,w=interp(y,CAB)
    return (u*w,y,h+.025*(1-abs(u)))

def side(y,z,s):
    h,w=interp(y,CAB)
    t=max(0,min(1,(z-.93)/(h-.93)))
    return (s*(.886*(1-t)+w*t),y,z)

def fit_surface(name,points,material,clearance=.015):
    """Subdivide an independent panel and place it outside the actual shell."""
    bm=bmesh.new()
    verts=[bm.verts.new(p) for p in points]
    centre=bm.verts.new(sum((Vector(p) for p in points),Vector())/len(points))
    for i in range(len(verts)):
        bm.faces.new((centre,verts[i],verts[(i+1)%len(verts)]))
    for it in range(4):
        edges=[e for e in bm.edges if e.calc_length()>.10]
        if not edges: break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    tree=BVHTree.FromObject(bpy.data.objects[P+"_Hull"],bpy.context.evaluated_depsgraph_get())
    for v in bm.verts:
        co,no,idx,d=tree.find_nearest(v.co)
        v.co=co+no*clearance
    bm.verts.ensure_lookup_table()
    idx={v:i for i,v in enumerate(bm.verts)}
    o=mesh(name,[tuple(v.co) for v in bm.verts],
           [tuple(idx[v] for v in f.verts) for f in bm.faces],material)
    bm.free()
    return o

def build():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.74,.75,.74),.25)
    glass=mat("Glass",(0.,0.,0.))
    tyre=mat("Tyre",(.018,.018,.018))
    trim=mat("Trim",(.022,.022,.022))
    chrome=mat("Chrome",(.66,.67,.68),.6)
    lamp=mat("Headlamp",(1.,1.,1.))
    red=mat("TailLamp",(.64,.01,.015))
    plate=mat("Plate",(.85,.85,.81))
    ys=sorted(set([r[0] for r in BODY]+
         [a+.375*math.cos(math.pi*i/20) for a in (-1.471,1.471) for i in range(21)]))
    v=[];f=[]
    for y in ys:
        w,h=interp(y,BODY)
        arch=.255
        for a in (-1.471,1.471):
            if abs(y-a)<.375:
                arch=max(arch,.335+math.sqrt(.375**2-(y-a)**2))
        bottom=.19+.10*max(0,(abs(y)-2.05)/.463)
        ring=[(0,bottom),(.65,bottom),(.80,arch),(w-.013,arch),
              (w,.76),(w-.016,h-.025),(.60,h+.005),(0,h+.015),
              (-.60,h+.005),(-w+.016,h-.025),(-w,.76),
              (-w+.013,arch),(-.80,arch),(-.65,bottom)]
        v.extend((x,y,z) for x,z in ring)
    for j in range(len(ys)-1):
        for k in range(14):
            f.append((j*14+k,j*14+(k+1)%14,(j+1)*14+(k+1)%14,(j+1)*14+k))
    f.extend([tuple(reversed(range(14))),tuple((len(ys)-1)*14+k for k in range(14))])
    start=len(v)
    for y,h,w in CAB:
        v.extend([(-.886,y,.925),(-w,y,h),(-w*.5,y,h+.0125),(0,y,h+.025),
                  (w*.5,y,h+.0125),(w,y,h),(.886,y,.925)])
    for j in range(len(CAB)-1):
        for k in range(7):
            f.append(tuple(start+i for i in
                (j*7+k,j*7+(k+1)%7,(j+1)*7+(k+1)%7,(j+1)*7+k)))
    f.extend([tuple(start+k for k in reversed(range(7))),
              tuple(start+(len(CAB)-1)*7+k for k in range(7))])
    mesh("_Hull",v,f,paint)
    bpy.context.view_layer.update()
    # The photograph's side glazing is approximately 0.43 m deep at this height.
    panels=[
      ("Front",[(-.94,.965),(-.72,1.15),(-.25,1.346),(.13,1.382),(.13,.965)]),
      ("Rear",[(.23,.965),(.23,1.382),(.68,1.38),(.96,1.316),(1.17,1.18),(1.17,.965)]),
      ("Quarter",[(1.25,.965),(1.25,1.17),(1.66,.965)])]
    for s,hand in ((1,"L"),(-1,"R")):
        for label,points in panels:
            fit_surface("_Glass"+label+hand,
                [(x+s*.014,y,z) for x,y,z in (side(y,z,s) for y,z in points)],glass)
    for name,y0,y1 in (("Windscreen",-1.0,-.31),("RearScreen",1.0,1.78)):
        # Boundary follows crown and intermediate stations.
        points=[roof(y0,u) for u in (-.92,-.5,0,.5,.92)]
        points += [roof(y,.92) for y,h,w in CAB if y0<y<y1]
        points += [roof(y1,u) for u in (.92,.5,0,-.5,-.92)]
        points += [roof(y,-.92) for y,h,w in reversed(CAB) if y0<y<y1]
        fit_surface("_"+name,[(x,y,z+.015) for x,y,z in points],glass)
    for a,label in ((-1.471,"Front"),(1.471,"Rear")):
        for s,hand in ((1,"L"),(-1,"R")):
            # Closed tyre with rounded shoulders and closed wheel centre.
            vs=[];fs=[];N=24;cx=s*.792
            profile=[(-.115,.21),(-.115,.29),(-.09,.326),(-.06,.335),
                     (.06,.335),(.09,.326),(.115,.29),(.115,.21)]
            for dx,r in profile:
                vs.extend((cx+dx,a+r*math.sin(i*2*math.pi/N),
                           .335+r*math.cos(i*2*math.pi/N)) for i in range(N))
            for j in range(len(profile)):
                for i in range(N):
                    fs.append((j*N+i,j*N+(i+1)%N,((j+1)%8)*N+(i+1)%N,((j+1)%8)*N+i))
            mesh("_Tyre"+label+hand,vs,fs,tyre)
            vs=[];fs=[]
            for dx in (s*.09,s*.119):
                vs.extend((cx+dx,a+.224*math.sin(i*2*math.pi/N),
                           .335+.224*math.cos(i*2*math.pi/N)) for i in range(N))
            fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]
            fs += [(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
            mesh("_Wheel"+label+hand,vs,fs,chrome)
            vs=[];fs=[]
            for i in range(10):
                base=len(vs)
                for r,t in ((.09,.12),(.205,.10),(.205,.42),(.09,.43)):
                    ang=i*math.pi/5+t
                    vs.append((cx+s*.1205,a+r*math.sin(ang),.335+r*math.cos(ang)))
                fs.append(tuple(range(base,base+4)))
            mesh("_WheelVents"+label+hand,vs,fs,trim)
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    print("Core built; length 5.062, wheelbase 2.942, roof 1.444, nominal glass band .417 m.")

def join_parts(suffix,names):
    objects=[bpy.data.objects[P+n] for n in names]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.object.join()
    objects[0].name=P+suffix

def details():
    paint=bpy.data.materials[P+"Paint"];chrome=bpy.data.materials[P+"Chrome"]
    trim=bpy.data.materials[P+"Trim"];head=bpy.data.materials[P+"Headlamp"]
    red=bpy.data.materials[P+"TailLamp"];plate=bpy.data.materials[P+"Plate"]
    box("_FrontBumper",(0,-2.385,.35),(1.61,.292,.18),paint,.055)
    box("_RearBumper",(0,2.385,.35),(1.65,.292,.18),paint,.055)
    # One continuous tall single frame, including the region behind the plate.
    outline=[(-.46,.905),(.46,.905),(.43,.40),(.35,.32),(-.35,.32),(-.43,.40)]
    mesh("_GrilleFrame",[(x,-2.520,z) for x,z in outline],
         [tuple(range(6))],chrome)
    inner=[(x*.91,-2.524,.61+(z-.61)*.92) for x,z in outline]
    mesh("_Grille",inner,[tuple(range(6))],trim)
    bars=[]
    for i in range(7):
        z=.39+i*.072
        w=.72+.12*(z-.39)/.432
        box("_Bar"+str(i),(0,-2.526,z),(w,.008,.012),chrome)
        bars.append("_Bar"+str(i))
    join_parts("_GrilleBars",bars)
    box("_FrontPlate",(0,-2.525,.57),(.47,.012,.115),plate,.005)
    box("_RearPlate",(0,2.524,.68),(.46,.012,.13),plate,.006)
    for s,hand in ((1,"L"),(-1,"R")):
        # Rectangular lamps mounted across the nose, slightly swept at the outer edge.
        points=[(s*.49,-2.526,.91),(s*.82,-2.526,.90),
                (s*.835,-2.526,.735),(s*.50,-2.526,.735)]
        points += [(x,y+.028,z) for x,y,z in points]
        mesh("_Headlamp"+hand,points,[(0,1,2,3),(7,6,5,4),
             (0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],head)
        box("_HeadlampSeal"+hand,(s*.663,-2.51,.8225),(.375,.020,.205),trim,.008)
        box("_LowerIntake"+hand,(s*.65,-2.517,.408),(.36,.023,.115),trim,.015)
        box("_MirrorMount"+hand,(s*.91,-.82,1.01),(.10,.12,.08),trim,.02)
        box("_Mirror"+hand,(s*.992,-.82,1.09),(.23,.255,.125),paint,.045)
        for name,y in (("Front",.04),("Rear",1.02)):
            box("_Handle"+name+hand,(s*.938,y,.87),(.033,.16,.035),chrome,.01)
        box("_RubbingStrip"+hand,(s*.935,.02,.525),(.025,2.20,.025),chrome,.007)
        # Wrap-around tail light: side section follows the last width stations.
        vs=[];fs=[]
        for y in (2.06,2.30,2.513):
            w,h=interp(y,BODY)
            vs.extend([(s*(w+.008),y,.70),(s*(w-.008),y,.905)])
        fs.extend([(0,1,3,2),(2,3,5,4)])
        vs.extend([(s*.46,2.529,.70),(s*.46,2.529,.89)])
        fs.append((4,5,7,6))
        mesh("_TailLamp"+hand,vs,fs,red)
    print("Single-frame grille and details built.")

def camera(label):
    configs={
      "a":((-5.3,-7.5,2.65),(0,0,.72),40),
      "b":((-8,-10,2.5),(0,0,.72),48),
      "front":((-7,-10,2.6),(0,0,.72),48),
      "rear":((5,7.2,2.3),(0,0,.72),40),
      "side-profile":((12,-.4,1.45),(0,0,.72),48)}
    if label.startswith("turn"):
        a=int(label[4:])*math.pi/4
        eye=(10*math.sin(a),-10*math.cos(a),2.7); target=(0,0,.72);lens=48
    else: eye,target,lens=configs[label]
    o=bpy.data.objects.get("ComparisonCamera")
    if not o:
        o=bpy.data.objects.new("ComparisonCamera",bpy.data.cameras.new("ComparisonCamera"))
        bpy.context.collection.objects.link(o)
    o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP';o.data.lens=lens
    if label=="side-profile":
        o.data.type='ORTHO';o.data.ortho_scale=6
        o.location=(12,0,.722)
        o.rotation_euler=(Vector((0,0,.722))-o.location).to_track_quat('-Z','Y').to_euler()
    bpy.context.scene.camera=o

def capture(label,tag="core"):
    camera(label)
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=1000;sc.render.resolution_y=530
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=False
    sc.display.shading.light='STUDIO'
    sc.display.shading.color_type='MATERIAL'
    sc.display.shading.show_cavity=False
    sc.display.shading.show_shadows=True
    sc.display.shading.background_type='WORLD'
    sc.world.color=(.24,.24,.24)
    sc.view_settings.view_transform='Standard'
    bpy.ops.object.select_all(action='DESELECT')
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True)
    print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"audi-a8-d3.blend"))

def export_pak():
    before=bounds()
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P)]
    backups=[]
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            old=o.data;mw=o.matrix_world.copy();temp=old.copy()
            temp.transform(Matrix.Diagonal((.70942,.56754,.70942,1))@mw)
            backups.append((o,old,mw,temp))
            o.data=temp;o.matrix_world=Matrix.Identity(4);o.select_set(True)
        bpy.context.view_layer.objects.active=meshes[0]
        bpy.ops.wm.collada_export(filepath=str(OUT/"audi-a8-d3.dae"),check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("Metres geometry restored.",json.dumps(before))
