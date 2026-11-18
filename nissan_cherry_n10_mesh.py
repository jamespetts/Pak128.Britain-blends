"""Datsun Cherry N10 three-door Stage A, measured against supplied photographs.

Image 1 is oblique, not an orthographic profile. Its wheel centres are approximately
(350,550), (1310,600); roof edges (450,140), (940,140); door edges
(600,320), (1080,340). These are projected landmarks, not metre measurements.
Images 2 and 4 establish the round lamps and shallow horizontal grille.
Image 3 is five-door: it is not used for the three-door side or roof stations.
Published calibration supplied by the orchestrator: 3.820 x 1.580 x 1.370,
wheelbase 2.395 m, English Wikipedia Nissan Cherry N10 dimension box.
Neutral paint is a single recolouring placeholder, not a selected colourway.
"""
import bpy
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P = 'DatsunCherryN10'
ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-cherry-n10.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-cherry-n10')
BODY = [(-1.85,.735,.815),(-1.72,.770,.840),(-1.25,.790,.880),
        (-.82,.790,.925),(0,.790,.935),(1.10,.785,.950),
        (1.64,.770,.940),(1.85,.730,.890)]
ROOF = [(-.85,.935,.748),(-.40,1.325,.655),(-.25,1.350,.651),
        (.60,1.350,.651),(.79,1.330,.658),(1.77,.950,.744)]
FA, RA = -1.16, 1.235

def configure():
    h.P, h.MASTER, h.REF = P, MASTER, REF
    h.BODY, h.ROOF = BODY, ROOF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build_shell():
    configure()
    if bpy.data.scenes.get(P+'StageA'):
        raise RuntimeError('Existing Cherry scene: do not overwrite without review')
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.022,.022,.022)),
                     ('Chrome',(.60,.60,.60)),('Hub',(.46,.46,.46)),
                     ('Lamp',(.90,.90,.84)),('Tail',(.65,.012,.012)),
                     ('Amber',(.85,.25,.012)),('Plate',(.85,.85,.80))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.7)
    ys=sorted(set([a[0] for a in BODY]+[cy+.290*math.cos(i*math.pi/24)
                  for cy in (FA,RA) for i in range(25)]))
    verts=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.215
        for cy in (FA,RA):
            d=abs(y-cy)
            if d<.290:
                under=max(under,.270+math.sqrt(max(0,.290**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(under+.01,.38)),
                      (-w,y,z-.10),(-w*.955,y,z),(0,y,z+.015),
                      (w*.955,y,z),(w,y,z-.10),(w,y,max(under+.01,.38)),
                      (w*.97,y,under)])
    n=9
    faces=[tuple(range(n-1,-1,-1)),tuple((len(ys)-1)*n+j for j in range(n))]
    for i in range(len(ys)-1):
        faces.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)])
    h.mesh('Hull',verts,faces,paint)
    verts=[]
    for y,z,w in ROOF:
        verts.extend([(-.748,y,.925),(-w,y,z),(0,y,z+.020),(w,y,z),(.748,y,.925)])
    faces=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('CabinClosedRoof',verts,faces,paint)
    dark,hub=[bpy.data.materials[P+s] for s in ['Rubber','Hub']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,y in [('F',FA),('R',RA)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.745,y,.270,.270,.155,[dark,hub])
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.925)/(top-.925)
    return (sg*(.748*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,normal in [('Windscreen',-.80,-.425,(0,-.65,.76)),
                               ('RearScreen',.86,1.65,(0,.36,.93))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        normal=Vector(normal).normalized()
        v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                v.append(tuple(Vector((x,y,z+.02*(1-abs(x)/w)))+normal*.015))
        k=len(v)
        v += [tuple(Vector(p)-normal*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f += [q,tuple(a+k for a in reversed(q))]
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,points in [
            ('DoorGlass',[(-.775,.965),(-.36,1.293),(-.23,1.312),(.32,1.312),(.35,.965)]),
            ('QuarterGlass',[(.455,.965),(.425,1.312),(.60,1.312),(.74,1.295),(1.50,.985),(1.48,.965)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in points],glass,(sg,0,.22))
    save()

def details():
    configure()
    paint,dark,chrome,lamp,red,amber,plate=[bpy.data.materials[P+s] for s in
                   ['Paint','Rubber','Chrome','Lamp','Tail','Amber','Plate']]
    h.box('Grille',(0,-1.854,.679),(1.415,.035,.245),dark)
    for i in range(6):
        h.box('GrilleSlat_%d'%i,(0,-1.875,.582+i*.038),(.84,.012,.009),chrome)
    h.box('GrilleBadge',(0,-1.886,.690),(.039,.012,.092),chrome)
    for tag,sg in [('L',1),('R',-1)]:
        # Round lamps lie inside the nose envelope, not above the bonnet.
        pts=[(sg*.560+.110*math.cos(i*math.tau/20),-1.858,
              .695+.110*math.sin(i*math.tau/20)) for i in range(20)]
        h.panel('Headlamp_'+tag,pts,lamp,(0,-1,0),.020,.045)
        h.box('SideIndicator_'+tag,(sg*.775,-1.60,.745),(.025,.105,.043),amber)
        h.tube('RubbingStrip_'+tag,[(sg*.786,y,.480) for y in [-1.70,-.74,.35,.88,1.66]],.010,dark)
        h.box('Handle_'+tag,(sg*.790,.235,.850),(.021,.115,.034),chrome)
        h.tube('DoorSeam_'+tag,[(sg*.755,.405,.933),(sg*.792,.405,.61),
                               (sg*.769,.405,.240)],.0025,dark)
        # Compact rear panels remain on the planar tail face, inside the corners.
        h.box('Taillamp_'+tag,(sg*.550,1.852,.730),(.300,.035,.180),red)
        h.box('RearIndicator_'+tag,(sg*.550,1.875,.680),(.285,.014,.064),amber)
        h.box('ReverseLamp_'+tag,(sg*.444,1.876,.771),(.060,.016,.074),lamp)
        h.box('BumperIndicator_'+tag,(sg*.55,-1.903,.474),(.155,.014,.060),amber)
    for end,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+end,(0,sg*1.859,.480),(1.55,.09,.120),dark)
        h.box('BumperChrome_'+end,(0,sg*1.902,.524),(1.43,.004,.014),chrome)
        h.box('Plate_'+end,(0,sg*1.904,.452),(.330,.012,.090),plate)
    # Retain measured wheelbase and exact overall length including bumpers.
    save()

def capture(stem,direction,scale=4.7,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)

def export():
    configure()
    h.export()

def bounds(path):
    configure()
    h.bounds(path)

def resolve_detail_intersections():
    """Initial review: keep grille bars off lamps and plates off bumper faces."""
    for i in range(6):
        ob=bpy.data.objects[P+'_GrilleSlat_%d'%i]
        for v in ob.data.vertices:
            v.co.x=math.copysign(.42,v.co.x)
    for end,sg in [('F',-1),('R',1)]:
        for stem in ['Bumper_', 'BumperChrome_']:
            ob=bpy.data.objects[P+'_'+stem+end]
            for v in ob.data.vertices:
                v.co.y-=sg*.006
    save()
