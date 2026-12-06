# Anglia rework — Phase 1: reference photographs and photo-measured spec (2026-11-15)

The FordAnglia100E and FordAnglia105E geometry was built from text/dimension tables and is
REJECTED: both read as generic hatchbacks at the rear; the user's words: "They were famous
for their rear shape, but these renders look like modern hatchbacks." The rear of the 105E
is its defining feature and must be unmistakable; the 100E's rear must read as its period
shape. This is a geometry/images rework; the `.dat` values (dates, weights, comfort) and
en.tab entries stay unchanged.

PHASE 1 ONLY IN THIS RUN — no Blender geometry edits. Phase 2 (the build) is authorised by
the orchestrator only after the spec below passes the gate check (see
`New/ai/graphics/visual-asset-controls.md`, Gate A).

HARD RULE: shape and proportions come ONLY from direct reference photographs (or drawings
if photographs cannot be found), measured by you. Text sources supply nothing about shape.
The only permitted use of text numbers is calibrating overall scale (the known overall
dimensions below), exactly as the original photograph-based A4 run did. IGNORE every prose
description of these cars' shape, including earlier briefs — an earlier brief of mine
asserted the 105E's rear-window direction from memory and got it wrong.

STEPS:
1. Vision check: open 2–3 photographs and state what you see. If you cannot process
   images, STOP and report — a text-only model cannot do this job.
2. Reference set: starting material exists in `ai/temp/refs/` (10 photos + crops) and
   `ai/temp/refs2/` (16 photos + 2 contact sheets) from an earlier aborted run. Web search
   works again (websearch/webfetch) — verify and extend the set. Required coverage per
   model: rear three-quarter, side, front three-quarter, front, plus every shape-defining
   view (for the 105E above all the rear window/boots; for the 100E the rear/boots).
   Wikimedia Commons, owners' clubs and Autopaedia have yielded results. If a needed view
   cannot be found after honest effort, STOP and say so — the user will be asked to supply
   photographs.
3. Measure from the photographs: calibrate px↔m from a known feature or the overall
   dimensions (100E: L 3.854, W 1.537, H 1.454, WB 2.210 m; 105E: L 3.900, W 1.451,
   H 1.436, WB 2.299 m — scale calibration ONLY), then derive: overhangs, roofline
   profile, glass angles and edges (for the 105E especially the rear window's rake
   direction and amount as seen in the photos), boot deck length/height/position, tail
   profile, lamp and bumper positions, wheel size/arch relationships. Record each
   measurement with the photograph it came from.
4. Produce the shape spec: for each model, the concrete geometry changes to the existing
   4.5 masters (`Git Blends/Pak128.Britain-blends/citycars/4.5/ford-anglia-100e.blend`,
   `-105e.blend`) that will make the silhouette match the photographs — describing the
   target rear shapes as measured, in numbers, citing the photographs.
5. STOP and report: the photo inventory (with angles and files), the measured proportions
   with photo citations, the proposed geometry changes, and any view still missing.
   Compliance: state explicitly for Gate A that shape came from photographs and name the
   photographs used.

The report is the Phase 1 deliverable. Do NOT run git commit.
