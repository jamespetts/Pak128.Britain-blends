"""Stage A: independent photograph-referenced Rover XX fastback shell."""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb

P = 'Rover800XX'

def build():
    s = cb.SPECS['rover_800_xx']
    scene = bpy.data.scenes.get(P+'StageA')
    if scene is None:
        scene = bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene = scene
    for ob in list(scene.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    paint = cb.material(P+'Paint',(.83,.82,.74,1))
    glass = cb.material(P+'Glass',(0,0,0,1),roughness=.8)
    dark = cb.material(P+'Rubber',(.025,.025,.025,1))
    hub = cb.material(P+'Alloy',(.48,.49,.50,1))
    lamp = cb.material(P+'Lamp',(.86,.86,.75,1))
    red = cb.material(P+'Tail',(.48,.015,.025,1))
    amber = cb.material(P+'Amber',(.65,.20,.015,1))
    plate = cb.material(P+'Plate',(.85,.85,.80,1))

    def mesh(n,v,f,m):
        return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))
    def box(n,c,d,m):
        return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])
    def panel(n,pts,m,normal,proud=.015):
        normal=Vector(normal).normalized()
        a=[Vector(v)+normal*proud for v in pts]
        b=[v-normal*.006 for v in a]
        k=len(a)
        return mesh(n,[tuple(v) for v in a+b],
                    [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+
                    [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)
    fa=-s['L']/2+s['front_overhang']
    ra=fa+s['WB']
    stations=[(-2.325,.780,.825),(-2.22,.825,.855),(-1.80,.855,.895),
              (-1.05,.865,.950),(0,.865,.966),(1.35,.860,.985),
              (2.04,.830,.985),(2.325,.790,.925)]
    def interp(y,idx):
        for a,b in zip(stations,stations[1:]):
            if a[0]<=y<=b[0]:
                t=(y-a[0])/(b[0]-a[0])
                return a[idx]*(1-t)+b[idx]*t
        return stations[0 if y<0 else -1][idx]
    ys=sorted(set([v[0] for v in stations]+
       [cy+.335*math.cos(i*math.pi/16) for cy in (fa,ra) for i in range(17)]))
    verts=[]
    for y in ys:
        hw,z=interp(y,1),interp(y,2)
        under=.225
        for cy in (fa,ra):
            d=abs(y-cy)
            if d<.335:
                under=max(under,.302+math.sqrt(max(0,.335**2-d*d)))
        verts.extend([(-hw*.97,y,under),(-hw,y,max(under+.012,.40)),
                      (-hw*.975,y,z),(0,y,z+.007),(hw*.975,y,z),
                      (hw,y,max(under+.012,.40)),(hw*.97,y,under)])
    faces=[]
    for i in range(len(ys)-1):
        faces.extend([(i*7+j,(i+1)*7+j,(i+1)*7+(j+1)%7,i*7+(j+1)%7) for j in range(7)])
    faces += [tuple(range(6,-1,-1)),tuple((len(ys)-1)*7+j for j in range(7))]
    mesh('Hull',verts,faces,paint)
    roof=s['roof_stations']
    verts=[]
    for y,z,w in roof:
        verts.extend([(-.802,y,.938),(-w,y,z),(0,y,z+.012),(w,y,z),(.802,y,.938)])
    faces=[]
    for i in range(3):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    faces += [tuple(range(4,-1,-1)),tuple(15+j for j in range(5))]
    mesh('Cabin',verts,faces,paint)
    panel('Windscreen',[(-.750,-1.025,.980),(.750,-1.025,.980),
          (.677,-.500,1.365),(0,-.500,1.377),(-.677,-.500,1.365)],
          glass,(0,-.62,.80))
    panel('HatchGlass',[(-.675,.705,1.370),(0,.705,1.382),(.675,.705,1.370),
          (.747,1.965,1.006),(-.747,1.965,1.006)],glass,(0,.28,.96))
    for side,sign in [('L',1),('R',-1)]:
        def window(n,pts):
            return panel(n+'_'+side,[(sign*x,y,z) for x,y,z in pts],glass,(sign,.0,.22))
        window('FrontDoorGlass',[(.796,-.970,.980),(.716,-.470,1.350),
                                (.716,.080,1.350),(.796,.080,.980)])
        window('RearDoorGlass',[(.796,.150,.980),(.716,.150,1.350),
                               (.716,.650,1.350),(.778,1.010,.990)])
        window('QuarterGlass',[(.790,1.100,.990),(.727,.750,1.338),
                              (.788,1.885,1.002)])
        box('MirrorStem_'+side,(sign*.834,-.873,1.005),(.10,.10,.065),dark)
        box('Mirror_'+side,(sign*.908,-.860,1.045),(.16,.20,.115),paint)
        for k,(a,b) in enumerate([(-2.18,fa-.34),(fa+.34,ra-.34),(ra+.34,2.20)]):
            box('RubbingStrip_%s_%d'%(side,k),(sign*.855,(a+b)/2,.580),(.025,b-a,.052),dark)
        for k,y in enumerate([-.03,.98]):
            box('DoorHandle_%s_%d'%(side,k),(sign*.843,y,.875),(.035,.15,.037),paint)
        for tag,cy in [('F',fa),('R',ra)]:
            cb.build_wheel(P+'_Wheel_'+tag+side,sign*(s['W']/2-.045),cy,.302,.302,.195,[dark,hub])
        box('Headlamp_'+side,(sign*.535,-2.329,.751),(.425,.036,.133),lamp)
        box('FrontWrapLamp_'+side,(sign*.795,-2.230,.750),(.042,.195,.133),lamp)
        box('Taillamp_'+side,(sign*.495,2.326,.778),(.555,.036,.200),red)
        box('TailWrapLamp_'+side,(sign*.800,2.190,.778),(.035,.280,.200),red)
        box('TailIndicator_'+side,(sign*.690,2.341,.828),(.150,.012,.070),amber)
    box('Grille',(0,-2.335,.733),(.600,.035,.040),dark)
    for end,sign in [('F',-1),('R',1)]:
        box('Bumper_'+end,(0,sign*2.295,.492),(1.620,.080,.245),paint)
        box('BumperInsert_'+end,(0,sign*2.338,.532),(1.628,.018,.055),dark)
        box('Plate_'+end,(0,sign*2.338,.443 if sign<0 else .771),(.390,.018,.105),plate)
    box('Spoiler',(0,2.015,1.047),(1.540,.155,.042),paint)
    for sign in [-1,1]:
        box('SpoilerSupport_'+str(sign),(sign*.57,2.015,1.010),(.085,.10,.075),paint)
    close_roof()
    bpy.context.view_layer.update()
    return scene

def close_roof():
    """Authorised roof-only correction; other parts remain untouched."""
    import bmesh
    cabin=bpy.data.objects[P+'_Cabin']
    # Replace only the two central roof faces with an explicit closed roof.
    bm=bmesh.new()
    bm.from_mesh(cabin.data)
    remove=[f for f in bm.faces
            if all(-.481 <= v.co.y <= .651 and v.co.z > 1.38
                   for v in f.verts)]
    bmesh.ops.delete(bm,geom=remove,context='FACES_ONLY')
    for edge in list(bm.edges):
        if not edge.link_faces:
            bm.edges.remove(edge)
    for vertex in list(bm.verts):
        if not vertex.link_edges:
            bm.verts.remove(vertex)
    bm.to_mesh(cabin.data)
    bm.free()
    old=bpy.data.objects.get(P+'_Roof')
    if old:
        bpy.data.objects.remove(old,do_unlink=True)
    section=[(-.745,1.350),(-.745,1.360),(-.728,1.386),
             (0,1.398),(.728,1.386),(.745,1.360),(.745,1.350)]
    verts=[(x,y,z) for y in (-.520,.730) for x,z in section]
    n=len(section)
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    cb.add_mesh(P+'_Roof',verts,faces,
                [bpy.data.materials[P+'Paint']],[0]*len(faces))
    # Keep proud screen headers beneath the new roof's upper envelope.
    for name in ('Windscreen','HatchGlass'):
        screen=bpy.data.objects.get(P+'_'+name)
        if screen:
            for vertex in screen.data.vertices:
                if vertex.co.z > 1.30:
                    limit=1.370+.012*max(0,1-abs(vertex.co.x)/.730)
                    vertex.co.z=min(vertex.co.z,limit)
    bpy.context.view_layer.update()

def save(root):
    build()
    path=os.path.join(root,'citycars','4.5','rover-800-xx.blend')
    bpy.ops.wm.save_as_mainfile(filepath=path)

def export(root,report_path):
    """Scene-scoped equivalent of cb.export_pak_dae; preserve other scenes."""
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    report={'objects':[], 'count':len(obs)}
    for ob in sorted(obs,key=lambda o:o.name):
        report['objects'].append({'name':ob.name,'world_bounds_m':cb.world_bbox(ob)})
    with open(report_path,'w') as f:
        json.dump(report,f,indent=2)
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    for ob in obs:
        for v in ob.data.vertices:
            v.co.x*=cb.FX
            v.co.y*=cb.FY
            v.co.z*=cb.FZ
        ob.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]
    bpy.context.view_layer.update()
    path=os.path.join(root,'citycars','4.5','rover-800-xx.dae')
    bpy.ops.wm.collada_export(filepath=path,selected=True,check_existing=False)
    print('EXPORTED',len(obs))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'citycars','4.5','rover-800-xx.blend'))

def capture(folder,stem,direction):
    scene=bpy.context.scene
    try:
        scene.render.engine='BLENDER_WORKBENCH'
    except TypeError as e:
        raise RuntimeError(str(e))
    sh=scene.display.shading
    sh.light='STUDIO'
    sh.color_type='MATERIAL'
    sh.show_shadows=True
    sh.show_cavity=True
    sh.background_type='WORLD'
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.18,.18,.18)
    cam=bpy.data.objects.get(P+'_ReviewCamera')
    if cam is None:
        cam=bpy.data.objects.new(P+'_ReviewCamera',bpy.data.cameras.new(P+'_ReviewCamera'))
        scene.collection.objects.link(cam)
    cam.data.type='ORTHO'
    cam.data.ortho_scale=5.65
    target=Vector((0,0,.70))
    cam.location=target+Vector(direction).normalized()*10
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.camera=cam
    scene.render.resolution_x=1000
    scene.render.resolution_y=650
    scene.render.resolution_percentage=100
    scene.render.filepath=os.path.join(folder,'model-'+stem+'-final.png')
    bpy.ops.render.render(write_still=True)
