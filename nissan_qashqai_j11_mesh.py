"""J11 2014-17: independent shell measured from the four local photographs.

Photo 1 is facelift: shell only, no rack. Photos 2/4 govern the early nose;
photo 3 governs the tail. Photo 1 approximate pixel landmarks: nose 25,
tail 1271, axle centres 493/1134, roof sheet 217, ground 716.
Oblique projected WB/L .514 is not the calibrated .6041.
Calibration supplied: English Wikipedia Nissan Qashqai J11 dimension box,
4.380 x 1.800 x 1.590 m, WB 2.646 m. Width excludes mirrors.
"""
import bpy
import bmesh
import math
import os
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT=os.path.dirname(__file__)
P='NissanQashqaiJ11'
MASTER=os.path.join(ROOT,'citycars','4.5','nissan-qashqai-j11.blend')
REF=os.path.join(ROOT,'citycars','references','nissan-qashqai-j11')
AXLES=(-1.290,1.356)
# Entirely new stations: y, half width, shoulder/deck height.
BODY=[(-2.16,.730,.955),(-2.06,.805,1.006),(-1.85,.869,1.065),
      (-1.29,.900,1.115),(-.90,.897,1.130),(0,.895,1.150),
      (.75,.897,1.195),(1.356,.898,1.225),(1.80,.870,1.240),
      (2.04,.820,1.185),(2.16,.755,1.100)]
ROOF=[(-.99,1.128,.835),(-.78,1.290,.802),(-.50,1.476,.751),
      (-.27,1.545,.728),(.05,1.565,.721),(.65,1.560,.724),
      (1.10,1.540,.733),(1.38,1.500,.747),(1.58,1.380,.781),
      (1.94,1.227,.812)]

def configure():
    h.P=P; h.MASTER=MASTER; h.REF=REF; h.BODY=BODY; h.ROOF=ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def belt(y):
    return h.interp(BODY,y,2)-.008

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    b=belt(y); bw=h.interp(BODY,y,1)*.94
    t=max(0,min(1,(z-b)/max(.001,top-b)))
    return (sg*(bw*(1-t)+w*t),y,z)

def shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.022,.022,.022)),
                     ('Chrome',(.65,.65,.65)),('Hub',(.48,.48,.48)),
                     ('Lamp',(.90,.90,.87)),('Tail',(.65,.008,.018)),
                     ('Plate',(.88,.88,.84)),('RearPlate',(.86,.64,.02))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+[cy+.374*math.cos(i*math.pi/24)
                 for cy in AXLES for i in range(25)]))
    v=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.270
        for cy in AXLES:
            d=abs(y-cy)
            if d<.374:
                under=max(under,.347+math.sqrt(max(0,.374**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.012,.43)),
                  (-w*.994,y,max(under+.026,z-.13)),(-w*.94,y,z-.008),
                  (-w*.50,y,z+.016),(0,y,z+.026),(w*.50,y,z+.016),
                  (w*.94,y,z-.008),(w*.994,y,max(under+.026,z-.13)),
                  (w,y,max(under+.012,.43)),(w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    hull=h.mesh('Hull',v,f,paint)
    dark=bpy.data.materials[P+'Rubber']; hull.data.materials.append(dark)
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
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.855,cy,.347,.347,.215,
                           [dark,bpy.data.materials[P+'Hub']])
    save()

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.94,-.315,(0,-.65,.76)),
                             ('RearScreen',1.435,1.874,(0,.65,.76))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized(); v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.052,0,w-.052]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v); v += [tuple(Vector(p)-n*.030) for p in v]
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
          ('FrontDoorGlass',[(-.86,1.167),(-.69,1.300),(-.45,1.463),(-.25,1.506),(.17,1.526),(.19,1.185)]),
          ('RearDoorGlass',[(.27,1.190),(.25,1.526),(.65,1.521),(1.08,1.499),(1.18,1.440),(1.17,1.246),(.91,1.210)]),
          ('QuarterGlass',[(1.24,1.260),(1.23,1.462),(1.36,1.456),(1.53,1.350),(1.49,1.310)])]
        for name,yz in windows:
            ob=h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,0))
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
            bm.to_mesh(ob.data);bm.free()
            for v in ob.data.vertices:
                x,y,z=v.co; surf=side(y,z,sg)[0]
                offset=sg*x-sg*surf
                v.co.x=surf+sg*(.015 if offset>0 else -.015)
        # Bright window-surround blade follows the tapered quarter opening.
        yz=[(-.85,1.151),(.19,1.169),(.91,1.194),(1.20,1.244),
            (1.54,1.327),(1.59,1.360),(1.38,1.485),(1.10,1.523),
            (.25,1.550),(-.26,1.531),(-.48,1.486),(-.72,1.317),(-.88,1.174)]
        h.tube('ChromeSideBlade_'+tag,[(side(y,z,sg)[0]+sg*.017,y,z) for y,z in yz],.010,bpy.data.materials[P+'Chrome'])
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
            pts=[(sg*(h.interp(BODY,cy+.375*math.cos(t),1)+.001),
                  cy+.375*math.cos(t),.347+.375*math.sin(t))
                 for t in [i*math.pi/16 for i in range(17)]]
            h.tube('ArchTrim_'+ax+tag,pts,.022,dark)
        h.box('Sill_'+tag,(sg*.863,.04,.320),(.045,1.90,.100),dark)
        for j,y in enumerate([.04,.97]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.895,y,1.079+y*.045),(.032,.180,.038),paint)
        h.box('MirrorStem_'+tag,(sg*.853,-.76,1.195),(.13,.12,.055),dark)
        ob=h.box('Mirror_'+tag,(sg*.935,-.74,1.252),(.18,.22,.125),paint)
        mod=ob.modifiers.new('Rounded mirror','BEVEL');mod.width=.038;mod.segments=3
        bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
        # Swept narrow pre-facelift lamp, projected onto the actual nose.
        pts=[(sg*.345,-2.16,.904),(sg*.702,-2.16,.938),
             (sg*.824,-2.16,1.046),(sg*.603,-2.16,1.017),(sg*.465,-2.16,.985)]
        ob=h.panel('Headlamp_'+tag,pts,lamp,(0,-1,0),.015,.035);project(ob,-1,-2.16)
        # Separate rear-facing and side-facing lamp parts avoid crossing a corner.
        pts=[(sg*.355,2.16,1.007),(sg*.695,2.16,1.006),
             (sg*.772,2.16,1.178),(sg*.515,2.16,1.160)]
        ob=h.panel('Taillamp_'+tag,pts,red,(0,1,0),.015,.035);project(ob,1,2.16)
        ob=h.panel('ReverseLamp_'+tag,[(sg*.422,2.16,1.057),(sg*.680,2.16,1.056),
             (sg*.730,2.16,1.137),(sg*.504,2.16,1.119)],lamp,(0,1,0),.021,.030);project(ob,1,2.16)
        # Tail lamp's swept flank section conforms to the shoulder surface.
        pts=[]
        for y,z in [(1.71,1.218),(2.035,1.180),(2.04,1.048),(1.88,1.105)]:
            w=h.interp(BODY,y,1)
            # Upper side tapers from .994w at z-0.13 to .94w at z-.008.
            deck=h.interp(BODY,y,2)
            t=max(0,min(1,(z-(deck-.13))/.122))
            pts.append((sg*w*(.994*(1-t)+.94*t),y,z))
        h.panel('TaillampFlank_'+tag,pts,red,(sg,0,0),.012,.030)
        # Circular fog-lamp chrome surround, photographed on early cars.
        pts=[(sg*.637+.082*math.cos(t),-2.16,.510+.065*math.sin(t))
             for t in [i*math.tau/24 for i in range(25)]]
        ob=h.tube('FogRing_'+tag,pts,.010,chrome);project(ob,-1,-2.16)
        for v in ob.data.vertices:
            v.co.y-=.035
        ob=h.panel('FogLamp_'+tag,[(sg*.637+.067*math.cos(t),-2.16,.510+.051*math.sin(t))
                   for t in [i*math.tau/24 for i in range(24)]],dark,(0,-1,0),.015,.030)
        project(ob,-1,-2.16)
        for v in ob.data.vertices:
            v.co.y-=.030
    pts=[(-.465,-2.16,.996),(.465,-2.16,.996),(.235,-2.16,.825),(-.235,-2.16,.825)]
    ob=h.panel('Grille',pts,dark,(0,-1,0),.017,.035);project(ob,-1,-2.16)
    pts=[(-.355,-2.16,.990),(-.215,-2.16,.840),(0,-2.16,.823),(.215,-2.16,.840),(.355,-2.16,.990)]
    ob=h.tube('GrilleV',pts,.025,chrome);project(ob,-1,-2.16)
    pts=[(.065*math.cos(t),-2.190,.923+.065*math.sin(t))
         for t in [i*math.tau/24 for i in range(25)]]
    ob=h.tube('NissanBadge',pts,.010,chrome);project(ob,-1,-2.16)
    ob=h.box('BadgeBar',(0,-2.190,.923),(.14,.020,.024),chrome);project(ob,-1,-2.16)
    for end,sg in [('F',-1),('R',1)]:
        v=[]
        for a,w in [(1.88,.857),(2.05,.810),(2.17,.735)]:
            v.extend([(-w*.96,sg*a,.270),(-w,sg*a,.33),(-w,sg*a,.48),
                      (-w*.97,sg*a,.565),(w*.97,sg*a,.565),(w,sg*a,.48),
                      (w,sg*a,.33),(w*.96,sg*a,.270)])
        f=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            f.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        h.mesh('Bumper_'+end,v,f,dark)
        ob=h.box('Plate_'+end,(0,sg*2.18,.695 if sg<0 else .855),(.43,.020,.105),white if sg<0 else yellow)
    ob=h.box('LowerIntake',(0,-2.175,.516),(.88,.030,.165),dark)
    h.box('HatchHandle',(0,2.175,1.013),(.37,.020,.035),chrome)
    h.tube('RearWiper',[(.0,1.887,1.274),(-.34,1.839,1.293)],.010,dark)
    # Fit overall extremities, preserving axles; exact 4.380 m total.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1; a=abs(v.co.y)
            if a>1.78:
                v.co.y=sg*(1.78+(a-1.78)*(.410)/(ends[sg]-1.78))
    save()

def export():
    configure();h.export()

def capture(stem,direction,scale=5.3,perspective=False):
    configure();h.capture(stem,direction,scale,perspective)
    bpy.context.scene.display.shading.show_shadows=False
    bpy.ops.render.render(write_still=True)

def bounds(path):
    configure();h.bounds(path)
