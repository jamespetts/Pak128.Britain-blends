"""Independent J12 launch-phase shell, measured against local photographs 1-4.

Photos 1/4 show the facelift; 2/3 show the launch car (same registration).
The even phase split selects launch. Photo 1 projected nose/tail x 1234/55,
axles x 732/171, roof z 77, tyre-ground z 584/544: WB/projected length .476,
not an orthographic ratio. Photo 2 axles x 657/1165, overall x 44/1227:
.429. These oblique ratios cannot replace calibrated WB/L .60226.
Photo 3 supplies the upright tail, rising belt and tapered quarter glazing.
Calibration supplied: English Wikipedia Nissan Qashqai J12 infobox:
L 4.425, W 1.835, H 1.625, WB 2.665 m; width excludes mirrors.
No geometry is inherited from J11. Shared helpers make closed primitives only.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT=os.path.dirname(__file__)
P='NissanQashqaiJ12'
MASTER=os.path.join(ROOT,'citycars','4.5','nissan-qashqai-j12.blend')
REF=os.path.join(ROOT,'citycars','references','nissan-qashqai-j12')
AXLES=(-1.3025,1.3625)
BODY=[(-2.18,.750,1.000),(-2.09,.815,1.042),(-1.88,.887,1.100),
      (-1.3025,.9175,1.137),(-.94,.912,1.151),(-.30,.909,1.172),
      (.40,.912,1.199),(1.02,.915,1.242),(1.3625,.9175,1.265),
      (1.78,.895,1.276),(2.06,.850,1.228),(2.18,.795,1.161)]
ROOF=[(-1.01,1.150,.854),(-.77,1.346,.807),(-.51,1.528,.758),
      (-.29,1.588,.744),(.02,1.600,.739),(.58,1.598,.742),
      (.98,1.584,.750),(1.29,1.563,.762),(1.49,1.528,.775),
      (1.68,1.425,.803),(1.99,1.265,.836)]

def configure():
    h.P=P; h.MASTER=MASTER; h.REF=REF; h.BODY=BODY; h.ROOF=ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def belt(y):
    return h.interp(BODY,y,2)-.008

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    b=belt(y); bw=h.interp(BODY,y,1)*.945
    t=max(0,min(1,(z-b)/max(.001,top-b)))
    return (sg*(bw*(1-t)+w*t),y,z)

def loft(name,rings,mat):
    n=len(rings[0]); v=[p for row in rings for p in row]
    f=[tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        f.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)])
    return h.mesh(name,v,f,mat)

def shell():
    configure()
    if bpy.data.scenes.get(P+'StageA'):
        raise RuntimeError('J12 scene already exists; do not overwrite silently')
    scene=bpy.data.scenes.new(P+'StageA'); bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.022,.022,.022)),
                     ('Chrome',(.65,.65,.65)),('Hub',(.48,.48,.48)),
                     ('Lamp',(.90,.90,.87)),('Tail',(.65,.008,.018)),
                     ('Plate',(.88,.88,.84)),('RearPlate',(.86,.64,.02))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+[cy+.379*math.cos(i*math.pi/24)
                 for cy in AXLES for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2); under=.275
        for cy in AXLES:
            d=abs(y-cy)
            if d<.379:
                under=max(under,.355+math.sqrt(max(0,.379**2-d*d)))
        rings.append([(-w*.975,y,under),(-w,y,max(under+.012,.440)),
                      (-w*.997,y,max(under+.026,z-.115)),(-w*.945,y,z-.008),
                      (-w*.52,y,z+.014),(0,y,z+.024),(w*.52,y,z+.014),
                      (w*.945,y,z-.008),(w*.997,y,max(under+.026,z-.115)),
                      (w,y,max(under+.012,.440)),(w*.975,y,under)])
    ob=loft('Hull',rings,paint); dark=bpy.data.materials[P+'Rubber']
    ob.data.materials.append(dark)
    for poly in ob.data.polygons:
        if poly.index>=2 and (poly.index-2)%11 in [0,9,10]:
            poly.material_index=1
    rings=[]
    for y,z,w in ROOF:
        bw=h.interp(BODY,y,1)*.945
        rings.append([(-bw,y,belt(y)),(-w,y,z),(0,y,z+.025),
                      (w,y,z),(bw,y,belt(y))])
    loft('CabinClosedRoof',rings,paint)
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in zip(['F','R'],AXLES):
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.8725,cy,.355,.355,.225,
                           [dark,bpy.data.materials[P+'Hub']])
    save()

def glazing():
    configure(); glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.958,-.337,(0,-.72,.69)),
                             ('RearScreen',1.545,1.939,(0,.62,.78))]:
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
        for name,yz in [
          ('FrontDoorGlass',[(-.90,1.196),(-.69,1.359),(-.46,1.512),(-.29,1.549),(.15,1.560),(.19,1.210)]),
          ('RearDoorGlass',[(.27,1.216),(.23,1.560),(.58,1.559),(.97,1.543),(1.12,1.504),(1.19,1.282),(.92,1.248)]),
          ('QuarterGlass',[(1.25,1.299),(1.21,1.505),(1.36,1.494),(1.56,1.412),(1.60,1.360)])]:
            ob=h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,0))
            bm=bmesh.new(); bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
            bm.to_mesh(ob.data); bm.free()
            for v in ob.data.vertices:
                x,y,z=v.co; surf=side(y,z,sg)[0]
                v.co.x=surf+sg*(.015 if sg*(x-surf)>0 else -.015)
        yz=[(-.91,1.179),(.20,1.192),(.93,1.232),(1.23,1.282),(1.63,1.345)]
        h.tube('WindowLowerTrim_'+tag,[(side(y,z,sg)[0]+sg*.014,y,z) for y,z in yz],.009,bpy.data.materials[P+'Chrome'])
    save()

def project(ob,sg,base):
    hull=bpy.data.objects[P+'_Hull']
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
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
            pts=[(sg*(h.interp(BODY,cy+.380*math.cos(t),1)+.001),
                  cy+.380*math.cos(t),.355+.380*math.sin(t))
                 for t in [i*math.pi/20 for i in range(21)]]
            h.tube('ArchTrim_'+ax+tag,pts,.021,dark)
        h.box('Sill_'+tag,(sg*.882,.04,.326),(.045,1.92,.100),dark)
        for j,y in enumerate([.035,.98]):
            h.box('Handle_%s_%d'%(tag,j),(sg*.911,y,1.123+y*.045),(.032,.178,.038),paint)
        h.box('MirrorStem_'+tag,(sg*.866,-.78,1.244),(.13,.125,.058),dark)
        ob=h.box('Mirror_'+tag,(sg*.950,-.77,1.300),(.18,.215,.124),paint)
        mod=ob.modifiers.new('Rounded mirror','BEVEL'); mod.width=.035; mod.segments=3
        bpy.context.view_layer.objects.active=ob; bpy.ops.object.modifier_apply(modifier=mod.name)
        # Launch C-shaped lamp: separate thin upper DRL and broader lower unit.
        pts=[(sg*.377,-2.18,.949),(sg*.736,-2.18,.976),
             (sg*.806,-2.18,1.054),(sg*.615,-2.18,1.018)]
        ob=h.panel('Headlamp_'+tag,pts,lamp,(0,-1,0),.015,.035); project(ob,-1,-2.18)
        pts=[(sg*.390,-2.18,1.002),(sg*.803,-2.18,1.086),
             (sg*.780,-2.18,1.105),(sg*.430,-2.18,1.033)]
        ob=h.panel('UpperDRL_'+tag,pts,lamp,(0,-1,0),.015,.035); project(ob,-1,-2.18)
        pts=[(sg*.733,-2.18,.632),(sg*.795,-2.18,.840),
             (sg*.797,-2.18,.951),(sg*.755,-2.18,.929)]
        ob=h.panel('BumperInset_'+tag,pts,dark,(0,-1,0),.015,.035); project(ob,-1,-2.18)
        # Narrow horizontal tail lamps; rear and flank are separate fitted panels.
        pts=[(sg*.345,2.18,1.092),(sg*.738,2.18,1.100),
             (sg*.802,2.18,1.207),(sg*.410,2.18,1.221)]
        ob=h.panel('Taillamp_'+tag,pts,red,(0,1,0),.015,.035); project(ob,1,2.18)
        pts=[(sg*.450,2.18,1.115),(sg*.730,2.18,1.119),
             (sg*.759,2.18,1.153),(sg*.471,2.18,1.161)]
        ob=h.panel('ReverseLamp_'+tag,pts,lamp,(0,1,0),.021,.030); project(ob,1,2.18)
        pts=[]
        for y,z in [(1.64,1.253),(2.04,1.220),(2.06,1.116),(1.84,1.182)]:
            w=h.interp(BODY,y,1); deck=h.interp(BODY,y,2)
            t=max(0,min(1,(z-(deck-.115))/.107))
            pts.append((sg*w*(.997*(1-t)+.945*t),y,z))
        ob=h.panel('TaillampFlank_'+tag,pts,red,(sg,0,0),.012,.030)
        fit_flank(ob,sg)
        h.box('RearReflector_'+tag,(sg*.635,2.181,.392),(.22,.026,.040),red)
    pts=[(-.487,-2.18,1.027),(.487,-2.18,1.027),(.246,-2.18,.704),(-.246,-2.18,.704)]
    ob=h.panel('Grille',pts,dark,(0,-1,0),.017,.035); project(ob,-1,-2.18)
    pts=[(-.480,-2.18,1.018),(-.257,-2.18,.721),(0,-2.18,.701),(.257,-2.18,.721),(.480,-2.18,1.018)]
    ob=h.tube('GrilleV',pts,.026,chrome); project(ob,-1,-2.18)
    pts=[(.066*math.cos(t),-2.205,.913+.066*math.sin(t)) for t in [i*math.tau/24 for i in range(25)]]
    ob=h.tube('NissanBadge',pts,.009,chrome); project(ob,-1,-2.18)
    ob=h.box('BadgeBar',(0,-2.205,.913),(.14,.020,.025),chrome); project(ob,-1,-2.18)
    for end,sg in [('F',-1),('R',1)]:
        rings=[]
        for a,w in [(1.91,.875),(2.07,.840),(2.19,.775)]:
            rings.append([(-w*.96,sg*a,.275),(-w,sg*a,.34),(-w,sg*a,.48),
                          (-w*.97,sg*a,.567),(w*.97,sg*a,.567),(w,sg*a,.48),
                          (w,sg*a,.34),(w*.96,sg*a,.275)])
        loft('Bumper_'+end,rings,dark)
        h.box('Plate_'+end,(0,sg*2.20,.639 if sg<0 else .943),(.43,.020,.105),white if sg<0 else yellow)
    h.box('LowerIntake',(0,-2.198,.419),(.97,.025,.112),dark)
    h.box('HatchHandle',(0,2.194,1.088),(.36,.025,.030),chrome)
    h.tube('RearWiper',[(0,1.941,1.313),(-.33,1.897,1.336)],.010,dark)
    # Reference photograph 3 shows a short integral roof-edge overhang.
    loft('RoofTrailingLip',[[(-w,y,z-.025),(-w,y,z),(0,y,z+.020),(w,y,z),(w,y,z-.025)]
         for y,z,w in [(1.36,1.550,.765),(1.52,1.530,.780),(1.57,1.503,.786)]],paint)
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1; a=abs(v.co.y)
            if a>1.80:
                v.co.y=sg*(1.80+(a-1.80)*.4125/(ends[sg]-1.80))
    fit_width()
    save()

def export():
    configure(); h.export()

def capture(stem,direction,scale=5.4,perspective=False):
    configure(); h.capture(stem,direction,scale,perspective)
    bpy.context.scene.display.shading.show_shadows=False
    bpy.ops.render.render(write_still=True)

def bounds(path):
    configure(); h.bounds(path)

def fit_flank(ob,sg):
    """Fit every lamp vertex to the real side, including the shoulder crease."""
    hull=bpy.data.objects[P+'_Hull']
    bm=bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
    bm.to_mesh(ob.data); bm.free()
    for v in ob.data.vertices:
        x,y,z=v.co; w=h.interp(BODY,y,1); deck=h.interp(BODY,y,2)
        t=max(0,min(1,(z-(deck-.115))/.107))
        base=sg*w*(.997*(1-t)+.945*t)
        outside=sg*(x-base)>0
        hit,loc,n,idx=hull.ray_cast(Vector((sg*4,y,z)),Vector((-sg,0,0)))
        if not hit:
            raise RuntimeError('Flank lamp outside support')
        v.co.x=loc.x+sg*(.012 if outside else -.018)

def fit_width():
    """Keep arch cladding and handles inside the calibrated non-mirror width."""
    for ob in bpy.context.scene.objects:
        if ob.type!='MESH' or 'Mirror' in ob.name:
            continue
        for v in ob.data.vertices:
            v.co.x=max(-.9175,min(.9175,v.co.x))
