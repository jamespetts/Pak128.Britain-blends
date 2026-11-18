"""Photograph-referenced P12 four-door saloon; Stage A, real metres.

Calibration supplied by commissioning session: Wikipedia Nissan Primera P12,
4.565 x 1.760 x 1.480 m, wheelbase 2.704 m.
Reference 1 is slightly rear-oblique: projected axle/length about .59.
Reference 2 is a liftback and is used only for the common nose.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'NissanPrimeraP12'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT,'citycars','4.5','nissan-primera-p12.blend')
REF = os.path.join(ROOT,'citycars','references','nissan-primera-p12')
# Rounded bonnet, high shoulder, separate short saloon boot.
BODY = [(-2.255,.680,.795),(-2.170,.776,.862),(-1.940,.842,.935),
        (-1.382,.880,1.005),(-1.030,.880,1.046),(0,.880,1.050),
        (1.322,.873,1.075),(1.660,.855,1.083),(2.090,.795,1.050),
        (2.255,.710,.988)]
ROOF = [(-1.055,1.048,.803),(-.850,1.215,.773),(-.550,1.398,.724),
        (-.310,1.448,.698),(.040,1.455,.693),(.420,1.449,.699),
        (.740,1.415,.717),(.960,1.342,.746),(1.240,1.195,.782),
        (1.540,1.084,.807)]
BASE = 1.045

def configure():
    h.P,h.MASTER,h.REF,h.BODY,h.ROOF=P,MASTER,REF,BODY,ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rings,mat):
    n=len(rings[0])
    v=[p for r in rings for p in r]
    f=[tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        f.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)])
    return h.mesh(name,v,f,mat)

def build_shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(x for x in vals if x=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral inspection paint only; no production colourway selection.
    for name,rgb in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),
                     ('Rubber',(.018,.018,.018)),('Chrome',(.62,.62,.62)),
                     ('Hub',(.48,.48,.48)),('Lamp',(.88,.89,.86)),
                     ('Tail',(.66,.008,.015)),('Plate',(.90,.90,.86)),
                     ('RearPlate',(.90,.65,.015))]:
        cb.material(P+name,(*rgb,1),roughness=.7)
    paint=bpy.data.materials[P+'Paint']
    ys=sorted(set([s[0] for s in BODY]+[cy+.333*math.cos(i*math.pi/24)
                 for cy in (-1.382,1.322) for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.218
        for cy in (-1.382,1.322):
            d=abs(y-cy)
            if d<.333:
                under=max(under,.317+math.sqrt(max(0,.333**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(under+.012,.40)),
                      (-w*.995,y,max(under+.025,z-.14)),(-w*.94,y,z-.012),
                      (-w*.55,y,z+.018),(0,y,z+.030),(w*.55,y,z+.018),
                      (w*.94,y,z-.012),(w*.995,y,max(under+.025,z-.14)),
                      (w,y,max(under+.012,.40)),(w*.97,y,under)])
    loft('Hull',rings,paint)
    loft('CabinClosedRoof',[[(-.803,y,BASE),(-w,y,z),(0,y,z+.025),
                            (w,y,z),(.803,y,BASE)] for y,z,w in ROOF],paint)
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=max(0,min(1,(z-BASE)/max(.001,top-BASE)))
    return (sg*(.803*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-1.007,-.385,(0,-.65,.76)),
                             ('RearScreen',.995,1.480,(0,.55,.83))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.05,0,w-.05]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f += [(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])]
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,stations in [
            ('FrontDoorGlass',[(-.960,1.077,1.086),(-.798,1.077,1.225),
                (-.505,1.077,1.379),(-.280,1.077,1.414),(-.025,1.077,1.418)]),
            ('RearDoorGlass',[(.065,1.079,1.418),(.400,1.079,1.409),
                (.690,1.079,1.379),(.875,1.079,1.317)]),
            ('QuarterGlass',[(.930,1.083,1.282),(1.090,1.087,1.199),
                             (1.270,1.097,1.111)])]:
            rings=[]
            for y,b,t in stations:
                pts=[side(y,b,sg),side(y,(b+t)/2,sg),side(y,t,sg)]
                rings.append([(x+sg*.015,y,z) for x,y,z in pts]+
                             [(x-sg*.015,y,z) for x,y,z in reversed(pts)])
            loft(name+'_'+tag,rings,glass)
    save()

def fit_to_hull(ob,sg,baseline):
    hull=bpy.data.objects[P+'_Hull']
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=7,use_grid_fill=True)
    bm.to_mesh(ob.data);bm.free()
    for v in ob.data.vertices:
        x,y,z=v.co
        hit,loc,n,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
        if not hit:
            raise RuntimeError('Detail outside supporting body '+ob.name)
        v.co=loc+n*(sg*(y-baseline))

def details():
    configure()
    paint,dark,chrome,hub,lamp,red,white,yellow=[
        bpy.data.materials[P+n] for n in
        ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',-1.382),('R',1.322)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.835,cy,.317,.317,.205,[dark,hub])
        h.box('MirrorStem_'+tag,(sg*.803,-.875,1.105),(.100,.13,.085),dark)
        ob=h.box('Mirror_'+tag,(sg*.879,-.905,1.155),(.155,.220,.122),paint)
        mod=ob.modifiers.new('Rounded mirror','BEVEL');mod.width=.035;mod.segments=2
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        for j,y in enumerate([-.275,.735]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.871,y,.971),(.028,.170,.040),paint)
        for j,y in enumerate([.025,1.03]):
            h.tube('DoorSeam_%s_%d'%(tag,j),[(sg*.859,y,1.035),
                    (sg*.880,y-.025,.66),(sg*.854,y-.13,.270)],.003,dark)
        h.box('SideIndicator_'+tag,(sg*.879,-1.055,.862),(.018,.070,.038),lamp)
        # Exactly one large swept cluster per side, with no separate lamp discs.
        ob=h.panel('Headlamp_'+tag,[(sg*x,-2.255,z) for x,z in
                  [(.285,.755),(.650,.767),(.780,.863),(.735,.959),
                   (.553,.982),(.449,.944)]],lamp,(0,-1,0),.015,.030)
        fit_to_hull(ob,-1,-2.255)
        # Slim divided opening under the bonnet lip, one chrome blade each side.
        pts=[(sg*x,-2.255,z) for x,z in
             [(.055,.738),(.277,.743),(.416,.847),(.087,.829)]]
        ob=h.panel('Grille_'+tag,pts,dark,(0,-1,0),.016,.032)
        fit_to_hull(ob,-1,-2.255)
        ob=h.tube('GrilleBlade_'+tag,[(sg*.075,-2.280,.765),
                  (sg*.266,-2.280,.772),(sg*.331,-2.280,.801)],.009,chrome)
        fit_to_hull(ob,-1,-2.255)
        # Vertical saloon tail clusters fitted to the rounded tail surface.
        ob=h.panel('Taillamp_'+tag,[(sg*x,2.255,z) for x,z in
                   [(.535,.663),(.658,.674),(.658,.936),(.605,.960),
                    (.520,.964)]],red,(0,1,0),.015,.030)
        fit_to_hull(ob,1,2.255)
        ob=h.panel('ReverseLamp_'+tag,[(sg*x,2.255,z) for x,z in
                   [(.531,.798),(.657,.803),(.657,.851),(.526,.850)]],
                   lamp,(0,1,0),.022,.030)
        fit_to_hull(ob,1,2.255)
    ob=h.box('NissanBadge',(0,-2.255,.898),(.065,.022,.061),chrome)
    fit_to_hull(ob,-1,-2.255)
    for end,sg in [('F',-1),('R',1)]:
        rings=[]
        for y,w in [(2.00,.831),(2.17,.779),(2.274,.680)]:
            rings.append([(-w*.96,sg*y,.230),(-w,sg*y,.335),
                          (-w,sg*y,.560),(-w*.99,sg*y,.696),
                          (w*.99,sg*y,.696),(w,sg*y,.560),
                          (w,sg*y,.335),(w*.96,sg*y,.230)])
        loft('Bumper_'+end,rings,paint)
        h.box('Plate_'+end,(0,sg*2.289 if sg<0 else sg*2.273,.535 if sg<0 else .827),
              (.425,.020,.110),white if sg<0 else yellow)
    h.box('LowerIntake',(0,-2.282,.349),(.91,.018,.095),dark)
    h.box('RearBadge',(0,2.267,1.000),(.055,.025,.052),chrome)
    # Preserve wheelbase, calibrate only extreme nose and tail to overall length.
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in obs for v in o.data.vertices) for sg in [-1,1]}
    for ob in obs:
        for v in ob.data.vertices:
            if abs(v.co.y)>1.80:
                sg=-1 if v.co.y<0 else 1
                v.co.y=sg*(1.80+(abs(v.co.y)-1.80)*(.4825)/(ends[sg]-1.80))
    save()

def export():
    configure()
    h.export()

def bounds(path):
    configure()
    h.bounds(path)

def capture(stem,direction,scale=5.2,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)
    # Workbench shadow maps produce false detached lines from thin glazing.
    bpy.context.scene.display.shading.show_shadows=False
    bpy.ops.render.render(write_still=True)
