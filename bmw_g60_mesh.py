"""G60 saloon Stage A, independently constructed from bmw-g60-1..4.jpg."""
import os
import math
import json
import bpy
import bmesh
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'BMW5G60'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-g60.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-g60')
# y, half width, upper shoulder height. No other BMW meshes are used.
BODY = [(-2.51,.79,.88),(-2.43,.88,.97),(-2.20,.925,1.015),
        (-1.62,.95,1.065),(-1.03,.945,1.095),(-.55,.94,1.08),
        (.35,.94,1.095),(1.10,.95,1.12),(1.55,.945,1.125),
        (2.02,.92,1.115),(2.38,.875,1.08),(2.51,.81,1.015)]
# y, roof-edge height, roof-edge half width; transverse crown adds .025.
ROOF = [(-1.03,1.105,.845),(-.82,1.29,.794),(-.53,1.445,.742),
        (-.29,1.483,.723),(.08,1.490,.720),(.53,1.485,.722),
        (.85,1.455,.738),(1.08,1.395,.76),(1.35,1.245,.807),
        (1.66,1.13,.849)]
AXLES = (-1.61,1.385)

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF
    h.BODY=BODY
    h.ROOF=ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(i for i in vals if i=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for n,c in [('Glazing',(0,0,0)),('Rubber',(.018,.018,.018)),
                ('Chrome',(.60,.60,.60)),('Lamp',(.8,.84,.86)),
                ('Tail',(.65,.008,.018)),('Plate',(.85,.85,.85))]:
        cb.material(P+n,(*c,1))
    ys=sorted(set([r[0] for r in BODY]+[cy+.365*math.cos(i*math.pi/32)
                  for cy in AXLES for i in range(33)]))
    v=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.20
        for cy in AXLES:
            d=abs(y-cy)
            if d<.365:
                under=max(under,.35+math.sqrt(max(0,.365**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.008,.44)),
                  (-w*.995,y,z-.14),(-w*.94,y,z-.015),
                  (-w*.52,y,z+.016),(0,y,z+.03),(w*.52,y,z+.016),
                  (w*.94,y,z-.015),(w*.995,y,z-.14),
                  (w,y,max(under+.008,.44)),(w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    h.mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        base=h.interp(BODY,y,2)-.025
        v.extend([(-.87,y,base),(-w,y,z),(0,y,z+.025),(w,y,z),(.87,y,base)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('Cabin',v,f,paint)
    for sg,tag in [(1,'L'),(-1,'R')]:
        for cy,end in zip(AXLES,['F','R']):
            cb.build_wheel(P+'_Wheel_'+end+tag,sg*.905,cy,.35,.35,.235,
                           [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Chrome']])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    base=h.interp(BODY,y,2)-.025
    t=(z-base)/(top-base)
    return (sg*(.87*(1-t)+w*t),y,z)

def details():
    configure()
    paint,glass,dark,chrome,lamp,red,plate=[bpy.data.materials[P+n] for n in
        ['Paint','Glazing','Rubber','Chrome','Lamp','Tail','Plate']]
    for name,y0,y1,normal in [('Windscreen',-.98,-.45,(0,-.65,.76)),
                              ('RearScreen',.96,1.58,(0,.60,.80))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,glass)
    for sg,tag in [(1,'L'),(-1,'R')]:
        for name,yz in [
            ('FrontDoorGlass',[(-.90,1.115),(-.72,1.28),(-.47,1.425),(-.24,1.455),(.21,1.459),(.25,1.113)]),
            ('RearDoorGlass',[(.31,1.115),(.27,1.459),(.52,1.455),(.81,1.426),(1.01,1.369),(1.10,1.14)]),
            ('QuarterGlass',[(1.17,1.14),(1.08,1.34),(1.27,1.25),(1.43,1.16),(1.37,1.137)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.3))
        h.tube('WindowSill_'+tag,[tuple(Vector(side(y,z,sg))+Vector((sg*.015,0,0)))
               for y,z in [(-.91,1.10),(.3,1.10),(1.44,1.13)]],.009,chrome)
        for y in [-.12,.89]:
            h.box('Handle_'+tag+str(y),(sg*.94,y,1.015),(.025,.165,.042),dark)
        h.box('MirrorStem_'+tag,(sg*.917,-.82,1.14),(.12,.10,.045),dark)
        h.box('Mirror_'+tag,(sg*1.015,-.84,1.20),(.18,.24,.12),paint)
        h.tube('LowerTrim_'+tag,[(sg*.92,y,.27) for y in [-1.17,.1,.98]],.018,dark)
        # Lamps are fitted onto the local nose and tail surfaces by ray casting.
        for name,coords,mat,front in [
            ('Headlamp',[(.53,.875),(.82,.90),(.86,1.005),(.50,.94)],lamp,True),
            ('Taillamp',[(.30,.91),(.80,.91),(.83,1.015),(.72,1.04),(.38,.975)],red,False)]:
            pts=[]
            for x,z in coords:
                hit,loc,n,idx=bpy.data.objects[P+'_Hull'].ray_cast(Vector((sg*x,-4 if front else 4,z)),Vector((0,1 if front else -1,0)))
                if not hit:
                    raise RuntimeError('Lamp misses hull '+name)
                pts.append(tuple(loc))
            h.panel(name+'_'+tag,pts,mat,(0,-1 if front else 1,0),.012,.04)
        grille=[(.025,.64),(.35,.64),(.50,.75),(.51,.91),(.42,.975),(.08,.965),(.025,.91)]
        h.panel('GrilleSurround_'+tag,[(sg*x,-2.517,z) for x,z in grille],chrome,(0,-1,0),.008,.035)
        cx,cz=.255,.805
        h.panel('Grille_'+tag,[(sg*(cx+(x-cx)*.90),-2.528,cz+(z-cz)*.88) for x,z in grille],dark,(0,-1,0),.008,.025)
        for i in range(5):
            h.box('GrilleSlat_'+tag+str(i),(sg*(.09+i*.074),-2.541,.81),(.012,.012,.24),chrome)
    h.box('Bumper_F',(0,-2.43,.43),(1.69,.20,.28),paint)
    h.box('Bumper_R',(0,2.43,.43),(1.70,.20,.30),paint)
    h.box('LowerIntake',(0,-2.537,.36),(1.40,.02,.15),dark)
    h.box('RearValance',(0,2.535,.255),(1.57,.025,.12),dark)
    h.box('Plate_F',(0,-2.551,.565),(.45,.018,.11),plate)
    h.box('Plate_R',(0,2.525,.79),(.45,.018,.11),plate)
    # Keep the measured body envelope; mirrors are excluded from published body width.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for o in objects:
        for v in o.data.vertices:
            if abs(v.co.y)>2.2:
                sg=-1 if v.co.y<0 else 1
                v.co.y=sg*(2.2+(abs(v.co.y)-2.2)*.330/(ends[sg]-2.2))
    save()

def export():
    configure()
    h.export()

def finish_lamps():
    configure()
    hull=bpy.data.objects[P+'_Hull']
    dark=bpy.data.materials[P+'Rubber']
    lamp=bpy.data.materials[P+'Lamp']
    for tag,sg in [('L',1),('R',-1)]:
        ob=bpy.data.objects[P+'_Headlamp_'+tag]
        ob.data.materials[0]=dark
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
        bm.to_mesh(ob.data)
        bm.free()
        for v in ob.data.vertices:
            hit,loc,n,idx=hull.ray_cast(Vector((v.co.x,-4,v.co.z)),Vector((0,1,0)))
            if hit:
                v.co.y=loc.y-.014
        pts=[]
        for x,z in [(.54,.925),(.80,.978),(.82,.995),(.52,.944)]:
            hit,loc,n,idx=hull.ray_cast(Vector((sg*x,-4,z)),Vector((0,1,0)))
            if hit:
                pts.append(tuple(loc+Vector((0,-.022,0))))
        h.panel('HeadlampLight_'+tag,pts,lamp,(0,-1,0),.008,.012)
    save()

def capture(stem,direction,scale=6.2,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)

def repair_glazing():
    """Conform complete tessellated panels to the actual supporting cabin."""
    from mathutils.bvhtree import BVHTree
    configure()
    cabin=bpy.data.objects[P+'_Cabin']
    tree=BVHTree.FromPolygons([v.co.copy() for v in cabin.data.vertices],
                             [p.vertices[:] for p in cabin.data.polygons])
    for ob in list(bpy.context.scene.objects):
        sideglass='DoorGlass' in ob.name or 'QuarterGlass' in ob.name
        screen=ob.name in [P+'_Windscreen',P+'_RearScreen']
        if not (sideglass or screen):
            continue
        old=ob.data
        k=len(old.vertices)//2
        if sideglass:
            points=[(old.vertices[i].co+old.vertices[i+k].co)*.5 for i in range(k)]
            faces=[tuple(range(k))]
        else:
            points=[(old.vertices[i].co+old.vertices[i+k].co)*.5 for i in range(k)]
            rows=k//3
            faces=[(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                   for i in range(rows-1) for j in range(2)]
        me=bpy.data.meshes.new(ob.name+'Seated')
        me.from_pydata(points,[],faces)
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=8,use_grid_fill=True)
        bm.to_mesh(me)
        bm.free()
        outer=[]
        inner=[]
        for v in me.vertices:
            x,y,z=v.co
            sg=1 if x>=0 else -1
            origin=Vector((sg*3,y,z)) if sideglass else Vector((x,y,3))
            direction=Vector((-sg,0,0)) if sideglass else Vector((0,0,-1))
            loc,n,idx,d=tree.ray_cast(origin,direction)
            if loc is None:
                raise RuntimeError('No glazing support '+ob.name)
            outer.append(tuple(loc+n*.015))
            inner.append(tuple(loc-n*.005))
        faces=[tuple(p.vertices) for p in me.polygons]
        count=len(outer)
        edges={}
        for f in faces:
            for a,b in zip(f,f[1:]+f[:1]):
                key=tuple(sorted((a,b)))
                edges[key]=edges.get(key,0)+1
        closed=faces+[tuple(i+count for i in reversed(f)) for f in faces]
        closed.extend((a,b,b+count,a+count) for (a,b),n in edges.items() if n==1)
        me.clear_geometry()
        me.from_pydata(outer+inner,[],closed)
        me.materials.append(bpy.data.materials[P+'Glazing'])
        bm=bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(me); bm.free()
        ob.data=me
        me.update()
    save()

def repair_mirrors():
    """Extend the existing stems into the cabin and mirror housings."""
    for tag,sg in [('L',1),('R',-1)]:
        ob=bpy.data.objects[P+'_MirrorStem_'+tag]
        verts,faces=cb.box(sg*.901,-.82,1.145,.192,.10,.055)
        ob.data.clear_geometry()
        ob.data.from_pydata(verts,[],faces)
        ob.data.update()
    save()

def repair_scuttle():
    """Remove the exposed front cabin cap beneath the windscreen base."""
    cabin=bpy.data.objects[P+'_Cabin']
    hull=bpy.data.objects[P+'_Hull']
    # The first cabin ring previously projected above the bonnet as a vertical step.
    # Match that ring to the existing bonnet surface without altering its contour.
    for v in cabin.data.vertices[:5]:
        x,y,z=v.co
        hit,loc,n,idx=hull.ray_cast(Vector((x,y,3)),Vector((0,0,-1)))
        if not hit:
            raise RuntimeError('Scuttle misses bonnet')
        v.co.z=loc.z-.001
    cabin.data.update()
    # Re-seat the windscreen on the repaired scuttle without changing its outline.
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons([v.co.copy() for v in cabin.data.vertices],
                             [p.vertices[:] for p in cabin.data.polygons])
    screen=bpy.data.objects[P+'_Windscreen']
    k=len(screen.data.vertices)//2
    for i in range(k):
        mid=(screen.data.vertices[i].co+screen.data.vertices[i+k].co)*.5
        loc,n,idx,d=tree.ray_cast(Vector((mid.x,mid.y,3)),Vector((0,0,-1)))
        if loc is None:
            raise RuntimeError('Windscreen misses repaired scuttle')
        screen.data.vertices[i].co=loc+n*.015
        screen.data.vertices[i+k].co=loc-n*.005
    screen.data.update()
    save()
