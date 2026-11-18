"""Fixed Golf V five-door mesh operations, measured against the two local photographs."""
import bpy
import bmesh
import math
from mathutils import Vector

P = "VWGolfMk5"
# y, half width, underside, waist height, roof half width, crown height
SECTIONS = [
    (-2.102,.695,.31,.685,.610,.785),
    (-1.98,.824,.255,.76,.735,.850),
    (-1.62,.867,.245,.885,.767,.935),
    (-1.04,.8795,.245,.975,.774,1.015),
    (-.81,.878,.245,.994,.734,1.215),
    (-.49,.872,.245,1.012,.667,1.447),
    (-.10,.869,.245,1.025,.677,1.479),
    (.51,.870,.245,1.035,.681,1.474),
    (1.08,.871,.245,1.042,.658,1.438),
    (1.37,.861,.245,1.035,.637,1.377),
    (1.79,.830,.255,.985,.710,1.063),
    (2.02,.782,.285,.865,.704,.947),
    (2.102,.692,.32,.695,.625,.835),
]

def mat(suffix, rgb, rough=.45, metallic=0):
    name=P+suffix
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True
    n=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    n.inputs["Base Color"].default_value=(*rgb,1)
    n.inputs["Roughness"].default_value=rough
    n.inputs["Metallic"].default_value=metallic
    m.diffuse_color=(*rgb,1)
    return m

def mesh(name, vertices, faces, material):
    me=bpy.data.meshes.new(P+name)
    me.from_pydata(vertices,[],faces); me.update()
    ob=bpy.data.objects.new(P+name,me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(material)
    return ob

def normals(ob):
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(ob.data); bm.free()

def join(obs,name):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.ops.object.join()
    obs[0].name=P+name
    return obs[0]

def panel(name, pts, material):
    return mesh(name,pts,[tuple(range(len(pts)))],material)

def surface_panel(name, pts, material, body, axis, sign, offset=.018):
    """Subdivide a panel, ray-project it to the skin, and offset it outwards."""
    from mathutils.bvhtree import BVHTree
    from mathutils.geometry import tessellate_polygon
    # Triangulate in the viewing plane so projected polygons remain well formed.
    coords=[Vector(p) for p in pts]
    for p in coords: p[axis]=0
    tris=tessellate_polygon([coords])
    faces=[tuple(p if isinstance(p,int) else min(range(len(coords)),key=lambda j:(coords[j]-p).length)
                 for p in tri) for tri in tris]
    ob=mesh(name,[tuple(p) for p in coords],faces,material)
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=14,use_grid_fill=True)
    src=bmesh.new(); src.from_mesh(body.data)
    tree=BVHTree.FromBMesh(src)
    for v in bm.verts:
        origin=v.co.copy(); origin[axis]=sign*4
        direction=Vector((0,0,0)); direction[axis]=-sign
        hit,normal,index,dist=tree.ray_cast(origin,direction)
        if hit is None: raise RuntimeError((name,tuple(origin)))
        v.co=hit; v.co[axis]+=sign*offset
    bm.to_mesh(ob.data); bm.free(); src.free()
    return ob

def section(y):
    for a,b in zip(SECTIONS,SECTIONS[1:]):
        if a[0] <= y <= b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return [a[i]*(1-t)+b[i]*t for i in range(1,6)]
    raise ValueError(y)

def top(x,y):
    w,bot,belt,rw,z=section(y)
    return z-.035*abs(x)/rw

def side_x(y,z):
    w,bot,belt,rw,roof=section(y)
    return w+(rw-w)*(z-belt)/(roof-.035-belt)

def build_base():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint=mat("Paint",(.64,.66,.67),.31,.12)
    rubber=mat("Rubber",(.023,.026,.030),.8)
    chrome=mat("Chrome",(.67,.70,.73),.25,.65)
    black=mat("Black",(.018,.022,.027))
    lamps=mat("Headlamp",(.72,.82,.87),.22,.2)
    tail=mat("Tail",(.67,.016,.025),.28)
    plate=mat("Plate",(.89,.90,.82))
    verts=[]
    for y,w,b,wa,rw,ro in SECTIONS:
        verts.extend([(-w,y,b),(-w,y,wa),(-rw,y,ro-.035),
                      (0,y,ro),(rw,y,ro-.035),(w,y,wa),
                      (w,y,b),(0,y,b)])
    faces=[tuple(reversed(range(8)))]
    for j in range(len(SECTIONS)-1):
        for k in range(8):
            faces.append((j*8+k,j*8+(k+1)%8,(j+1)*8+(k+1)%8,(j+1)*8+k))
    faces.append(tuple((len(SECTIONS)-1)*8+k for k in range(8)))
    body=mesh("Body",verts,faces,paint); normals(body)
    for i,(y,s) in enumerate((y,s) for y in (-1.30,1.278) for s in (-1,1)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.329,depth=.36,
            location=(s*.845,y,.317),rotation=(0,math.pi/2,0))
        cut=bpy.context.object
        bpy.context.view_layer.objects.active=body
        mod=body.modifiers.new("WheelArch","BOOLEAN"); mod.object=cut
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cut,do_unlink=True)
        bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=.317,depth=.218,
            location=(s*.753,y,.317),rotation=(0,math.pi/2,0))
        tyre=bpy.context.object; tyre.data.materials.append(rubber)
        bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=.218,depth=.012,
            location=(s*.865,y,.317),rotation=(0,math.pi/2,0))
        hub=bpy.context.object; hub.data.materials.append(chrome)
        wheel=join([tyre,hub],"Wheel"+str(i+1))
    # Large swept headlamps rise towards the outer rear edge of the bonnet.
    heads=[]; tails=[]
    for s in (-1,1):
        heads.append(panel("Headlamp",[(s*.325,-2.077,.765),(s*.735,-2.013,.765),
            (s*.806,-1.91,.845),(s*.779,-1.665,.925),
            (s*.570,-1.80,.915),(s*.385,-1.985,.83)],lamps))
        tails.append(panel("TailLamp",[(s*.39,2.073,.79),(s*.719,2.03,.77),
            (s*.811,1.87,.86),(s*.802,1.80,1.00),(s*.50,1.98,.94)],tail))
    for group,sign in [(heads,-1),(tails,1)]:
        for i,ob in enumerate(group):
            group[i]=surface_panel(ob.name,[tuple(v.co) for v in ob.data.vertices],
                                   ob.data.materials[0],body,1,sign,.022)
            bpy.data.objects.remove(ob,do_unlink=True)
    join(heads,"Headlamps"); join(tails,"TailLamps")
    # Black lower valances and rub strips; joined disconnected components.
    trim=[
        panel("FrontValance",[(-.65,-2.081,.36),(.65,-2.081,.36),
            (.72,-2.05,.48),(-.72,-2.05,.48)],black),
        panel("RearValance",[(-.68,2.079,.32),(.68,2.079,.32),
            (.77,2.052,.52),(-.77,2.052,.52)],black)]
    for s in (-1,1):
        trim.append(panel("BumperStrip",[(s*.40,-2.098,.60),(s*.76,-2.025,.60),
            (s*.77,-2.025,.665),(s*.40,-2.098,.665)],black))
        trim.append(panel("DoorStrip",[(s*.884,-.83,.59),(s*.884,.87,.59),
            (s*.884,.87,.635),(s*.884,-.83,.635)],black))
    for i,ob in enumerate(trim):
        axis=0 if "DoorStrip" in ob.name else 1
        sign=1 if sum(v.co[axis] for v in ob.data.vertices)>0 else -1
        trim[i]=surface_panel("BumperSkin",[tuple(v.co) for v in ob.data.vertices],
                              black,body,axis,sign)
        bpy.data.objects.remove(ob,do_unlink=True)
    join(trim,"Bumpers")
    grill=[
        panel("Grille",[(-.36,-2.111,.685),(.36,-2.111,.685),
            (.42,-2.085,.807),(-.42,-2.085,.807)],black),
        panel("ChromeStrip",[(-.405,-2.097,.78),(.405,-2.097,.78),
            (.42,-2.097,.80),(-.42,-2.097,.80)],chrome)]
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,
        location=(0,-2.115,.76))
    badge=bpy.context.object; badge.scale=(.085,.015,.085)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    badge.data.materials.append(chrome); grill.append(badge)
    join(grill,"Grille")
    join([panel("FrontPlate",[(-.23,-2.105,.505),(.23,-2.105,.505),
        (.23,-2.105,.605),(-.23,-2.105,.605)],plate),
        panel("RearPlate",[(-.23,2.11,.55),(.23,2.11,.55),
        (.23,2.11,.66),(-.23,2.11,.66)],plate)],"Plates")
    mirrors=[]
    for s in (-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,
            radius=1,location=(s*.843,-.78,1.052))
        ob=bpy.context.object; ob.scale=(.0365,.115,.060)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.data.materials.append(paint); mirrors.append(ob)
    join(mirrors,"Mirrors")
    for ob in bpy.context.scene.objects:
        if ob.type=="MESH": normals(ob)
    bpy.context.scene.unit_settings.scale_length=1
    # Workbench inspection only; pakset rendering is left to Blender 2.79.
    sc=bpy.context.scene
    try: sc.render.engine="BLENDER_WORKBENCH"
    except TypeError: pass
    sc.display.shading.light="STUDIO"
    sc.display.shading.color_type="MATERIAL"
    sc.display.shading.show_shadows=True
    sc.display.shading.show_cavity=True
    sc.display.shading.background_type="WORLD"
    sc.world.color=(.14,.14,.14)
    print("BASE_OBJECTS",len(sc.objects))

def build_glazing():
    glass=mat("Glass",(.033,.072,.106),.22,.18)
    panels=[]
    # A separate top panel follows each body-section break. Vertical offset is
    # .018 m: normal separation .012-.018 m on both sloped screens.
    for name,ys,widths in [
        ("Windscreen",[-1.005,-.81,-.52],[.714,.683,.620]),
        ("HatchGlass",[1.395,1.60,1.765],[.586,.615,.654])]:
        vs=[]
        for y,width in zip(ys,widths):
            for x in (-width,0,width):
                vs.append((x,y,top(x,y)+.018))
        fs=[]
        for j in range(len(ys)-1):
            for k in range(2):
                a=j*3+k
                fs.append((a,a+1,a+4,a+3))
        panels.append(mesh(name,vs,fs,glass))
    # Each door window is its own detached mesh island, outside the side skin.
    for s in (-1,1):
        for name,rows in [
            ("FrontDoorGlass",[(-.97,1.035,1.047),(-.81,1.037,1.163),
                (-.49,1.049,1.390),(-.10,1.060,1.418),(.14,1.063,1.416)]),
            ("RearDoorGlass",[(.23,1.065,1.415),(.51,1.070,1.414),
                (1.08,1.075,1.378),(1.245,1.071,1.342)])]:
            pts=[]
            for y,low,high in rows:
                pts.append((s*1.2,y,low))
            for y,low,high in reversed(rows):
                pts.append((s*1.2,y,high))
            panels.append(surface_panel(name,pts,glass,
                          bpy.data.objects[P+"Body"],0,s,.016))
    glazing=join(panels,"Glazing"); normals(glazing)
    # Axis projection can meet the upper A-pillar at a shallow angle. Enforce
    # the requested spacing along the actual body normal, not along that axis.
    from mathutils.bvhtree import BVHTree
    skin=bmesh.new(); skin.from_mesh(bpy.data.objects[P+"Body"].data)
    tree=BVHTree.FromBMesh(skin)
    bm=bmesh.new(); bm.from_mesh(glazing.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2,use_grid_fill=True)
    def space_vertex(v):
        for repeat in range(6):
            hit,n,index,d=tree.find_nearest(v.co)
            v.co=hit+n*.016
            hit,n,index,d=tree.find_nearest(v.co)
            if (v.co-hit).dot(n)>.012: break
    for v in bm.verts: space_vertex(v)
    # Refine only triangles crossing a change of body plane; their interiors
    # must satisfy the spacing rule as well as their vertices.
    for repeat in range(6):
        bad=[]
        for f in bm.faces:
            p=f.calc_center_median(); hit,n,index,d=tree.find_nearest(p)
            if (p-hit).dot(n)<.0105: bad.append(f)
        if not bad: break
        edges=list({e for f in bad for e in f.edges})
        bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
        for v in bm.verts: space_vertex(v)
    bm.to_mesh(glazing.data); bm.free(); skin.free()
    normals(glazing)
    glazing["window_offset_metres"]=.016
    glazing["offset_direction"]="body_surface_normal"
    print("COMPLETE_OBJECTS",len(bpy.context.scene.objects))

if __name__=="__main__":
    build_base()
