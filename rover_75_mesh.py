"""Independent Rover 75 saloon geometry, from r75-1/r75-2 photographs."""
import bpy
import math
import os
import json
import bmesh
from mathutils import Vector
import car_builder as cb

P = 'Rover75'


def enum_set(owner, prop, wanted):
    values = [v.identifier for v in owner.bl_rna.properties[prop].enum_items]
    if wanted not in values:
        raise RuntimeError((prop, wanted, values))
    setattr(owner, prop, wanted)


def build():
    s = cb.SPECS['rover_75']
    scene = bpy.data.scenes.get(P+'StageA')
    if scene is None:
        scene = bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene = scene
    for ob in list(scene.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    enum_set(scene.unit_settings, 'system', 'METRIC')
    scene.unit_settings.scale_length = 1
    paint = cb.material(P+'Paint',(.20,.28,.38,1))
    glass = cb.material(P+'Glass',(0,0,0,1),roughness=.85)
    dark = cb.material(P+'Rubber',(.018,.018,.018,1))
    chrome = cb.material(P+'Chrome',(.66,.67,.68,1),metallic=.7)
    alloy = cb.material(P+'Alloy',(.48,.49,.50,1))
    light = cb.material(P+'Lamp',(.85,.86,.79,1))
    red = cb.material(P+'Tail',(.62,.012,.018,1))
    white = cb.material(P+'Plate',(.87,.87,.80,1))
    yellow = cb.material(P+'RearPlate',(.85,.57,.025,1))
    badge = cb.material(P+'Badge',(.18,.055,.035,1))

    def mesh(n,v,f,m):
        return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

    def box(n,c,d,m):
        return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])

    def solid_panel(n,pts,m,normal,proud=.015,depth=.027):
        normal=Vector(normal).normalized()
        a=[Vector(v)+normal*proud for v in pts]
        b=[v-normal*depth for v in a]
        k=len(a)
        return mesh(n,[tuple(v) for v in a+b],
                    [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+
                    [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)

    def tube(n,pts,r,m):
        v=[]
        for i,p in enumerate(pts):
            tangent=Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])
            tangent.normalize()
            a=tangent.cross(Vector((0,0,1)))
            if a.length<.01:
                a=tangent.cross(Vector((0,1,0)))
            a.normalize()
            b=tangent.cross(a).normalized()
            for j in range(6):
                v.append(tuple(Vector(p)+r*(a*math.cos(j*math.tau/6)+b*math.sin(j*math.tau/6))))
        f=[tuple(range(5,-1,-1))]
        for i in range(len(pts)-1):
            f.extend([(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for j in range(6)])
        f.append(tuple((len(pts)-1)*6+j for j in range(6)))
        return mesh(n,v,f,m)

    def oval(n,x,y,z,rx,rz,m):
        pts=[(x+rx*math.cos(i*math.tau/24),y,z+rz*math.sin(i*math.tau/24)) for i in range(24)]
        return solid_panel(n,pts,m,(0,-1,0),.012,.045)

    # Body stations measured approximately from the two oblique photographs.
    stations=[(-2.351,.830,.930),(-2.300,.853,.949),(-2.12,.871,.970),
              (-1.70,.884,.975),(-1.10,.889,1.000),(-.85,.889,1.006),
              (0,.889,1.020),(.90,.885,1.035),(1.48,.871,1.042),
              (1.90,.870,1.030),(2.22,.859,1.010),(2.351,.830,.978)]
    def interp(y,k):
        for a,b in zip(stations,stations[1:]):
            if a[0]<=y<=b[0]:
                t=(y-a[0])/(b[0]-a[0])
                return a[k]*(1-t)+b[k]*t
        return stations[0 if y<0 else -1][k]

    fa=-s['L']/2+s['front_overhang']
    ra=fa+s['WB']
    ys=sorted(set([v[0] for v in stations]+
         [cy+.345*math.cos(i*math.pi/20) for cy in (fa,ra) for i in range(21)]))
    verts=[]
    for y in ys:
        w,z=interp(y,1),interp(y,2)
        under=.225+.075*max(0,(abs(y)-2.12)/.231)
        for cy in (fa,ra):
            d=abs(y-cy)
            if d<.345:
                under=max(under,.316+math.sqrt(max(0,.345**2-d*d)))
        verts.extend([(-w*.955,y,under),(-w,y,max(under+.012,.42)),
                      (-w*.992,y,max(under+.018,z-.17)),(-w*.935,y,z-.025),
                      (-w*.60,y,z+.022),(0,y,z+.045),
                      (w*.60,y,z+.022),(w*.935,y,z-.025),
                      (w*.992,y,max(under+.018,z-.17)),(w,y,max(under+.012,.42)),
                      (w*.955,y,under)])
    faces=[]
    for i in range(len(ys)-1):
        faces.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    faces += [tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    mesh('Hull',verts,faces,paint)

    # Every band includes BOTH roof halves, sidewalls and underside.
    roof=[(-1.045,1.002,.799),(-.900,1.125,.773),(-.665,1.318,.716),
          (-.455,1.383,.692),(-.12,1.399,.693),(.36,1.399,.696),
          (.70,1.385,.706),(.88,1.325,.724),(1.14,1.160,.772),(1.48,1.042,.810)]
    def roof_at(y):
        for a,b in zip(roof,roof[1:]):
            if a[0]<=y<=b[0]:
                t=(y-a[0])/(b[0]-a[0])
                return a[1]*(1-t)+b[1]*t,a[2]*(1-t)+b[2]*t
        raise ValueError(y)
    def sidepoint(y,z,sign):
        top,w=roof_at(y)
        t=max(0,min(1,(z-.998)/(top-.998)))
        return (sign*(.811*(1-t)+w*t),y,z)
    verts=[]
    for y,z,w in roof:
        verts.extend([(-.811,y,.997),(-w,y,z),(0,y,z+.025),
                      (w,y,z),(.811,y,.997)])
    faces=[]
    for i in range(len(roof)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    faces += [tuple(range(4,-1,-1)),tuple((len(roof)-1)*5+j for j in range(5))]
    cabin=mesh('Cabin',verts,faces,paint)
    # Screens follow the sampled support, not four corners below a crown.
    for n,y0,y1,normal in [('Windscreen',-1.008,-.488,(0,-.65,.76)),
                          ('RearScreen',.903,1.420,(0,.52,.85))]:
        a,wa=roof_at(y0)
        b,wb=roof_at(y1)
        pts=[(-wa+.045,y0,a+.001),(0,y0,a+.013),(wa-.045,y0,a+.001),
             (wb-.045,y1,b+.001),(0,y1,b+.013),(-wb+.045,y1,b+.001)]
        # Curved screen support consists of several longitudinal bands.
        mids=[q[0] for q in roof if y0<q[0]<y1]
        rows=[y0]+mids+[y1]
        screen_v=[]
        offset=Vector(normal).normalized()*.015
        for y in rows:
            z,w=roof_at(y)
            screen_v.extend([tuple(Vector(p)+offset) for p in
                             [(-w+.045,y,z+.001),(0,y,z+.026),(w-.045,y,z+.001)]])
        front_count=len(screen_v)
        screen_v += [tuple(Vector(p)-Vector(normal).normalized()*.027) for p in screen_v]
        sf=[]
        for k in range(len(rows)-1):
            for j in range(2):
                q=(k*3+j,k*3+j+1,(k+1)*3+j+1,(k+1)*3+j)
                sf.append(q)
                sf.append(tuple(i+front_count for i in reversed(q)))
        rim=[0,1,2]+[k*3+2 for k in range(1,len(rows))]+[
            (len(rows)-1)*3+1,(len(rows)-1)*3]+[k*3 for k in range(len(rows)-2,0,-1)]
        sf.extend([(a,b,b+front_count,a+front_count) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(n,screen_v,sf,glass)
        boundary=[]
        for y in rows:
            z,w=roof_at(y)
            boundary.append((-w+.036,y,z+.019))
        for y in reversed(rows):
            z,w=roof_at(y)
            boundary.append((w-.036,y,z+.019))
        boundary.append(boundary[0])
        tube(n+'ChromeFrame',boundary,.009,chrome)

    for tag,sign in [('L',1),('R',-1)]:
        for n,yz in [
            ('FrontDoorGlass',[(-.935,1.034),(-.625,1.294),(-.435,1.350),(.075,1.362),(.075,1.034)]),
            ('RearDoorGlass',[(.145,1.034),(.145,1.362),(.65,1.337),(.955,1.056)]),
            ('QuarterGlass',[(1.005,1.055),(.775,1.299),(1.235,1.070)])]:
            pts=[sidepoint(y,z,sign) for y,z in yz]
            solid_panel(n+'_'+tag,pts,glass,(sign,0,.22))
            tube(n+'Frame_'+tag,[tuple(Vector(p)+Vector((sign*.018,0,.004))) for p in pts+[pts[0]]],.008,chrome)
        tube('WaistChrome_'+tag,[(sign*interp(y,1)*.95,y,interp(y,2)-.025)
                                for y in [-2.10,-1.70,-1.05,0,.90,1.48,1.90,2.13]],.012,chrome)
        tube('SillRubbingStrip_'+tag,[(sign*.869,y,.330) for y in [fa+.37,0,ra-.37]],.027,dark)
        tube('SillChrome_'+tag,[(sign*.883,y,.347) for y in [fa+.38,0,ra-.38]],.012,chrome)
        for k,y in enumerate([-.02,.96]):
            box('Handle_%s_%d'%(tag,k),(sign*.877,y,.947),(.035,.160,.033),chrome)
        box('MirrorStem_'+tag,(sign*.815,-.872,1.038),(.14,.12,.055),dark)
        # Rounded mirror cover from a scaled sphere, applied in mesh coordinates.
        v=[]; f=[]
        for i in range(9):
            th=math.pi*i/8
            for j in range(16):
                ph=math.tau*j/16
                v.append((sign*(.917+.105*math.sin(th)*math.cos(ph)),
                          -.857+.118*math.sin(th)*math.sin(ph),1.085+.074*math.cos(th)))
        for i in range(8):
            f.extend([(i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j) for j in range(16)])
        mirror=mesh('Mirror_'+tag,v,f,chrome)
        bm=bmesh.new()
        bm.from_mesh(mirror.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mirror.data)
        bm.free()
        for ax,cy in [('F',fa),('R',ra)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sign*.844,cy,.316,.316,.205,[dark,alloy])
        for k,(x,rx,rz) in enumerate([(.465,.110,.103),(.700,.125,.112)]):
            oval('HeadlampRim_%s_%d'%(tag,k),sign*x,-2.345,.794,rx+.012,rz+.010,chrome)
            oval('Headlamp_%s_%d'%(tag,k),sign*x,-2.360,.794,rx,rz,light)
        # Tall outer tail lamps visible in r75-2; rearward face on rounded tail.
        pts=[(sign*.560,2.351,.655),(sign*.790,2.351,.655),
             (sign*.790,2.351,.835),(sign*.730,2.351,.936),
             (sign*.650,2.351,.942),(sign*.570,2.351,.900)]
        solid_panel('Taillamp_'+tag,pts,red,(0,1,0),.017,.065)
        solid_panel('ReverseLamp_'+tag,[(sign*.565,2.367,.671),(sign*.628,2.367,.671),
                    (sign*.685,2.367,.880),(sign*.620,2.367,.900)],light,(0,1,0),.009,.025)

    # Rounded, shield-like radiator opening with a bright frame and vertical bars.
    grille=[(-.325,-2.360,.919),(-.365,-2.360,.867),(-.311,-2.360,.708),
            (-.22,-2.360,.679),(.22,-2.360,.679),(.311,-2.360,.708),
            (.365,-2.360,.867),(.325,-2.360,.919)]
    solid_panel('Grille',grille,dark,(0,-1,0),.012,.05)
    tube('GrilleChrome',[(x,y-.027,z) for x,y,z in grille+[grille[0]]],.021,chrome)
    for i in range(-10,11):
        x=i*.027
        tube('GrilleSlat_%02d'%(i+10),[(x,-2.389,.720),(x,-2.389,.889)],.005,chrome)
    solid_panel('Badge', [(-.038,-2.413,.916),(.038,-2.413,.916),
                         (.025,-2.413,.841),(0,-2.413,.820),(-.025,-2.413,.841)],
                badge,(0,-1,0),.008,.025)
    for end,sign in [('F',-1),('R',1)]:
        box('Bumper_'+end,(0,sign*2.303,.498),(1.605,.098,.265),paint)
        tube('BumperChrome_'+end,[(-.80,sign*2.23,.621),(-.69,sign*2.358,.621),
             (0,sign*2.370,.621),(.69,sign*2.358,.621),(.80,sign*2.23,.621)],.019,chrome)
        box('Plate_'+end,(0,sign*2.371,.474 if sign<0 else .799),(.430,.020,.107),white if sign<0 else yellow)
    tube('BootChrome',[(-.43,2.350,.898),(0,2.370,.915),(.43,2.350,.898)],.023,chrome)
    box('LowerIntake',(0,-2.361,.333),(1.15,.024,.084),dark)
    bpy.context.view_layer.update()
    return scene


def save(root):
    build()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'citycars','4.5','rover-75.blend'))


def export(root,report_path):
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    report={'count':len(obs),'objects':[]}
    for ob in sorted(obs,key=lambda o:o.name):
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        boundary=sum(e.is_boundary for e in bm.edges)
        bm.free()
        report['objects'].append({'name':ob.name,'world_bounds_m':cb.world_bbox(ob),'boundary_edges':boundary})
    with open(report_path,'w') as f:
        json.dump(report,f,indent=2)
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    try:
        for ob in obs:
            for v in ob.data.vertices:
                v.co.x*=cb.FX
                v.co.y*=cb.FY
                v.co.z*=cb.FZ
            ob.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=os.path.join(root,'citycars','4.5','rover-75.dae'),
                                 selected=True,check_existing=False)
        print('EXPORTED',len(obs))
    finally:
        bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'citycars','4.5','rover-75.blend'))


def capture(folder,stem,direction):
    scene=bpy.context.scene
    try:
        scene.render.engine='BLENDER_WORKBENCH'
    except TypeError as e:
        raise RuntimeError(str(e))
    sh=scene.display.shading
    enum_set(sh,'light','STUDIO')
    enum_set(sh,'color_type','MATERIAL')
    enum_set(sh,'background_type','WORLD')
    sh.show_shadows=True
    sh.show_cavity=True
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.19,.19,.19)
    cam=bpy.data.objects.get(P+'_ReviewCamera')
    if cam is None:
        cam=bpy.data.objects.new(P+'_ReviewCamera',bpy.data.cameras.new(P+'_ReviewCamera'))
        scene.collection.objects.link(cam)
    enum_set(cam.data,'type','ORTHO')
    cam.data.ortho_scale=5.65
    target=Vector((0,0,.72))
    cam.location=target+Vector(direction).normalized()*10
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.camera=cam
    scene.render.resolution_x=1000
    scene.render.resolution_y=650
    scene.render.resolution_percentage=100
    scene.render.filepath=os.path.join(folder,'model-'+stem+'-final.png')
    bpy.ops.render.render(write_still=True)
