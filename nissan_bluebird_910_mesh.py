"""Photograph-referenced Bluebird 910 four-door saloon, Stage A metres master."""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'NissanBluebird910'
MASTER = os.path.join(ROOT,'citycars','4.5','nissan-bluebird-910.blend')
DAE = MASTER[:-6]+'.dae'
REF = os.path.join(ROOT,'citycars','references','nissan-bluebird-910')
# Stations measured from reference 1; front -Y. Published dimensions calibrate.
BODY = [(-2.125,.775,.830),(-1.97,.810,.865),(-1.38,.825,.910),
        (-.74,.825,.947),(.30,.825,.947),(1.32,.825,.960),
        (1.98,.807,.935),(2.125,.780,.905)]
ROOF = [(-.755,.950,.776),(-.245,1.355,.676),(-.12,1.375,.671),
        (.78,1.375,.671),(.91,1.355,.680),(1.345,.965,.777)]
AXLES = (-1.380,1.145)

def configure():
    h.P=P

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build_shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral working material, not a selected production colourway.
    paint=cb.material(P+'Paint',(.55,.55,.55,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.025,.025,.025)),
                     ('Chrome',(.65,.65,.65)),('Hub',(.48,.48,.48)),
                     ('Lamp',(.9,.9,.86)),('Tail',(.65,.008,.015)),
                     ('Amber',(.9,.25,.01)),('Plate',(.85,.85,.8))]:
        cb.material(P+name,(*rgb,1),roughness=.7)
    ys=sorted(set([r[0] for r in BODY]+
                  [cy+.332*math.cos(i*math.pi/24) for cy in AXLES for i in range(25)]))
    v=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.245
        for cy in AXLES:
            d=abs(y-cy)
            if d<.332:
                under=max(under,.310+math.sqrt(max(0,.332**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.01,.35)),
                  (-w,y,max(under+.02,z-.13)),(-w*.965,y,z-.012),
                  (0,y,z+.015),(w*.965,y,z-.012),
                  (w,y,max(under+.02,z-.13)),(w,y,max(under+.01,.35)),
                  (w*.97,y,under)])
    f=[tuple(range(8,-1,-1)),tuple((len(ys)-1)*9+j for j in range(9))]
    for i in range(len(ys)-1):
        f.extend([(i*9+j,(i+1)*9+j,(i+1)*9+(j+1)%9,i*9+(j+1)%9) for j in range(9)])
    h.mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        v.extend([(-.779,y,.938),(-w,y,z),(0,y,z+.025),(w,y,z),(.779,y,.938)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('CabinClosedRoof',v,f,paint)
    for sg,tag in [(1,'L'),(-1,'R')]:
        for cy,end in zip(AXLES,['F','R']):
            cb.build_wheel(P+'_Wheel_'+end+tag,sg*.780,cy,.310,.310,.175,
                           [bpy.data.materials[P+'Rubber'],bpy.data.materials[P+'Hub']])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.938)/(top-.938)
    return (sg*(.779*(1-t)+w*t),y,z)

def details():
    configure()
    glass,chrome,dark,lamp,tail,amber,plate=[bpy.data.materials[P+s] for s in
                         ['Glass','Chrome','Rubber','Lamp','Tail','Amber','Plate']]
    for name,y0,y1,normal in [('Windscreen',-.715,-.275,(0,-.622,.783)),
                              ('RearScreen',.945,1.300,(0,.668,.744))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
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
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.665,.979),(-.209,1.319),(-.10,1.337),(.145,1.337),(.145,.979)]),
            ('RearDoorGlass',[(.205,.979),(.205,1.337),(.750,1.337),(.777,.979)]),
            ('QuarterGlass',[(.815,.979),(.790,1.330),(.873,1.312),(1.208,1.007),(1.208,.979)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.24))
        h.tube('BeltTrim_'+tag,[(sg*(h.interp(BODY,y,1)+.002),y,.795)
                              for y in [-2.08,-1.38,-.6,.3,1.3,2.08]],.009,dark)
        h.tube('LowerTrim_'+tag,[(sg*.826,y,.498) for y in [-.98,.2,.79]],.018,dark)
        for name,y in [('Front',.025),('Rear',.965)]:
            h.box('Handle_'+name+'_'+tag,(sg*.822,y,.878),(.027,.145,.033),chrome)
        for name,pts in [('B',[(.18,.938),(.18,.55),(.19,.25)]),
                         ('Front',[(-.77,.94),(-.91,.76),(-.96,.27)]),
                         ('Rear',[(1.23,.94),(1.23,.65),(.84,.27)])]:
            h.tube('DoorSeam_'+name+'_'+tag,[(sg*.827,y,z) for y,z in pts],.0025,dark)
        h.box('MirrorStalk_'+tag,(sg*.817,-.62,1.002),(.08,.04,.075),dark)
        h.box('Mirror_'+tag,(sg*.846,-.64,1.065),(.115,.165,.108),dark)
        # Broad rectangular headlights and outer amber corner indicators.
        h.box('Headlamp_'+tag,(sg*.521,-2.132,.743),(.409,.034,.171),lamp)
        h.box('FrontIndicator_'+tag,(sg*.757,-2.129,.735),(.061,.035,.162),amber)
        h.box('Taillamp_'+tag,(sg*.515,2.133,.752),(.503,.034,.202),tail)
        h.box('TailIndicator_'+tag,(sg*.748,2.140,.752),(.060,.037,.202),amber)
        h.box('ReverseLamp_'+tag,(sg*.395,2.151,.752),(.064,.022,.164),lamp)
    h.box('Grille',(0,-2.137,.744),(.602,.035,.173),dark)
    for i in range(5):
        h.box('GrilleSlat_%d'%i,(0,-2.158,.681+i*.031),(.593,.016,.008),chrome)
    for tag,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+tag,(0,sg*2.124,.462),(1.620,.102,.123),dark)
        h.box('BumperChrome_'+tag,(0,sg*2.145,.491),(1.574,.036,.026),chrome)
        for side_sg in [-1,1]:
            h.box('BumperWrap_'+tag+str(side_sg),(side_sg*.790,sg*2.025,.462),(.070,.225,.123),dark)
        h.box('Plate_'+tag,(0,sg*2.135,.717 if sg==1 else .350),(.435,.050,.112),plate)
    save()

def export():
    configure()
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(P+'_')]
    bounds={o.name:cb.world_bbox(o) for o in objects}
    hull=[min(b[i] for b in bounds.values()) if i%2==0 else max(b[i] for b in bounds.values()) for i in range(6)]
    with open(os.path.join(REF,'nissan-bluebird-910-bounds.json'),'w') as f:
        json.dump({'objects':bounds,'hull':hull,'count':len(objects)},f,indent=2)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in objects:
        for v in o.data.vertices:
            v.co.x*=cb.FX;v.co.y*=cb.FY;v.co.z*=cb.FZ
        o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    try:
        bpy.ops.wm.collada_export(filepath=DAE,selected=True,check_existing=False)
    finally:
        for o in objects:
            for v in o.data.vertices:
                v.co.x/=cb.FX;v.co.y/=cb.FY;v.co.z/=cb.FZ
            o.data.update()
        bpy.context.view_layer.update()
    print('EXPORTED',DAE,len(objects),os.path.getsize(DAE))

def capture(stem,direction,scale=5.2,perspective=False):
    configure()
    h.REF=REF
    h.capture(stem,direction,scale,perspective)
