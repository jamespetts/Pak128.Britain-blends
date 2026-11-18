"""Photograph-referenced three-door R3 variant of the accepted HH-R."""
import bpy
import bmesh
import os
import json
import math
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'Rover200R3'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'rover-200-r3.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'rover-200-r3')
BODY = [(-1.965,.718,.730),(-1.895,.776,.785),(-1.685,.821,.835),
        (-1.105,.845,.895),(-.855,.845,.923),(.175,.845,.935),
        (.85,.842,.955),(1.395,.830,.965),(1.70,.805,.953),
        (1.86,.775,.915),(1.965,.736,.855)]
ROOF = [(-.865,.932,.773),(-.685,1.107,.744),(-.435,1.314,.698),
        (-.255,1.380,.677),(.005,1.395,.673),(.50,1.395,.673),
        (.82,1.377,.682),(1.02,1.325,.699),(1.40,1.130,.748),
        (1.83,.975,.783)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF
    h.BODY=BODY
    h.ROOF=ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build():
    configure()
    source=bpy.data.scenes.get('Rover400HHRStageA')
    if source is None:
        raise RuntimeError('HH-R source scene is required')
    scene=bpy.data.scenes.get(P+'StageA')
    if scene is None:
        scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for o in list(scene.objects):
        bpy.data.objects.remove(o,do_unlink=True)
    for old in list(bpy.data.materials):
        if old.name.startswith('Rover400HHR'):
            name=old.name.replace('Rover400HHR',P,1)
            mat=bpy.data.materials.get(name)
            if mat is None:
                mat=old.copy()
                mat.name=name
    paint=bpy.data.materials[P+'Paint']
    cb.material(P+'Glass',(0,0,0,1),roughness=.7)
    # Source meshes and materials are copied, never shared or changed.
    keep=['Headlamp','Grille','RoverBadge','Bumper_F','BumperRubbing_F',
          'Plate_F','LowerIntake','Mirror','SideIndicator','Wheel_']
    for old in list(source.objects):
        suffix=old.name.replace('Rover400HHR_','',1)
        if old.type!='MESH' or not any(suffix.startswith(k) for k in keep):
            continue
        before=cb.world_bbox(old)
        ob=old.copy()
        ob.data=old.data.copy()
        ob.name=P+'_'+suffix
        scene.collection.objects.link(ob)
        for i,mat in enumerate(ob.data.materials):
            ob.data.materials[i]=bpy.data.materials[mat.name.replace('Rover400HHR',P,1)]
        for v in ob.data.vertices:
            v.co.x*=1.690/1.695
            v.co.y+=.055 if suffix.startswith('Wheel_R') else .175
        print('COPY',old.name,before,'TO',ob.name,cb.world_bbox(ob))
    # Closed body, with true arch openings. Axles remain exactly 2.500 m apart.
    ys=sorted(set([r[0] for r in BODY]+[cy+.315*math.cos(i*math.pi/24)
                  for cy in (-1.105,1.395) for i in range(25)]))
    verts=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.205
        for cy in (-1.105,1.395):
            d=abs(y-cy)
            if d<.315:
                under=max(under,.290+math.sqrt(max(0,.315**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(under+.012,.36)),
                      (-w*.995,y,max(under+.025,z-.12)),(-w*.94,y,z-.012),
                      (-w*.55,y,z+.018),(0,y,z+.030),(w*.55,y,z+.018),
                      (w*.94,y,z-.012),(w*.995,y,max(under+.025,z-.12)),
                      (w,y,max(under+.012,.36)),(w*.97,y,under)])
    faces=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        faces.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    h.mesh('Hull',verts,faces,paint)
    verts=[]
    for y,z,w in ROOF:
        verts.extend([(-.788,y,.924),(-w,y,z),(0,y,z+.025),(w,y,z),(.788,y,.924)])
    faces=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('CabinClosedRoof',verts,faces,paint)
    save()

def side(y,z,sign):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=max(0,min(1,(z-.924)/max(.001,top-.924)))
    return (sign*(.788*(1-t)+w*t),y,z)

def details():
    configure()
    stems=['Windscreen','RearScreen','DoorGlass','QuarterGlass','RubbingStrip',
           'Handle','DoorSeam','Taillamp','ReverseLamp','Bumper_R','BumperRubbing_R',
           'Plate_R','RoofSpoiler','HatchHandle','RearWiper']
    for o in list(bpy.context.scene.objects):
        if any(o.name.startswith(P+'_'+s) for s in stems):
            bpy.data.objects.remove(o,do_unlink=True)
    paint,glass,dark,red,lamp,yellow=[bpy.data.materials[P+s] for s in
                ['Paint','Glass','Rubber','Tail','Lamp','RearPlate']]
    for name,y0,y1,normal in [('Windscreen',-.830,-.290,(0,-.65,.76)),
                             ('RearScreen',1.055,1.755,(0,.60,.80))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        verts=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.043,0,w-.043]:
                verts.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(verts)
        verts += [tuple(Vector(p)-n*.030) for p in verts]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        # One long opening front door and one fixed quarter panel per side.
        for name,yz in [
            ('DoorGlass',[(-.775,.957),(-.635,1.090),(-.395,1.296),(-.215,1.348),
                          (.31,1.358),(.36,.957)]),
            ('QuarterGlass',[(.425,.957),(.375,1.358),(.50,1.358),(.78,1.340),
                             (.96,1.290),(1.15,1.177),(1.35,1.060),(1.37,.977)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.25))
        h.tube('RubbingStrip_'+tag,[(sg*(h.interp(BODY,y,1)+.002),y,.510) for y in [-.735,.35,1.12]],.027,dark)
        h.box('Handle_'+tag,(sg*.842,.265,.855),(.030,.145,.045),dark)
        h.tube('DoorSeam_'+tag,[(sg*(h.interp(BODY,y,1)+.003),y,z) for y,z in
                               [(.40,.925),(.40,.57),(.375,.255)]],.003,dark)
        # Broad-based triangular hatch lamps, not the saloon's narrow lamps.
        pts=[(sg*.445,1.965,.565),(sg*.746,1.965,.573),(sg*.750,1.965,.735),
             (sg*.674,1.965,.915),(sg*.590,1.965,.925)]
        rear=h.panel('Taillamp_'+tag,pts,red,(0,1,0),.015,.050)
        reverse=h.panel('ReverseLamp_'+tag,[(sg*.560,1.978,.780),(sg*.722,1.978,.780),
                         (sg*.667,1.978,.890),(sg*.600,1.978,.895)],lamp,(0,1,0),.015,.050)
        hull=bpy.data.objects[P+'_Hull']
        for ob in [rear,reverse]:
            bm=bmesh.new(); bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
            bm.to_mesh(ob.data); bm.free()
            for v in ob.data.vertices:
                x,y,z=v.co
                hit,loc,n,idx=hull.ray_cast(Vector((x,4,z)),Vector((0,-1,0)))
                if not hit:
                    raise RuntimeError('Lamp outside supporting shell '+ob.name)
                v.co=loc+n*.014
                v.co.y+=(y-1.965)+.003
    # A small roof-edge spoiler follows the transverse roof crown.
    verts=[]
    for y,z,w in [(.90,1.366,.697),(1.075,1.365,.710),(1.12,1.318,.716)]:
        verts.extend([(-w,y,z-.035),(-w,y,z),(0,y,z+.018),(w,y,z),(w,y,z-.035)])
    faces=[tuple(range(4,-1,-1)),tuple(10+j for j in range(5))]
    for i in range(2):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('RoofSpoiler',verts,faces,paint)
    verts=[]
    for y,w in [(1.765,.802),(1.89,.778),(1.985,.711)]:
        verts.extend([(-w*.96,y,.230),(-w,y,.300),(-w,y,.490),
                      (-w*.98,y,.563),(w*.98,y,.563),(w,y,.490),
                      (w,y,.300),(w*.96,y,.230)])
    faces=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
    for i in range(2):
        faces.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
    h.mesh('Bumper_R',verts,faces,paint)
    h.tube('BumperRubbing_R',[(-.794,1.79,.473),(-.747,1.925,.473),(-.648,1.975,.473),
                             (.648,1.975,.473),(.747,1.925,.473),(.794,1.79,.473)],.027,dark)
    h.box('Plate_R',(0,1.975,.720),(.405,.020,.120),yellow)
    h.box('HatchHandle',(0,1.975,.850),(.37,.028,.045),dark)
    h.tube('RearWiper',[(.08,1.760,1.020),(.39,1.701,1.046)],.012,dark)
    # Fit extremities only; do not change the wheel positions or wheelbase.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            a=abs(v.co.y)
            if a>1.72:
                v.co.y=sg*(1.72+(a-1.72)*(1.985-1.72)/(ends[sg]-1.72))
    save()

def capture(stem,direction,scale=4.9,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def fit_front():
    """Transfer the accepted nose's surface offsets onto the new hull."""
    from mathutils.bvhtree import BVHTree
    oldh=bpy.data.objects['Rover400HHR_Hull']
    newh=bpy.data.objects[P+'_Hull']
    oldtree=BVHTree.FromPolygons([v.co for v in oldh.data.vertices],
                                [p.vertices[:] for p in oldh.data.polygons])
    stems=['Headlamp','Grille','RoverBadge','Bumper_F','BumperRubbing_F','Plate_F','LowerIntake']
    for ob in list(bpy.context.scene.objects):
        suffix=ob.name[len(P)+1:]
        if not any(suffix.startswith(s) for s in stems):
            continue
        old=bpy.data.objects.get('Rover400HHR_'+suffix)
        for v,ov in zip(ob.data.vertices,old.data.vertices):
            x,z=v.co.x,v.co.z
            loc,n,idx,dist=oldtree.ray_cast(Vector((ov.co.x,-4,z)),Vector((0,1,0)))
            b,newloc,nn,ii=newh.ray_cast(Vector((x,-4,z)),Vector((0,1,0)))
            if loc is not None and b:
                v.co.y=newloc.y+ov.co.y-loc.y
    save()

def finish():
    configure()
    scene=bpy.context.scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1.0
    amber=cb.material(P+'Amber',(.92,.30,.015,1))
    hull=bpy.data.objects[P+'_Hull']
    for tag,sg in [('L',1),('R',-1)]:
        name=P+'_FrontIndicator_'+tag
        if bpy.data.objects.get(name):
            bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
        ob=h.panel('FrontIndicator_'+tag,[(sg*.605,-1.965,.663),(sg*.719,-1.965,.681),
                    (sg*.705,-1.965,.750),(sg*.616,-1.965,.759)],amber,(0,-1,0),.015,.030)
        bm=bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
        bm.to_mesh(ob.data); bm.free()
        for v in ob.data.vertices:
            x,y,z=v.co
            hit,loc,n,idx=hull.ray_cast(Vector((x,-4,z)),Vector((0,1,0)))
            if hit:
                v.co.y=loc.y-.030+(y+1.980)
    objects=[o for o in scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            a=abs(v.co.y)
            if a>1.72:
                v.co.y=sg*(1.72+(a-1.72)*(1.985-1.72)/(ends[sg]-1.72))
    save()

def refine_lamps():
    """Keep the lamp outline on the tail rather than across the shoulder break."""
    configure()
    hull=bpy.data.objects[P+'_Hull']
    for tag,sg in [('L',1),('R',-1)]:
        for stem,mat,yz in [
            ('Taillamp','Tail',[(.425,.565),(.738,.573),(.738,.720),
                               (.660,.880),(.601,.885)]),
            ('ReverseLamp','Lamp',[(.535,.758),(.704,.758),(.654,.856),(.606,.862)])]:
            old=bpy.data.objects.get(P+'_'+stem+'_'+tag)
            if old:
                bpy.data.objects.remove(old,do_unlink=True)
            ob=h.panel(stem+'_'+tag,[(sg*x,1.965,z) for x,z in yz],
                       bpy.data.materials[P+mat],(0,1,0),.015,.030)
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=4,use_grid_fill=True)
            bm.to_mesh(ob.data);bm.free()
            for v in ob.data.vertices:
                x,y,z=v.co
                hit,loc,n,idx=hull.ray_cast(Vector((x,4,z)),Vector((0,-1,0)))
                if not hit:
                    raise RuntimeError('Lamp outside supporting surface')
                v.co=loc+n*.014
                v.co.y+=(y-1.965)+.003
                if stem=='ReverseLamp':
                    v.co.y+=.006
    save()

def bounds(path):
    configure()
    h.bounds(path)

def export():
    configure()
    h.export()
