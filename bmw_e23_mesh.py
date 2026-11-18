"""E23 pre-facelift European saloon, independent photo-derived shell, metres."""
import bpy
import os
import math
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

P='BMW7E23'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','bmw-e23.blend')
REF=os.path.join(ROOT,'citycars','references','bmw-e23')
# Image 1 is oblique, not orthographic. Axles/roof stations are perspective
# estimates calibrated to the supplied European dimensions, not US bumper length.
BODY=[(-2.365,.810,.870),(-2.23,.862,.900),(-1.65,.895,.943),
      (-1.43,.900,.958),(-.91,.900,.985),(0,.900,.990),
      (1.365,.895,1.000),(1.60,.885,.997),(2.20,.852,.953),
      (2.365,.820,.910)]
ROOF=[(-.940,.991,.825),(-.75,1.130,.794),(-.44,1.365,.745),
      (-.30,1.402,.730),(0,1.410,.730),(.68,1.407,.732),
      (.92,1.390,.743),(1.10,1.280,.770),(1.44,1.018,.824)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def loft(name,rows,mat):
    n=len(rows[0])
    v=[p for row in rows for p in row]
    f=[tuple(range(n-1,-1,-1)),tuple((len(rows)-1)*n+j for j in range(n))]
    for i in range(len(rows)-1):
        f.extend([(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for j in range(n)])
    return h.mesh(name,v,f,mat)

def build_shell():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(i for i in vals if i=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral unassigned paint placeholder; colourways belong to Stage B.
    for name,rgb in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),
                     ('Rubber',(.018,.018,.018)),('Chrome',(.65,.65,.65)),
                     ('Hub',(.46,.46,.46)),('Lamp',(.9,.89,.82)),
                     ('Tail',(.64,.008,.012)),('Amber',(.95,.28,.008)),
                     ('Plate',(.85,.85,.80)),('RearPlate',(.85,.62,.015))]:
        cb.material(P+name,(*rgb,1),roughness=.7)
    paint=bpy.data.materials[P+'Paint']
    ys=sorted(set([r[0] for r in BODY]+[cy+.337*math.cos(i*math.pi/32)
                  for cy in (-1.430,1.365) for i in range(33)]))
    rows=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.235
        for cy in (-1.430,1.365):
            d=abs(y-cy)
            if d<.337:
                under=max(under,.318+math.sqrt(max(0,.337**2-d*d)))
        rows.append([(-w*.965,y,under),(-w,y,max(.42,under+.01)),
                     (-w,y,max(z-.11,under+.02)),(-w*.965,y,z-.008),
                     (-w*.55,y,z+.012),(0,y,z+.020),(w*.55,y,z+.012),
                     (w*.965,y,z-.008),(w,y,max(z-.11,under+.02)),
                     (w,y,max(.42,under+.01)),(w*.965,y,under)])
    loft('Hull',rows,paint)
    loft('Cabin',[[(-.825,y,.982),(-w,y,z),(0,y,z+.020),
                   (w,y,z),(.825,y,.982)] for y,z,w in ROOF],paint)
    save()

def side(y,z,sg):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=max(0,min(1,(z-.982)/(top-.982)))
    return (sg*(.825*(1-t)+w*t),y,z)

def glazing():
    configure()
    glass=bpy.data.materials[P+'Glass']
    for name,y0,y1,norm in [('Windscreen',-.890,-.425,(0,-.62,.78)),
                              ('RearScreen',.97,1.38,(0,.63,.77))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        normal=Vector(norm).normalized()
        front=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                front.append(tuple(Vector((x,y,z+.020*(1-abs(x)/w)))+normal*.015))
        k=len(front)
        verts=front+[tuple(Vector(p)-normal*.030) for p in front]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.84,1.025),(-.69,1.145),(-.40,1.350),(-.28,1.369),(.19,1.375),(.24,1.026)]),
            ('RearDoorGlass',[(.30,1.027),(.25,1.375),(.66,1.373),(.86,1.356),(1.01,1.260),(.99,1.028)]),
            ('QuarterGlass',[(1.045,1.028),(1.065,1.223),(1.245,1.083),(1.20,1.032)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.16))
    save()

def details():
    configure()
    paint,dark,chrome,hub,lamp,red,amber,white,yellow=[bpy.data.materials[P+n] for n in
        ['Paint','Rubber','Chrome','Hub','Lamp','Tail','Amber','Plate','RearPlate']]
    for tag,sg in [('L',1),('R',-1)]:
        for ax,y in [('F',-1.430),('R',1.365)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sg*.855,y,.318,.318,.195,[dark,hub])
        h.tube('RubbingStrip_'+tag,[(sg*(h.interp(BODY,y,1)+.002),y,.535) for y in [-1.05,0,1.0]],.020,dark)
        for j,y in enumerate([.09,.96]):
            h.box('Handle_%s_%s'%(tag,j),(sg*.902,y,.902),(.022,.145,.035),chrome)
        for j,y in enumerate([.27,1.12]):
            h.tube('DoorSeam_%s_%s'%(tag,j),[(sg*.901,y,.978),(sg*.904,y,.56),(sg*.87,y+.05,.25)],.0025,dark)
        h.box('MirrorStem_'+tag,(sg*.847,-.73,1.045),(.08,.095,.035),dark)
        h.box('Mirror_'+tag,(sg*.902,-.72,1.09),(.115,.17,.09),dark)
        h.box('GrilleField_'+tag,(sg*.475,-2.371,.752),(.615,.025,.235),dark)
        for j in range(5):
            h.box('GrilleSlat_%s_%s'%(tag,j),(sg*.475,-2.390,.665+j*.043),(.605,.012,.009),chrome)
        # Two round lamps on each side, larger outer lamp, as in image 4.
        for j,x,r in [(0,.665,.106),(1,.427,.089)]:
            pts=[(sg*(x+r*math.cos(i*math.tau/24)),-2.391,.752+r*math.sin(i*math.tau/24)) for i in range(24)]
            h.panel('Headlamp_%s_%s'%(tag,j),pts,lamp,(0,-1,0),.010,.040)
        h.box('FrontIndicator_'+tag,(sg*.795,-2.374,.742),(.09,.033,.202),amber)
        # Tall narrow, separate pre-facelift kidneys, not facelift wide openings.
        pts=[(sg*.025,-2.381,.868),(sg*.142,-2.381,.857),
             (sg*.150,-2.381,.645),(sg*.055,-2.381,.633)]
        h.panel('Kidney_'+tag,pts,dark,(0,-1,0))
        h.tube('KidneyChrome_'+tag,[(x,y-.02,z) for x,y,z in pts+[pts[0]]],.010,chrome)
        for j in range(4):
            x=sg*(.055+j*.022)
            h.tube('KidneySlat_%s_%s'%(tag,j),[(x,-2.403,.66),(x,-2.403,.845)],.0035,chrome)
        h.box('Taillamp_'+tag,(sg*.575,2.372,.770),(.455,.030,.183),red)
        h.box('RearIndicator_'+tag,(sg*.752,2.390,.770),(.100,.018,.174),amber)
        h.box('ReverseLamp_'+tag,(sg*.545,2.394,.781),(.095,.015,.090),white)
    for end,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+end,(0,sg*2.377,.552),(1.73,.106,.105),chrome)
        h.box('BumperRubber_'+end,(0,sg*2.398,.548),(1.75,.055,.060),dark)
        for tag,x in [('L',.858),('R',-.858)]:
            h.box('BumperReturn_%s_%s'%(end,tag),(x,sg*2.24,.550),(.075,.30,.095),dark)
        h.box('Plate_'+end,(0,sg*(2.414 if sg<0 else 2.392),.451 if sg<0 else .758),
              (.40,.022,.095),white if sg<0 else yellow)
    h.box('LowerIntake',(0,-2.374,.386),(.95,.028,.065),dark)
    save()

def export():
    configure()
    h.export()

def capture(stem,direction,scale=5.7,perspective=False):
    configure()
    h.capture(stem,direction,scale,perspective)
    if perspective:
        cam=bpy.context.scene.camera
        target=Vector((0,0,.70))
        cam.location=target+(cam.location-target)*1.45
        bpy.ops.render.render(write_still=True)

def bounds(path):
    configure()
    h.bounds(path)
