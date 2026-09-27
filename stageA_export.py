# stageA_export.py — export model layers from a .blend to Collada interchange (.dae).
#
# Pipeline role: Stage A / modify-existing interchange step for the Pak128.Britain AI
# asset pipeline (see New/ai/graphics/blender-rendering.md, New/ai/graphics/ai-pipeline.md
# in the pakset repository). Reads a working-copy .blend and writes a .dae for editing in
# modern Blender; a later Stage B step re-imports the .dae into Blender 2.79 for rendering.
#
# Requirements: Blender 2.79 headless. Newer Blender versions use a different Collada
# exporter and different layer APIs; do not run this script under any other version.
#
# Usage (from any working directory; <out.dae> MUST be an absolute path):
#   blender.exe --background --python stageA_export.py -- <blend> <out.dae>
#       [--layers 1,6] [--no-fonts] [--keep-meta] [--apply-mirrors]
#
# Behaviour:
#   - Opens <blend> read-only and NEVER saves it. All changes below happen in memory only.
#   - --layers (default "1") selects the model layers to export (1-20). Exactly those scene
#     layers are enabled, because the 2.79 Collada exporter silently skips objects on
#     invisible layers even when selected.
#   - Layer 3 must contain the light rig (Sphere handle, sun, cameras); its presence is
#     validated and it is never exported.
#   - In-scope FONT objects are converted to mesh first (conversion requires the font's
#     layer to be visible); --no-fonts leaves them unconverted (and hence unexported).
#   - EMPTY objects are always skipped; META objects are skipped unless --keep-meta.
#     Cameras, lamps and all other non-mesh types are never exported.
#   - --apply-mirrors bakes MIRROR modifiers in memory before export (interchange drops
#     unapplied modifiers, which would arrive as half models).
#   - Material names that collide after space-to-underscore sanitisation (e.g. "Black
#     lining" vs "Black_lining") are renamed to collision-free names in memory; renames are
#     reported in the JSON summary.
#   - Relative <out.dae> paths are rejected (a relative render/export path once resolved
#     outside the project directory).
#
# Output: exactly one summary line on stdout. On success:
#     EXPORT_JSON {"blend": ..., "out": ..., ...}
# On failure:
#     EXPORT_FAIL <reason>
# with process exit code 1.
#
# Tracked in the blends repository (approved 2026-09-25) as pipeline tooling. Permanent
# home; do not copy it back to ai/temp/ scratch.

import bpy
import json
import os
import sys


def fail(reason):
    print("EXPORT_FAIL " + reason)
    sys.stdout.flush()
    sys.exit(1)


def parse_args(argv):
    """Return (blend, out, layers_csv, no_fonts, keep_meta, apply_mirrors)."""
    seps = [i for i, a in enumerate(argv) if a == "--"]
    if not seps:
        fail("missing -- separator before script arguments")
    args = argv[seps[-1] + 1:]
    if len(args) < 2:
        fail("usage: stageA_export.py -- <blend> <out.dae> [--layers 1,6] "
             "[--no-fonts] [--keep-meta] [--apply-mirrors]")
    blend, out = args[0], args[1]
    layers_csv, no_fonts, keep_meta, apply_mirrors = "1", False, False, False
    i = 2
    while i < len(args):
        a = args[i]
        if a == "--layers":
            i += 1
            if i >= len(args):
                fail("--layers needs a value such as 1,6")
            layers_csv = args[i]
        elif a == "--no-fonts":
            no_fonts = True
        elif a == "--keep-meta":
            keep_meta = True
        elif a == "--apply-mirrors":
            apply_mirrors = True
        else:
            fail("unknown argument: " + a)
        i += 1
    return blend, out, layers_csv, no_fonts, keep_meta, apply_mirrors


def parse_layers(layers_csv):
    """Turn "1,6" into zero-based [0, 5]; fail on anything outside 1-20."""
    try:
        layers = [int(s.strip()) for s in layers_csv.split(",") if s.strip() != ""]
    except ValueError:
        fail("cannot parse --layers value: " + layers_csv)
    if not layers:
        fail("empty --layers value")
    for n in layers:
        if n < 1 or n > 20:
            fail("layer out of range 1-20: %d" % n)
    return sorted(set(n - 1 for n in layers))


def deselect_all():
    for o in bpy.data.objects:
        o.select = False


def main():
    blend, out, layers_csv, no_fonts, keep_meta, apply_mirrors = parse_args(sys.argv)
    layer_idx = parse_layers(layers_csv)

    if not os.path.isfile(blend):
        fail("blend file not found: " + blend)
    if not os.path.isabs(out):
        fail("relative output path rejected (must be absolute): " + out)
    out_dir = os.path.dirname(out)
    if out_dir != "" and not os.path.isdir(out_dir):
        fail("output directory does not exist: " + out_dir)

    # Read-only open. This script never calls any save operator; the .blend on
    # disk is left byte-identical.
    bpy.ops.wm.open_mainfile(filepath=blend)
    scn = bpy.context.scene

    # Layer 3 (index 2) holds the light rig: validate presence, never export it.
    rig = [o for o in bpy.data.objects
           if len(o.layers) > 2 and o.layers[2]
           and (o.type in ("LAMP", "LIGHT") or o.name == "Sphere")]
    if not rig:
        fail("no lamp/Sphere light rig on layer 3 in " + blend)

    # Enable exactly the requested model layers. The 2.79 Collada exporter skips
    # objects on invisible layers even when selected.
    for i in range(20):
        scn.layers[i] = (i in layer_idx)

    in_scope = [o for o in bpy.data.objects
                if any(i < len(o.layers) and o.layers[i] for i in layer_idx)]

    converted_fonts = 0
    if not no_fonts:
        for o in [o for o in in_scope if o.type == "FONT"]:
            deselect_all()
            o.select = True
            scn.objects.active = o
            bpy.ops.object.convert(target="MESH")
            converted_fonts += 1

    applied_mirrors = 0
    if apply_mirrors:
        for o in [o for o in in_scope if o.type == "MESH"]:
            for mod in [m for m in o.modifiers if m.type == "MIRROR"]:
                deselect_all()
                o.select = True
                scn.objects.active = o
                bpy.ops.object.modifier_apply(apply_as="DATA", modifier=mod.name)
                applied_mirrors += 1

    # Recompute scope after conversion (converted fonts are now MESH).
    in_scope = [o for o in bpy.data.objects
                if any(i < len(o.layers) and o.layers[i] for i in layer_idx)]
    exportable = []
    skipped = {}
    for o in in_scope:
        if o.type == "MESH":
            exportable.append(o)
        elif o.type == "META" and keep_meta:
            exportable.append(o)
        else:
            skipped[o.type] = skipped.get(o.type, 0) + 1
    if not exportable:
        fail("no exportable objects on layers: " + layers_csv)

    # Repair space/underscore material-id collisions in memory. The Collada
    # exporter sanitises spaces to underscores, silently merging materials whose
    # names differ only that way (e.g. "Black lining" vs "Black_lining").
    renames = []
    seen = {}
    mats = []
    for o in exportable:
        data = getattr(o, "data", None)
        for m in (getattr(data, "materials", []) or []):
            if m is not None and m not in mats:
                mats.append(m)
    for m in sorted(mats, key=lambda m: m.name):
        sanitised = m.name.replace(" ", "_")
        if sanitised in seen:
            base = sanitised
            n = 2
            while (base + "_%d" % n) in seen or \
                    (base + "_%d" % n) in bpy.data.materials:
                n += 1
            new_name = base + "_%d" % n
            renames.append([m.name, new_name])
            m.name = new_name
            seen[new_name] = m
        else:
            seen[sanitised] = m

    deselect_all()
    for o in exportable:
        o.select = True

    try:
        bpy.ops.wm.collada_export(filepath=out, check_existing=False,
                                  selected=True)
    except Exception as e:  # noqa: BLE001 - report any exporter failure as JSON
        fail("collada export failed: %s: %s" % (type(e).__name__, e))

    summary = {
        "blend": os.path.abspath(blend),
        "out": out,
        "layers": [i + 1 for i in layer_idx],
        "objects": len(exportable),
        "polygons": sum(len(o.data.polygons) for o in exportable
                        if o.type == "MESH"),
        "materials": len(mats),
        "converted_fonts": converted_fonts,
        "applied_mirrors": applied_mirrors,
        "material_renames": renames,
        "skipped_by_type": skipped,
    }
    print("EXPORT_JSON " + json.dumps(summary, sort_keys=True))
    sys.stdout.flush()


main()
