"""Photo-referenced Anglia mesh construction for the live Blender 4.5 editor.

Metres; X width, front -Y, Z up. No rendering or file writes on import.
References: citycars/handoff-assets/anglia-refs/, especially AL-17-79 pic7,
1963 Ford Anglia 105E 1.0 Rear, and 1963 Saloon (15316029686).
100E: Ford Anglia 100E (1958) (49383021388), 1956 Ford Anglia 100E 1.2
Rear (1), and 1956 Ford Anglia 100E 1.2 Front.
Overall dimensions retained from the existing project specification.

Use build_105e() or build_100e() in a NEW live Blender scene; do not rebuild
over a hand-edited master. Save the metres source under citycars/4.5/.
In a fresh MCP call, set P to the appropriate object prefix and call
export_pak(absolute_dae_path). It restores the original unscaled meshes.
Stage B uses stageB_car_prepare.py and stageB_car_render.py with the
matching citycars/ford-anglia-<model>-colours.json list.
"""
import math
import bpy
import bmesh
from mathutils import Vector

P = "FordAnglia105E"
M = {}


def material(role, colour, roughness=0.45, metallic=0):
    name = P + role
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    node = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    node.inputs["Base Color"].default_value = (*colour, 1)
    node.inputs["Roughness"].default_value = roughness
    node.inputs["Metallic"].default_value = metallic
    m.diffuse_color = (*colour, 1)
    M[role] = m
    return m


def materials():
    material("Paint", (0.29, 0.47, 0.59))
    material("Glass", (0.035, 0.065, 0.085), 0.18)
    material("Rubber", (0.018, 0.021, 0.024), 0.8)
    material("Chrome", (0.65, 0.69, 0.72), 0.22, 0.8)
    material("Lens", (0.86, 0.87, 0.81), 0.2)
    material("Amber", (0.87, 0.29, 0.015), 0.2)
    material("Red", (0.58, 0.015, 0.02), 0.2)
    material("Grille", (0.10, 0.12, 0.13), 0.6)


def mesh(name, verts, faces, roles="Paint"):
    me = bpy.data.meshes.new(P + "_" + name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(P + "_" + name, me)
    bpy.context.scene.collection.objects.link(ob)
    keys = list(M)
    for key in keys:
        me.materials.append(M[key])
    if isinstance(roles, str):
        roles = [roles] * len(faces)
    for face, role in zip(me.polygons, roles):
        face.material_index = keys.index(role)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(me)
    bm.free()
    return ob


def curve(table, y):
    for (a, v), (b, w) in zip(table, table[1:]):
        if a <= y <= b:
            return v + (w - v) * (y - a) / (b - a)
    return table[0][1] if y < table[0][0] else table[-1][1]


def loft(name, rings, role="Paint", caps=True):
    n = len(rings[0])
    verts = [p for ring in rings for p in ring]
    faces = []
    for k in range(len(rings) - 1):
        for j in range(n):
            a, b = k * n + j, k * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    if caps:
        faces.extend([tuple(reversed(range(n))),
                      tuple(range((len(rings) - 1) * n, len(rings) * n))])
    return mesh(name, verts, faces, role)


def tube(name, points, radius, role="Chrome", segments=8):
    rings = []
    for k, p in enumerate(points):
        p = Vector(p)
        d = Vector(points[min(k + 1, len(points) - 1)]) - Vector(points[max(k - 1, 0)])
        d.normalize()
        u = d.cross(Vector((0, 0, 1)))
        if u.length < 0.01:
            u = d.cross(Vector((0, 1, 0)))
        u.normalize()
        v = d.cross(u).normalized()
        rings.append([p + radius * (u * math.cos(i * math.tau / segments)
                                   + v * math.sin(i * math.tau / segments))
                      for i in range(segments)])
    return loft(name, rings, role)


def rounded(poly, cut=0.06, steps=3):
    result = []
    for k, p in enumerate(poly):
        p = Vector(p)
        a, b = Vector(poly[k - 1]), Vector(poly[(k + 1) % len(poly)])
        a, b = p.lerp(a, cut), p.lerp(b, cut)
        for i in range(steps + 1):
            t = i / steps
            result.append((1-t)**2*a + 2*t*(1-t)*p + t*t*b)
    return result


def panel(name, outer, normal, role="Glass", rounding=0.06):
    """Opaque glazing/lens inset with two concentric trim strips."""
    poly = rounded(outer, rounding)
    c = sum(poly, Vector()) / len(poly)
    normal = Vector(normal)
    rings = [[c + (p-c)*scale + normal*offset for p in poly]
             for scale, offset in ((1, 0.006), (0.975, 0.008), (0.94, 0.009))]
    n = len(poly)
    verts = [p for ring in rings for p in ring]
    faces, roles = [], []
    for k, mat in enumerate(("Chrome", "Rubber")):
        for j in range(n):
            faces.append((k*n+j, k*n+(j+1)%n, (k+1)*n+(j+1)%n, (k+1)*n+j))
            roles.append(mat)
    faces.append(tuple(range(2*n, 3*n)))
    roles.append(role)
    return mesh(name, verts, faces, roles)


AXLES = (-1.19, 1.109)
R = 0.287
WIDTH = [(-1.88, .66), (-1.76, .706), (-1.19, .7255), (-.77, .7255),
         (.7, .7255), (1.109, .718), (1.75, .695), (1.89, .67)]
SHOULDER = [(-1.88, .865), (-1.70, .900), (-.77, .947),
            (.8, .947), (1.12, .935), (1.65, .962), (1.89, .988)]
DECK = [(-1.88, .775), (-1.70, .815), (-.77, .943), (.95, .925),
        (1.12, .891), (1.5, .884), (1.75, .855), (1.89, .801)]


def lower(y):
    z = .267
    for axle in AXLES:
        d = abs(y-axle)
        if d < .348:
            z = max(z, .287 + .335 * math.sqrt(1-(d/.348)**2))
    return z


def hull():
    ys = {p[0] for table in (WIDTH, SHOULDER, DECK) for p in table}
    for a in AXLES:
        ys.update(a + .348 * math.cos(i*math.pi/20) for i in range(21))
    ys.update((-.5, 0, .3, .98, 1.3, 1.8))
    rings = []
    for y in sorted(ys):
        w, sh, deck, bottom = curve(WIDTH,y), curve(SHOULDER,y), curve(DECK,y), lower(y)
        half = [(0, .225), (.45, .225), (w-.07, bottom),
                (w-.025, bottom+.008), (w, .72),
                (w-.01, sh-.025), (w-.052, sh),
                (w-.145, min(sh-.003,deck+.015+.075*max(0,min(1,(-.90-y)/.70))))
                if y < -.90 else (w-.145,deck+.015),
                (.34, deck+.015), (0, deck+.022)]
        # Side panels stay continuous above the arch. Underside remains inboard.
        rings.append([(x,y,z) for x,z in half] +
                     [(-x,y,z) for x,z in reversed(half[1:-1])])
    return loft("Hull", rings)


def side_x(z):
    return .660 - (z-.94)/(.425)*.080


def screen(name, base_y, base_z, roof_y, roof_z, crown, base_width=.660, roof_width=None):
    roof_width = side_x(roof_z) if roof_width is None else roof_width
    def surface(u,v):
        w = base_width + (roof_width-base_width)*v
        return (u*w,base_y+(roof_y-base_y)*v,
                base_z+v*(roof_z-base_z+crown*curve([(0,1),(.72,.75),(1,0)],abs(u))))
    # Keep the crowned outer boundary sampled, including the roof's exact
    # cross-section breaks. A four-corner boundary would leave a gap at its crown.
    us = sorted(set([i/30 for i in range(-30,31)] + [-.72,.72]))
    vs = [i/40 for i in range(41)]
    n = len(us)
    verts = [surface(u,v) for v in vs for u in us]
    faces,roles = [],[]
    for j in range(len(vs)-1):
        for i in range(n-1):
            faces.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i))
            u,v=(us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2
            # Rounded rectangle signed distance in approximate screen metres.
            qx,qz=abs(u)*.6-(.575-.035),abs(v-.5)*.4-(.181-.035)
            d=math.hypot(max(qx,0),max(qz,0))+min(max(qx,qz),0)-.035
            roles.append("Paint" if d>0 else
                         "Chrome" if d>-.007 else
                         "Rubber" if d>-.015 else "Glass")
    return mesh(name,verts,faces,roles)


def cabin():
    stations = [(-.79,.935,0), (-.49,1.350,.048), (-.39,1.370,.056),
                (.25,1.380,.056), (.98,1.350,.052), (1.13,1.330,.042)]
    # Roof and windscreen are one capped volume, with an explicit reverse-rake rear.
    rings = []
    for y,z,crown in stations:
        base = .930
        w = side_x(z)
        half = [(0,base), (.660,base), (w,z), (w*.72,z+crown*.75),
                (0,z+crown)]
        rings.append([(x,y,zz) for x,zz in half] +
                     [(-x,y,zz) for x,zz in reversed(half[1:-1])])
    # The last section has a different foot station, forward of the roof edge.
    for i in (0,1,7):
        x,y,z = rings[-1][i]
        rings[-1][i] = (x,.99,z)
    ob = loft("Cabin", rings)
    # Replace the windscreen-band and rear-cap support faces with curved,
    # material-partitioned screens. No painted face remains behind the glazing.
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    dead = [bm.faces[i] for i in (2,3,4,5,len(bm.faces)-1)]
    bmesh.ops.delete(bm,geom=dead,context="FACES_ONLY")
    bm.to_mesh(ob.data)
    bm.free()
    screen("Windscreen",-.79,.935,-.49,1.350,.048)
    screen("RearWindow",.99,.930,1.13,1.330,.042)
    for sign, tag in ((1,"L"),(-1,"R")):
        def side(poly):
            return [(sign*side_x(z),y,z) for y,z in poly]
        panel("DoorGlass_"+tag,
              side([(-.724,.969),(-.435,1.318),(.205,1.333),(.205,.969)]),
              (sign,0,.18), rounding=.055)
        panel("QuarterGlass_"+tag,
              side([(.295,.969),(.295,1.332),(.980,1.292),(.715,.969)]),
              (sign,0,.18), rounding=.10)
        tube("VentDivider_"+tag,
             side([(-.505,.976),(-.400,1.314)]), .006)
        tube("RoofGutter_"+tag, [(sign*side_x(z),y,z+.006)
             for y,z in ((-.48,1.35),(-.39,1.37),(.25,1.38),(.98,1.35),(1.13,1.33))],
             .007)
    return ob


def wheels():
    for axle, atag in zip(AXLES, ("F","R")):
        for sign, tag in ((1,"L"),(-1,"R")):
            rings = []
            # Closed tyre sides, rounded shoulders and slightly domed hubcap.
            profile = [(.490,0),(.490,.20),(.500,.263),(.520,R),
                       (.626,R),(.652,.270),(.662,.207),
                       (.668,.172),(.687,.125),(.696,.04),(.696,0)]
            for x,r in profile:
                rings.append([(sign*x,axle+r*math.sin(i*math.tau/32),
                               R+r*math.cos(i*math.tau/32)) for i in range(32)])
            ob = loft("Wheel_"+atag+tag, rings, caps=False)
            keys = list(M)
            for poly in ob.data.polygons:
                band = poly.index // 32
                poly.material_index = keys.index("Chrome" if band >= 6 else "Rubber")


def body_trim():
    for sign,tag in ((1,"L"),(-1,"R")):
        tube("SideTrim_"+tag,
             [(sign*(curve(WIDTH,y)+.002),y,z) for y,z in
              ((-1.88,.838),(-1.73,.724),(-.77,.724),(.7,.724),(1.63,.724),(1.89,.976))],
             .006)
        tube("DoorHandle_"+tag,[(sign*.731,.025,.850),(sign*.731,.175,.850)],.012)
        tube("SillTrim_"+tag,[(sign*.697,-.79,.285),(sign*.697,.72,.285)],.004)
        for y,endz,stag in ((.24,.94,"Rear"),(-.79,.935,"Front")):
            tube("DoorSeam_"+stag+tag,
                 [(sign*(curve(WIDTH,y)-.010),y,.274),
                  (sign*(curve(WIDTH,y)+.001),y,.72),
                  (sign*(curve(WIDTH,y)-.012),y,endz)],
                 .002,"Grille",6)
    # Rounded bumper bars, including short returns into the wings.
    for y,tag in ((-1.915,"F"),(1.915,"R")):
        direction = 1 if y < 0 else -1
        points = [(-.69,y+direction*.13,.407),(-.71,y+direction*.025,.407),
                  (-.61,y,.407),(0,y+( -.004 if y < 0 else .004),.407),
                  (.61,y,.407),(.71,y+direction*.025,.407),(.69,y+direction*.13,.407)]
        # Elliptical bar, with solid ends.
        rings = []
        for k,p in enumerate(points):
            tangent = Vector(points[min(k+1,len(points)-1)])-Vector(points[max(k-1,0)])
            tangent.normalize()
            horizontal = Vector((-tangent.y,tangent.x,0))
            rings.append([Vector(p)+horizontal*.031*math.cos(i*math.tau/12)
                          +Vector((0,0,.045*math.sin(i*math.tau/12))) for i in range(12)])
        loft("Bumper_"+tag,rings,"Chrome")


def disk(name,x,y,z,r,role):
    # A shallow closed lens/bezel, with its outer face beyond the host panel.
    direction = 1 if y > 0 else -1
    rings = []
    for yy,rr in ((y-direction*.018,r*.88),(y,r),(y+direction*.006,r*.94)):
        rings.append([(x+rr*math.cos(i*math.tau/32),yy,
                       z+rr*math.sin(i*math.tau/32)) for i in range(32)])
    return loft(name,rings,role)


def details():
    for sign,tag in ((1,"L"),(-1,"R")):
        # Round headlamps sit within the raised outer bonnet wings.
        disk("HeadlampBezel_"+tag,sign*.548,-1.892,.758,.102,"Chrome")
        disk("Headlamp_"+tag,sign*.548,-1.904,.758,.089,"Lens")
        # The tall amber wedge and circular red lens are separate shapes.
        x = sign*.613
        panel("TailAmber_"+tag,
              [(x-sign*.054,1.891,.740),(x+sign*.054,1.891,.740),
               (x+sign*.036,1.891,.956),(x-sign*.020,1.891,.965)],
              (0,1,0),"Amber",.08)
        disk("TailRedBezel_"+tag,x,1.903,.662,.085,"Chrome")
        disk("TailRed_"+tag,x,1.916,.662,.071,"Red")
        panel("Indicator_"+tag,
              [(sign*.505,-1.893,.488),(sign*.650,-1.893,.495),
               (sign*.575,-1.893,.621)],(0,-1,0),"Lens",.13)
    panel("GrilleSurround",
          [(-.490,-1.893,.481),(.490,-1.893,.481),
           (.465,-1.893,.641),(-.465,-1.893,.641)],(0,-1,0),"Grille",.04)
    for k in range(6):
        z = .497 + k*.026
        tube("GrilleBar_%02d"%k,[(-.465,-1.911,z),(.465,-1.911,z)],.003,"Chrome",4)
    for k in range(25):
        x = -.456 + k*.038
        tube("GrilleUpright_%02d"%k,[(x,-1.912,.493),(x,-1.912,.627)],
             .0018,"Chrome",4)
    panel("FrontBadge",
          [(-.038,-1.894,.696),(.038,-1.894,.696),
           (.038,-1.894,.723),(-.038,-1.894,.723)],(0,-1,0),"Lens",.1)
    for y,z,tag,w in ((-1.944,.405,"F",.23),(1.886,.510,"R",.26)):
        panel("NumberPlate_"+tag,[(-w,y,z-.055),(w,y,z-.055),
                                  (w,y,z+.055),(-w,y,z+.055)],
              (0,-1 if y < 0 else 1,0),"Rubber",.035)
    # Boot lid perimeter and central handle, attached to its rear panel.
    def top(x,y):
        w,sh,d = curve(WIDTH,y),curve(SHOULDER,y),curve(DECK,y)
        return curve([(0,d+.022),(.34,d+.015),(w-.145,d+.015),(w-.052,sh)],abs(x))
    for sign,tag in ((1,"L"),(-1,"R")):
        tube("BootSeam_"+tag,
             [(sign*x,y,top(x,y)+.001) for x,y in ((.52,1.14),(.54,1.5),(.55,1.77))]
             + [(sign*.55,1.891,.800)],.002,"Grille",6)
    tube("BootSeam_Transverse", [(-.55,1.891,.8),(.55,1.891,.8)],.002,"Grille",6)
    tube("BootHandle", [(-.055,1.896,.707),(.055,1.896,.707)],.008)


def build_105e():
    global P,AXLES,R
    P,AXLES,R = "FordAnglia105E",(-1.19,1.109),.287
    materials()
    hull()
    cabin()
    wheels()
    body_trim()
    details()
    return finish_shell()


def finish_shell():
    # The principal shell includes the roof and glazing, not only the lower body.
    # Stage B checks attachments against _Hull; roof trim attaches to this shell.
    shell_names = ("Hull","Cabin","Windscreen","RearWindow",
                   "DoorGlass_L","DoorGlass_R","QuarterGlass_L","QuarterGlass_R")
    parts = [bpy.data.objects[P+"_"+name] for name in shell_names]
    verts,faces,roles = [],[],[]
    keys = list(M)
    for ob in parts:
        offset = len(verts)
        verts.extend(ob.matrix_world @ v.co for v in ob.data.vertices)
        for face in ob.data.polygons:
            faces.append(tuple(offset+i for i in face.vertices))
            roles.append(keys[face.material_index])
    target = parts[0]
    old_data = target.data
    joined = bpy.data.meshes.new(P+"_CompleteShell")
    joined.from_pydata(verts,[],faces)
    for key in keys:
        joined.materials.append(M[key])
    for face,role in zip(joined.polygons,roles):
        face.material_index = keys.index(role)
    joined.update()
    target.data = joined
    for ob in parts[1:]:
        bpy.data.objects.remove(ob,do_unlink=True)
    if old_data.users == 0:
        bpy.data.meshes.remove(old_data)
    # Collapse the coincident polar vertices used by the solid wheel profiles.
    for ob in bpy.context.scene.objects:
        if ob.type == "MESH" and ob.name.startswith(P):
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.000001)
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            bm.to_mesh(ob.data)
            bm.free()
    bpy.context.view_layer.update()
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and o.name.startswith(P)]


def hull_100e():
    widths = [(-1.85,.645),(-1.80,.693),(-1.60,.736),(-1.17,.759),
              (-.65,.7685),(.65,.7685),(1.04,.756),(1.5,.721),
              (1.70,.682),(1.81,.637),(1.87,.573)]
    shoulders = [(-1.85,.884),(-1.65,.930),(-.65,.957),(.8,.957),
                 (1.2,.941),(1.5,.922),(1.7,.851),(1.81,.728),(1.87,.515)]
    decks = [(-1.85,.815),(-1.65,.867),(-.65,.945),(.9,.935),
             (1.14,.932),(1.35,.936),(1.5,.925),(1.65,.894),
             (1.76,.821),(1.83,.685),(1.87,.50)]
    ys = {p[0] for table in (widths,shoulders,decks) for p in table}
    ys.update(i*.10 for i in range(-18,19))
    for a in AXLES:
        ys.update(a+.35*math.cos(i*math.pi/20) for i in range(21))
    rings = []
    for y in sorted(ys):
        w,sh,d = curve(widths,y),curve(shoulders,y),curve(decks,y)
        bottom = .270
        for axle in AXLES:
            q = abs(y-axle)/.35
            if q < 1:
                # The aperture has a flatter crown than a semicircular arch.
                bottom = max(bottom,.29+.325*max(0,1-q**3)**(1/3))
        wing_deck = min(sh-.004,d+.012+.055*max(0,min(1,(-1.0-y)/.60)))
        crown = .050-(.050-.018)*max(0,min(1,(y-.85)/.29))
        half = [(0,.23),(.45,.23),(w-.065,bottom),(w-.025,bottom+.008),
                (w,.755),(w-.012,sh-.04),(w-.048,sh),
                (w-.13,wing_deck),
                (.38,d+crown*.8),(0,d+crown)]
        # Rounded nose and tail have no isolated vertical projection above deck.
        if y > 1.7:
            half[4] = (w,min(.755,sh-.07))
        rings.append([(x,y,z) for x,z in half] +
                     [(-x,y,z) for x,z in reversed(half[1:-1])])
    return loft("Hull",rings)


def cabin_100e():
    def x(z):
        return .690-(z-.94)/.46*.10
    stations=[(-.65,.95,0),(-.32,1.35,.060),(-.20,1.38,.065),
              (.25,1.39,.064),(.60,1.375,.055),(.77,1.33,.050),(1.14,.95,0)]
    rings=[]
    for y,z,crown in stations:
        w=x(z)
        half=[(0,.932),(.690,.932),(w,z),(w*.72,z+crown*.75),(0,z+crown)]
        rings.append([(xx,y,zz) for xx,zz in half]+
                     [(-xx,y,zz) for xx,zz in reversed(half[1:-1])])
    ob=loft("Cabin",rings)
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    remove=[bm.faces[k*8+j] for k in (0,5) for j in (2,3,4,5)]
    bmesh.ops.delete(bm,geom=remove,context="FACES_ONLY")
    bm.to_mesh(ob.data)
    bm.free()
    screen("Windscreen",-.65,.95,-.32,1.35,.060,.690,x(1.35))
    screen("RearWindow",1.14,.95,.77,1.33,.050,.690,x(1.33))
    for sign,tag in ((1,"L"),(-1,"R")):
        def side(poly):
            return [(sign*x(z),y,z) for y,z in poly]
        panel("DoorGlass_"+tag,
              side([(-.585,.979),(-.255,1.333),(.343,1.346),(.343,.979)]),
              (sign,0,.21),rounding=.10)
        panel("QuarterGlass_"+tag,
              side([(.435,.979),(.435,1.344),(.690,1.316),(1.027,.979)]),
              (sign,0,.21),rounding=.13)
        tube("VentDivider_"+tag,side([(-.399,.990),(-.222,1.326)]),.006)
        tube("RoofGutter_"+tag,[(sign*x(z),y,z+.003) for y,z in
             ((-.64,.954),(-.32,1.35),(-.20,1.38),(.25,1.39),(.60,1.375),
              (.77,1.33),(1.13,.96))],.006)


def trim_100e():
    for sign,tag in ((1,"L"),(-1,"R")):
        tube("SideTrim_"+tag,[(sign*x,y,.766) for x,y in
             ((.690,-1.78),(.758,-1.17),(.771,-.65),(.771,.65),(.735,1.45))],.006)
        tube("DoorHandle_"+tag,[(sign*.766,.19,.873),(sign*.766,.33,.873)],.010)
        for y,key in ((-.65,"Front"),(.39,"Rear")):
            tube("DoorSeam_"+key+tag,
                 [(sign*.738,y,.285),(sign*.771,y,.755),(sign*.724,y,.950)],
                 .002,"Grille",6)
    for y,tag,direction in ((-1.89,"F",1),(1.89,"R",-1)):
        points=[(-.68,y+direction*.10,.415),(-.725,y+direction*.025,.415),
                (-.65,y,.415),(0,y,.415),(.65,y,.415),
                (.725,y+direction*.025,.415),(.68,y+direction*.10,.415)]
        rings=[]
        for k,p in enumerate(points):
            d=Vector(points[min(k+1,len(points)-1)])-Vector(points[max(k-1,0)])
            d.normalize()
            n=Vector((-d.y,d.x,0))
            rings.append([Vector(p)+n*.037*math.cos(i*math.tau/12)
                          +Vector((0,0,.041*math.sin(i*math.tau/12)))
                          for i in range(12)])
        loft("Bumper_"+tag,rings,"Chrome")


def details_100e():
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update()
    body = BVHTree.FromObject(bpy.data.objects[P+"_Hull"],
                              bpy.context.evaluated_depsgraph_get())
    def on_deck(x,y):
        hit=body.ray_cast(Vector((x,y,3)),Vector((0,0,-1)),5)[0]
        assert hit is not None
        return (x,y,hit.z+.001)
    def on_back(x,z):
        hit=body.ray_cast(Vector((x,3,z)),Vector((0,-1,0)),5)[0]
        assert hit is not None
        return (x,hit.y+.001,z)
    def rear_patch(xz):
        # Rear wing curves forward as it rises. A flat vertical lamp plane would
        # leave its upper lens unsupported above that rounded wing.
        return [(x,1.86-.35*(z-.5),z) for x,z in xz]
    for sign,tag in ((1,"L"),(-1,"R")):
        # One vertically elongated housing, round headlight above small sidelight.
        x=sign*.536
        panel("HeadlightHousing_"+tag,
              [(x-.102,-1.852,.547),(x+.102,-1.852,.547),
               (x+.106,-1.852,.858),(x-.106,-1.852,.858)],
              (0,-1,0),"Chrome",.20)
        disk("Headlamp_"+tag,x,-1.865,.782,.092,"Lens")
        panel("Sidelight_"+tag,
              [(x-.055,-1.865,.573),(x+.055,-1.865,.573),
               (x+.055,-1.865,.628),(x-.055,-1.865,.628)],
              (0,-1,0),"Lens",.12)
        # Small vertical rear-wing lenses, not the 105E's fin-mounted round lamps.
        x=sign*.550
        panel("TailLamp_"+tag,
              rear_patch([(x-.042,.515),(x+.042,.515),
                          (x+.042,.775),(x-.042,.775)]),
              (0,.944,.330),"Rubber",.16)
        panel("TailRed_"+tag,
              [(x,y+.005,z) for x,y,z in rear_patch([(x-.032,.543),(x+.032,.543),
                          (x+.032,.650),(x-.032,.650)])],
              (0,.944,.330),"Red",.10)
        panel("TailAmber_"+tag,
              [(x,y+.005,z) for x,y,z in rear_patch([(x-.032,.682),(x+.032,.682),
                          (x+.032,.762),(x-.032,.762)])],
              (0,.944,.330),"Amber",.10)
    panel("GrilleSurround",
          [(-.393,-1.857,.488),(.393,-1.857,.488),
           (.363,-1.857,.734),(-.363,-1.857,.734)],
          (0,-1,0),"Grille",.14)
    for k in range(8):
        z=.504+k*.029
        w=.371 if k < 6 else .350
        tube("GrilleBar_%02d"%k,[(-w,-1.875,z),(w,-1.875,z)],.0035,"Chrome",4)
    for k in range(21):
        x=-.348+k*.0348
        tube("GrilleUpright_%02d"%k,[(x,-1.876,.505),(x,-1.876,.707)],.002,"Chrome",4)
    # The boot lid is visibly domed and then turns down; its seam follows that skin.
    for sign,tag in ((1,"L"),(-1,"R")):
        tube("BootSeam_"+tag,
             [on_deck(sign*x,y) for x,y in ((.51,1.18),(.53,1.4),(.53,1.60),(.50,1.75))]
             + [on_back(sign*.47,.71)],.002,"Grille",6)
    tube("BootSeam_Transverse",[on_back(-.47,.71),on_back(.47,.71)],.002,"Grille",6)
    tube("BootHandle",[on_back(-.055,.735),on_back(.055,.735)],.009)
    # Rear number plate is mounted on the curved lower tail, above the bumper.
    for y,z,tag,w in ((-1.919,.379,"F",.235),(1.862,.533,"R",.25)):
        panel("NumberPlate_"+tag,[(-w,y,z-.055),(w,y,z-.055),
              (w,y,z+.055),(-w,y,z+.055)],(0,-1 if y<0 else 1,0),"Rubber",.06)


def build_100e():
    global P,AXLES,R
    P,AXLES,R="FordAnglia100E",(-1.17,1.04),.29
    materials()
    material("Paint",(.52,.51,.45))
    hull_100e()
    cabin_100e()
    wheels()
    trim_100e()
    details_100e()
    objects = finish_shell()
    fit_rear_lamps(objects)
    return objects


def fit_rear_lamps(objects):
    """Conform the small 100E lamp housings to the curved rear wings."""
    from mathutils.bvhtree import BVHTree
    hull = bpy.data.objects[P+"_Hull"]
    tree = BVHTree.FromObject(hull,bpy.context.evaluated_depsgraph_get())
    for ob in objects:
        if not any(key in ob.name for key in ("_TailLamp_","_TailRed_","_TailAmber_")):
            continue
        old = ob.data
        n = 16  # panel()'s rounded four-corner perimeter, four samples per corner
        verts,faces,indices = [],[],[]
        offset = .006 if "_TailLamp_" in ob.name else .011
        hits = []
        for vertex in old.vertices:
            p = vertex.co.copy()
            hit = tree.ray_cast(Vector((p.x,3,p.z)),Vector((0,-1,0)),6)[0]
            if hit is None:
                raise ValueError("Unsupported lamp vertex: "+ob.name)
            hits.append(hit)
            p.y = hit.y+offset
            verts.append(p)
        for face in old.polygons:
            faces.append(tuple(face.vertices))
            indices.append(face.material_index)
        # Close the perimeter with a back surface inside the body.
        start=len(verts)
        verts.extend((p.x,p.y-.005,p.z) for p in hits[:n])
        for i in range(n):
            faces.append((i,(i+1)%n,start+(i+1)%n,start+i))
            indices.append(0)
        faces.append(tuple(reversed(range(start,start+n))))
        indices.append(0)
        data=bpy.data.meshes.new(ob.name+"_Conformal")
        data.from_pydata(verts,[],faces)
        for mat in old.materials:
            data.materials.append(mat)
        for face,index in zip(data.polygons,indices):
            face.material_index=index
        data.update()
        ob.data=data
        if old.users==0:
            bpy.data.meshes.remove(old)
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
    bpy.context.view_layer.update()


def export_pak(dae_path):
    """Export only this scene's car, using temporary scaled mesh datablocks.

    The saved metres master and all original mesh datablocks are unchanged.
    Selection, transforms, active object and mesh pointers are restored in finally.
    """
    import os
    from mathutils import Matrix
    if not os.path.isabs(dae_path):
        raise ValueError("Absolute DAE path required")
    objects = [o for o in bpy.context.scene.objects
               if o.type == "MESH" and o.name.startswith(P+"_")]
    assert objects and any(o.name == P+"_Hull" for o in objects)
    scale = Matrix.Diagonal((.70942,.56754,.70942,1))
    states = []
    selected = list(bpy.context.selected_objects)
    active = bpy.context.view_layer.objects.active
    try:
        for ob in bpy.context.scene.objects:
            ob.select_set(False)
        for ob in objects:
            original,world = ob.data,ob.matrix_world.copy()
            temporary = original.copy()
            states.append((ob,original,world,temporary))
            temporary.transform(scale @ world)
            ob.data = temporary
            ob.matrix_world = Matrix.Identity(4)
            ob.select_set(True)
        bpy.context.view_layer.objects.active = objects[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=dae_path,selected=True,
                                  check_existing=False,triangulate=True,
                                  apply_modifiers=True)
        print("ANGLIA_EXPORTED",len(objects),dae_path)
    finally:
        for ob,original,world,temporary in states:
            ob.data = original
            ob.matrix_world = world
            ob.select_set(False)
            bpy.data.meshes.remove(temporary)
        for ob in selected:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = active
        bpy.context.view_layer.update()
