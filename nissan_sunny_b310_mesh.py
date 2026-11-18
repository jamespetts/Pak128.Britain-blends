"""Early four-door B310. Reference 1 withdrawn (different car).

Profile calibrated to supplied dimensions, not measured from a profile photo.
Images 3 and 4 supply body, roof, glazing and trim; image 2 supplies no geometry.
Axle offset and intermediate contours remain oblique-photo interpretations.
"""
import bpy
import math
import os
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'DatsunSunnyB310'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-sunny-b310.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-sunny-b310')
BODY = [(-1.91,.735,.805),(-1.74,.780,.840),(-1.20,.795,.875),
        (-.80,.795,.895),(0,.795,.900),(1.12,.790,.905),
        (1.70,.770,.880),(1.91,.735,.845)]
ROOF = [(-.82,.910,.746),(-.37,1.325,.645),(-.20,1.345,.640),
        (.56,1.345,.640),(.72,1.325,.650),(1.17,.920,.742)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def side(y,z,sign):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.9)/max(.001,top-.9)
    return (sign*(.746*(1-t)+w*t),y,z)

def build_shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral working material only, not a chosen production colourway.
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for name,c in [('Glass',(0,0,0)),('Rubber',(.018,.018,.018)),
                   ('Chrome',(.65,.65,.65)),('Lamp',(.9,.9,.85)),
                   ('Tail',(.65,.015,.015)),('Amber',(.9,.25,.01))]:
        cb.material(P+name,(*c,1))
    axles=(-1.18,1.16)
    ys=sorted(set([r[0] for r in BODY]+[cy+.29*math.cos(i*math.pi/24)
                    for cy in axles for i in range(25)]))
    verts=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.215
        for cy in axles:
            d=abs(y-cy)
            if d<.29:
                under=max(under,.270+math.sqrt(max(0,.29**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(under+.012,.38)),
                      (-w,y,z-.10),(-w*.96,y,z),(0,y,z+.012),
                      (w*.96,y,z),(w,y,z-.10),(w,y,max(under+.012,.38)),
                      (w*.97,y,under)])
    faces=[tuple(range(8,-1,-1)),tuple((len(ys)-1)*9+j for j in range(9))]
    for i in range(len(ys)-1):
        faces += [(i*9+j,(i+1)*9+j,(i+1)*9+(j+1)%9,i*9+(j+1)%9) for j in range(9)]
    h.mesh('Hull',verts,faces,paint)
    verts=[]
    for y,z,w in ROOF:
        verts.extend([(-.746,y,.89),(-w,y,z),(0,y,z+.020),(w,y,z),(.746,y,.89)])
    faces=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces += [(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)]
    h.mesh('CabinClosedRoof',verts,faces,paint)
    for tag,y,sg in [('FL',axles[0],1),('FR',axles[0],-1),('RL',axles[1],1),('RR',axles[1],-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.750,y,.270,.270,.155,
                       [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Chrome']])
    save()

def details():
    configure()
    paint,glass,dark,chrome,lamp,red,amber=[bpy.data.materials[P+n] for n in
                    ['Paint','Glass','Rubber','Chrome','Lamp','Tail','Amber']]
    for name,y0,y1,normal in [('Windscreen',-.785,-.405,(0,-.68,.74)),
                              ('RearScreen',.755,1.125,(0,.67,.74))]:
        pts=[]
        for y in [y0,y1]:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            pts += [(-w+.045,y,z+.002),(0,y,z+.020),(w-.045,y,z+.002)]
        h.panel(name,[pts[i] for i in [0,1,2,5,4,3]],glass,normal)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [('FrontDoorGlass',[(-.735,.935),(-.345,1.295),(-.245,1.310),(.075,1.310),(.075,.935)]),
                        ('RearDoorGlass',[(.145,.935),(.145,1.310),(.555,1.310),(.655,1.287),(.830,1.125),(.830,.935)]),
                        ('RearQuarterGlass',[(.865,.935),(.865,1.092),(1.055,.935)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.20))
        for suffix,y in [('F',-.01),('R',.74)]:
            h.box('Handle_'+suffix+'_'+tag,(sg*.792,y,.815),(.027,.125,.035),chrome)
        for n,y in [('B',.11),('Rear',.96)]:
            h.tube('DoorSeam_'+n+'_'+tag,[(sg*.797,y,.88),(sg*.797,y,.60),(sg*.777,y,.235)],.003,dark)
        h.tube('SideTrim_'+tag,[(sg*(h.interp(BODY,y,1)+.004),y,.65) for y in [-1.70,-.85,.65,1.72]],.009,chrome)
        # Early car: one circular lamp in each rectangular black surround.
        h.box('LampSurround_'+tag,(sg*.560,-1.913,.680),(.290,.035,.240),dark)
        verts=[]
        for y in [-1.946,-1.910]:
            verts.extend([(sg*.560+.108*math.cos(i*math.tau/24),y,.680+.108*math.sin(i*math.tau/24)) for i in range(24)])
        faces=[tuple(range(23,-1,-1)),tuple(range(24,48))]
        faces += [(i,(i+1)%24,(i+1)%24+24,i+24) for i in range(24)]
        h.mesh('Headlamp_'+tag,verts,faces,lamp)
        h.box('TaillampFrame_'+tag,(sg*.505,1.914,.705),(.420,.035,.205),chrome)
        h.box('Taillamp_'+tag,(sg*.515,1.937,.705),(.300,.025,.155),red)
        h.box('RearIndicator_'+tag,(sg*.661,1.940,.705),(.058,.026,.155),amber)
        h.box('ReverseLamp_'+tag,(sg*.344,1.940,.705),(.050,.026,.155),lamp)
        h.box('BumperIndicator_'+tag,(sg*.505,-1.963,.483),(.160,.014,.064),amber)
    h.box('Grille',(0,-1.920,.685),(.810,.040,.210),dark)
    for i,z in enumerate([.610,.655,.700,.745,.790]):
        h.box('GrilleBar_%d'%i,(0,-1.945,z),(.800,.010,.009),chrome)
    h.box('GrilleBadge',(0,-1.955,.708),(.100,.012,.045),chrome)
    h.tube('MirrorStem_R',[(-.740,-.70,.925),(-.825,-.71,.975)],.018,dark)
    h.box('Mirror_R',(-.835,-.71,1.005),(.105,.145,.095),dark)
    for tag,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+tag,(0,sg*1.915,.480),(1.535,.110,.115),chrome)
        for sign in [-1,1]:
            h.box('BumperEnd_'+tag+str(sign),(sign*.755,sg*1.875,.480),(.065,.175,.125),dark)
        h.box('Plate_'+tag,(0,sg*1.964,.437),(.310,.012,.095),lamp)
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=4.7,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)
