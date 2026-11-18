"""Photograph-referenced Cayenne 9PA, live Blender 4.5 MCP Stage A operations."""
import bpy
import math
import json
from pathlib import Path
from mathutils import Vector, Matrix

P = "PorscheCayenne"
ROOT = Path(r"C:\Users\James E. Petts\Documents\Development\Simutrans\PakBritain sources")
OUT = ROOT / "Git Blends/Pak128.Britain-blends/citycars/4.5"
REF = OUT.parent / "references/porsche-cayenne"

def mat(suffix, rgb, metallic=0):
    name = P + suffix
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = .42
    return m

def mesh(suffix, verts, faces, material):
    name = P + suffix
    old = bpy.data.objects.get(name)
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    d = bpy.data.meshes.new(name)
    d.from_pydata(verts, [], faces)
    d.update()
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    d.materials.append(material)
    # Recalculate normals without depending on an editor context.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(d)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(d)
    bm.free()
    return o

def box(suffix, c, size, material, bevel=.0):
    x,y,z = c
    a,b,c = (n/2 for n in size)
    v = [(x+i*a,y+j*b,z+k*c) for i,j,k in
         [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
          (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
    o = mesh(suffix, v, [(0,3,2,1),(4,5,6,7),(0,1,5,4),
                         (1,2,6,5),(2,3,7,6),(3,0,4,7)], material)
    if bevel:
        mod = o.modifiers.new("Small edge radius", 'BEVEL')
        mod.width = bevel
        mod.segments = 2
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return o

def interp(y, table):
    if y <= table[0][0]:
        return table[0][1:]
    for a,b in zip(table,table[1:]):
        if y <= b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return tuple(a[i]*(1-t)+b[i]*t for i in range(1,len(a)))
    return table[-1][1:]

# Stations measured from photographs a, rear and side, with perspective correction.
# y, half width, bonnet/shoulder height. Front is -Y; left is +X.
BODY = [(-2.373,.73,.88),(-2.32,.835,.94),(-2.10,.905,1.055),
        (-1.78,.942,1.17),(-1.4,.949,1.14),(-.9,.931,1.145),
        (-.4,.929,1.105),(.4,.929,1.10),(1.0,.944,1.11),
        (1.455,.950,1.12),(1.92,.922,1.14),(2.22,.87,1.12),
        (2.373,.77,1.04)]
# y, roof-edge height, roof-edge half width.
CAB = [(-.93,1.115,.88),(-.77,1.28,.84),(-.20,1.615,.727),
       (.10,1.658,.737),(.8,1.669,.743),(1.25,1.65,.74),
       (1.49,1.60,.737),(1.72,1.465,.775),(2.13,1.125,.842)]
AXLES = (-1.4,1.455)

def roof(y, u):
    h,w=interp(y,CAB)
    return (u*w,y,h+.030*(1-abs(u)))

def side(y,z,s):
    h,w=interp(y,CAB)
    f=max(0,min(1,(z-1.085)/(h-1.085)))
    return (s*(.913*(1-f)+w*f),y,z)

def body_core():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.35,.36,.37),.25)
    mat("Glass",(0.,0.,0.))
    mat("Tyre",(.018,.018,.018))
    mat("Trim",(.025,.025,.025))
    mat("Silver",(.65,.66,.67),.65)
    mat("Headlamp",(.86,.88,.89),.2)
    mat("TailLamp",(.65,.012,.018))
    mat("Plate",(.84,.84,.80))
    ys=sorted(set([r[0] for r in BODY]+
                  [a+.445*math.cos(math.pi*i/18) for a in AXLES for i in range(19)]))
    v=[];f=[]
    for y in ys:
        w,h=interp(y,BODY)
        bottom=.285 + .18*max(0,(-y-1.80)/.591) + .07*max(0,(y-1.95)/.441)
        arch=max(.455,bottom+.035)
        for a in AXLES:
            if abs(y-a)<.445:
                arch=max(arch,.385+math.sqrt(.445**2-(y-a)**2))
        inner=min(.84,w-.04)
        ring=[(0,bottom),(min(.68,w*.80),bottom),(inner,arch), (w-.018,arch),
              (w, max(.91,arch+.03)),(w-.025,h-.025),
              (.62,h+.012),(0,h+.025),
              (-.62,h+.012),(-w+.025,h-.025),
              (-w,max(.91,arch+.03)),(-w+.018,arch),(-inner,arch),(-min(.68,w*.80),bottom)]
        v += [(x,y,z) for x,z in ring]
    n=14
    for j in range(len(ys)-1):
        for k in range(n):
            f.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    f += [tuple(reversed(range(n))),tuple((len(ys)-1)*n+k for k in range(n))]
    # Closed upper body, including supporting surfaces behind the separated windows.
    start=len(v)
    for y,h,w in CAB:
        v += [(-.913,y,1.075),(-w,y,h),(-w*.5,y,h+.015),
              (0,y,h+.030),(w*.5,y,h+.015),(w,y,h),(.913,y,1.075)]
    n=7
    for j in range(len(CAB)-1):
        for k in range(n):
            f.append(tuple(start+i for i in
                           (j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k)))
    f += [tuple(start+k for k in reversed(range(n))),
          tuple(start+(len(CAB)-1)*n+k for k in range(n))]
    hull=mesh("_Hull",v,f,paint)
    hull["construction"]="Lower body and upper body are separate closed mesh components."
    for a,label in zip(AXLES,("Front","Rear")):
        for s,hand in ((1,"L"),(-1,"R")):
            # Raised wheel arch lip, fitted to the local body width.
            vs=[];fs=[]
            low=math.asin((.455-.385)/.445)
            for dx in (.014,-.030):
                for i in range(21):
                    ang=low+(math.pi-2*low)*i/20
                    for r in (.445,.474):
                        y=a+r*math.cos(ang)
                        w,h=interp(y,BODY)
                        z=.385+r*math.sin(ang)
                        vs.append((s*(w+dx),y,z))
            for i in range(20):
                fs.append((i*2,i*2+1,i*2+3,i*2+2))
                fs.append((42+i*2,42+i*2+2,42+i*2+3,42+i*2+1))
                fs.append((i*2,i*2+2,44+i*2,42+i*2))
                fs.append((i*2+1,43+i*2,45+i*2,i*2+3))
            fs.extend([(0,42,43,1),(40,41,83,82)])
            mesh("_Arch"+label+hand,vs,fs,paint)
    # Tyres are closed ring profiles, not an open tread strip.
    for a,label in zip(AXLES,("Front","Rear")):
        for s,hand in ((1,"L"),(-1,"R")):
            cx=s*.79
            profile=[(-.145,.245),(-.145,.33),(-.12,.375),(-.08,.385),
                     (.08,.385),(.12,.375),(.145,.33),(.145,.245)]
            vs=[];fs=[];N=24
            for dx,r in profile:
                vs += [(cx+dx,a+r*math.sin(i*2*math.pi/N),
                        .385+r*math.cos(i*2*math.pi/N)) for i in range(N)]
            for j in range(len(profile)):
                for i in range(N):
                    fs.append((j*N+i,j*N+(i+1)%N,
                               ((j+1)%len(profile))*N+(i+1)%N,((j+1)%len(profile))*N+i))
            mesh("_Tyre"+label+hand,vs,fs,bpy.data.materials[P+"Tyre"])
            # Closed silver hub, five broad spokes remain visible at small scale.
            vs=[];fs=[]
            for dx in (s*.115,s*.149):
                vs += [(cx+dx,a+.252*math.sin(i*2*math.pi/N),
                        .385+.252*math.cos(i*2*math.pi/N)) for i in range(N)]
            fs += [tuple(range(N-1,-1,-1)),tuple(range(N,2*N))]
            for i in range(N):
                fs.append((i,(i+1)%N,N+(i+1)%N,N+i))
            mesh("_Wheel"+label+hand,vs,fs,bpy.data.materials[P+"Silver"])
            vents=[]; vf=[]
            for k in range(5):
                start=len(vents)
                for r,ang in ((.115,k*2*math.pi/5+.10),
                              (.224,k*2*math.pi/5+.16),
                              (.224,k*2*math.pi/5+.82),
                              (.115,k*2*math.pi/5+.80)):
                    vents.append((cx+s*.1505,a+r*math.sin(ang),.385+r*math.cos(ang)))
                vf.append(tuple(range(start,start+4)))
            mesh("_WheelVents"+label+hand,vents,vf,bpy.data.materials[P+"Trim"])
    bpy.context.scene.unit_settings.system='METRIC'
    bpy.context.scene.unit_settings.scale_length=1.
    OUT.mkdir(exist_ok=True)
    bpy.context.view_layer.update()
    print("Built lower and upper body, arch lips and four closed wheels.")

def glazing():
    glass=bpy.data.materials[P+"Glass"]
    # Side windows are sampled along the exact cabin side surface then offset
    # 15 mm in X, giving 13.8-15 mm normal clearance on the side slope.
    windows=[
        ("Front", [(-.80,1.14),(-.69,1.31),(-.16,1.572),
                   (.13,1.605),(.13,1.14)]),
        ("Rear",[(.25,1.14),(.25,1.61),(.77,1.62),
                 (1.04,1.60),(1.04,1.14)]),
        ("Quarter",[(1.15,1.14),(1.15,1.585),(1.42,1.55),
                    (1.58,1.45),(1.73,1.255),(1.74,1.19),(1.68,1.15)])]
    for s,hand in ((1,"L"),(-1,"R")):
        for label,points in windows:
            # Triangulate each edge through intermediate y samples, so windows
            # follow all underlying longitudinal roof section boundaries.
            pts=[]
            for a,b in zip(points,points[1:]+points[:1]):
                steps=max(1,int(abs(b[0]-a[0])/.07))
                for i in range(steps):
                    t=i/steps
                    y=a[0]*(1-t)+b[0]*t
                    z=a[1]*(1-t)+b[1]*t
                    x,_,_=side(y,z,s)
                    pts.append((x+s*.015,y,z))
            # Centre fan prevents a nonplanar n-gon exporter approximation.
            cy=sum(p[0] for p in points)/len(points)
            cz=sum(p[1] for p in points)/len(points)
            centre=side(cy,cz,s)
            centre=(centre[0]+s*.015,cy,cz)
            v=[centre]+pts
            f=[(0,i+1,(i+1)%len(pts)+1) for i in range(len(pts))]
            mesh("_Glass"+label+hand,v,f,glass)
    # Windscreen and rear glass follow the roof support samples; offset by
    # a surface normal, rather than moving them into the supporting paint.
    for name,y0,y1 in (("Windscreen",-.858,-.255),("RearScreen",1.58,2.065)):
        ys=sorted(set([y0,y1]+[y for y,h,w in CAB if y0<y<y1]+
                      [y0+(y1-y0)*i/8 for i in range(9)]))
        us=[-.92,-.5,0,.5,.92]
        vs=[];fs=[]
        for y in ys:
            for u in us:
                p=Vector(roof(y,u))
                dy=Vector(roof(y+.0001,u))-Vector(roof(y-.0001,u))
                dx=Vector(roof(y,u+.0001))-Vector(roof(y,u-.0001))
                normal=dx.cross(dy).normalized()
                if normal.z<0: normal=-normal
                vs.append(tuple(p+normal*.015))
        for j in range(len(ys)-1):
            for i in range(len(us)-1):
                a=j*len(us)+i
                fs.append((a,a+1,a+1+len(us),a+len(us)))
        mesh("_"+name,vs,fs,glass)
    # Subdivide and fit the panels to the *triangulated* support surface as well
    # as its analytical construction. Collada triangulation must not put glass
    # into a non-planar painted support face.
    import bmesh
    from mathutils.bvhtree import BVHTree
    bvh=BVHTree.FromObject(bpy.data.objects[P+"_Hull"],
                           bpy.context.evaluated_depsgraph_get())
    for o in list(bpy.context.scene.objects):
        if o.type!='MESH' or glass not in list(o.data.materials):
            continue
        bm=bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        for iteration in range(3):
            edges=[e for e in bm.edges if e.calc_length()>.14]
            if not edges: break
            bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        for v in bm.verts:
            co,no,idx,d=bvh.find_nearest(v.co)
            v.co=co+no*.0145
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
    print("Glazing: PorscheCayenneGlass RGB", tuple(glass.diffuse_color[:3]))

def bonnet_z(x,y):
    w,h=interp(y,BODY)
    x=abs(x)
    if x<=.62:
        return h+.025-.013*x/.62
    return h+.012-.037*(x-.62)/(w-.025-.62)

def fitted_lamp(suffix, outline, material, offset):
    """Closed appliqué with the complete lens fitted above the support triangles."""
    import bmesh
    from mathutils.bvhtree import BVHTree
    bvh=BVHTree.FromObject(bpy.data.objects[P+"_Hull"],
                           bpy.context.evaluated_depsgraph_get())
    centre=(sum(x for x,y in outline)/len(outline),
            sum(y for x,y in outline)/len(outline))
    points=[centre]+outline
    bm=bmesh.new()
    verts=[bm.verts.new((x,y,bonnet_z(x,y)+.008)) for x,y in points]
    for i in range(len(outline)):
        bm.faces.new((verts[0],verts[i+1],verts[(i+1)%len(outline)+1]))
    for iteration in range(3):
        edges=[e for e in bm.edges if e.calc_length()>.11]
        if not edges: break
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.verts.ensure_lookup_table()
    vs=[]; ns=[]
    for v in bm.verts:
        co,no,idx,d=bvh.find_nearest(v.co)
        vs.append(tuple(co+no*offset))
        ns.append(no)
    indices={v:i for i,v in enumerate(bm.verts)}
    fs=[tuple(indices[v] for v in face.verts) for face in bm.faces]
    boundary=[tuple(indices[v] for v in e.verts) for e in bm.edges if e.is_boundary]
    count=len(vs)
    vs += [tuple(Vector(p)-no*(offset+.02)) for p,no in zip(vs.copy(),ns)]
    fs += [tuple(count+i for i in reversed(face)) for face in fs.copy()]
    fs += [(a,b,count+b,count+a) for a,b in boundary]
    bm.free()
    mesh(suffix,vs,fs,material)

def details():
    paint=bpy.data.materials[P+"Paint"]
    trim=bpy.data.materials[P+"Trim"]
    silver=bpy.data.materials[P+"Silver"]
    head=bpy.data.materials[P+"Headlamp"]
    red=bpy.data.materials[P+"TailLamp"]
    # Low rounded bumper valances overlap the body; the foremost point is -2.391.
    box("_FrontBumper",(0,-2.22,.51),(1.57,.342,.23),trim,.065)
    box("_RearBumper",(0,2.23,.48),(1.61,.322,.24),trim,.055)
    # Three separate 9PA nose intakes, with visible painted separations.
    box("_GrilleCentre",(0,-2.378,.767),(.83,.025,.185),trim,.038)
    for s,hand in ((1,"L"),(-1,"R")):
        box("_Grille"+hand,(s*.606,-2.377,.706),(.267,.026,.272),trim,.055)
        for i in range(3):
            box("_GrilleBar"+hand+str(i),(s*.606,-2.388,.635+i*.065),
                (.222,.006,.008),silver)
    box("_FrontPlate",(0,-2.385,.625),(.47,.012,.115),
        bpy.data.materials[P+"Plate"],.006)
    for s,hand in ((1,"L"),(-1,"R")):
        # Swept, rounded triangular/oval 9PA headlight silhouette.
        outline=[(.48,-2.35),(.53,-2.365),(.67,-2.29),(.80,-2.18),
                 (.86,-2.02),(.84,-1.89),(.78,-1.855),(.70,-1.91),(.57,-2.10)]
        for suffix,scale,m,offset in (("Seal",1.04,trim,.008),("",1.,head,.018)):
            cx=sum(p[0] for p in outline)/len(outline)
            cy=sum(p[1] for p in outline)/len(outline)
            top=[(s*(cx+(x-cx)*scale),cy+(y-cy)*scale) for x,y in outline]
            fitted_lamp("_Headlamp"+hand+suffix,top,m,offset)
        # Mirrors have a short painted mount embedded at the A-pillar.
        box("_MirrorMount"+hand,(s*.914,-.67,1.16),(.12,.13,.09),trim,.025)
        box("_Mirror"+hand,(s*1.015,-.68,1.245),(.23,.24,.145),paint,.055)
        # Horizontal door handles and the bright sill moulding.
        for label,y in (("Front",.03),("Rear",.94)):
            box("_Handle"+label+hand,(s*.94,y,1.015),(.055,.17,.032),silver,.012)
        box("_Sill"+hand,(s*.929,.13,.489),(.044,1.94,.057),silver,.012)
        # Rear clusters wrap from the shoulder onto the tailgate corners.
        vs=[]; fs=[]
        for y,zt,zb in ((1.995,1.095,.82),(2.18,1.08,.80),
                        (2.22,1.065,.795),(2.373,1.015,.785)):
            w,h=interp(y,BODY)
            vs.extend([(s*(w+.010),y,zb),(s*(w+.010),y,zt)])
        fs=[(0,1,3,2),(2,3,5,4),(4,5,7,6)]
        vs.extend([(s*.60,2.388,.785),(s*.60,2.388,1.005)])
        fs.append((6,7,9,8))
        # Explicit small quads prevent triangulation across the wrap corner.
        mesh("_TailLamp"+hand,vs,fs,red)
    box("_RearPlate",(0,2.384,.792),(.43,.013,.16),
        bpy.data.materials[P+"Plate"],.012)
    # Rear roof spoiler is fitted across the rear glass's upper boundary.
    y0,y1=1.46,1.70
    vs=[]; fs=[]
    for y in (y0,y1):
        for dz in (.008,.055):
            for u in (-.98,-.5,0,.5,.98):
                x,_,z=roof(y,u)
                vs.append((x,y,z+dz))
    for i in range(4):
        fs.extend([(i,i+1,11+i,10+i),(5+i,15+i,16+i,6+i),
                   (i,5+i,6+i,1+i),(10+i,11+i,16+i,15+i)])
    fs.extend([(0,10,15,5),(4,9,19,14)])
    mesh("_Spoiler",vs,fs,paint)
    # Thin bright belt surrounds are limited to window-base strips at sprite scale.
    for s,hand in ((1,"L"),(-1,"R")):
        box("_WindowBase"+hand,(s*.917,.46,1.122),(.018,2.50,.018),silver,.005)
    print("Added fitted bumper valances, three intakes, lamps, mirrors, handles and sill trim.")

def setup_camera(label="a"):
    # Ordinary perspective camera, not the pakset render rig.
    configs={
        "a":((6.5,-3.5,1.53),(.0,.05,.85),40),
        "b":((-5,-12,3.2),(0,0,.85),52),
        "side":((-10,-8,2.6),(0,0,.84),52),
        "rear":((6,9,2.0),(0,.1,.83),48)}
    if label.startswith("turn-"):
        angle=int(label.split("-")[1])*math.pi/4
        eye=(10*math.sin(angle),-10*math.cos(angle),3.0)
        target=(0,0,.85)
        lens=52
    else:
        eye,target,lens=configs[label]
    o=bpy.data.objects.get("ComparisonCamera")
    if not o:
        d=bpy.data.cameras.new("ComparisonCamera")
        o=bpy.data.objects.new("ComparisonCamera",d)
        bpy.context.collection.objects.link(o)
    o.location=eye
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    o.data.type='PERSP'
    o.data.lens=lens
    bpy.context.scene.camera=o
    return o

def capture(label="a",tag="core"):
    sc=bpy.context.scene
    setup_camera(label)
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=900
    sc.render.resolution_y=570
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.film_transparent=False
    shading=sc.display.shading
    shading.light='STUDIO'
    shading.studiolight_rotate_z=.4
    shading.color_type='MATERIAL'
    shading.show_shadows=True
    shading.show_cavity=True
    shading.cavity_type='BOTH'
    shading.show_specular_highlight=True
    shading.background_type='WORLD'
    sc.world.color=(.22,.22,.22)
    sc.view_settings.view_transform='Standard'
    for o in bpy.context.selected_objects: o.select_set(False)
    sc.render.filepath=str(REF/("model-"+label+"-"+tag+".png"))
    bpy.ops.render.render(write_still=True)
    print(sc.render.filepath)

def save():
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"porsche-cayenne.blend"))

def bounds():
    result={}
    for o in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        if o.type!='MESH' or not o.name.startswith(P):
            continue
        points=[o.matrix_world@Vector(v) for v in o.bound_box]
        result[o.name]={
            "min":[round(min(v[i] for v in points),6) for i in range(3)],
            "max":[round(max(v[i] for v in points),6) for i in range(3)]}
    result["OVERALL"]={
        "min":[min(b["min"][i] for b in result.values()) for i in range(3)],
        "max":[max(b["max"][i] for b in result.values()) for i in range(3)]}
    return result

def export():
    original=bounds()
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P)]
    selected=list(bpy.context.selected_objects)
    original_active=bpy.context.view_layer.objects.active
    backups=[]
    S=Matrix.Diagonal((.70942,.56754,.70942,1))
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in objects:
            old=o.data
            mw=o.matrix_world.copy()
            temp=old.copy()
            temp.transform(S@mw)
            backups.append((o,old,mw,temp))
            o.data=temp
            o.matrix_world=Matrix.Identity(4)
            o.select_set(True)
        bpy.context.view_layer.objects.active=objects[0]
        bpy.ops.wm.collada_export(filepath=str(OUT/"porsche-cayenne.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old
            o.matrix_world=mw
            bpy.data.meshes.remove(temp)
        bpy.ops.object.select_all(action='DESELECT')
        for o in selected: o.select_set(True)
        bpy.context.view_layer.objects.active=original_active
        bpy.context.view_layer.update()
    assert bounds()==original,"Metres-state restoration mismatch"
    print("Pak-scale Collada exported; original metres meshes and transforms restored.")
    print("BOUNDS_JSON",json.dumps(original,sort_keys=True))
