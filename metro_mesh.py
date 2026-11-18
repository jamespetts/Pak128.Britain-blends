"""Austin Metro Mk2 photograph-specific Stage A finishing operations.

Uses car_builder's metres convention. The silver three-door reference supplies
the door/quarter glazing; the rear references supply the hatch and corner lamps.
No changes to other car generations.
"""
import bpy
import math
from mathutils import Vector


def finish(cb, key='austin_metro_mk2'):
    s = cb.SPECS[key]
    p = s['prefix']
    paint = bpy.data.materials[p + 'Paint']
    glass = cb.material(p + 'Glass', (0, 0, 0, 1), roughness=0.85)
    black = bpy.data.materials[p + 'Bumper']
    lamp = bpy.data.materials[p + 'Lamp']
    tail = bpy.data.materials[p + 'Tail']
    amber = cb.material(p + 'Amber', (0.90, 0.24, 0.015, 1))
    yellow = cb.material(p + 'RearPlate', (0.95, 0.65, 0.02, 1))
    for ob in list(bpy.data.objects):
        if ob.name.startswith(p + '_') and any(t in ob.name for t in
                ('Cabin', 'Glazing', 'Mirror', 'Rubbing', 'Slat', 'Indicator')):
            bpy.data.objects.remove(ob, do_unlink=True)

    # Five points per ring: bottom left/right, roof right/centre/left.
    ws, a, c, rear = s['ws_y'], s['a_y'], s['c_y'], cb._rs(s)
    stations = [ws, a, c, rear]
    rings = []
    for i, y in enumerate(stations):
        zb = cb._deck_z(s, y) - 0.008
        hb = s['W'] / 2 * cb._taper(s, y) * 0.965 - 0.018
        zt = zb + 0.004 if i in (0, 3) else s['H'] - (0.015 if i == 1 else 0.025)
        ht = hb if i in (0, 3) else hb * s['tumblehome']
        crown = 0 if i in (0, 3) else 0.015
        rings.append([(-hb,y,zb), (hb,y,zb), (ht,y,zt),
                      (0,y,zt+crown), (-ht,y,zt)])
    verts = sum(rings, [])
    faces = []
    for i in range(3):
        for j in range(5):
            faces.append((i*5+j, (i+1)*5+j, (i+1)*5+(j+1)%5, i*5+(j+1)%5))
    faces += [tuple(range(4,-1,-1)),tuple(range(15,20))]
    cb.add_mesh(p + '_Cabin', verts, faces, [paint], [0]*len(faces))

    def panel(name, vertices, normal):
        n = Vector(normal).normalized() * 0.015
        front = [Vector(v)+n for v in vertices]
        back = [v-n*0.20 for v in front]
        vv = [tuple(v) for v in front+back]
        k = len(front)
        ff = [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]
        ff += [(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
        return cb.add_mesh(p+'_Glazing_'+name,vv,ff,[glass],[0]*len(ff))

    def mix(v,w,t):
        return Vector(v).lerp(Vector(w),t)

    # Two adjoining facets in ONE window object, following the crowned screen.
    def screen(name, ri, rj, facing):
        lo, hi = rings[ri], rings[rj]
        allv, allf = [], []
        for left, right in ((4,3),(3,2)):
            v0,v1,v2,v3 = map(Vector,(lo[left],lo[right],hi[right],hi[left]))
            def surf(u,t):
                return mix(mix(v0,v1,u),mix(v3,v2,u),t)
            u0 = .065 if left == 4 else 0
            u1 = .935 if right == 2 else 1
            low = .25 if name == 'Hatch' else .10
            q = [surf(u0,low),surf(u1,low),surf(u1,.90),surf(u0,.90)]
            n = (v1-v0).cross(v3-v0).normalized()
            if n.y*facing < 0: n = -n
            off = len(allv)
            allv.extend(tuple(v+n*.015) for v in q)
            allv.extend(tuple(v+n*.012) for v in q)
            allf += [tuple(off+j for j in f) for f in
                     ((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0))]
        return cb.add_mesh(p+'_Glazing_'+name,allv,allf,[glass],[0]*len(allf))
    screen('Windscreen',0,1,-1)
    screen('Hatch',3,2,1)

    def side_surface(y,z,sign):
        for j in range(3):
            if stations[j]-1e-6 <= y <= stations[j+1]+1e-6:
                t = (y-stations[j])/(stations[j+1]-stations[j])
                bottom = mix(rings[j][1],rings[j+1][1],t)
                top = mix(rings[j][2],rings[j+1][2],t)
                f = (z-bottom.z)/(top.z-bottom.z)
                return (sign*(bottom.x+(top.x-bottom.x)*f),y,z)
        raise ValueError(y)
    def side_panel(name, yz, sign):
        # Split at supporting cabin stations: a single broad quad otherwise
        # intersects the slight change of side-plane at the rear roof corner.
        pieces = [yz]
        for split in (a,c):
            output = []
            for poly in pieces:
                for keep_low in (True,False):
                    clipped = []
                    for j,v in enumerate(poly):
                        w = poly[(j+1)%len(poly)]
                        inside = v[0] <= split if keep_low else v[0] >= split
                        other = w[0] <= split if keep_low else w[0] >= split
                        if inside: clipped.append(v)
                        if inside != other:
                            t = (split-v[0])/(w[0]-v[0])
                            clipped.append((split,v[1]+t*(w[1]-v[1])))
                    if len(clipped) >= 3: output.append(clipped)
            pieces = output
        vv,ff = [],[]
        n = Vector((sign,0,.15)).normalized()
        for poly in pieces:
            front = [Vector(side_surface(y,z,sign))+n*.015 for y,z in poly]
            back = [v-n*.003 for v in front]
            k,off = len(front),len(vv)
            vv.extend(tuple(v) for v in front+back)
            fs = [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]
            fs += [(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
            ff.extend(tuple(off+i for i in f) for f in fs)
        cb.add_mesh(p+'_Glazing_'+name,vv,ff,[glass],[0]*len(ff))
    for sign,tag in ((1,'L'),(-1,'R')):
        for name,yz in (
            ('Door',[(-.655,.940),(-.333,1.292),(.355,1.288),(.355,.940)]),
            ('Quarter',[(.425,.940),(.425,1.287),(1.155,1.280),(1.535,.940)])):
            side_panel(name+'_'+tag,yz,sign)
        # Black mirrors join the A-pillar; no detached supports.
        cb.add_boxes(p+'_Mirror_'+tag,[
            ((sign*.759,-.570,1.000,.130,.170,.105),0),
            ((sign*.711,-.555,.971,.100,.080,.055),0)], [black])
        cb.add_boxes(p+'_Rubbing_'+tag,[
            ((sign*.761,.180,.615,.030,1.920,.047),0)], [black])

    # Real wheel openings rather than a tyre tangent to an uncut side panel.
    hull = bpy.data.objects[p+'_Hull']
    bpy.context.view_layer.objects.active = hull
    for cy in (cb._fa(s),cb._ra(s)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.282, depth=2.1,
            location=(0,cy,s['wheel_r']), rotation=(0,math.pi/2,0))
        cutter = bpy.context.object
        boolean_type = next(i.identifier for i in
            bpy.types.Modifier.bl_rna.properties['type'].enum_items if i.name == 'Boolean')
        mod = hull.modifiers.new('Wheel opening',boolean_type)
        mod.operation = next(i.identifier for i in
            mod.bl_rna.properties['operation'].enum_items if i.name == 'Difference')
        mod.object = cutter
        bpy.context.view_layer.objects.active = hull
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(cutter,do_unlink=True)

    # Three horizontal grille slats, a shallow full-width nose panel.
    grille = bpy.data.objects[p+'_Grille']
    for z in (.704,.745,.786):
        cb.add_boxes(p+'_Slat_'+str(round(z*1000)),[
            ((0,-s['L']/2-.011,z,.880,.018,.010),0)],
            [bpy.data.materials[p+'Grille']])
    for sign,tag in ((1,'L'),(-1,'R')):
        cb.add_boxes(p+'_Indicator_'+tag,[
            ((sign*.658,-s['L']/2+.012,.743,.047,.055,.167),0)], [amber])
        # Amber lower strip on the broad rear corner lamp.
        ob = bpy.data.objects[p+'_Taillamp_'+tag]
        b = cb.world_bbox(ob)
        cb.add_boxes(p+'_RearIndicator_'+tag,[
            (((b[0]+b[1])/2,b[3]+.002,b[4]+.035,b[1]-b[0]-.006,.010,.062),0)], [amber])
    bpy.data.objects[p+'_Plate_R'].data.materials[0] = yellow
    for tag in ('L','R'):
        for part in ('Taillamp_','RearIndicator_'):
            for v in bpy.data.objects[p+'_'+part+tag].data.vertices:
                v.co.z -= .090
    # Plates sit below the bars as in the photographs, with exposed faces.
    for end in ('F','R'):
        ob = bpy.data.objects[p+'_Plate_'+end]
        for v in ob.data.vertices:
            v.co.x *= 1.50
            v.co.z = (.400 if end == 'F' else .365) + (v.co.z - (.400 if end == 'F' else s['rear_plate_z'])) * (0.100/.070)
    # Include end trim in the specified overall length without changing wheelbase.
    for ob in [o for o in bpy.data.objects if o.type == 'MESH']:
        for v in ob.data.vertices:
            y = v.co.y
            outer = s['L']/2+.022
            if y < -1.45:
                v.co.y += .022*(-1.45-y)/(outer-1.45)
            elif y > 1.45:
                v.co.y -= .022*(y-1.45)/(outer-1.45)
    ob = bpy.data.objects[p+'_Plate_R']
    lo,hi = cb.world_bbox(ob)[2:4]
    for v in ob.data.vertices:
        v.co.y = s['L']/2 - (.016 if v.co.y < (lo+hi)/2 else 0)
    return cb.report()
