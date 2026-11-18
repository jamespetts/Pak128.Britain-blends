"""N13 five-door hatch, new shell measured from local photographs 1--3.

Calibration supplied by commissioning session: English Wikipedia N13 box,
4.150 x 1.670 x 1.395 m, wheelbase 2.430 m. Oblique photographs do not permit
precise orthographic ratios. Image 4 is the three-door, used for nose only.
"""
import bpy
import bmesh
import math
import os
import json
from mathutils import Vector
import car_builder as cb
import rover_400_hhr_mesh as h

ROOT = os.path.dirname(__file__)
P = 'NissanSunnyN13'
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'nissan-sunny-n13.blend')
REF = os.path.join(ROOT, 'citycars', 'references', 'nissan-sunny-n13')
BODY = [(-2.045,.735,.790),(-1.96,.790,.820),(-1.65,.825,.850),
        (-1.22,.835,.875),(-.95,.835,.905),(0,.835,.920),
        (1.21,.830,.935),(1.75,.810,.930),(2.035,.760,.900)]
ROOF = [(-.970,.915,.785),(-.70,1.150,.746),(-.440,1.355,.700),
        (-.270,1.380,.697),(.65,1.380,.697),(.960,1.355,.705),
        (1.20,1.240,.732),(1.60,1.040,.770),(1.91,.925,.780)]

def configure():
    h.P=P
    h.MASTER=MASTER
    h.REF=REF

def save():
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=MASTER)

def build():
    configure()
    scene=bpy.data.scenes.get(P+'StageA') or bpy.data.scenes.new(P+'StageA')
    bpy.context.window.scene=scene
    if len(scene.objects):
        raise RuntimeError('Refusing to overwrite existing N13 scene')
    vals=[i.identifier for i in scene.unit_settings.bl_rna.properties['system'].enum_items]
    scene.unit_settings.system=next(v for v in vals if v=='METRIC')
    scene.unit_settings.scale_length=1
    # Neutral review value, not a chosen production colourway.
    paint=cb.material(P+'Paint',(.5,.5,.5,1))
    for name,rgb in [('Glass',(0,0,0)),('Rubber',(.035,.035,.035)),
                     ('Hub',(.55,.55,.55)),('Lamp',(.85,.85,.80)),
                     ('Tail',(.65,.015,.02)),('Amber',(.9,.25,.015)),
                     ('Plate',(.85,.85,.8)),('RearPlate',(.85,.63,.02))]:
        cb.material(P+name,tuple(rgb)+(1,),roughness=.75)
    ys=sorted(set([r[0] for r in BODY]+[cy+.303*math.cos(i*math.pi/24)
                  for cy in (-1.220,1.210) for i in range(25)]))
    verts=[]
    for y in ys:
        w,z=h.interp(BODY,y,1),h.interp(BODY,y,2)
        under=.205
        for cy in (-1.220,1.210):
            d=abs(y-cy)
            if d<.303:
                under=max(under,.282+math.sqrt(max(0,.303**2-d*d)))
        verts.extend([(-w*.97,y,under),(-w,y,max(.36,under+.01)),
                      (-w*.99,y,max(z-.10,under+.02)),(-w*.945,y,z),
                      (0,y,z+.018),(w*.945,y,z),
                      (w*.99,y,max(z-.10,under+.02)),
                      (w,y,max(.36,under+.01)),(w*.97,y,under)])
    faces=[tuple(range(8,-1,-1)),tuple((len(ys)-1)*9+j for j in range(9))]
    for i in range(len(ys)-1):
        faces.extend([(i*9+j,(i+1)*9+j,(i+1)*9+(j+1)%9,i*9+(j+1)%9)
                      for j in range(9)])
    h.mesh('Hull',verts,faces,paint)
    verts=[]
    for y,z,w in ROOF:
        verts.extend([(-.785,y,.905),(-w,y,z),(0,y,z+.015),
                      (w,y,z),(.785,y,.905)])
    faces=[tuple(range(4,-1,-1)),tuple((len(ROOF)-1)*5+j for j in range(5))]
    for i in range(len(ROOF)-1):
        faces.extend([(i*5+j,(i+1)*5+j,(i+1)*5+(j+1)%5,i*5+(j+1)%5)
                      for j in range(5)])
    h.mesh('CabinClosedRoof',verts,faces,paint)
    save()

def side(y,z,sign):
    top,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
    t=(z-.905)/(top-.905)
    return (sign*(.785*(1-t)+w*t),y,z)

def details():
    configure()
    paint,glass,dark,hub,lamp,red,amber,white,yellow=[
        bpy.data.materials[P+n] for n in
        ['Paint','Glass','Rubber','Hub','Lamp','Tail','Amber','Plate','RearPlate']]
    for tag,sign in [('L',1),('R',-1)]:
        for ax,cy in [('F',-1.220),('R',1.210)]:
            cb.build_wheel(P+'_Wheel_'+ax+tag,sign*.790,cy,.282,.282,.165,[dark,hub])
    for name,y0,y1,normal in [('Windscreen',-.925,-.465,(0,-.65,.76)),
                             ('RearScreen',1.015,1.795,(0,.48,.88))]:
        rows=[y0]+[r[0] for r in ROOF if y0<r[0]<y1]+[y1]
        n=Vector(normal).normalized()
        verts=[]
        for y in rows:
            z,w=h.interp(ROOF,y,1),h.interp(ROOF,y,2)
            for x in [-w+.045,0,w-.045]:
                verts.append(tuple(Vector((x,y,z+.015*(1-abs(x)/w)))+n*.015))
        k=len(verts)
        verts += [tuple(Vector(p)-n*.030) for p in verts]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(2):
                q=(i*3+j,i*3+j+1,(i+1)*3+j+1,(i+1)*3+j)
                faces.extend([q,tuple(a+k for a in reversed(q))])
        rim=[0,1,2]+[i*3+2 for i in range(1,len(rows))]+[
            (len(rows)-1)*3+1,(len(rows)-1)*3]+[i*3 for i in range(len(rows)-2,0,-1)]
        faces.extend([(a,b,b+k,a+k) for a,b in zip(rim,rim[1:]+rim[:1])])
        h.mesh(name,verts,faces,glass)
    for tag,sg in [('L',1),('R',-1)]:
        for name,yz in [
            ('FrontDoorGlass',[(-.88,.950),(-.65,1.145),(-.405,1.327),
                               (.035,1.345),(.070,.950)]),
            ('RearDoorGlass',[(.145,.950),(.110,1.345),(.65,1.345),
                              (.87,1.325),(.89,.950)]),
            ('RearQuarterGlass',[(.940,.950),(.920,1.310),(1.025,1.285),
                                 (1.255,.975),(1.255,.950)])]:
            h.panel(name+'_'+tag,[side(y,z,sg) for y,z in yz],glass,(sg,0,.20))
        for i,y in enumerate([.0,.99]):
            h.box('Handle_'+tag+'_'+str(i),(sg*.820,y,.847),(.034,.145,.043),dark)
        for i,y in enumerate([.115,1.32]):
            h.tube('DoorSeam_'+tag+'_'+str(i),[(sg*.826,y,.910),
                   (sg*.835,y,.63),(sg*.815,y-.08,.235)],.003,dark)
        h.tube('RubbingStrip_'+tag,[(sg*.830,y,.510) for y in [-.85,.1,.82]],.017,dark)
        h.box('Mirror_'+tag,(sg*.862,-.745,1.035),(.160,.180,.120),dark)
        h.box('MirrorMount_'+tag,(sg*.790,-.735,1.005),(.100,.120,.075),dark)
        h.box('Headlamp_'+tag,(sg*.535,-2.042,.730),(.360,.035,.150),lamp)
        h.box('FrontIndicator_'+tag,(sg*.704,-2.035,.730),(.090,.040,.150),amber)
        h.box('SideIndicator_'+tag,(sg*.829,-.96,.785),(.020,.050,.045),amber)
        # Rear lamps stay on flat rear face, entirely inside its corner envelope.
        h.box('Taillamp_'+tag,(sg*.568,2.035,.720),(.365,.030,.230),red)
        h.box('RearIndicator_'+tag,(sg*.625,2.054,.790),(.245,.018,.070),amber)
        h.box('ReverseLamp_'+tag,(sg*.450,2.055,.790),(.095,.020,.070),lamp)
        h.box('HatchHandle_'+tag,(sg*.300,2.053,.735),(.090,.034,.130),dark)
    # Two pairs of horizontal grille openings, separated by a painted centre bar.
    h.box('GrilleBacking',(0,-2.047,.730),(.690,.028,.145),dark)
    h.box('GrilleHorizontal',(0,-2.065,.730),(.700,.016,.024),paint)
    h.box('GrilleCentre',(0,-2.066,.730),(.060,.018,.145),paint)
    for tag,sg in [('F',-1),('R',1)]:
        h.box('Bumper_'+tag,(0,sg*1.991,.435),(1.600,.150,.260),dark)
        h.box('Plate_'+tag,(0,sg*2.072,.420 if sg<0 else .715),
              (.390,.006,.105),white if sg<0 else yellow)
    h.tube('RearWiper',[(.12,1.79,.992),(.18,1.38,1.165)],.009,dark)
    fit_surface_details()

def export():
    configure()
    h.export()

def fit_surface_details():
    """Fit front lighting to the tapered nose; keep rear door edge off tyre."""
    configure()
    hull=bpy.data.objects[P+'_Hull']
    dark=bpy.data.materials[P+'Rubber']
    for tag,sg in [('L',1),('R',-1)]:
        for stem,mid,cx,width,mat in [
            ('Headlamp',-2.042,.505,.300,bpy.data.materials[P+'Lamp']),
            ('FrontIndicator',-2.035,.722,.124,bpy.data.materials[P+'Amber'])]:
            ob=bpy.data.objects[P+'_'+stem+'_'+tag]
            bpy.data.objects.remove(ob,do_unlink=True)
            ob=h.box(stem+'_'+tag,(sg*cx,mid,.730),(width,.035,.150),mat)
            bm=bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.triangulate(bm,faces=list(bm.faces))
            bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
            bm.to_mesh(ob.data)
            bm.free()
            for v in ob.data.vertices:
                hit,loc,normal,index=hull.ray_cast(
                    Vector((v.co.x,-4,v.co.z)),Vector((0,1,0)))
                if not hit:
                    raise RuntimeError('Nose lamp outside shell: '+ob.name)
                v.co.y=loc.y+(v.co.y-mid)
            bm=bmesh.new()
            bm.from_mesh(ob.data)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(ob.data)
            bm.free()
        old=bpy.data.objects[P+'_DoorSeam_'+tag+'_1']
        bpy.data.objects.remove(old,do_unlink=True)
        h.tube('DoorSeam_'+tag+'_1',[(sg*.825,1.32,.910),
               (sg*.831,1.19,.680),(sg*.831,.94,.565),
               (sg*.815,.88,.235)],.003,dark)
    save()

def capture(stem,direction,scale=5.1,perspective=True):
    configure()
    h.capture(stem,direction,scale,perspective)

def bounds(path):
    configure()
    h.bounds(path)
