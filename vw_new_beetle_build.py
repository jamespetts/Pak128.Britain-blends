"""Fixed low-poly New Beetle mesh construction, metres, front -Y."""
import bpy
import math
from mathutils import Vector

PREFIX = "VWNewBeetle"


def material(name, color, roughness=0.65):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.use_nodes = True
    node = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*color, 1)
    return mat


def mesh(name, vertices, faces, mat):
    data = bpy.data.meshes.new(PREFIX + name)
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(PREFIX + name, data)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    for face in data.polygons:
        face.use_smooth = True
    return obj


def loft(name, rings, mat, cap=True):
    n = len(rings[0])
    vertices = [v for r in rings for v in r]
    faces = [(j*n+i, j*n+(i+1)%n, (j+1)*n+(i+1)%n, (j+1)*n+i)
             for j in range(len(rings)-1) for i in range(n)]
    if cap:
        faces += [tuple(reversed(range(n))), tuple((len(rings)-1)*n+i for i in range(n))]
    return mesh(name, vertices, faces, mat)


def ellipsoid(name, center, scale, mat, segments=16, rings=8):
    vertices = []
    for j in range(rings+1):
        a = math.pi*j/rings
        for i in range(segments):
            b = 2*math.pi*i/segments
            vertices.append((center[0]+scale[0]*math.sin(a)*math.cos(b),
                             center[1]+scale[1]*math.sin(a)*math.sin(b),
                             center[2]+scale[2]*math.cos(a)))
    faces = [(j*segments+i, j*segments+(i+1)%segments,
              (j+1)*segments+(i+1)%segments, (j+1)*segments+i)
             for j in range(rings) for i in range(segments)]
    return mesh(name, vertices, faces, mat)


def join(name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    objects[0].name = PREFIX + name
    return objects[0]


def build():
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material(PREFIX+"Paint", (0.13, 0.28, 0.45))
    glass = material(PREFIX+"Glass", (0.075, 0.13, 0.17), 0.3)
    tire = material(PREFIX+"Tire", (0.035, 0.038, 0.044))
    hub = material(PREFIX+"WheelSilver", (0.48, 0.50, 0.51))
    lamp = material(PREFIX+"Headlight", (0.85, 0.88, 0.78))
    red = material(PREFIX+"Taillight", (0.56, 0.025, 0.018))
    white = material(PREFIX+"Plate", (0.82, 0.82, 0.73))
    # Body stations measured proportionally from the supplied oblique photographs.
    stations = [
        (-2.064,.43,.49),(-1.98,.63,.65),(-1.80,.73,.78),
        (-1.60,.77,.85),(-1.40,.79,.90),(-1.2575,.80,.92),
        (-1.08,.80,.94),(-.90,.79,.94),(-.70,.77,.92),
        (-.50,.76,.90),(0,.76,.88),(.50,.77,.90),
        (.75,.78,.92),(.95,.79,.93),(1.10,.80,.92),
        (1.2575,.80,.90),(1.45,.79,.86),(1.65,.75,.79),
        (1.83,.67,.68),(1.98,.54,.56),(2.064,.36,.43)]
    rings = []
    for y,w,t in stations:
        arch = .22
        for wy in [-1.2575,1.2575]:
            d = abs(y-wy)
            if d < .35:
                arch = max(arch, .321+math.sqrt(.35**2-d*d))
        rings.append([(-.48*w,y,.22),(-w,y,arch),(-w,y,max(arch+.035,t-.15)),
                      (-.82*w,y,t-.015),(0,y,t),(.82*w,y,t-.015),
                      (w,y,max(arch+.035,t-.15)),(w,y,arch),(.48*w,y,.22)])
    parts = [loft("Body",rings,paint)]
    # One continuous domed canopy rather than a separate rectangular cabin.
    profile = [(-1.26,.52,.92),(-1.10,.60,1.10),(-.90,.65,1.27),
               (-.65,.68,1.40),(-.35,.69,1.477),(0,.69,1.498),
               (.35,.68,1.47),(.65,.66,1.39),(.90,.62,1.28),
               (1.12,.57,1.14),(1.34,.50,.99),(1.49,.39,.89)]
    canopy=[]
    for y,w,t in profile:
        canopy.append([(w*math.sin(-math.pi/2+math.pi*i/16),y,
                        .85+(t-.85)*math.cos(-math.pi/2+math.pi*i/16))
                       for i in range(17)])
    parts.append(loft("Roof",canopy,paint))
    # Four curved wings, incorporated into the body object.
    for s in [-1,1]:
        for wy in [-1.2575,1.2575]:
            rr=[]
            for j in range(21):
                a=math.pi*j/20
                rr.append([(s*x, wy+r*math.cos(a), .321+r*math.sin(a))
                           for x,r in [(.64,.35),(.825,.35),(.862,.385),
                                       (.83,.465),(.70,.51),(.62,.46)]])
            parts.append(loft("Wing",rr,paint))
    body=join("Body",parts)

    def shape(y):
        for (ya,wa,ta),(yb,wb,tb) in zip(profile,profile[1:]):
            if ya <= y <= yb:
                f=(y-ya)/(yb-ya)
                return wa+(wb-wa)*f,ta+(tb-ta)*f
        return profile[-1][1:]

    def point(y,a):
        w,t=shape(y)
        # Match the actual faceted canopy, rather than intersecting a second dome.
        step=(a+math.pi/2)/(math.pi/16)
        index=min(15,max(0,int(step)))
        f=step-index
        aa=-math.pi/2+math.pi*index/16
        ab=aa+math.pi/16
        sx=math.sin(aa)*(1-f)+math.sin(ab)*f
        cz=math.cos(aa)*(1-f)+math.cos(ab)*f
        return ((w+.014)*sx,y,.85+(t-.85)*cz+.014)

    patches=[]
    for s in [-1,1]:
        for low,high in [(-.94,.05),(.13,1.17)]:
            rr=[]
            for j in range(9):
                y=low+(high-low)*j/8
                rr.append([point(y,s*a) for a in [.66,.84,1.02,1.20,1.39]])
            patches.append(loft("SideGlass",rr,glass,False))
    for low,high in [(-1.17,-.59),(.79,1.40)]:
        rr=[]
        for j in range(7):
            y=low+(high-low)*j/6
            rr.append([point(y,-1.08+2.16*i/12) for i in range(13)])
        patches.append(loft("Screen",rr,glass,False))
    join("Glazing",patches)

    for side in [-1,1]:
        for wy in [-1.2575,1.2575]:
            rr=[]
            for x,r in [(side*.638,.29),(side*.65,.321),
                        (side*.82,.321),(side*.844,.285)]:
                rr.append([(x,wy+r*math.cos(2*math.pi*i/20),
                            .321+r*math.sin(2*math.pi*i/20)) for i in range(20)])
            wheel=loft("Wheel",rr,tire)
            cap=ellipsoid("Hub",(side*.846,wy,.321),(.009,.205,.205),hub)
            join("Wheel", [wheel,cap])
    bumpers=[]
    for y in [-1.99,1.99]:
        bumpers.append(ellipsoid("Bumper",(0,y,.38),(.56,.074,.11),paint))
    join("Bumpers",bumpers)
    headlights=[]
    tails=[]
    for s in [-1,1]:
        headlights.append(ellipsoid("Headlight",(s*.57,-1.784,.73),
                                   (.145,.075,.147),lamp))
        tails.append(ellipsoid("TailLight",(s*.57,1.79,.65),
                              (.118,.062,.126),red))
    join("Headlamps",headlights)
    join("TailLamps",tails)
    plates=[]
    for y in [-2.052,2.052]:
        plates.append(ellipsoid("Plate",(0,y,.40),(.23,.011,.065),white))
    join("Plates",plates)
    mirrors=[]
    for s in [-1,1]:
        mirrors.append(ellipsoid("Mirror",(s*.735,-.91,.99),(.12,.12,.065),paint))
        mirrors.append(ellipsoid("MirrorStem",(s*.65,-.91,.96),(.10,.045,.04),paint))
    join("Mirrors",mirrors)
    scene=bpy.context.scene
    scene.unit_settings.scale_length=1
    # Workbench is used only for modelling evidence, not pakset rendering.
    try:
        scene.render.engine="BLENDER_WORKBENCH"
    except TypeError as exc:
        raise RuntimeError("Workbench is required for modelling evidence: "+str(exc))
    shading=scene.display.shading
    for prop,value in [("light","STUDIO"),("color_type","MATERIAL"),
                       ("background_type","WORLD")]:
        choices={item.identifier for item in shading.bl_rna.properties[prop].enum_items}
        if value not in choices:
            raise RuntimeError("Unsupported shading option "+prop+": "+str(choices))
        setattr(shading,prop,value)
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=True
    scene.world.color=(.14,.14,.14)
    bpy.ops.object.select_all(action="DESELECT")
    return body


if __name__ == "__main__":
    build()
