"""Silver Cloud I radiator-only variant of the saved Bentley S1; live Blender 4.5 MCP."""
from pathlib import Path
exec(compile((Path(__file__).parent/"rolls_royce_silver_ghost_mesh.py").read_text(),
             "rolls_royce_silver_ghost_mesh.py","exec"))
import hashlib
import struct
from array import array
P="RollsRoyceSilverCloudI"
SOURCE_PREFIX="BentleyS1"
SOURCE=OUT/"bentley-s1.blend"
TARGET=OUT/"rolls-royce-silver-cloud-i.blend"
REF=OUT.parent/"references/rolls-royce-silver-cloud-i"
REPLACED={"_GrilleSurround","_GrilleCore","_GrilleBars"}

def normalized_name(name):
    for prefix in (SOURCE_PREFIX,P):
        if name.startswith(prefix):return name[len(prefix):]
    return name

def geometry_digest(o):
    h=hashlib.sha256()
    h.update(array('d',[v for row in o.matrix_world for v in row]).tobytes())
    h.update(array('f',[v for p in o.data.vertices for v in p.co]).tobytes())
    for f in o.data.polygons:
        h.update(struct.pack("<II",len(f.vertices),f.material_index))
        h.update(array('I',f.vertices).tobytes())
    h.update(json.dumps([(m.name,m.type,m.show_viewport,m.show_render) for m in o.modifiers]).encode())
    return h.hexdigest()

def material_snapshot():
    result={}
    for m in bpy.data.materials:
        if not (m.name.startswith(P) or m.name.startswith(SOURCE_PREFIX)):continue
        values={"diffuse":list(m.diffuse_color),"roughness":m.roughness,"metallic":m.metallic}
        if m.use_nodes:
            for node in m.node_tree.nodes:
                if node.type=="BSDF_PRINCIPLED":
                    for key in ("Base Color","Metallic","Roughness","Specular IOR Level"):
                        socket=node.inputs.get(key)
                        if socket:
                            value=socket.default_value
                            values[key]=list(value) if hasattr(value,"__len__") else value
        result[normalized_name(m.name)]=values
    return result

def snapshot_source():
    assert Path(bpy.data.filepath).resolve()==TARGET.resolve(),"Save the new copy before taking its baseline"
    meshes={normalized_name(o.name):geometry_digest(o) for o in bpy.context.scene.objects
            if o.type=="MESH" and o.name.startswith(SOURCE_PREFIX)}
    assert meshes,"The source S1 objects have not been loaded"
    return {"source":str(SOURCE),"source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "meshes":meshes,"materials":material_snapshot()}

def verify_copy(baseline):
    assert Path(bpy.data.filepath).resolve()==TARGET.resolve(),"Variant operations may only write the copy"
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==baseline["source_sha256"],"S1 source file changed"
    failures=[];count=0
    for suffix,digest in baseline["meshes"].items():
        if suffix in REPLACED:continue
        o=bpy.data.objects.get(P+suffix) or bpy.data.objects.get(SOURCE_PREFIX+suffix)
        if o is None or geometry_digest(o)!=digest:failures.append(suffix)
        count+=1
    assert not failures,("Carried geometry changed",failures)
    assert material_snapshot()==baseline["materials"],"A carried material's appearance changed"
    print("CARRIED_GEOMETRY_IDENTICAL",count,"meshes; vertices, faces, material indices and transforms")
    print("CARRIED_MATERIAL_APPEARANCE_IDENTICAL True")
    print("S1_SOURCE_SHA256_UNCHANGED",baseline["source_sha256"])

def object_box(o):
    points=[o.matrix_world@Vector(v) for v in o.bound_box]
    return ([round(min(p[i] for p in points),6) for i in range(3)],
            [round(max(p[i] for p in points),6) for i in range(3)])

def rename_copy():
    assert Path(bpy.data.filepath).resolve()==TARGET.resolve()
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(SOURCE_PREFIX):
            before=object_box(o);old=o.name;new=P+o.name[len(SOURCE_PREFIX):]
            assert bpy.data.objects.get(new) is None
            o.name=new
            after=object_box(o)
            print("RENAME_BOUNDS",old,before,"->",new,after)
            assert before==after
    for data in bpy.data.meshes:
        if data.name.startswith(SOURCE_PREFIX):data.name=P+data.name[len(SOURCE_PREFIX):]
    for m in bpy.data.materials:
        if m.name.startswith(SOURCE_PREFIX):
            name=P+m.name[len(SOURCE_PREFIX):]
            assert bpy.data.materials.get(name) is None
            m.name=name
    assert bpy.data.materials[P+"Paint"].name=="RollsRoyceSilverCloudIPaint"
    assert bpy.data.materials[P+"Glass"].name=="RollsRoyceSilverCloudIGlass"
    assert tuple(bpy.data.materials[P+"Glass"].diffuse_color[:3])==(0.,0.,0.)

def make_radiator():
    bright=bpy.data.materials[P+"Brightwork"]
    dark=bpy.data.materials[P+"GrilleDark"]
    for suffix in REPLACED|{"_Mascot"}:
        o=bpy.data.objects.get(P+suffix)
        if o:bpy.data.objects.remove(o,do_unlink=True)
    # Straight-sided, flat-topped bar opening beneath the shallow angular RR cap.
    outline=[(-.335,.355),(-.36,.390),(-.36,1.095),(0,1.205),
             (.36,1.095),(.36,.390),(.335,.355)]
    outline=[(x*.90,z) for x,z in outline]
    vs=[(x,y,z) for y in (-2.644,-2.568) for x,z in outline]
    n=len(outline);fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]
    fs += [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    mesh("_GrilleSurround",vs,fs,bright)
    mesh("_GrilleCore",[(-.2835,-2.653,.390),(-.2835,-2.653,1.075),
                        (.2835,-2.653,1.075),(.2835,-2.653,.390)],[(0,1,2,3)],dark)
    names=[]
    for i in range(9):
        name="_RRBar"+str(i)
        box(name,((i-4)*.0594,-2.653,.730),(.0135,.026,.690),bright,.003)
        names.append(name)
    join("_GrilleBars",names)
    # Small, simplified Spirit: plinth, inclined figure and swept-back drapery.
    p=Parts()
    p.rod((0,-2.600,1.195),(0,-2.600,1.222),.020,12)
    p.rod((0,-2.600,1.219),(0,-2.609,1.255),.007,8)
    p.rod((0,-2.608,1.251),(0,-2.618,1.268),.006,8)
    p.make("_MascotFigure",bright)
    c=Vector((0,-2.621,1.273));r=.010
    vs=[tuple(c+Vector(v)*r) for v in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
    mesh("_MascotHead",vs,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),
                           (2,0,5),(1,2,5),(3,1,5),(0,3,5)],bright)
    vs=[];fs=[]
    for s in (-1,1):
        start=len(vs)
        tri=[(s*.003,-2.607,1.251),(s*.045,-2.545,1.285),(s*.016,-2.575,1.242)]
        vs.extend(tri);vs.extend((x,y,z-.003) for x,y,z in tri)
        fs.extend([tuple(start+i for i in f) for f in
                   ((0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0))])
    mesh("_MascotDrapery",vs,fs,bright)
    join("_Mascot",["_MascotFigure","_MascotHead","_MascotDrapery"])

def apply_variant(baseline):
    verify_copy(baseline)
    rename_copy()
    audit=[(o.name,o.type) for o in bpy.context.scene.objects
           if o.type=="FONT" or any(word in o.name.lower() for word in ("badge","logo","mascot"))]
    print("SOURCE_BADGE_AUDIT",audit)
    assert not audit,"Review pre-existing badge/mascot objects rather than modifying blindly"
    make_radiator()
    verify_copy(baseline)
    b=bounds()["OVERALL"]
    assert b=={"min":[-.9145,-2.692,0.],"max":[.9145,2.692,1.6]},b
    print("OVERALL_BOUNDS_IDENTICAL",b)
    print("HUBCAPS_UNCHANGED True; plain concentric chrome caps; no manufacturer glyphs")

def camera(label):
    configs={
      "a":((-3.2,-6.4,2.3),(0,-.15,.78),34),
      "b":((-5.1,-5.8,2.15),(0,-.15,.78),36),
      "c":((-1.4,-6.8,1.85),(0,-.3,.78),35),
      "rear":((5.5,-6.0,2.0),(0,-.25,.78),36),
      "side":((-4.2,-6.5,2.2),(0,-.2,.78),35)}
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

def capture(label,tag="gateb1"):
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
    assert Path(bpy.data.filepath).resolve()==TARGET.resolve()
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET))

def export_pak():
    assert Path(bpy.data.filepath).resolve()==TARGET.resolve()
    before=bounds();backups=[]
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH" and o.name.startswith(P)]
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in meshes:
            old=o.data;mw=o.matrix_world.copy();temp=old.copy()
            temp.transform(Matrix.Diagonal((.70942,.56754,.70942,1))@mw)
            backups.append((o,old,mw,temp));o.data=temp;o.matrix_world=Matrix.Identity(4);o.select_set(True)
        bpy.context.view_layer.objects.active=meshes[0]
        bpy.ops.wm.collada_export(filepath=str(OUT/"rolls-royce-silver-cloud-i.dae"),
                                  check_existing=False,selected=True)
    finally:
        for o,old,mw,temp in backups:
            o.data=old;o.matrix_world=mw;bpy.data.meshes.remove(temp)
        bpy.context.view_layer.update()
    assert bounds()==before
    print("METRES_MESHES_AND_TRANSFORMS_RESTORED True")
