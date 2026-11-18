"""Independent photo-referenced Jaguar S-Type Stage A mesh and diagnostic captures."""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb

P = 'JaguarSType'
SLUG = 'jaguar-s-type-1963'


def enum_set(owner, prop, value):
    allowed = [v.identifier for v in owner.bl_rna.properties[prop].enum_items]
    if value not in allowed:
        raise RuntimeError((prop, value, allowed))
    setattr(owner, prop, value)


def build():
    s = cb.SPECS['jaguar_s_type_1963']
    scene = bpy.data.scenes.get(P+'StageA') or bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene = scene
    for ob in list(scene.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    enum_set(scene.unit_settings, 'system', 'METRIC')
    scene.unit_settings.scale_length = 1
    paint = cb.material(P+'Paint', (.03,.10,.06,1))
    glass = cb.material(P+'Glass', (0,0,0,1), roughness=.8)
    dark = cb.material(P+'Rubber', (.014,.014,.014,1))
    chrome = cb.material(P+'Chrome', (.70,.71,.72,1), metallic=.7)
    light = cb.material(P+'Lamp', (.88,.88,.78,1))
    red = cb.material(P+'Tail', (.65,.015,.02,1))
    amber = cb.material(P+'Amber', (.92,.25,.018,1))

    def mesh(n,v,f,m):
        return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))

    def box(n,c,d,m):
        return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])

    def tube(n,pts,r,m):
        v=[]
        for i,p in enumerate(pts):
            t=Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])
            t.normalize()
            a=t.cross(Vector((0,0,1)))
            if a.length<.01:
                a=t.cross(Vector((0,1,0)))
            a.normalize()
            b=t.cross(a).normalized()
            v.extend([tuple(Vector(p)+r*(a*math.cos(j*math.tau/6)+b*math.sin(j*math.tau/6))) for j in range(6)])
        f=[tuple(range(5,-1,-1))]
        for i in range(len(pts)-1):
            f.extend([(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for j in range(6)])
        f.append(tuple((len(pts)-1)*6+j for j in range(6)))
        return mesh(n,v,f,m)

    def panel(n,pts,m,normal):
        offset=Vector(normal).normalized()
        a=[Vector(p)+offset*.015 for p in pts]
        b=[p-offset*.030 for p in a]
        k=len(a)
        return mesh(n,[tuple(p) for p in a+b],
                    [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+
                    [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)

    def oval(n,x,y,z,rx,rz,m,normal=(0,-1,0)):
        return panel(n,[(x+rx*math.cos(i*math.tau/32),y,z+rz*math.sin(i*math.tau/32)) for i in range(32)],m,normal)

    def ellipsoid(n,c,r,m):
        v=[]; f=[]
        for i in range(13):
            th=math.pi*i/12
            for j in range(24):
                ph=math.tau*j/24
                v.append((c[0]+r[0]*math.sin(th)*math.cos(ph),
                          c[1]+r[1]*math.sin(th)*math.sin(ph),
                          c[2]+r[2]*math.cos(th)))
        for i in range(12):
            f.extend([(i*24+j,i*24+(j+1)%24,(i+1)*24+(j+1)%24,(i+1)*24+j) for j in range(24)])
        ob=mesh(n,v,f,m)
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(ob.data)
        bm.free()
        return ob

    # Approximate stations from the supplied oblique photographs: rounded nose,
    # long bonnet, low waist, broad rear haunches and descending separate boot.
    st=[(-2.30,.645,.810),(-2.24,.740,.900),(-2.08,.799,.975),
        (-1.76,.835,1.005),(-1.30,.8415,.997),(-.87,.837,1.005),
        (0,.832,1.000),(.90,.839,1.005),(1.43,.8415,1.010),
        (1.80,.823,.965),(2.12,.780,.915),(2.29,.710,.855)]
    def at(y,k):
        for a,b in zip(st,st[1:]):
            if a[0]<=y<=b[0]:
                t=(y-a[0])/(b[0]-a[0])
                return a[k]*(1-t)+b[k]*t
        return st[0 if y<0 else -1][k]
    fa=-s['L']/2+s['front_overhang']
    ra=fa+s['WB']
    ys=sorted(set([q[0] for q in st]+[cy+.347*math.cos(i*math.pi/24) for cy in (fa,ra) for i in range(25)]))
    v=[]
    for y in ys:
        w,z=at(y,1),at(y,2)
        low=.235
        for cy in (fa,ra):
            d=abs(y-cy)
            if d<.347:
                low=max(low,.325+math.sqrt(max(0,.347**2-d*d)))
        tail_drop=.115*max(0,min(1,(y-1.43)/.86))
        v.extend([(-w*.96,y,low),(-w,y,max(low+.01,.45)),
                  (-w*.98,y,max(low+.02,z-.12)),(-w*.87,y,z-.025),
                  (-w*.60,y,z+.006-tail_drop*.65),(0,y,z+.035-tail_drop),
                  (w*.60,y,z+.006-tail_drop*.65),(w*.87,y,z-.025),
                  (w*.98,y,max(low+.02,z-.12)),(w,y,max(low+.01,.45)),(w*.96,y,low)])
    f=[]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    f += [tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    mesh('Hull',v,f,paint)

    # Closed crown cross-sections: BOTH roof halves and underside.
    roof=[(-.94,1.006,.760),(-.83,1.155,.728),(-.62,1.330,.664),
          (-.42,1.385,.640),(-.10,1.395,.642),(.40,1.391,.648),
          (.72,1.362,.660),(.94,1.285,.691),(1.13,1.145,.731),
          (1.30,1.010,.772)]
    def roof_at(y):
        for a,b in zip(roof,roof[1:]):
            if a[0]<=y<=b[0]:
                t=(y-a[0])/(b[0]-a[0])
                return a[1]*(1-t)+b[1]*t,a[2]*(1-t)+b[2]*t
        raise ValueError(y)
    def side(y,z,sign):
        top,w=roof_at(y)
        t=max(0,min(1,(z-1.0)/(top-1.0)))
        return (sign*(.772*(1-t)+w*t),y,z)
    v=[]
    for y,z,w in roof:
        v.extend([(-.772,y,.995),(-w,y,z),(-w*.60,y,z+.018),
                  (0,y,z+.021),(w*.60,y,z+.018),(w,y,z),(.772,y,.995)])
    f=[]
    for i in range(len(roof)-1):
        f.extend([(i*7+j,(i+1)*7+j,(i+1)*7+(j+1)%7,i*7+(j+1)%7) for j in range(7)])
    f += [tuple(range(6,-1,-1)),tuple((len(roof)-1)*7+j for j in range(7))]
    cabin=mesh('Cabin',v,f,paint)
    for n,y0,y1,normal in [('Windscreen',-.912,-.493,(0,-.76,.65)),
                           ('RearScreen',.825,1.264,(0,.70,.71))]:
        rows=[y0]+[q[0] for q in roof if y0<q[0]<y1]+[y1]
        off=Vector(normal).normalized()*.015
        sv=[]
        for y in rows:
            z,w=roof_at(y)
            sv.extend([tuple(Vector(p)+off) for p in [(-w+.04,y,z+.002),(0,y,z+.023),(w-.04,y,z+.002)]])
        k=len(sv)
        sv += [tuple(Vector(p)-Vector(normal).normalized()*.03) for p in sv]
        sf=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                sf += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        sf.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(n,sv,sf,glass)
        tube(n+'Frame',[tuple(Vector(sv[i])+off*.18) for i in rim+[rim[0]]],.010,chrome)
    for tag,sign in [('L',1),('R',-1)]:
        for name,yz in [
            ('VentGlass',[(-.866,1.043),(-.642,1.295),(-.605,1.052)]),
            ('FrontDoorGlass',[(-.558,1.045),(-.592,1.313),(-.42,1.352),(.135,1.355),(.135,1.045)]),
            ('RearDoorGlass',[(.203,1.045),(.203,1.355),(.64,1.335),(.81,1.265),(.88,1.045)]),
            ('QuarterGlass',[(.933,1.045),(.87,1.223),(1.122,1.062)])]:
            # Small rounded corners retain the photograph's chrome-surrounded
            # window outline without changing the support surface.
            rounded=[]
            for i,p in enumerate(yz):
                prev=Vector(yz[i-1]); q=Vector(p); nxt=Vector(yz[(i+1)%len(yz)])
                a=q+(prev-q)*.13
                b=q+(nxt-q)*.13
                for k in range(5):
                    t=k/4
                    rounded.append(tuple((1-t)**2*a+2*(1-t)*t*q+t*t*b))
            yz=rounded
            pts=[side(y,z,sign) for y,z in yz]
            panel(name+'_'+tag,pts,glass,(sign,0,.22))
            tube(name+'Frame_'+tag,[tuple(Vector(p)+Vector((sign*.018,0,.004))) for p in pts+[pts[0]]],.009,chrome)
        tube('WaistChrome_'+tag,[(sign*at(y,1)*.882,y,at(y,2)-.020) for y in [-2.12,-1.76,-1.3,-.9,0,.9,1.43,1.80,2.12]],.010,chrome)
        for k,y in enumerate([.08,.92]):
            box('Handle_%s_%d'%(tag,k),(sign*.802,y,.970),(.045,.135,.027),chrome)
        tube('MirrorStem_'+tag,[(sign*.74,-.82,1.018),(sign*.862,-.86,1.115)],.014,chrome)
        oval('Mirror_'+tag,sign*.862,-.86,1.132,.062,.052,chrome)
        for ax,cy in [('F',fa),('R',ra)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sign*.7965,cy,.325,.325,.185,[dark,dark])
            # Wire rim, crossed spokes and small central spinner.
            x=sign*.807
            ring=[(x,cy+.218*math.cos(i*math.tau/40),.325+.218*math.sin(i*math.tau/40)) for i in range(41)]
            tube('WireRim_'+ax+tag,ring,.014,chrome)
            for i in range(24):
                a=i*math.tau/24
                for j,twist in enumerate([.46,-.46]):
                    tube('Spoke_%s%s_%d_%d'%(ax,tag,i,j),
                         [(sign*.823,cy+.047*math.cos(a+twist),.325+.047*math.sin(a+twist)),
                          (x,cy+.212*math.cos(a),.325+.212*math.sin(a))],.004,chrome)
            tube('Spinner_'+ax+tag,[(sign*.822,cy-.055,.325),(sign*.822,cy+.055,.325)],.024,chrome)
        for name,x,z,r in [('Headlamp',.569,.842,.126),('InboardLamp',.313,.665,.087)]:
            if name=='Headlamp':
                pv=[]; pf=[]
                rings=[(-2.295,.143,.842),(-2.18,.167,.827),
                       (-1.95,.174,.807),(-1.70,.160,.820)]
                for yy,rr,zz in rings:
                    pv.extend([(sign*x+rr*math.cos(i*math.tau/24),yy,zz+rr*math.sin(i*math.tau/24)) for i in range(24)])
                for k in range(len(rings)-1):
                    pf.extend([(k*24+i,k*24+(i+1)%24,(k+1)*24+(i+1)%24,(k+1)*24+i) for i in range(24)])
                pf += [tuple(range(23,-1,-1)),tuple((len(rings)-1)*24+i for i in range(24))]
                mesh('HeadlampWing_'+tag,pv,pf,paint)
            oval(name+'Rim_'+tag,sign*x,-2.289,z,r+.013,r+.013,chrome)
            oval(name+'_'+tag,sign*x,-2.308,z,r,r,light)
        oval('Indicator_'+tag,sign*.657,-2.274,.525,.075,.032,amber)
        oval('TaillampChrome_'+tag,sign*.624,2.260,.658,.064,.181,chrome,(0,1,0))
        oval('Taillamp_'+tag,sign*.624,2.280,.628,.049,.119,red,(0,1,0))
        oval('TailIndicator_'+tag,sign*.624,2.285,.779,.048,.061,amber,(0,1,0))
    oval('GrilleChrome',0,-2.312,.739,.235,.305,chrome)
    oval('Grille',0,-2.331,.739,.213,.280,dark)
    for i in range(-7,8):
        x=i*.026
        h=.266*math.sqrt(max(0,1-(x/.207)**2))
        tube('GrilleBar_%02d'%(i+7),[(x,-2.350,.739-h),(x,-2.350,.739+h)],.0045,chrome)
    tube('BonnetCentre',[(0,-2.13,1.001),(0,-1.72,1.044),(0,-.95,1.043)],.005,chrome)
    for end,sign in [('F',-1),('R',1)]:
        tube('Bumper_'+end,[(x,sign*y,.422) for x,y in [(-.77,2.17),(-.70,2.29),(-.45,2.339),(0,2.339),(.45,2.339),(.70,2.29),(.77,2.17)]],.036,chrome)
        for tag,x in [('L',.46),('R',-.46)]:
            tube('Overrider_'+end+tag,[(x,sign*2.333,.335),(x,sign*2.343,.565)],.034,chrome)
        box('Plate_'+end,(0,sign*2.346,.364 if sign<0 else .611),(.30,.020,.119 if sign<0 else .215),dark)
    bpy.context.view_layer.update()
    # Fail numerically if the primary closed shell has missing edges.
    bm=bmesh.new()
    bm.from_mesh(cabin.data)
    bad=sum(not e.is_manifold for e in bm.edges)
    bm.free()
    if bad:
        raise RuntimeError('Cabin non-manifold edges: %d'%bad)
    return scene


def save(root):
    build()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,'citycars','4.5',SLUG+'.blend'))


def export(root, report_path):
    """Scene-scoped export: never scale another scene's geometry."""
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    rows=[{'name':o.name,'world_bounds_m':cb.world_bbox(o)} for o in sorted(obs,key=lambda o:o.name)]
    with open(report_path,'w') as f:
        json.dump({'count':len(obs),'objects':rows},f,indent=2)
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
    bpy.ops.wm.collada_export(filepath=os.path.join(root,'citycars','4.5',SLUG+'.dae'),selected=True,check_existing=False)
    print('EXPORTED',len(obs))
    bpy.ops.wm.open_mainfile(filepath=os.path.join(root,'citycars','4.5',SLUG+'.blend'))


def capture(folder, stem, direction, roll=0, perspective=False):
    """Diagnostic workbench image only; not a pakset render."""
    scene=bpy.context.scene
    old_engine=scene.render.engine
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
    scene.world.color=(.23,.23,.23)
    cam=bpy.data.objects.get(P+'_ReviewCamera')
    if cam is None:
        cam=bpy.data.objects.new(P+'_ReviewCamera',bpy.data.cameras.new(P+'_ReviewCamera'))
        scene.collection.objects.link(cam)
    enum_set(cam.data,'type','PERSP' if perspective else 'ORTHO')
    cam.data.ortho_scale=5.50
    cam.data.lens=38
    target=Vector((0,0,.70))
    cam.location=target+Vector(direction).normalized()*(7.2 if perspective else 10)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.rotation_euler.rotate_axis('Z',roll)
    scene.camera=cam
    scene.render.resolution_x=1100
    scene.render.resolution_y=780
    scene.render.resolution_percentage=100
    scene.render.filepath=os.path.join(folder,'model-'+stem+'-final.png')
    bpy.ops.render.render(write_still=True)
    scene.render.engine=old_engine
