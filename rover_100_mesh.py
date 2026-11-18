"""Independent Rover 100 scene copied from the Rover Metro metres master."""
import bpy
import os
import json

ROOT = os.path.dirname(__file__)
MASTER = os.path.join(ROOT, 'citycars', '4.5', 'rover-100.blend')
COLOURS = [['FlameRed', [.52,.09,.09]], ['TahitiBlue', [.05,.13,.32]],
           ['WhiteDiamond', [.88,.88,.86]], ['SilverLeaf', [.55,.56,.57]]]


def build(cb):
    source = bpy.data.scenes['Rover Metro Stage A']
    existing = bpy.data.scenes.get('Rover 100 Stage A')
    if existing:
        for ob in list(existing.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.scenes.remove(existing)
    scene = bpy.data.scenes.new('Rover 100 Stage A')
    scene.unit_settings.system = source.unit_settings.system
    scene.unit_settings.scale_length = 1
    bpy.context.window.scene = scene
    materials = {}
    records = []
    for src in source.objects:
        if src.type != 'MESH':
            continue
        suffix = src.name.split('_', 1)[1]
        if suffix.startswith(('Headlamp', 'Indicator', 'Badge')):
            continue
        before = cb.world_bbox(src)
        ob = src.copy()
        ob.data = src.data.copy()
        ob.name = 'Rover100_' + suffix
        scene.collection.objects.link(ob)
        if suffix == 'Intake':
            for v in ob.data.vertices:
                v.co.z -= .19
                v.co.x *= 1.22
        for i, mat in enumerate(src.data.materials):
            if mat.name not in materials:
                m = mat.copy()
                m.name = mat.name.replace('RoverMetro', 'Rover100', 1)
                materials[mat.name] = m
            ob.data.materials[i] = materials[mat.name]
        records.append(dict(source=src.name, copy=ob.name,
                            source_bounds=before, copy_bounds=cb.world_bbox(ob)))
    bumper = materials['RoverMetroBumper']
    bumper.diffuse_color = (.075,.080,.083,1)
    next(n for n in bumper.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.075,.080,.083,1)
    lamp = materials.get('RoverMetroLamp') or cb.material('Rover100Lamp', (.78,.81,.79,1))
    dark = materials['RoverMetroIntake']
    badge = cb.material('Rover100Badge', (.40,.39,.33,1))

    def panel(name, outline, mat, offset=0):
        front = [(x,-1.692+.065*(abs(x)/.7825)**3+offset,z) for x,z in outline]
        back = [(x,y+.035,z) for x,y,z in front]
        n = len(front)
        faces = [tuple(range(n)), tuple(range(2*n-1,n-1,-1))]
        faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        return cb.add_mesh('Rover100_'+name,front+back,faces,[mat],[0]*len(faces))

    # Rounded trapezoidal headlamps: low inner corner, convex upper outline.
    for sign, tag in ((1,'L'),(-1,'R')):
        outline = [(.399,.674),(.695,.674),(.721,.692),(.711,.762),
                   (.692,.820),(.662,.847),(.596,.853),(.513,.840),
                   (.450,.812),(.414,.772)]
        panel('Headlamp_'+tag,[(sign*x,z) for x,z in outline],lamp,-.003)
    panel('Grille',[(-.350,.699),(.350,.699),(.374,.717),(.385,.771),
                   (.365,.787),(-.365,.787),(-.385,.771),(-.374,.717)],dark,-.007)
    # Paint-coloured central bridge dividing the grille, with Rover shield.
    panel('GrilleBridge',[(-.028,.699),(.028,.699),(.038,.787),(-.038,.787)],
          materials['RoverMetroPaint'],-.009)
    panel('Badge',[(-.023,.777),(.023,.777),(.019,.720),(0,.706),(-.019,.720)],
          badge,-.011)
    with open(os.path.join(ROOT,'../../ai/temp/rover-100-copy-bounds.json'),'w') as f:
        json.dump(records,f,indent=2)
    with open(os.path.join(ROOT,'citycars/rover-100-colours.json'),'w') as f:
        json.dump(COLOURS,f,indent=2)
    bpy.data.libraries.write(MASTER,{scene},fake_user=True)
    print('SAVED', MASTER, 'meshes',len(scene.objects))
    return scene
