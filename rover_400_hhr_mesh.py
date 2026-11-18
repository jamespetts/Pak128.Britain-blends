"""HH-R saloon: independent photograph-referenced Stage A construction."""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb

P = 'Rover400HHR'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'rover-400-hhr.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'rover-400-hhr')
# Oblique photographs are used for proportions, not exact orthographic measurements.
# hhr-1: shallow rounded bonnet, arched roof, slim lamps, broad split grille.
# hhr-2: fixed backlight, short distinct boot, tall outer rear lamps.
BODY = [(-2.140,.720,.730),(-2.070,.778,.785),(-1.86,.823,.835),
        (-1.28,.8475,.895),(-1.03,.8475,.923),(0,.8475,.935),
        (.85,.844,.948),(1.36,.835,.948),(1.72,.818,.936),
        (2.04,.780,.891),(2.140,.738,.820)]
ROOF = [(-1.040,.932,.775),(-.86,1.087,.746),(-.61,1.284,.700),
        (-.43,1.350,.679),(-.17,1.365,.675),(.36,1.365,.675),
        (.65,1.344,.688),(.83,1.292,.710),(1.08,1.106,.754),
        (1.36,.949,.790)]


def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))


def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])


def interp(st,y,k):
    for a,b in zip(st,st[1:]):
        if a[0]<=y<=b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return a[k]*(1-t)+b[k]*t
    return st[0 if y<st[0][0] else -1][k]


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


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def build_shell():
    scene=bpy.data.scenes.get(P+'StageA')
    if scene is None:
        scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    for o in list(scene.objects):
        if o.name.startswith(P+'_'):
            bpy.data.objects.remove(o,do_unlink=True)
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.55,.56,.57,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.025,.025,.025)),
                     ('Chrome',(.68,.69,.70)),('Hub',(.48,.49,.50)),
                     ('Lamp',(.88,.89,.83)),('Tail',(.65,.008,.018)),
                     ('Plate',(.88,.88,.83)),('RearPlate',(.86,.64,.02))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    s=cb.SPECS['rover_400_hhr']
    fa=-s['L']/2+s['front_overhang']; ra=fa+s['WB']
    ys=sorted(set([r[0] for r in BODY]+[cy+.315*math.cos(i*math.pi/24) for cy in (fa,ra) for i in range(25)]))
    v=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.205
        for cy in (fa,ra):
            d=abs(y-cy)
            if d<.315:
                under=max(under,.290+math.sqrt(max(0,.315**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.012,.36)),
                  (-w*.995,y,max(under+.025,z-.12)),(-w*.94,y,z-.012),
                  (-w*.55,y,z+.018),(0,y,z+.030),
                  (w*.55,y,z+.018),(w*.94,y,z-.012),
                  (w*.995,y,max(under+.025,z-.12)),(w,y,max(under+.012,.36)),(w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        v.extend([(-.790,y,.924),(-w,y,z),(0,y,z+.025),(w,y,z),(.790,y,.924)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    mesh('CabinClosedRoof',v,f,paint)
    save()


def side(y,z,sign):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    t=max(0,min(1,(z-.924)/max(.001,top-.924)))
    return (sign*(.790*(1-t)+w*t),y,z)


def glazing():
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(P+'_') and any(k in o.name for k in ['Glass','Windscreen','RearScreen']):
            bpy.data.objects.remove(o,do_unlink=True)
    glass=bpy.data.materials[P+'Glass']
    # Sample the complete support surface, including the crown and slope breaks.
    for name,y0,y1,normal in [('Windscreen',-1.005,-.465,(0,-.65,.76)),
                               ('RearScreen',.835,1.300,(0,.60,.80))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized(); v=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.043,0,w-.043]:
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
        mesh(name,v,f,glass)
    for tag,sign in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.95,.957),(-.81,1.070),(-.57,1.266),(-.39,1.318),(-.03,1.331),(.02,.957)]),
            ('RearDoorGlass',[(.085,.957),(.035,1.331),(.35,1.331),(.60,1.310),(.75,1.257),(.78,.957)]),
            ('QuarterGlass',[(.825,.957),(.795,1.222),(.97,1.092),(1.10,.997),(1.10,.957)])]:
            # Add roof-station intersections to avoid faceted support protrusion.
            pts=[side(y,z,sign) for y,z in yz]
            panel(name+'_'+tag,pts,glass,(sign,0,.25))
    save()


def details():
    keep=['Hull','CabinClosedRoof','Windscreen','RearScreen',
          'FrontDoorGlass_L','FrontDoorGlass_R','RearDoorGlass_L','RearDoorGlass_R','QuarterGlass_L','QuarterGlass_R']
    for o in list(bpy.context.scene.objects):
        if o.name.startswith(P+'_') and o.name[len(P)+1:] not in keep:
            bpy.data.objects.remove(o,do_unlink=True)
    paint,dark,chrome,hub,lamp,red,white,yellow=[bpy.data.materials[P+n] for n in
        ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Plate','RearPlate']]
    for tag,sign in [('L',1),('R',-1)]:
        for ax,cy in [('F',-1.280),('R',1.340)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sign*.8025,cy,.290,.290,.175,[dark,hub])
        tube('RubbingStrip_'+tag,[(sign*(interp(BODY,y,1)+.002),y,.510) for y in [-.91,0,.90]],.027,dark)
        for j,y in enumerate([-.12,.79]):
            box('Handle_%s_%d'%(tag,j),(sign*.844,y,.855),(.030,.145,.045),dark)
        box('MirrorStem_'+tag,(sign*.800,-.90,.980),(.105,.115,.040),dark)
        # Bevelled closed boxes, not floating planes.
        o=box('Mirror_'+tag,(sign*.886,-.88,1.025),(.180,.205,.115),dark)
        mod=o.modifiers.new('Rounded mirror','BEVEL')
        mod.width=.035; mod.segments=3
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=mod.name)
        # Elongated lamps curve with the rounded bonnet corners after projection.
        pts=[(sign*.290,-2.140,.651),(sign*.690,-2.140,.651),
             (sign*.735,-2.140,.690),(sign*.714,-2.140,.768),
             (sign*.335,-2.140,.777)]
        panel('Headlamp_'+tag,pts,lamp,(0,-1,0),.015,.045)
        pts=[(sign*.485,2.140,.548),(sign*.740,2.140,.563),
             (sign*.755,2.140,.660),(sign*.738,2.140,.785),
             (sign*.665,2.140,.875),(sign*.586,2.140,.890)]
        panel('Taillamp_'+tag,pts,red,(0,1,0),.015,.050)
        panel('ReverseLamp_'+tag,[(sign*.490,2.151,.642),(sign*.535,2.151,.642),
              (sign*.580,2.151,.815),(sign*.548,2.151,.820)],lamp,(0,1,0),.015,.050)
        box('SideIndicator_'+tag,(sign*.843,-1.00,.730),(.020,.080,.035),yellow)
        # Fine door shut lines across the painted lower body.
        for j,y in enumerate([.05,.99]):
            tube('DoorSeam_%s_%d'%(tag,j),[(sign*(interp(BODY,y,1)+.003),y,.900),
                 (sign*(interp(BODY,y,1)+.003),y,.570),
                 (sign*(interp(BODY,y,1)*.974),y-.025,.250)],.003,dark)
    # Rounded corporate shield, chrome surround, split vertical bars.
    pts=[(-.275,-2.140,.772),(.275,-2.140,.772),(.285,-2.140,.724),
         (.246,-2.140,.626),(.17,-2.140,.611),(-.17,-2.140,.611),
         (-.246,-2.140,.626),(-.285,-2.140,.724)]
    panel('Grille',pts,dark,(0,-1,0),.015,.050)
    tube('GrilleSurround',[(x,y-.020,z) for x,y,z in pts+[pts[0]]],.014,chrome)
    for i in range(-10,11):
        x=i*.023
        tube('GrilleSlat_%02d'%(i+10),[(x,-2.166,.638),(x,-2.166,.755)],.0035,chrome)
    box('GrilleDivider',(0,-2.170,.699),(.025,.016,.142),chrome)
    box('RoverBadge',(0,-2.183,.733),(.022,.012,.042),red)
    for end,sg in [('F',-1),('R',1)]:
        v=[]
        for y,w in [(1.94,.804),(2.065,.780),(2.160,.713)]:
            v.extend([(-w*.96,sg*y,.230),(-w,sg*y,.300),(-w,sg*y,.490),
                      (-w*.98,sg*y,.563),(w*.98,sg*y,.563),(w,sg*y,.490),
                      (w,sg*y,.300),(w*.96,sg*y,.230)])
        f=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            f.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        mesh('Bumper_'+end,v,f,paint)
        tube('BumperRubbing_'+end,[(-.796,sg*1.965,.473),(-.749,sg*2.10,.473),
              (-.65,sg*2.164,.473),(.65,sg*2.164,.473),(.749,sg*2.10,.473),(.796,sg*1.965,.473)],.027,dark)
        box('Plate_'+end,(0,sg*2.168,.428 if sg<0 else .720),(.405,.020,.095),white if sg<0 else yellow)
    box('LowerIntake',(0,-2.166,.298),(.870,.020,.068),dark)
    # End appliques are projected onto actual support, preserving their depth.
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        front=any(ob.name.startswith(P+'_'+n) for n in ['Headlamp','Grille','RoverBadge'])
        rear=any(ob.name.startswith(P+'_'+n) for n in ['Taillamp','ReverseLamp'])
        if not (front or rear):
            continue
        bm=bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
        bm.to_mesh(ob.data); bm.free()
        sg=-1 if front else 1
        for v in ob.data.vertices:
            x,y,z=v.co
            hit,loc,normal,index=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
            if not hit:
                raise RuntimeError('Detail outside support '+ob.name+str(tuple(v.co)))
            v.co=loc+normal*.014
            v.co.y+=(y-sg*2.140)+sg*.003
        bm=bmesh.new(); bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bm.to_mesh(ob.data); bm.free()
        for poly in ob.data.polygons:
            poly.use_smooth=True
    # Explicit boot-lid seam follows the upper deck, distinct from the rear screen.
    seam=tube('BootLidSeam',[(x,1.42,.99) for x in [-.68,-.4,0,.4,.68]],.003,dark)
    for v in seam.data.vertices:
        hit,loc,normal,index=hull.ray_cast(Vector((v.co.x,v.co.y,2)),Vector((0,0,-1)))
        if hit:
            v.co.z=loc.z+.005+(v.co.z-.99)
    save()


def adjust_rear_lamps():
    """Replace only the rear lamps on an existing, dimension-finished master."""
    hull=bpy.data.objects[P+'_Hull']
    red=bpy.data.materials[P+'Tail']
    lamp=bpy.data.materials[P+'Lamp']
    for tag,sign in [('L',1),('R',-1)]:
        for stem in ['Taillamp','ReverseLamp']:
            old=bpy.data.objects.get(P+'_'+stem+'_'+tag)
            if old:
                print('BEFORE',old.name,cb.world_bbox(old))
                bpy.data.objects.remove(old,do_unlink=True)
        pts=[(sign*.485,2.140,.548),(sign*.740,2.140,.563),
             (sign*.755,2.140,.660),(sign*.738,2.140,.785),
             (sign*.665,2.140,.875),(sign*.586,2.140,.890)]
        rear=panel('Taillamp_'+tag,pts,red,(0,1,0),.015,.050)
        reverse=panel('ReverseLamp_'+tag,[(sign*.490,2.151,.642),(sign*.535,2.151,.642),
                      (sign*.580,2.151,.815),(sign*.548,2.151,.820)],lamp,(0,1,0),.015,.050)
        for ob in [rear,reverse]:
            bm=bmesh.new(); bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=5,use_grid_fill=True)
            bm.to_mesh(ob.data); bm.free()
            for v in ob.data.vertices:
                x,y,z=v.co
                hit,loc,normal,index=hull.ray_cast(Vector((x,4,z)),Vector((0,-1,0)))
                if not hit:
                    raise RuntimeError('Rear lamp outside support '+ob.name+str(tuple(v.co)))
                v.co=loc+normal*.014
                v.co.y+=(y-2.140)+.003
            bm=bmesh.new(); bm.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
            bm.to_mesh(ob.data); bm.free()
            for poly in ob.data.polygons:
                poly.use_smooth=True
            print('AFTER',ob.name,cb.world_bbox(ob))
        b=cb.world_bbox(rear)
        assert b[5]-b[4]>.33, 'Rear lamp height adjustment missing'
        assert b[1]-b[0]<.30, 'Rear lamp width adjustment missing'
    save()


def capture(stem,direction,scale=5.3,perspective=False):
    scene=bpy.context.scene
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
    for owner,prop,wanted in [(cam.data,'type','PERSP' if perspective else 'ORTHO'),(scene.render.image_settings,'file_format','PNG'),
            (scene.display.shading,'light','STUDIO'),(scene.display.shading,'color_type','MATERIAL'),
            (scene.display.shading,'background_type','WORLD')]:
        vals=[i.identifier for i in owner.bl_rna.properties[prop].enum_items]
        setattr(owner,prop,next(v for v in vals if v==wanted))
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.18,.18,.18)
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=False
    scene.display.shading.show_specular_highlight=False
    scene.render.resolution_x=1100; scene.render.resolution_y=700
    scene.render.resolution_percentage=100
    cam.data.ortho_scale=scale
    cam.data.lens=45
    target=Vector((0,0,.70))
    cam.location=target+Vector(direction).normalized()*(6.5 if perspective else 12)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(REF,'model-'+stem+'-final.png')
    bpy.ops.render.render(write_still=True)


def finish_dimensions():
    """Fit the complete bumper/trim length, leaving axles and wheelbase unchanged."""
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            a=abs(v.co.y)
            if a>1.75:
                v.co.y=sg*(1.75+(a-1.75)*(2.160-1.75)/(ends[sg]-1.75))
    save()
    print('Complete length 4.320 m; wheelbase retained at 2.620 m')


def bounds(path):
    rows=[{'name':o.name,'world_bounds_metres':cb.world_bbox(o),
           'vertices':len(o.data.vertices),'faces':len(o.data.polygons)}
          for o in bpy.context.scene.objects if o.type=='MESH']
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print('Mesh count',len(rows))


def export():
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    snapshot={o.name:[v.co.copy() for v in o.data.vertices] for o in objects}
    bpy.ops.object.select_all(action='DESELECT')
    try:
        for o in objects:
            for v in o.data.vertices:
                v.co.x*=cb.FX; v.co.y*=cb.FY; v.co.z*=cb.FZ
            o.select_set(True)
        bpy.context.view_layer.objects.active=objects[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=MASTER[:-6]+'.dae',selected=True,check_existing=False)
        print('EXPORTED objects',len(objects))
    finally:
        for o in objects:
            for v,p in zip(o.data.vertices,snapshot[o.name]):
                v.co=p
        bpy.context.view_layer.update()
        error=max((v.co-p).length for o in objects for v,p in zip(o.data.vertices,snapshot[o.name]))
        print('METRES_RESTORED max_vertex_error',error)
