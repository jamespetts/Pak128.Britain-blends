"""Independent pre-facelift P11 saloon, referenced to the four local photographs.

Calibration supplied by commissioning session: 4.430 x 1.715 x 1.400 m,
2.600 m wheelbase (English Wikipedia Nissan Primera P11 dimension box).
Side photograph pixel axle/length ratio is approximately .610 rather than .587;
perspective (unequal wheel sizes) prevents exact orthographic measurement.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'NissanPrimeraP11'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-primera-p11.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-primera-p11')
BODY = [(-2.19,.710,.740),(-2.10,.790,.800),(-1.82,.838,.865),
        (-1.30,.8575,.920),(-1.02,.8575,.957),(0,.8575,.967),
        (1.30,.850,.983),(1.72,.828,.980),(2.08,.785,.945),
        (2.19,.730,.880)]
ROOF = [(-1.06,.960,.792),(-.88,1.100,.758),(-.64,1.300,.710),
        (-.45,1.363,.685),(-.18,1.375,.681),(.40,1.375,.681),
        (.68,1.356,.695),(.86,1.300,.715),(1.08,1.120,.755),
        (1.38,.985,.790)]


def configure():
    h.P, h.MASTER, h.REF, h.BODY, h.ROOF = P, MASTER, REF, BODY, ROOF


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def loft(name, rings, mat):
    n = len(rings[0])
    v = [p for ring in rings for p in ring]
    f = [tuple(range(n-1,-1,-1)), tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        f.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)])
    return h.mesh(name,v,f,mat)


def build_shell():
    configure()
    scene = bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene = scene
    vals = [i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system = next(x for x in vals if x=='METRIC')
    scene.unit_settings.scale_length = 1
    for suffix,rgb in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),
                       ('Rubber',(.018,.018,.018)),('Chrome',(.62,.62,.62)),
                       ('Hub',(.48,.48,.48)),('Lamp',(.88,.89,.86)),
                       ('Tail',(.66,.008,.015)),('Plate',(.9,.9,.86)),
                       ('RearPlate',(.9,.65,.015)),('Amber',(.92,.28,.012))]:
        cb.material(P+suffix,(*rgb,1),roughness=.7)
    paint = bpy.data.materials[P+'Paint']
    ys = sorted(set([s[0] for s in BODY]+[cy+.310*math.cos(i*math.pi/24)
                for cy in (-1.30,1.30) for i in range(25)]))
    rings = []
    for y in ys:
        w,z = h.interp(BODY,y,1),h.interp(BODY,y,2)
        under = .225
        for cy in (-1.30,1.30):
            d = abs(y-cy)
            if d < .310:
                under = max(under,.295+math.sqrt(max(0,.310**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(under+.012,.40)),
                      (-w*.995,y,max(under+.025,z-.12)),(-w*.94,y,z-.012),
                      (-w*.55,y,z+.018),(0,y,z+.030),(w*.55,y,z+.018),
                      (w*.94,y,z-.012),(w*.995,y,max(under+.025,z-.12)),
                      (w,y,max(under+.012,.40)),(w*.97,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.792,y,.958),(-w,y,z),(0,y,z+.025),
                            (w,y,z),(.792,y,.958)] for y,z,w in ROOF],paint)
    save()


def side(y,z,sg):
    top,w = h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t = (z-.958)/(top-.958)
    return (sg*(.792*(1-t)+w*t),y,z)


def glazing():
    configure()
    glass = bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-1.015,-.505,(0,-.65,.76)),
                              ('RearScreen',.890,1.320,(0,.62,.78))]:
        rows = [y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n = Vector(normal).normalized()
        v = []
        for y in rows:
            z,w = h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.05,0,w-.05]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k = len(v)
        v += [tuple(Vector(p)-n*.03) for p in v]
        f = []
        for i in range(len(rows)-1):
            for j in range(2):
                q = (i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim = [0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f += [(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])]
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,stations in [
            ('FrontDoorGlass',[(-.96,.992,1.005),(-.84,.992,1.095),
                (-.62,.992,1.270),(-.43,.992,1.325),(-.07,.992,1.335)]),
            ('RearDoorGlass',[(.015,.992,1.335),(.40,.992,1.335),
                (.65,.992,1.317),(.76,.992,1.287)]),
            ('QuarterGlass',[(.81,.997,1.260),(.94,1.010,1.190),
                             (1.10,1.030,1.075)])]:
            rings = []
            for y,b,t in stations:
                pts = [side(y,b,sg),side(y,(b+t)/2,sg),side(y,t,sg)]
                rings.append([(x+sg*.015,y,z) for x,y,z in pts]+
                             [(x-sg*.015,y,z) for x,y,z in reversed(pts)])
            loft(name+'_'+tag,rings,glass)
    save()


def details():
    configure()
    paint,dark,chrome,hub,lamp,red,white,yellow,amber = [
        bpy.data.materials[P+n] for n in
        ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Plate','RearPlate','Amber']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',-1.30),('R',1.30)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.8125,cy,.295,.295,.185,[dark,hub])
        h.tube('RubbingStrip_'+tag,[(sg*(h.interp(BODY,y,1)+.001),y,.505)
                                  for y in [-.92,0,.92]],.020,dark)
        for j,y in enumerate([-.27,.73]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.854,y,.867),(.027,.145,.045),dark)
        h.box('MirrorStem_'+tag,(sg*.785,-.91,1.005),(.13,.13,.060),dark)
        ob = h.box('Mirror_'+tag,(sg*.862,-.94,1.045),(.155,.200,.115),paint)
        mod = ob.modifiers.new('Rounded mirror','BEVEL')
        mod.width=.025; mod.segments=2
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        h.box('SideIndicator_'+tag,(sg*.851,-.99,.774),(.022,.075,.04),amber)
        for j,y in enumerate([-.015,.91]):
            h.tube('DoorSeam_%s_%d'%(tag,j),[(sg*.856,y,.952),
                     (sg*.858,y,.55),(sg*.832,y-.04,.26)],.003,dark)
        h.panel('Headlamp_'+tag,[(sg*x,-2.19,z) for x,z in
                [(.375,.683),(.754,.704),(.749,.839),(.493,.830),(.440,.790)]],
                lamp,(0,-1,0),.015,.04)
        h.panel('FrontIndicator_'+tag,[(sg*x,-2.19,z) for x,z in
                [(.701,.707),(.758,.716),(.751,.838),(.697,.838)]],
                lamp,(0,-1,0),.022,.035)
        h.panel('Taillamp_'+tag,[(sg*x,2.19,z) for x,z in
                [(.279,.649),(.711,.660),(.756,.712),(.752,.857),(.298,.874)]],
                red,(0,1,0),.015,.04)
        h.panel('ReverseLamp_'+tag,[(sg*x,2.19,z) for x,z in
                [(.295,.779),(.750,.767),(.752,.857),(.298,.874)]],
                lamp,(0,1,0),.022,.035)
        pts=[(sg*x,-2.19,z) for x,z in
             [(.050,.720),(.314,.721),(.348,.758),(.362,.824),
              (.133,.824),(.096,.799)]]
        h.panel('Grille_'+tag,pts,dark,(0,-1,0),.015,.040)
        h.tube('GrilleSurround_'+tag,[(x,y-.022,z) for x,y,z in pts+[pts[0]]],.009,chrome)
        h.tube('GrilleBar_'+tag,[(sg*.092,-2.217,.768),(sg*.347,-2.217,.768)],.006,chrome)
    h.box('NissanBadge',(0,-2.220,.785),(.047,.015,.045),chrome)
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        suffix=ob.name[len(P)+1:]
        front=any(suffix.startswith(s) for s in ['Headlamp','FrontIndicator','Grille','NissanBadge'])
        rear=any(suffix.startswith(s) for s in ['Taillamp','ReverseLamp'])
        if not (front or rear):
            continue
        sg=-1 if front else 1
        bm=bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
        bm.to_mesh(ob.data);bm.free()
        for v in ob.data.vertices:
            x,y,z=v.co
            hit,loc,n,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
            if not hit:
                raise RuntimeError('Detail outside support '+ob.name)
            v.co.y=loc.y+(y-sg*2.19)
    for end,sg in [('F',-1),('R',1)]:
        rings=[]
        for y,w in [(1.96,.827),(2.12,.785),(2.205,.710)]:
            rings.append([(-w*.96,sg*y,.235),(-w,sg*y,.31),(-w,sg*y,.565),
                          (-w*.98,sg*y,.650),(w*.98,sg*y,.650),
                          (w,sg*y,.565),(w,sg*y,.31),(w*.96,sg*y,.235)])
        loft('Bumper_'+end,rings,paint)
        h.tube('BumperRubbing_'+end,[(-.824,sg*1.98,.567),(-.766,sg*2.14,.567),
               (-.66,sg*2.205,.567),(.66,sg*2.205,.567),
               (.766,sg*2.14,.567),(.824,sg*1.98,.567)],.025,dark)
        h.box('Plate_'+end,(0,sg*2.207,.490 if sg<0 else .750),
              (.42,.016,.105),white if sg<0 else yellow)
    h.box('LowerIntake',(0,-2.210,.350),(.78,.018,.095),dark)
    h.box('RearPlateSurround',(0,2.195,.759),(.50,.024,.154),dark)
    # Low boot spoiler as shown in all side/rear references.
    for sg in [-1,1]:
        h.box('SpoilerFoot_'+('L' if sg>0 else 'R'),(sg*.54,1.91,1.035),
              (.065,.17,.14),paint)
    loft('BootSpoiler',[[(-.68,y,z),(-.68,y,z+.035),(0,y,z+.045),
                        (.68,y,z+.035),(.68,y,z)] for y,z in
                       [(1.83,1.095),(1.98,1.095),(2.04,1.070)]],paint)
    # Fit only the extremities, retaining exact axle positions.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            if abs(v.co.y)>1.75:
                sg=-1 if v.co.y<0 else 1
                v.co.y=sg*(1.75+(abs(v.co.y)-1.75)*(.465)/(ends[sg]-1.75))
    save()
    repair_boot()
    repair_tail_lamps()


def export():
    configure()
    h.export()


def capture(stem,direction,scale=5.1,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)


def bounds(path):
    configure()
    h.bounds(path)


def repair_boot():
    """Scoped repair: leave the existing boot surface plain."""
    configure()
    for suffix in ['BootSpoiler', 'SpoilerFoot_L', 'SpoilerFoot_R']:
        ob = bpy.data.objects.get(P+'_'+suffix)
        if ob is not None:
            bpy.data.objects.remove(ob, do_unlink=True)
    save()


def repair_tail_lamps():
    """Flat corner panels on the planar rear cap, visible face 15 mm proud."""
    configure()
    hull = bpy.data.objects[P+'_Hull']
    rear_y = max(v.co.y for v in hull.data.vertices)
    for tag,sg in [('L',1),('R',-1)]:
        for stem,material,outline in [
            ('Taillamp','Tail',[(.279,.649),(.658,.660),(.675,.685),
                               (.675,.766),(.290,.777)]),
            ('ReverseLamp','Lamp',[(.290,.777),(.675,.766),(.675,.852),
                                   (.298,.864)])]:
            old = bpy.data.objects.get(P+'_'+stem+'_'+tag)
            if old is not None:
                bpy.data.objects.remove(old, do_unlink=True)
            for x,z in outline:
                hit,loc,n,idx = hull.ray_cast(Vector((sg*x,4,z)),Vector((0,-1,0)))
                if not hit or abs(loc.y-rear_y) > .0001:
                    raise RuntimeError('Lamp boundary not on planar rear cap')
            h.panel(stem+'_'+tag,[(sg*x,rear_y,z) for x,z in outline],
                    bpy.data.materials[P+material],(0,1,0),.015,.004)
    save()
