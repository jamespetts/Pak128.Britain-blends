"""Early J10, measured against the four local photographs; live Stage A only.

Calibration supplied by brief: Wikipedia Nissan Qashqai J10, 4.315 x 1.780
x 1.605 m, wheelbase 2.630 m. Photos 1-3 show facelift trim; photo 4 governs
the early nose. Image 1 landmarks (1920 x 868): nose x1795, tail x102,
axles x1450/375, ground y800, roof sheet y165, rails y145. Perspective
means these are approximate rather than orthographic measurements.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'NissanQashqaiJ10'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-qashqai-j10.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-qashqai-j10')
BODY = [(-2.1375,.716,.880),(-2.04,.802,.964),(-1.82,.859,1.012),
        (-1.2375,.890,1.071),(-.79,.887,1.105),(0,.887,1.135),
        (.76,.884,1.176),(1.3925,.880,1.197),(1.84,.851,1.180),
        (2.05,.804,1.115),(2.1375,.748,1.035)]
ROOF = [(-.91,1.103,.818),(-.70,1.249,.790),(-.38,1.448,.746),
        (-.16,1.529,.719),(.10,1.550,.711),(.64,1.548,.713),
        (1.12,1.530,.721),(1.38,1.490,.740),(1.63,1.333,.778),
        (1.94,1.165,.804)]
AXLES = (-1.2375,1.3925)

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF
    h.BODY=BODY
    h.ROOF=ROOF

def belt(y):
    return h.interp(BODY,y,2)-.008

def side(y,z,sg):
    base=belt(y)
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    bw=h.interp(BODY,y,1)*.94
    t=max(0,min(1,(z-base)/max(.001,top-base)))
    return (sg*(bw*(1-t)+w*t),y,z)

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral inspection placeholder; the orchestrator supplies the colourways.
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.022,.022,.022)),
                     ('Chrome',(.62,.62,.62)),('Hub',(.48,.48,.48)),
                     ('Lamp',(.90,.90,.86)),('Tail',(.65,.008,.018)),
                     ('Plate',(.88,.88,.84)),('RearPlate',(.86,.64,.02))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+[cy+.375*math.cos(i*math.pi/24)
                for cy in AXLES for i in range(25)]))
    v=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.265
        for cy in AXLES:
            d=abs(y-cy)
            if d<.375:
                under=max(under,.350+math.sqrt(max(0,.375**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.012,.44)),
                  (-w*.995,y,max(under+.026,z-.14)),(-w*.94,y,z-.008),
                  (-w*.50,y,z+.016),(0,y,z+.026),(w*.50,y,z+.016),
                  (w*.94,y,z-.008),(w*.995,y,max(under+.026,z-.14)),
                  (w,y,max(under+.012,.44)),(w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    hull=h.mesh('Hull',v,f,paint)
    # Black lower cladding follows the arch boundary, not a rectangular overlay.
    dark=bpy.data.materials[P+'Rubber']
    hull.data.materials.append(dark)
    for poly in hull.data.polygons:
        if poly.index>=2 and (poly.index-2)%11 in [0,9,10]:
            poly.material_index=1
    v=[]
    for y,z,w in ROOF:
        bw=h.interp(BODY,y,1)*.94
        v.extend([(-bw,y,belt(y)),(-w,y,z),(0,y,z+.025),
                  (w,y,z),(bw,y,belt(y))])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('CabinClosedRoof',v,f,paint)
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in zip(['F','R'],AXLES):
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.845,cy,.350,.350,.215,
                           [dark,bpy.data.materials[P+'Hub']])
    save()

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.856,-.225,(0,-.66,.75)),
                             ('RearScreen',1.432,1.878,(0,.65,.76))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.052,0,w-.052]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        windows=[
          ('FrontDoorGlass',[(-.79,1.144),(-.63,1.260),(-.34,1.435),(-.125,1.490),(.13,1.503),(.15,1.168)]),
          ('RearDoorGlass',[(.23,1.172),(.21,1.503),(.64,1.499),(1.02,1.480),(.99,1.207)]),
          ('QuarterGlass',[(1.07,1.211),(1.10,1.476),(1.32,1.445),(1.49,1.354),(1.46,1.310),(1.23,1.222)])]
        for name,yz in windows:
            # Triangulation plus sampling follows the actual changing cabin surface.
            ob=h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,0))
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
            bm.to_mesh(ob.data);bm.free()
            for v in ob.data.vertices:
                x,y,z=v.co
                surf=side(y,z,sg)[0]
                # closed panel has outer 15 mm, inner 15 mm.
                offset=sg*x-sg*surf
                v.co.x=surf+sg*(.015 if offset>0 else -.015)
    save()

def project(ob,sg,base):
    hull=bpy.data.objects[P+'_Hull']
    bm=bmesh.new();bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
    bm.to_mesh(ob.data);bm.free()
    for v in ob.data.vertices:
        x,y,z=v.co
        hit,loc,n,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
        if not hit:
            raise RuntimeError('Unsupported detail '+ob.name+str(tuple(v.co)))
        v.co.y=loc.y+(y-base)

def details():
    configure()
    paint,dark,chrome,lamp,red,white,yellow=[bpy.data.materials[P+n] for n in
             ['Paint','Rubber','Chrome','Lamp','Tail','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in zip(['F','R'],AXLES):
            # Fine arch edging, small clearance above the actual tyre.
            pts=[(sg*(h.interp(BODY,cy+.376*math.cos(t),1)+.002),
                  cy+.376*math.cos(t),.350+.376*math.sin(t))
                 for t in [i*math.pi/16 for i in range(17)]]
            h.tube('ArchTrim_'+ax+tag,pts,.023,dark)
        h.box('Sill_'+tag,(sg*.855,.08,.320),(.045,1.83,.110),dark)
        for j,y in enumerate([.02,.89]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.880,y,1.044+y*.035),(.035,.185,.040),paint)
        h.box('MirrorStem_'+tag,(sg*.844,-.71,1.155),(.13,.12,.055),dark)
        ob=h.box('Mirror_'+tag,(sg*.922,-.69,1.211),(.18,.22,.130),paint)
        mod=ob.modifiers.new('Rounded mirror','BEVEL');mod.width=.042;mod.segments=3
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        # Early nose: tall swept-back polygon rather than facelift horizontal lamp.
        pts=[(sg*.335,-2.1375,.817),(sg*.731,-2.1375,.832),
             (sg*.769,-2.1375,.985),(sg*.680,-2.1375,1.011),
             (sg*.501,-2.1375,.961)]
        ob=h.panel('Headlamp_'+tag,pts,lamp,(0,-1,0),.015,.035)
        project(ob,-1,-2.1375)
        pts=[(sg*.390,2.1375,.815),(sg*.728,2.1375,.825),
             (sg*.788,2.1375,1.081),(sg*.690,2.1375,1.112),
             (sg*.441,2.1375,1.017)]
        ob=h.panel('Taillamp_'+tag,pts,red,(0,1,0),.015,.035)
        project(ob,1,2.1375)
        ob=h.panel('ReverseLamp_'+tag,[(sg*.438,2.1375,.990),
              (sg*.730,2.1375,1.045),(sg*.745,2.1375,1.082),
              (sg*.476,2.1375,1.026)],lamp,(0,1,0),.021,.030)
        project(ob,1,2.1375)
        # Roof rails observed in all white-car photographs; below calibrated top.
        h.tube('RoofRail_'+tag,[(sg*.63,-.18,1.548),(sg*.63,.03,1.585),
              (sg*.63,1.10,1.585),(sg*.63,1.31,1.522)],.020,chrome)
    pts=[(-.365,-2.1375,.958),(.365,-2.1375,.958),(.330,-2.1375,.805),
         (-.330,-2.1375,.805)]
    ob=h.panel('Grille',pts,dark,(0,-1,0),.017,.035);project(ob,-1,-2.1375)
    for j,z in enumerate([.844,.894,.940]):
        ob=h.box('GrilleSlat_%d'%j,(0,-2.1595,z),(.64,.018,.016),chrome)
        project(ob,-1,-2.1375)
    # Central Nissan circle with horizontal bar.
    pts=[(.079*math.cos(t),-2.170,.888+.079*math.sin(t))
         for t in [i*math.tau/24 for i in range(25)]]
    ob=h.tube('NissanBadge',pts,.012,chrome);project(ob,-1,-2.1375)
    ob=h.box('BadgeBar',(0,-2.181,.888),(.17,.020,.026),chrome);project(ob,-1,-2.1375)
    for end,sg in [('F',-1),('R',1)]:
        v=[]
        for a,w in [(1.88,.841),(2.04,.811),(2.1435,.736)]:
            v.extend([(-w*.96,sg*a,.265),(-w,sg*a,.33),(-w,sg*a,.54),
                      (-w*.97,sg*a,.594),(w*.97,sg*a,.594),(w,sg*a,.54),
                      (w,sg*a,.33),(w*.96,sg*a,.265)])
        f=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            f.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        h.mesh('Bumper_'+end,v,f,dark)
        h.box('Plate_'+end,(0,sg*2.1475,.690 if sg<0 else .850),(.43,.020,.105),white if sg<0 else yellow)
    h.box('LowerIntake',(0,-2.150,.465),(.80,.025,.160),dark)
    h.box('HatchHandle',(0,2.153,.991),(.36,.020,.039),paint)
    h.tube('RearWiper',[(.0,1.887,1.219),(-.36,1.843,1.243)],.011,dark)
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.2,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)
    # Workbench's shadow map produces false diagonal stripes under thin rails.
    bpy.context.scene.display.shading.show_shadows=False
    bpy.ops.render.render(write_still=True)

def finish_dimensions():
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for o in objects:
        for v in o.data.vertices:
            sg=-1 if v.co.y<0 else 1
            a=abs(v.co.y)
            if a>1.78:
                v.co.y=sg*(1.78+(a-1.78)*(2.1575-1.78)/(ends[sg]-1.78))
        o.data.update()
    save()

def bounds(path):
    configure()
    h.bounds(path)
