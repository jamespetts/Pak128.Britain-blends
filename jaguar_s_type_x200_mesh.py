"""Photo-referenced Jaguar X200 metres geometry and diagnostic captures."""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb

P = 'JaguarSTypeX200'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT,'citycars','4.5','jaguar-s-type-x200.blend')
REF = os.path.join(ROOT,'citycars','references','jaguar-s-type-x200')


def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))


def panel(n,pts,m,normal,proud=.015,depth=.030):
    normal=Vector(normal).normalized()
    a=[Vector(p)+normal*proud for p in pts]
    k=len(a)
    return mesh(n,[tuple(p) for p in a]+[tuple(p-normal*depth) for p in a],
                [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+
                [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)


def tube(n,pts,r,m):
    v=[]
    for i,p in enumerate(pts):
        t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
        a=t.cross(Vector((0,0,1)))
        if a.length<.01:
            a=t.cross(Vector((0,1,0)))
        a.normalize()
        b=t.cross(a).normalized()
        v.extend([tuple(Vector(p)+r*(a*math.cos(j*math.tau/8)+b*math.sin(j*math.tau/8))) for j in range(8)])
    f=[tuple(range(7,-1,-1)),tuple((len(pts)-1)*8+j for j in range(8))]
    for i in range(len(pts)-1):
        f.extend([(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for j in range(8)])
    return mesh(n,v,f,m)


def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])


def interp(st,y,k):
    for a,b in zip(st,st[1:]):
        if a[0]<=y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return a[k]*(1-t)+b[k]*t
    return st[0 if y<st[0][0] else -1][k]


# Side-photo pixel landmarks: nose 51, front axle 320, rear axle 1452,
# tail 1864; roof crown y=88, ground y=640. Coordinates mapped to launch length.
BODY=[(-2.386,.755,.730),(-2.30,.824,.810),(-2.05,.867,.866),
      (-1.70,.899,.906),(-1.12,.9095,.957),(-.95,.9095,.968),
      (0,.9095,.974),(.95,.905,.958),(1.55,.900,.944),
      (1.95,.882,.925),(2.28,.848,.890),(2.386,.800,.817)]
ROOF=[(-1.11,.968,.820),(-.93,1.082,.797),(-.66,1.244,.754),
      (-.40,1.355,.710),(-.13,1.385,.700),(.30,1.390,.700),
      (.68,1.370,.712),(.96,1.320,.733),(1.18,1.199,.771),
      (1.48,1.040,.812),(1.66,.967,.829)]


def side(y,z,sign):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    t=max(0,min(1,(z-.966)/max(.001,top-.966)))
    return (sign*(.829*(1-t)+w*t),y,z)


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def build_shell():
    scene=bpy.data.scenes.get(P+'StageA')
    if scene is None:
        scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for o in list(scene.objects):
        if o.name.startswith(P):
            bpy.data.objects.remove(o,do_unlink=True)
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.30,.42,.47,1))
    cb.material(P+'Glass',(0,0,0,1),roughness=.85)
    cb.material(P+'Rubber',(.014,.014,.014,1))
    cb.material(P+'Chrome',(.66,.67,.68,1),metallic=.7)
    cb.material(P+'Alloy',(.50,.51,.52,1))
    cb.material(P+'Lamp',(.89,.90,.83,1))
    cb.material(P+'Tail',(.68,.008,.014,1))
    cb.material(P+'Plate',(.88,.88,.83,1))
    cb.material(P+'RearPlate',(.86,.61,.015,1))
    s=cb.SPECS['jaguar_s_type_x200']
    fa=-s['L']/2+s['front_overhang']
    ra=fa+s['WB']
    ys=sorted(set([r[0] for r in BODY]+[cy+.351*math.cos(i*math.pi/24) for cy in (fa,ra) for i in range(25)]))
    v=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.195+.060*max(0,(abs(y)-2.1)/.286)
        for cy in (fa,ra):
            d=abs(y-cy)
            if d<.351:
                under=max(under,.326+math.sqrt(max(0,.351**2-d*d)))
        v.extend([(-w*.96,y,under),(-w,y,max(under+.012,.38)),
                  (-w*.997,y,max(under+.020,z-.14)),(-w*.94,y,z-.016),
                  (-w*.60,y,z+.018),(0,y,z+.036),
                  (w*.60,y,z+.018),(w*.94,y,z-.016),
                  (w*.997,y,max(under+.020,z-.14)),(w,y,max(under+.012,.38)),(w*.96,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        v.extend([(-.829,y,.958),(-w,y,z),(0,y,z+.025),(w,y,z),(.829,y,.958)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    mesh('CabinClosedRoof',v,f,paint)
    save()


def details():
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(P+'_') and o.name not in (P+'_Hull',P+'_CabinClosedRoof'):
            bpy.data.objects.remove(o,do_unlink=True)
    paint,glass,dark,chrome,alloy,lamp,red,white,yellow=[bpy.data.materials[P+n] for n in
        ['Paint','Glass','Rubber','Chrome','Alloy','Lamp','Tail','Plate','RearPlate']]
    # Grid surfaces retain every sampled supporting-roof station and its crown.
    for name,y0,y1,normal in [('Windscreen',-1.056,-.425,(0,-.60,.80)),
                               ('RearScreen',.978,1.587,(0,.57,.82))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        v=[]
        normal=Vector(normal).normalized()
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            # Exact crowned support interpolation across X, with side margins.
            for x in [-w+.046,0,w-.046]:
                p=Vector((x,y,z+.025*(1-abs(x)/w)))
                v.append(tuple(p+normal*.015))
        k=len(v)
        v += [tuple(Vector(p)-normal*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(name,v,f,glass)
        tube(name+'Chrome',[v[i] for i in rim+[rim[0]]],.009,chrome)
    for tag,sign in [('L',1),('R',-1)]:
        windows=[
            ('FrontDoorGlass',[(-.98,.990),(-.65,1.217),(-.38,1.324),(-.12,1.351),(.225,1.351),(.155,.990)]),
            ('RearDoorGlass',[(.238,.990),(.303,1.351),(.67,1.332),(.91,1.282),(.86,.990)]),
            ('QuarterGlass',[(.90,.990),(.95,1.262),(1.095,1.184),(1.205,1.083),(1.23,1.027),(1.20,.990)])]
        for name,yz in windows:
            pts=[side(y,z,sign) for y,z in yz]
            panel(name+'_'+tag,pts,glass,(sign,0,.25))
            tube(name+'Chrome_'+tag,[tuple(Vector(p)+Vector((sign*.017,0,.004))) for p in pts+[pts[0]]],.008,chrome)
        for j,y in enumerate([-.02,1.03]):
            box('Handle_%s_%d'%(tag,j),(sign*.898,y,.876),(.028,.170,.031),chrome)
        box('MirrorStem_'+tag,(sign*.843,-.85,1.008),(.14,.13,.045),dark)
        # Ellipsoidal closed mirror, flattened low-poly rings.
        v=[]; f=[]
        for i in range(9):
            th=math.pi*i/8
            for j in range(16):
                ph=math.tau*j/16
                v.append((sign*(.929+.090*math.sin(th)*math.cos(ph)),-.83+.111*math.sin(th)*math.sin(ph),1.059+.073*math.cos(th)))
        for i in range(8):
            f.extend([(i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j) for j in range(16)])
        ob=mesh('Mirror_'+tag,v,f,paint)
        bm=bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        bm.to_mesh(ob.data); bm.free()
        for ax,cy in [('F',-1.694),('R',1.214)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sign*.8645,cy,.326,.326,.225,[dark,alloy])
        for j,(x,z,rx,rz) in enumerate([(.43,.637,.081,.094),(.674,.671,.108,.110)]):
            for suffix,rad,m,y in [('Rim',.010,chrome,-2.371),('',0,lamp,-2.381)]:
                pts=[(sign*x+(rx+rad)*math.cos(i*math.tau/24),y,z+(rz+rad)*math.sin(i*math.tau/24)) for i in range(24)]
                panel('Headlamp%s_%s_%d'%(suffix,tag,j),pts,m,(0,-1,0),.012,.060)
        pts=[(sign*.535,2.366,.595),(sign*.795,2.366,.605),(sign*.805,2.366,.786),
             (sign*.753,2.366,.868),(sign*.643,2.366,.835)]
        panel('Taillamp_'+tag,pts,red,(0,1,0),.015,.080)
        panel('ReverseLamp_'+tag,[(sign*.65,2.385,.795),(sign*.77,2.385,.802),
              (sign*.747,2.385,.845),(sign*.69,2.385,.833)],lamp,(0,1,0),.008,.030)
        tube('Sill_'+tag,[(sign*.873,y,.220) for y in [-1.30,0,.82]],.023,paint)
    pts=[(.208*math.cos(i*math.tau/32),-2.378,.647+.180*math.sin(i*math.tau/32)) for i in range(32)]
    panel('OvalGrille',pts,dark,(0,-1,0),.015,.060)
    tube('OvalGrilleChrome',[(x,y-.020,z) for x,y,z in pts+[pts[0]]],.018,chrome)
    for i in range(-6,7):
        x=i*.027
        h=.167*math.sqrt(1-(x/.208)**2)
        tube('GrilleSlat_%02d'%(i+6),[(x,-2.419,.647-h),(x,-2.419,.647+h)],.004,chrome)
    for end,sign in [('F',-1),('R',1)]:
        v=[]
        for y,w in [(2.18,.863),(2.30,.843),(2.398,.773)]:
            v.extend([(-w*.96,sign*y,.298),(-w,sign*y,.340),
                      (-w,sign*y,.465),(-w*.96,sign*y,.518),
                      (w*.96,sign*y,.518),(w,sign*y,.465),
                      (w,sign*y,.340),(w*.96,sign*y,.298)])
        f=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            f.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        mesh('Bumper_'+end,v,f,paint)
        for tag,sg in [('L',1),('R',-1)]:
            tube('BumperChrome_'+end+tag,[(sg*.25,sign*2.404,.527),(sg*.68,sign*2.394,.527),(sg*.84,sign*2.26,.527)],.014,chrome)
        box('Plate_'+end,(0,sign*2.405,.415 if sign<0 else .745),(.435,.018,.103),white if sign<0 else yellow)
    tube('BootChrome',[(-.38,2.382,.835),(0,2.399,.857),(.38,2.382,.835)],.017,chrome)
    box('LowerIntake',(0,-2.406,.295),(.95,.020,.065),dark)
    # Fit appliques to the actual rounded end surface; a shared vertical
    # plane leaves the lamp crowns unsupported above the sloping bonnet.
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        front=any(ob.name.startswith(P+'_'+n) for n in ['Headlamp','OvalGrille','GrilleSlat'])
        rear=any(ob.name.startswith(P+'_'+n) for n in ['Taillamp','ReverseLamp','BootChrome'])
        if not (front or rear):
            continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
        bm.to_mesh(ob.data)
        bm.free()
        for v in ob.data.vertices:
            x,y,z=v.co
            sign=-1 if front else 1
            hit,loc,normal,index=hull.ray_cast(Vector((x,sign*4,z)),Vector((0,-sign,0)))
            if not hit:
                raise RuntimeError('End detail outside hull envelope: '+ob.name+str(tuple(v.co)))
            v.co.y=loc.y+(y-sign*2.386)+sign*.018
    save()


def capture(stem,direction,scale=5.7):
    scene=bpy.context.scene
    if scene.render.engine!='BLENDER_WORKBENCH':
        try:
            scene.render.engine='BLENDER_WORKBENCH'
        except TypeError as exc:
            raise RuntimeError(str(exc))
    name=P+'_ReviewCamera'
    cam=bpy.data.objects.get(name)
    if cam is None:
        cam=bpy.data.objects.new(name,bpy.data.cameras.new(name))
        scene.collection.objects.link(cam)
    scene.camera=cam
    for owner,prop,wanted in [(cam.data,'type','ORTHO'),(scene.render.image_settings,'file_format','PNG'),
            (scene.display.shading,'light','STUDIO'),(scene.display.shading,'color_type','MATERIAL'),
            (scene.display.shading,'background_type','WORLD')]:
        vals=[i.identifier for i in owner.bl_rna.properties[prop].enum_items]
        setattr(owner,prop,next(v for v in vals if v==wanted))
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.18,.18,.18)
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=True
    scene.display.shading.show_specular_highlight=False
    scene.render.resolution_x=1100
    scene.render.resolution_y=650
    scene.render.resolution_percentage=100
    cam.data.ortho_scale=scale
    target=Vector((0,0,.70))
    cam.location=target+Vector(direction).normalized()*12
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(REF,'model-'+stem+'-final.png')
    bpy.ops.render.render(write_still=True)


def bounds(path):
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o),'vertices':len(o.data.vertices),
           'faces':len(o.data.polygons)} for o in bpy.context.scene.objects if o.type=='MESH']
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print('Jaguar mesh count',len(rows))


def export():
    """Scene-scoped export: other open vehicle scenes must remain untouched."""
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    snapshot={o.name:[v.co.copy() for v in o.data.vertices] for o in objects}
    bpy.ops.object.select_all(action='DESELECT')
    try:
        for o in objects:
            for v in o.data.vertices:
                v.co.x*=cb.FX
                v.co.y*=cb.FY
                v.co.z*=cb.FZ
            o.select_set(True)
        bpy.context.view_layer.objects.active=objects[0]
        bpy.context.view_layer.update()
        path=MASTER[:-6]+'.dae'
        bpy.ops.wm.collada_export(filepath=path,selected=True,check_existing=False)
        print('EXPORTED',path,'objects',len(objects))
    finally:
        for o in objects:
            for v,p in zip(o.data.vertices,snapshot[o.name]):
                v.co=p
        bpy.context.view_layer.update()
        error=max((v.co-p).length for o in objects for v,p in zip(o.data.vertices,snapshot[o.name]))
        print('METRES_RESTORED max_vertex_error',error)
