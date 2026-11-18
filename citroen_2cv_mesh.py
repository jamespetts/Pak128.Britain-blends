"""Photograph-referenced 1960s/70s six-light Citroen 2CV. Blender 4.5, metres."""
import os

_helpers = os.path.join(os.path.dirname(__file__), "ford_model_y_build.py")
with open(_helpers, encoding="utf-8") as _f:
    _source = _f.read().replace("FordModelY", "Citroen2CV").replace("ford-model-y", "citroen-2cv")
exec(compile(_source, _helpers, "exec"), dict(globals(), __name__="helpers"), _ns := {})
# Keep helper functions in their original shared global namespace.
_g = _ns["Parts"].make.__globals__
_g.update(_ns)
Parts = _ns["Parts"]
material = _ns["material"]
invoke = _ns["invoke"]
finish_normals = _ns["finish_normals"]
save_and_export = _ns["save_and_export"]
bpy = _g["bpy"]
math = _g["math"]
PREFIX = "Citroen2CV"


def build_shell():
    invoke(bpy.ops.object.select_all, action="SELECT")
    bpy.ops.object.delete(use_global=False)
    paint = material("Paint", (.45,.46,.47), .1)
    black = material("Black", (.025,.029,.032))
    cloth = material("Canvas", (.045,.049,.052))
    glass = material("Glass", (.15,.26,.32), .15)
    tyre = material("Tyre", (.018,.021,.024))
    chrome = material("Chrome", (.63,.66,.67), .65)
    rim = material("WheelGrey", (.52,.53,.50), .15)
    lamp = material("Headlamp", (.87,.86,.72), .1)
    red = material("TailRed", (.58,.018,.012))
    p = Parts()
    p.box((0,0,.30),(1.15,3.48,.13),1)
    # Narrow, crowned bonnet descending to the nose; broad, tall cabin.
    rings = []
    for y,w,h in [(-1.82,.35,.78),(-1.68,.41,.88),(-1.40,.47,.98),
                  (-1.03,.53,1.055),(-.60,.60,1.09)]:
        rings.append([(-w,y,.37),(-w,y,h-.10),(-w*.78,y,h-.025),
                      (0,y,h),(w*.78,y,h-.025),(w,y,h-.10),(w,y,.37)])
    p.loft(rings)
    rings = []
    for y,w,h,b in [(-.60,.60,1.09,.32),(.3,.61,1.07,.30),
                    (1.14,.61,1.04,.32),(1.51,.57,.97,.34),
                    (1.76,.49,.83,.37),(1.84,.40,.61,.40)]:
        rings.append([(-w*.93,y,b),(-w,y,b+.09),(-w,y,h),
                      (w,y,h),(w,y,b+.09),(w*.93,y,b)])
    p.loft(rings)
    # Cabin side panels lie on x=.61-(z-1.04)*.18.
    def sx(z):
        return .61-(z-1.04)*.18
    profile = [(-.60,1.04),(-.29,1.51),(-.08,1.57),(.35,1.59),
               (.86,1.55),(1.20,1.43),(1.48,1.19),(1.55,1.04)]
    for side in (-1,1):
        p.face([(side*sx(z),y,z) for y,z in profile])
    p.face([(-.61,-.60,1.04),(.61,-.60,1.04),
            (sx(1.51),-.29,1.51),(-sx(1.51),-.29,1.51)])
    roof = []
    for y,z in profile[1:]:
        roof.append([(-sx(z),y,z),(-.44,y,z+.007),(0,y,z+.01),
                     (.44,y,z+.007),(sx(z),y,z)])
    # Stop canvas at the boot, preserving the characteristic curved rear.
    for a,b in zip(roof,roof[1:]):
        for i in range(4):
            p.face([a[i],a[i+1],b[i+1],b[i]],2 if i in (1,2) else 0)
    # Separate wings with actual openings around the front wheels.
    for side in (-1,1):
        arches=[]
        for i in range(17):
            a=math.radians(-108+i*13.5)
            arches.append([(side*x,-1.18+r*math.sin(a),.32+r*math.cos(a))
                           for x,r in [(.43,.39),(.52,.49),(.65,.51),(.74,.44),
                                       (.74,.365),(.65,.405),(.52,.40),(.43,.355)]])
        p.loft(arches)
        # Rear wing is a rounded skirt, covering the upper half of the tyre.
        rear=[]
        for y,w,h in [(.68,.62,.55),(.80,.69,.73),(1.06,.74,.83),
                      (1.33,.74,.81),(1.58,.69,.66),(1.71,.60,.44)]:
            rear.append([(side*.49,y,.32),(side*w,y,.34),(side*w,y,h-.10),
                         (side*(w-.05),y,h),(side*.49,y,h)])
        p.loft(rear)
        # Door seams and external hinges remain attached to the shell.
        for y in (.27,1.03):
            p.box((side*.613,y,.68),(.009,.014,.69),1)
        for y in (-.52,.31):
            for z in (.54,.94):
                p.box((side*.623,y,z),(.027,.058,.042),3)
        for y in (.19,.95):
            p.box((side*.624,y,1.015),(.028,.11,.022),3)
    body=p.make("Body",[paint,black,cloth,chrome])
    for side in (-1,1):
        for i,y in enumerate((-1.18,1.22)):
            w=Parts()
            w.cylinder((side*.64,y,.32),.32,.18,mat=0,count=20)
            w.cylinder((side*.733,y,.32),.222,.012,mat=1,count=20)
            w.cylinder((side*.74,y,.32),.09,.002,mat=2,count=16)
            w.make("Wheel"+("L" if side<0 else "R")+str(i),[tyre,rim,chrome])
    p=Parts()
    for end in (-1,1):
        sections=[]
        for x in (-.67,-.49,-.23,0,.23,.49,.67):
            y=end*(1.90-.075*(abs(x)/.67)**2)
            sections.append([(x,y-.03,.33),(x,y+.03,.33),
                             (x,y+.03,.40),(x,y-.03,.40)])
        p.loft(sections)
        for x in (-.43,.43):
            p.box((x,end*1.88,.43),(.055,.075,.25))
    p.make("Bumpers",[chrome])
    p=Parts()
    for side in (-1,1):
        p.cylinder((side*.57,-1.50,.89),.115,.16,axis=1,mat=0,count=16)
        p.cylinder((side*.57,-1.586,.89),.095,.014,axis=1,mat=1,count=16)
        p.box((side*.57,-1.46,.77),(.045,.055,.12),2)
    p.make("Headlamps",[paint,lamp,chrome])
    p=Parts()
    for side in (-1,1):
        p.box((side*.40,1.784,.69),(.085,.036,.11),0)
        p.box((side*.40,1.805,.69),(.065,.012,.085),1)
    p.make("TailLamps",[black,red])
    p=Parts()
    outline=[(-.28,.74),(-.31,.69),(-.27,.44),(-.20,.40),
             (.20,.40),(.27,.44),(.31,.69),(.28,.74)]
    p.face([(x,-1.833,z) for x,z in outline],0)
    p.face([(x*.91,-1.840,.57+(z-.57)*.87) for x,z in outline],1)
    for x in (-.245,-.196,-.147,-.098,-.049,0,.049,.098,.147,.196,.245):
        p.box((x,-1.849,.575),(.014,.013,.278),0)
    # Two chevrons on the central grille.
    for z in (.60,.65):
        p.face([(-.067,-1.86,z), (0,-1.86,z+.032),(.067,-1.86,z),
                (.058,-1.86,z-.011),(0,-1.86,z+.017),(-.058,-1.86,z-.011)],0)
    p.make("Grille",[chrome,black])
    p=Parts()
    p.box((0,-1.867,.32),(.36,.02,.11))
    p.box((0,1.85,.52),(.34,.02,.11))
    p.make("Plates",[black])
    sc=bpy.context.scene
    sc.unit_settings.system=next(i.identifier for i in sc.unit_settings.bl_rna.properties["system"].enum_items if i.identifier=="METRIC")
    sc.unit_settings.scale_length=1
    bpy.context.view_layer.objects.active=body
    invoke(bpy.ops.object.select_all,action="SELECT")
    finish_normals()
    print("SHELL",len(sc.objects),"objects")


def build_glazing():
    g=Parts()
    # Exact exterior planes, then 0.015 m outward displacement.
    def front(u,t):
        return (u*(.61-.0846*t),-.60+.31*t,1.04+.47*t)
    g.panel([front(-.89,.13),front(.89,.13),front(.89,.93),
             front(-.89,.93)],(0,-1,.3))
    def sx(z):
        return .61-(z-1.04)*.18
    for side in (-1,1):
        for yz in [[(-.52,1.09),(.23,1.09),(.23,1.515),(-.06,1.50),(-.25,1.44)],
                   [(.31,1.09),(.99,1.09),(.99,1.43),(.84,1.49),(.31,1.52)],
                   [(1.07,1.09),(1.42,1.09),(1.34,1.26),(1.20,1.39),(1.07,1.44)]]:
            g.panel([(side*sx(z),y,z) for y,z in yz],(side,0,.18))
    # Rear pane sits on the rear slope between y1.20/z1.43 and y1.48/z1.19.
    def rear(u,t):
        z=1.43-.24*t
        return (u*sx(z),1.20+.28*t,z)
    g.panel([rear(-.70,.15),rear(.70,.15),rear(.70,.88),
             rear(-.70,.88)],(0,1,.5))
    g.make("Glazing",[bpy.data.materials[PREFIX+"Glass"]])
    print("GLAZING",len(g.f),"independent panes, outward offset 0.015 m")


if __name__=="__main__":
    build_shell()
