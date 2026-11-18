"""P10 mainstream four-door saloon; live Blender Stage A, photograph referenced.

Shape references: citycars/references/nissan-primera-p10/*-1..4.jpg.
All are oblique views. Image 1 is front, not rear, three-quarter.
Calibration supplied by commissioning session: 4.481 x 1.747 x 1.372 m,
wheelbase 2.704 m. Image 1's apparent axle spacing is about 610 pixels
against about 1210 pixels overall, but the visible nose width contributes
substantially to that overall projection: it is not an orthographic ratio.
Paint retains Blender's default neutral material; no livery is selected here.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb

P = 'NissanPrimeraP10'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-primera-p10.blend')
DAE = MASTER[:-6] + '.dae'
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-primera-p10')
AXLES = (-1.360, 1.344)
BODY = [(-2.215,.755,.793),(-2.13,.814,.825),(-1.88,.852,.864),
        (-1.36,.8735,.916),(-1.02,.8735,.952),(0,.8735,.957),
        (.85,.870,.967),(1.344,.866,.968),(1.80,.846,.963),
        (2.12,.811,.947),(2.215,.760,.915)]
ROOF = [(-1.035,.959,.804),(-.82,1.110,.763),(-.49,1.326,.707),
        (-.34,1.348,.699),(-.10,1.350,.698),(.52,1.350,.701),
        (.72,1.335,.710),(.88,1.282,.730),(1.12,1.121,.772),
        (1.39,.978,.812)]


def interp(st,y,k):
    for a,b in zip(st,st[1:]):
        if a[0] <= y <= b[0]:
            t=(y-a[0])/(b[0]-a[0])
            return a[k]*(1-t)+b[k]*t
    return st[0 if y<st[0][0] else -1][k]


def mesh(n,v,f,m):
    return cb.add_mesh(P+'_'+n,v,f,[m],[0]*len(f))


def box(n,c,d,m):
    return cb.add_boxes(P+'_'+n,[(tuple(c)+tuple(d),0)],[m])


def panel(n,pts,m,normal,proud=.015,depth=.030):
    normal=Vector(normal).normalized()
    a=[Vector(p)+normal*proud for p in pts]
    k=len(a)
    return mesh(n,[tuple(p) for p in a]+[tuple(p-normal*depth) for p in a],
                [tuple(range(k)),tuple(range(2*k-1,k-1,-1))]+
                [(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],m)


def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)


def build_shell():
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=bpy.data.materials.get(P+'Paint')
    if paint is None:
        paint=bpy.data.materials.new(P+'Paint')
        paint.use_nodes=True
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.025,.025,.025)),
                     ('Hub',(.48,.49,.50)),('Lamp',(.88,.89,.83)),
                     ('Tail',(.65,.008,.018)),('Amber',(.9,.29,.015)),
                     ('Plate',(.88,.88,.83)),('RearPlate',(.86,.64,.02))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+
                  [cy+.311*math.cos(i*math.pi/24) for cy in AXLES for i in range(25)]))
    verts=[]
    for y in ys:
        w,z=interp(BODY,y,1),interp(BODY,y,2)
        under=.205
        for cy in AXLES:
            d=abs(y-cy)
            if d<.311:
                under=max(under,.292+math.sqrt(max(0,.311**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(under+.012,.38)),
                      (-w*.995,y,max(under+.025,z-.11)),(-w*.95,y,z-.012),
                      (-w*.55,y,z+.012),(0,y,z+.024),(w*.55,y,z+.012),
                      (w*.95,y,z-.012),(w*.995,y,max(under+.025,z-.11)),
                      (w,y,max(under+.012,.38)),(w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11)
                  for j in range(11)])
    mesh('Hull',verts,f,paint)
    verts=[]
    for y,z,w in ROOF:
        verts.extend([(-.812,y,.948),(-w,y,z),(0,y,z+.022),
                      (w,y,z),(.812,y,.948)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5)
                  for j in range(5)])
    mesh('CabinClosedRoof',verts,f,paint)
    save()


def side(y,z,sg):
    top,w=interp(ROOF,y,1),interp(ROOF,y,2)
    t=(z-.948)/max(.001,top-.948)
    return (sg*(.812*(1-t)+w*t),y,z)


def glazing():
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-1.002,-.505,(0,-.57,.82)),
                             ('RearScreen',.902,1.335,(0,.56,.83))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=interp(ROOF,y,1),interp(ROOF,y,2)
            for x in [-w+.047,0,w-.047]:
                v.append(tuple(Vector((x,y,z+.022*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.948,.987),(-.777,1.093),(-.462,1.298),
                               (-.310,1.314),(.15,1.315),(.18,.987)]),
            ('RearDoorGlass',[(.249,.987),(.22,1.315),(.51,1.315),
                              (.69,1.298),(.78,1.265),(.96,.987)]),
            ('QuarterGlass',[(1.01,.987),(.827,1.227),(.859,1.218),
                             (1.075,1.075),(1.17,1.014),(1.17,.987)])]:
            panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.25))
    save()


def details():
    paint,dark,hub,lamp,red,amber,white,yellow=[bpy.data.materials[P+n] for n in
                ['Paint','Rubber','Hub','Lamp','Tail','Amber','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in zip(['F','R'],AXLES):
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.8285,cy,.292,.292,.175,[dark,hub])
        box('RubbingStrip_'+tag,(sg*.873,0,.540),(.022,2.01,.045),dark)
        for j,y in enumerate([.04,.94]):
            box('Handle_%s_%d'%(tag,j),(sg*.860,y,.868),(.030,.150,.043),dark)
        box('MirrorStem_'+tag,(sg*.815,-.88,1.002),(.100,.115,.050),dark)
        ob=box('Mirror_'+tag,(sg*.885,-.90,1.042),(.177,.215,.112),dark)
        mod=ob.modifiers.new('Rounded mirror','BEVEL')
        mod.width=.035
        mod.segments=3
        bpy.context.view_layer.objects.active=ob
        bpy.ops.object.modifier_apply(modifier=mod.name)
        box('SideIndicator_'+tag,(sg*.869,-1.09,.654),(.024,.082,.038),amber)
        panel('Headlamp_'+tag,[(sg*.275,-2.215,.632),(sg*.724,-2.215,.640),
              (sg*.735,-2.215,.765),(sg*.317,-2.215,.790)],lamp,(0,-1,0))
        panel('FrontIndicator_'+tag,[(sg*.640,-2.221,.646),(sg*.735,-2.221,.650),
              (sg*.731,-2.221,.756),(sg*.657,-2.221,.764)],lamp,(0,-1,0))
        panel('Taillamp_'+tag,[(sg*.355,2.215,.597),(sg*.735,2.215,.607),
              (sg*.750,2.215,.766),(sg*.709,2.215,.813),
              (sg*.324,2.215,.813)],red,(0,1,0))
        box('RearIndicator_'+tag,(sg*.653,2.223,.771),(.175,.030,.054),amber)
        box('ReverseLamp_'+tag,(sg*.430,2.224,.773),(.130,.030,.049),lamp)
    panel('Grille',[(-.285,-2.215,.650),(.285,-2.215,.650),
          (.301,-2.215,.771),(-.301,-2.215,.771)],dark,(0,-1,0))
    box('GrilleBar',(0,-2.237,.704),(.552,.021,.020),paint)
    box('Badge',(0,-2.252,.721),(.055,.016,.066),hub)
    for end,sg in [('F',-1),('R',1)]:
        verts=[]
        for y,w in [(2.00,.844),(2.14,.815),(2.2305,.759)]:
            verts.extend([(-w*.97,sg*y,.230),(-w,sg*y,.32),
                          (-w,sg*y,.534),(-w*.98,sg*y,.602),
                          (w*.98,sg*y,.602),(w,sg*y,.534),
                          (w,sg*y,.32),(w*.97,sg*y,.230)])
        f=[tuple(range(7,-1,-1)),tuple(16+j for j in range(8))]
        for i in range(2):
            f.extend([(i*8+j,(i+1)*8+j,(i+1)*8+(j+1)%8,i*8+(j+1)%8) for j in range(8)])
        mesh('Bumper_'+end,verts,f,dark)
        box('Plate_'+end,(0,sg*2.2335,.487 if sg<0 else .730),
            (.405,.014,.105),white if sg<0 else yellow)
    box('LowerIntake',(0,-2.234,.322),(.74,.012,.088),dark)
    # Project lamp and grille skins to the real curved body, retaining thickness.
    hull=bpy.data.objects[P+'_Hull']
    for ob in list(bpy.context.scene.objects):
        front=any(ob.name.startswith(P+'_'+n) for n in ['Headlamp','FrontIndicator','Grille','Badge'])
        rear=any(ob.name.startswith(P+'_'+n) for n in ['Taillamp','ReverseLamp','RearIndicator'])
        if not (front or rear):
            continue
        bm=bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=2,use_grid_fill=True)
        bm.to_mesh(ob.data)
        bm.free()
        sg=-1 if front else 1
        for v in ob.data.vertices:
            x,y,z=v.co
            hit,loc,n,idx=hull.ray_cast(Vector((x,sg*4,z)),Vector((0,-sg,0)))
            if not hit:
                raise RuntimeError('Detail outside support '+ob.name)
            v.co.y=loc.y+(y-sg*2.215)
    # Hold the requested length without moving either axle.
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    for sg in [-1,1]:
        end=max(sg*v.co.y for o in obs for v in o.data.vertices)
        for o in obs:
            for v in o.data.vertices:
                a=sg*v.co.y
                if a>1.85:
                    v.co.y=sg*(1.85+(a-1.85)*(2.2405-1.85)/(end-1.85))
    save()


def export():
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    bpy.ops.object.select_all(action='DESELECT')
    try:
        for ob in obs:
            for v in ob.data.vertices:
                v.co.x*=cb.FX
                v.co.y*=cb.FY
                v.co.z*=cb.FZ
            ob.select_set(True)
        bpy.context.view_layer.objects.active=obs[0]
        bpy.context.view_layer.update()
        bpy.ops.wm.collada_export(filepath=DAE,selected=True,check_existing=False)
        print('DAE_OBJECT_COUNT',len(obs))
    finally:
        for ob in obs:
            for v in ob.data.vertices:
                v.co.x/=cb.FX
                v.co.y/=cb.FY
                v.co.z/=cb.FZ
        bpy.context.view_layer.update()


def lamp_borders():
    """Dark rubber lamp surrounds distinguish pale lenses from neutral paint."""
    dark=bpy.data.materials[P+'Rubber']
    for tag,sg in [('L',1),('R',-1)]:
        lamp=bpy.data.objects[P+'_Headlamp_'+tag]
        # Duplicate the closed fitted skin, expand in its XZ plane and recess
        # it 4 mm behind the lens. The back remains inside the body cap.
        ob=lamp.copy()
        ob.data=lamp.data.copy()
        ob.name=P+'_HeadlampSurround_'+tag
        bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.clear()
        ob.data.materials.append(dark)
        b=cb.world_bbox(lamp)
        cx=(b[0]+b[1])/2
        cz=(b[4]+b[5])/2
        for v in ob.data.vertices:
            v.co.x=cx+(v.co.x-cx)*1.035
            v.co.z=cz+(v.co.z-cz)*1.095
            v.co.y+=.004
    save()


def bounds():
    obs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    rows={o.name:list(cb.world_bbox(o)) for o in obs}
    values=list(rows.values())
    total=[(min if i%2==0 else max)(r[i] for r in values) for i in range(6)]
    report={'object_count':len(obs),'bounds_order':['xmin','xmax','ymin','ymax','zmin','zmax'],
            'objects':rows,'overall':total,'wheelbase':AXLES[1]-AXLES[0],
            'glazing_material':P+'Glass','glazing_rgb':[0,0,0]}
    path=os.path.join(REF,'stage-a-bounds.json')
    with open(path,'w') as f:
        json.dump(report,f,indent=2)
    print(json.dumps(report,indent=2))


def capture(stem,direction,scale=5.3,perspective=True):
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
    for owner,prop,wanted in [(cam.data,'type','PERSP' if perspective else 'ORTHO'),
            (scene.render.image_settings,'file_format','PNG'),
            (scene.display.shading,'light','STUDIO'),
            (scene.display.shading,'color_type','MATERIAL'),
            (scene.display.shading,'background_type','WORLD')]:
        vals=[i.identifier for i in owner.bl_rna.properties[prop].enum_items]
        setattr(owner,prop,next(v for v in vals if v==wanted))
    if scene.world is None:
        scene.world=bpy.data.worlds.new(P+'ReviewWorld')
    scene.world.color=(.18,.18,.18)
    scene.display.shading.show_shadows=True
    scene.display.shading.show_cavity=False
    scene.display.shading.show_specular_highlight=False
    scene.render.resolution_x=1000
    scene.render.resolution_y=650
    scene.render.resolution_percentage=100
    cam.data.ortho_scale=scale
    cam.data.lens=48
    target=Vector((0,0,.70))
    cam.location=target+Vector(direction).normalized()*(7.5 if perspective else 12)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=os.path.join(REF,'model-'+stem+'.png')
    bpy.ops.render.render(write_still=True)
