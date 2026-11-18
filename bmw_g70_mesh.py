"""BMW G70 DPE saloon; new photo-derived shell, real metres, front -Y."""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'BMW7G70'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'bmw-g70.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'bmw-g70')
# Rows: longitudinal station, half width, shoulder height.
# Profile and cabin transitions read from bmw-g70-1; plan taper from 2/3/4.
BODY = [(-2.6775,.900,1.035),(-2.57,.935,1.060),(-2.30,.960,1.075),
        (-1.56,.975,1.074),(-1.10,.971,1.100),(0,.970,1.115),
        (1.00,.975,1.135),(1.655,.970,1.137),(2.12,.951,1.108),
        (2.50,.913,1.065),(2.6775,.850,1.025)]
# Rows: longitudinal station, roof edge height, roof edge half width.
ROOF = [(-1.10,1.105,.882),(-.88,1.245,.842),(-.58,1.425,.790),
        (-.32,1.495,.765),(.02,1.514,.758),(.68,1.514,.760),
        (.96,1.490,.777),(1.18,1.425,.806),(1.46,1.253,.850),
        (1.78,1.135,.885)]
AXLES = (-1.560,1.655)

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rows,mat):
    n=len(rows[0])
    verts=[p for row in rows for p in row]
    faces=[tuple(range(n-1,-1,-1)),tuple((len(rows)-1)*n+j for j in range(n))]
    for i in range(len(rows)-1):
        faces.extend((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n))
    return h.mesh(name,verts,faces,mat)

def shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    scene.unit_settings.system=next(i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items if i.identifier=='METRIC')
    scene.unit_settings.scale_length=1
    # Single neutral inspection paint, not a selected production colourway.
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                     ('Chrome',(.65,.65,.65)),('Hub',(.44,.44,.44)),
                     ('Lamp',(.90,.92,.93)),('Tail',(.55,.009,.016)),
                     ('Plate',(.88,.88,.85)),('Grille',(.025,.025,.025))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.65)
    ys=sorted(set([r[0] for r in BODY]+[cy+.391*math.cos(i*math.pi/32) for cy in AXLES for i in range(33)]))
    rows=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.205
        for cy in AXLES:
            d=abs(y-cy)
            if d<.391:
                under=max(under,.370+math.sqrt(max(0,.391**2-d*d)))
        rows.append([(-w*.97,y,under),(-w,y,max(under+.010,.40)),
                     (-w,y,max(under+.02,z-.18)),(-w*.965,y,z-.01),
                     (-w*.55,y,z+.018),(0,y,z+.030),
                     (w*.55,y,z+.018),(w*.965,y,z-.01),
                     (w,y,max(under+.02,z-.18)),(w,y,max(under+.01,.40)),(w*.97,y,under)])
    loft('Hull',rows,paint)
    rows=[]
    for y,z,w in ROOF:
        base=h.interp(BODY,y,2)-.012
        rows.append([(-.895,y,base),(-w,y,z),(0,y,z+.030),(w,y,z),(.895,y,base)])
    loft('Cabin',rows,paint)
    for tag,cy,sg in [('FL',AXLES[0],1),('FR',AXLES[0],-1),('RL',AXLES[1],1),('RR',AXLES[1],-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.930,cy,.370,.370,.245,
                       [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    base=h.interp(BODY,y,2)-.012
    t=(z-base)/(top-base)
    return (sg*(.895*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-1.065,-.365,(0,-.65,.76)),
                              ('RearScreen',1.025,1.705,(0,.60,.80))]:
        ys=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        rows=[]
        for y in ys:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            rows.append([tuple(Vector((x,y,z+.030*(1-abs(x)/w)))+n*.015)
                         for x in [-w+.045,0,w-.045]])
        verts=[p for row in rows for p in row]
        k=len(verts)
        verts += [tuple(Vector(p)-n*.030) for p in verts]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces.extend((a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1]))
        h.mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-1.00,1.133),(-.82,1.250),(-.54,1.410),(-.30,1.458),(.13,1.476),(.13,1.147)]),
            ('RearDoorGlass',[(.205,1.148),(.205,1.476),(.67,1.476),(.92,1.453),(1.10,1.402),(1.10,1.163)]),
            ('QuarterGlass',[(1.15,1.163),(1.15,1.378),(1.36,1.254),(1.47,1.188),(1.43,1.168)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.20))
        for name,yz in [('WindowSill',[(-1.05,1.115),(.15,1.130),(1.48,1.150)]),
                        ('WindowTop',[(-1.05,1.132),(-.85,1.276),(-.55,1.439),(-.30,1.482),(.67,1.495),(.94,1.472),(1.15,1.410),(1.50,1.196),(1.48,1.15)])]:
            h.tube(name+'_'+tag,[side(y,z,sg) for y,z in yz],.009,bpy.data.materials[P+'Chrome'])
    save()

def details():
    configure()
    paint,chrome,dark,lamp,red,plate=[bpy.data.materials[P+n] for n in ['Paint','Chrome','Grille','Lamp','Tail','Plate']]
    # DPE grille outline, tall rounded polygonal kidneys, unlit.
    for tag,sg in [('L',1),('R',-1)]:
        outline=[(.035,.540),(.055,.835),(.155,.977),(.404,.987),(.495,.938),
                 (.526,.820),(.506,.550),(.416,.475),(.145,.475)]
        pts=[(sg*x,-2.678,z) for x,z in outline]
        h.panel('Kidney_'+tag,pts,dark,(0,-1,0),.010,.045)
        h.tube('KidneyChrome_'+tag,[(sg*x,-2.692,z) for x,z in outline+[outline[0]]],.014,chrome)
        for j in range(6):
            x=.110+j*.065
            ztop=.904 if j==0 else .959
            h.box('KidneySlat_'+tag+str(j),(sg*x,-2.694,(.515+ztop)/2),(.014,.025,ztop-.515),chrome)
        # Upper DRL and lower, dark recessed headlight units are separate.
        h.panel('DRL_'+tag,[(sg*.545,-2.678,.965),(sg*.860,-2.678,1.000),
                (sg*.853,-2.678,.944),(sg*.565,-2.678,.920)],lamp,(0,-1,0),.010,.040)
        h.panel('HeadlampHousing_'+tag,[(sg*.550,-2.678,.840),(sg*.866,-2.678,.870),
                (sg*.862,-2.678,.735),(sg*.595,-2.678,.718)],dark,(0,-1,0),.011,.040)
        for j in range(2):
            h.box('Headlamp_'+tag+str(j),(sg*(.635+j*.135),-2.695,.783),(.080,.020,.043),bpy.data.materials[P+'Hub'])
        h.panel('Taillamp_'+tag,[(sg*.340,2.678,.954),(sg*.833,2.678,1.008),
                (sg*.856,2.678,.958),(sg*.767,2.678,.910),(sg*.370,2.678,.913)],red,(0,1,0),.010,.040)
        # Side return of each slim tail lamp, attached along the rear quarter.
        h.panel('TaillampReturn_'+tag,[(sg*.952,2.12,1.063),(sg*.914,2.50,1.025),
                (sg*.913,2.50,.978),(sg*.952,2.12,1.023)],red,(sg,.1,0),.009,.035)
        h.tube('TailChrome_'+tag,[(sg*.36,2.695,.963),(sg*.82,2.695,1.016)],.008,chrome)
        h.box('FrontAirCurtain_'+tag,(sg*.857,-2.682,.492),(.045,.030,.280),dark)
        for label,y in [('Front',-.12),('Rear',1.06)]:
            h.box(label+'HandleTrim_'+tag,(sg*.968,y,.982),(.022,.230,.038),chrome)
            h.box(label+'Handle_'+tag,(sg*.982,y,.982),(.015,.175,.022),dark)
        for label,y in [('Front',.19),('Rear',1.45)]:
            yz=[(y,1.11),(y-.06,.84),(y-.13,.43),(y-.20,.24)]
            h.tube(label+'DoorSeam_'+tag,[(sg*(h.interp(BODY,yy,1)+.004),yy,z) for yy,z in yz],.003,dark)
        h.tube('SillChrome_'+tag,[(sg*.958,-1.10,.255),(sg*.972,.25,.255),(sg*.965,1.22,.270)],.018,chrome)
        h.box('MirrorStem_'+tag,(sg*.942,-.91,1.15),(.160,.085,.050),dark)
        h.box('Mirror_'+tag,(sg*1.015,-.93,1.215),(.190,.250,.108),paint)
        h.box('MirrorGlass_'+tag,(sg*1.015,-.798,1.215),(.156,.025,.080),bpy.data.materials[P+'Glass'])
    for tag,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+tag,(0,sg*2.650,.365),(1.750,.075,.245),paint)
        h.box('LowerIntake_'+tag,(0,sg*2.686,.327),(1.340,.020,.130),dark)
        h.tube('BumperChrome_'+tag,[(-.84,sg*2.684,.245),(-.65,sg*2.690,.237),(.65,sg*2.690,.237),(.84,sg*2.684,.245)],.018,chrome)
        h.box('Plate_'+tag,(0,sg*2.707,.345 if sg<0 else .485),(.510,.017,.110),plate)
    save()

def finish():
    """Fit only external end details to exact length; preserve axle positions."""
    configure()
    # Join the rear quarter lamp returns continuously to the rear-facing lamps.
    for tag,sg in [('L',1),('R',-1)]:
        old=bpy.data.objects.get(P+'_TaillampReturn_'+tag)
        if old:
            bpy.data.objects.remove(old,do_unlink=True)
        rows=[]
        for y in [2.12,2.30,2.50,2.60,2.678]:
            w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
            rows.append([(sg*(w*.970+.010),y,z-.005),
                         (sg*(w*.983+.010),y,z-.047),
                         (sg*(w*.960),y,z-.047),
                         (sg*(w*.950),y,z-.005)])
        loft('TaillampReturn_'+tag,rows,bpy.data.materials[P+'Tail'])
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            if abs(v.co.y)>2.20:
                v.co.y=sg*(2.20+(abs(v.co.y)-2.20)*(.4955)/(ends[sg]-2.20))
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=6.3,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)
    if perspective:
        scene=bpy.context.scene
        target=Vector((0,0,.70))
        scene.camera.location=target+Vector(direction).normalized()*10.0
        scene.camera.rotation_euler=(target-scene.camera.location).to_track_quat('-Z','Y').to_euler()
        bpy.context.view_layer.update()
        bpy.ops.render.render(write_still=True)

def report(path):
    rows=[dict(name=o.name,world_bounds_metres=cb.world_bbox(o)) for o in bpy.context.scene.objects if o.type=='MESH']
    with open(path,'w') as f:
        json.dump(rows,f,indent=2)
    print(json.dumps(rows))
