"""N12 Cherry three-door; new photograph-referenced Stage A shell, metres.

References: citycars/references/nissan-cherry-n12/nissan-cherry-n12-[1-4].jpg.
Image 2 is five-door and is used for the nose only. Oblique-photo estimates:
bonnet about 1.0 m, roof about 1.35 m, straight sloping hatch about .9 m.
Calibration supplied by the brief: English Wikipedia Nissan Pulsar N12 box,
3.960 x 1.620 x 1.390 m, wheelbase 2.415 m. Width excludes door mirrors.
Paint is a neutral inspection placeholder, not a selected production colour.
"""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'NissanCherryN12'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-cherry-n12.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-cherry-n12')
BODY = [(-1.92,.750,.790),(-1.76,.795,.815),(-1.17,.810,.856),
        (-.89,.810,.878),(.35,.810,.888),(1.245,.805,.910),
        (1.76,.785,.920),(1.92,.750,.905)]
ROOF = [(-.90,.895,.762),(-.43,1.365,.665),(-.25,1.375,.660),
        (.65,1.370,.662),(.91,1.355,.670),(1.82,.930,.750)]
FA, RA = -1.17, 1.245

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rings,mat):
    n=len(rings[0])
    v=[p for ring in rings for p in ring]
    f=[tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+j for j in range(n))]
    for i in range(len(rings)-1):
        f.extend([(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n)])
    return h.mesh(name,v,f,mat)

def build_shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    for name,col in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),
                     ('Rubber',(.024,.024,.024)),('Hub',(.48,.49,.50)),
                     ('Lamp',(.88,.88,.82)),('Tail',(.65,.012,.018)),
                     ('Amber',(.85,.24,.012)),('Chrome',(.58,.59,.60)),
                     ('Plate',(.88,.88,.83)),('RearPlate',(.85,.62,.025))]:
        cb.material(P+name,tuple(col)+(1,),roughness=.75)
    paint=bpy.data.materials[P+'Paint']
    ys=sorted(set([r[0] for r in BODY]+[cy+.294*math.cos(i*math.pi/24)
                      for cy in (FA,RA) for i in range(25)]))
    rings=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.205
        for cy in (FA,RA):
            d=abs(y-cy)
            if d<.294:
                under=max(under,.278+math.sqrt(max(0,.294**2-d*d)))
        rings.append([(-w*.97,y,under),(-w,y,max(.36,under+.009)),
                     (-w*.99,y,z-.075),(-w*.94,y,z),
                     (0,y,z+.012),(w*.94,y,z),
                     (w*.99,y,z-.075),(w,y,max(.36,under+.009)),
                     (w*.97,y,under)])
    loft('Hull',rings,paint)
    rings=[]
    for y,z,w in ROOF:
        base=h.interp(BODY,y,2)-.012
        rings.append([(-.762,y,base),(-w,y,z),(0,y,z+.015),
                      (w,y,z),(.762,y,base)])
    loft('CabinClosedRoof',rings,paint)
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    base=h.interp(BODY,y,2)-.012
    t=(z-base)/(top-base)
    return (sg*(.762*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.855,-.460,(0,-.707,.707)),
                              ('RearScreen',.965,1.715,(0,.423,.906))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.040,0,w-.040]:
                v.append(tuple(Vector((x,y,z+.015*(1-abs(x)/w)))+n*.015))
        k=len(v)
        v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('DoorGlass',[(-.818,.925),(-.405,1.327),(-.25,1.337),
                          (.36,1.334),(.42,.934)]),
            ('QuarterGlass',[(.50,.936),(.45,1.332),(.65,1.330),
                             (.86,1.316),(1.58,.980),(1.58,.949)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.21))
    save()

def details():
    configure()
    paint,dark,hub,lamp,red,amber,chrome,white,yellow=[
        bpy.data.materials[P+s] for s in
        ['Paint','Rubber','Hub','Lamp','Tail','Amber','Chrome','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,cy in [('F',FA),('R',RA)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.765,cy,.278,.278,.155,[dark,hub])
        h.tube('RubbingStrip_'+tag,[(sg*(h.interp(BODY,y,1)+.001),y,.440)
                                  for y in [-.80,.44,.92]],.023,dark)
        h.box('Handle_'+tag,(sg*.803,.31,.823),(.025,.122,.060),dark)
        h.tube('DoorSeam_'+tag,[(sg*.804,.47,.891),(sg*.814,.49,.45),
                              (sg*.790,.43,.225)],.003,dark)
        h.box('MirrorStem_'+tag,(sg*.774,-.78,.941),(.105,.115,.045),dark)
        h.box('Mirror_'+tag,(sg*.842,-.76,.990),(.143,.190,.104),dark)
        h.box('SideIndicator_'+tag,(sg*.809,-.91,.713),(.018,.060,.038),amber)
        # Lamps are wholly within the flat end faces, not wrapped across corners.
        h.box('Headlamp_'+tag,(sg*.548,-1.919,.700),(.270,.035,.160),lamp)
        h.box('CornerLamp_'+tag,(sg*.716,-1.917,.700),(.060,.035,.160),lamp)
        h.box('Taillamp_'+tag,(sg*.555,1.920,.703),(.330,.036,.265),red)
        h.box('RearIndicator_'+tag,(sg*.572,1.940,.624),(.289,.012,.065),amber)
        h.box('ReverseLamp_'+tag,(sg*.426,1.946,.624),(.060,.012,.065),lamp)
        h.box('FrontIndicator_'+tag,(sg*.535,-1.975,.484),(.170,.012,.056),amber)
    h.box('Grille',(0,-1.923,.702),(.800,.035,.165),dark)
    for i in range(4):
        h.box('GrilleSlat_%d'%i,(0,-1.945,.645+i*.037),(.796,.012,.008),hub)
    for end,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+end,(0,sg*1.925,.485),(1.550,.110,.125),dark)
        for tag,sx in [('L',1),('R',-1)]:
            h.box('BumperReturn_'+end+tag,(sx*.776,sg*1.80,.485),(.052,.230,.125),dark)
        h.box('BumperChrome_'+end,(0,sg*1.979,.552),(1.490,.002,.012),chrome)
    h.box('Plate_F',(0,-1.977,.382),(.410,.006,.100),white)
    h.box('Plate_R',(0,1.945,.681),(.410,.018,.110),yellow)
    h.box('HatchTrim',(0,1.933,.856),(1.450,.025,.034),dark)
    h.box('LowerIntake',(0,-1.925,.323),(.650,.025,.047),dark)
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=4.7,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)
