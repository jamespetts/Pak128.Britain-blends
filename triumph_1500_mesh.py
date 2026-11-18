"""Triumph 1500 FWD 1970-73. Independent photo-derived shell.

References: citycars/references/triumph-1500/triumph-1500-{2,3,4}.jpg.
Profile dimension-calibrated: no side photograph supplied.
Calibration supplied from English Wikipedia Triumph 1500 specifications:
4.115 x 1.575 x 1.372 m; wheelbase 2.464 m.
Neutral paint is a review placeholder, not a selected historical colourway.
"""
import bpy
import math
import os
import car_builder as cb
import rover_400_hhr_mesh as h

P='Triumph1500'
ROOT=os.path.dirname(__file__)
MASTER=os.path.join(ROOT,'citycars','4.5','triumph-1500.blend')
REF=os.path.join(ROOT,'citycars','references','triumph-1500')
BODY=[(-2.015,.715,.820),(-1.94,.760,.865),(-1.65,.781,.900),
      (-1.255,.7875,.924),(-.84,.7875,.940),(.2,.7875,.949),
      (1.209,.783,.952),(1.68,.768,.940),(1.98,.738,.925),
      (2.015,.720,.890)]
ROOF=[(-.86,.943,.726),(-.64,1.190,.677),(-.46,1.326,.642),
      (-.29,1.347,.645),(.40,1.347,.645),(.65,1.326,.650),
      (.82,1.220,.676),(1.08,.956,.728)]

def configure():
    h.P=P; h.MASTER=MASTER; h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def side(y,z,sg):
    top=h.interp(ROOF,y,1); w=h.interp(ROOF,y,2)
    t=max(0,min(1,(z-.938)/max(.001,top-.938)))
    return (sg*(.735*(1-t)+w*t),y,z)

def build():
    configure()
    scene=bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    mats={}
    for n,rgb in [('Paint',(.55,.55,.55)),('Glass',(0,0,0)),
                  ('Rubber',(.018,.018,.018)),('Chrome',(.68,.68,.68)),
                  ('Lamp',(.92,.92,.86)),('Tail',(.65,.008,.012)),
                  ('Amber',(.92,.29,.015))]:
        mats[n]=cb.material(P+n,(*rgb,1))
    paint=mats['Paint']
    ys=sorted(set([r[0] for r in BODY]+[cy+.302*math.cos(i*math.pi/24)
              for cy in (-1.255,1.209) for i in range(25)]))
    v=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.215
        for cy in (-1.255,1.209):
            d=abs(y-cy)
            if d<.302:
                under=max(under,.282+math.sqrt(max(0,.302**2-d*d)))
        v.extend([(-w*.97,y,under),(-w,y,max(under+.012,.36)),
                  (-w,y,max(under+.02,z-.11)),(-w*.95,y,z-.012),
                  (-w*.55,y,z+.012),(0,y,z+.020),(w*.55,y,z+.012),
                  (w*.95,y,z-.012),(w,y,max(under+.02,z-.11)),
                  (w,y,max(under+.012,.36)),(w*.97,y,under)])
    f=[tuple(range(10,-1,-1)),tuple((len(ys)-1)*11+j for j in range(11))]
    for i in range(len(ys)-1):
        f.extend([(i*11+j,(i+1)*11+j,(i+1)*11+(j+1)%11,i*11+(j+1)%11) for j in range(11)])
    h.mesh('Hull',v,f,paint)
    v=[]
    for y,z,w in ROOF:
        v.extend([(-.735,y,.932),(-w,y,z),(0,y,z+.025),(w,y,z),(.735,y,.932)])
    f=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        f.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5) for j in range(5)])
    h.mesh('CabinClosedRoof',v,f,paint)
    for tag,cy,sg in [('FL',-1.255,1),('FR',-1.255,-1),('RL',1.209,1),('RR',1.209,-1)]:
        cb.build_wheel(P+'_Wheel_'+tag,sg*.7425,cy,.282,.282,.155,
                       [mats['Rubber'],mats['Chrome']])
    save()

def details():
    configure()
    paint,glass,dark,chrome,lamp,red,amber=[bpy.data.materials[P+n] for n in
        ['Paint','Glass','Rubber','Chrome','Lamp','Tail','Amber']]
    # Screens sampled on their actual crowned supporting surface.
    for name,y0,y1,normal in [('Windscreen',-.817,-.485,(0,-.82,.57)),
                             ('RearScreen',.696,1.035,(0,.82,.57))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        from mathutils import Vector
        n=Vector(normal).normalized(); v=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.035,0,w-.035]:
                v.append(tuple(Vector((x,y,z+.025*(1-abs(x)/w)))+n*.015))
        k=len(v);v += [tuple(Vector(p)-n*.030) for p in v]
        f=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                f.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[(len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        f.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,v,f,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('VentGlass',[(-.79,.974),(-.635,1.15),(-.60,.974)]),
            ('FrontDoorGlass',[(-.56,.974),(-.59,1.215),(-.438,1.295),(-.04,1.31),(-.04,.974)]),
            ('RearDoorGlass',[(.025,.974),(.025,1.31),(.39,1.31),(.58,1.285),(.73,1.17),(.76,.974)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.20))
        for j,(a,b) in enumerate([(-1.92,-1.55),(-.955,.909),(1.509,1.90)]):
            h.tube('ChromeSideStrip_'+tag+str(j),[(sg*(h.interp(BODY,y,1)+.003),y,.405)
                                    for y in [a,(a+b)/2,b]],.009,chrome)
        for j,y in enumerate([-.14,.66]):
            h.box('Handle_'+tag+str(j),(sg*.785,y,.906),(.025,.14,.025),chrome)
        for j,y in enumerate([-.84,0,.91]):
            h.tube('DoorSeam_'+tag+str(j),[(sg*.789,y,.923),(sg*.790,y,.68),(sg*.780,y,.44)],.0025,dark)
        # Lamps remain within the flat rear face, not around its corners.
        h.box('Taillamp_'+tag,(sg*.51,2.018,.713),(.375,.030,.123),red)
        h.box('ReverseLamp_'+tag,(sg*.365,2.036,.713),(.080,.012,.112),lamp)
        h.box('RearIndicator_'+tag,(sg*.58,2.036,.713),(.105,.012,.112),amber)
        h.box('Grille_'+tag,(sg*.268,-2.023,.719),(.445,.040,.185),dark)
        for j in range(4):
            h.box('GrilleBar_'+tag+str(j),(sg*.268,-2.047,.657+j*.041),(.438,.012,.009),chrome)
        for j,x in enumerate([.541,.702]):
            # Round lamps, axis Y, with a chrome surround.
            for stem,r,mat,y in [('LampRim',.091,chrome,-2.022),('Headlamp',.077,lamp,-2.041)]:
                pts=[(sg*x+r*math.cos(a*math.tau/20),y,.735+r*math.sin(a*math.tau/20)) for a in range(20)]
                h.panel(stem+'_'+tag+str(j),pts,mat,(0,-1,0),.008,.035)
        h.box('FrontIndicator_'+tag,(sg*.587,-2.02,.477),(.175,.025,.065),amber)
        h.tube('MirrorStem_'+tag,[(sg*.60,-1.05,.952),(sg*.65,-1.09,1.085)],.010,chrome)
        h.box('Mirror_'+tag,(sg*.65,-1.09,1.10),(.105,.045,.060),chrome)
    for end,sg in [('F',-1),('R',1)]:
        h.tube('Bumper_'+end,[(-.760,sg*1.80,.553),(-.754,sg*1.96,.553),
                    (-.68,sg*2.03,.553),(.68,sg*2.03,.553),
                    (.754,sg*1.96,.553),(.760,sg*1.80,.553)],.0275,chrome)
        h.box('Plate_'+end,(0,sg*2.027,.455 if sg<0 else .716),(.38,.023,.095),dark)
        for tag,x in [('L',.43),('R',-.43)]:
            h.box('Overrider_'+end+tag,(x,sg*2.033,.51),(.050,.040,.16),chrome)
    # All exterior extremities fit the supplied 4.115 m length.
    objects=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ends={sg:max(sg*v.co.y for o in objects for v in o.data.vertices) for sg in [-1,1]}
    for ob in objects:
        for v in ob.data.vertices:
            sg=-1 if v.co.y<0 else 1
            if abs(v.co.y)>1.75:
                v.co.y=sg*(1.75+(abs(v.co.y)-1.75)*(.3075)/(ends[sg]-1.75))
    save()

def export():
    configure(); h.export()

def capture(stem,direction,scale=4.9,perspective=False):
    configure();h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure();h.bounds(path)
