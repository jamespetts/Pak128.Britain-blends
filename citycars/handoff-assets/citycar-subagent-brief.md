# Standing brief: citycar family creation subagents (2026-11-15)

SUBAGENT MODEL PREFERENCE `[USER-DIRECTION:2026-11-15]`: DeepSeek V4.1 Flash **1017** on
**Prima Labs** (`primalabs/primalabs-ai/DeepSeek-V4.1-Flash-1017`) — observed fastest.
Fallback: Fireworks 1017 (`fireworks-ai/accounts/fireworks/models/deepseek-v4p1-flash-1017`).
Never Novita DeepSeek (observed very slow: ~65–170 s per turn). A running session's model
can be switched mid-run: `opencode api post /api/session/<id>/model --data
'{"model":{"providerID":"primalabs","id":"primalabs-ai/DeepSeek-V4.1-Flash-1017"}}'` —
NOTE the `id` is the BARE model ID (no provider prefix); the resolver prepends providerID,
and a full path silently produces an unusable "primalabs/primalabs/..." reference.
Web search runs on Exa per the global AGENTS.md rules (one search per turn with
subject/constraint/time/source-preference in the query; fetch pages before relying on
results; record source URLs).

**HARD RULE (2026-11-15): build shape ONLY from direct reference photographs of the real
car (or scale drawings if photographs cannot be found). The agent that drives the Blender
MCP must work from the photographs itself — look at them, measure the subject's proportions
from them, and iterate the geometry against them. NEVER derive shape from text
descriptions, dimension boxes or memory. If a needed photograph cannot be found after
honest effort, STOP and report so the user can be prompted to supply photographs. No
geometry is built without photographic (or drawing) reference in hand.**

SESSION CONTINUITY `[USER-DIRECTION:2026-11-15]`: research AND build happen in ONE
session — the agent that gathers/measures the photographs is the agent that builds, with
the images in context throughout. Never hand a spec to a fresh session to build; never
split research and build across sessions. Report gate compliance in the final report.

GATES (from `New/ai/graphics/visual-asset-controls.md` — read that doc): **Gate A** —
reference images and basic measurements exist before geometry (1–3 images per vehicle
typically suffice); if images cannot be found, stop and ask the user. **Gate B** — before
rendering, capture the model at the reference image's angle beside the image and iterate
until the silhouette matches; only model-vs-image comparisons count. **Escalation rule** —
"the builder cannot express X" about a shape-defining feature is a STOP condition for the
user, never a recorded deviation. Report compliance (images used, Gate B evidence) in
your final report.

You are creating private-car (citycar) assets for the pak128.Britain-Ex pakset, end to end
through the established MCP Blender pipeline. Working directory:
`C:\Users\James E. Petts\Documents\Development\Simutrans\PakBritain sources`.
Do NOT run any git commit; report at the end and leave commits to the orchestrator.

READ FIRST (in the working directory), in this order:
1. `AGENTS.md` — hard rules. Non-negotiable. In particular: precise literal language only;
   priors are not evidence (search hints only, verify everything); all scratch files go in
   `ai/temp/`; irreplaceable files (e.g. `.blend` working copies) are saved inside the
   relevant repository, never solely in `ai/temp/`; only `New/` and
   `Git Blends/Pak128.Britain-blends/` are in-scope repositories.
2. `New/ai/project-notes.md`
3. `New/ai/objects/citycar.md` — citycar conventions: colour rule (real UK paint colours and
   names, DVSA colour shares), staggered per-colour intro/retire dates by observed road
   presence (production dates are floor/ceiling only), DistributionWeight method, comfort
   fields, the per-view image offset table (E: -33,14; SE: -13,0; S: 0,0; SW: -8,10; W: 4,5;
   NW: 12,10; N: 0,33; NE: 0,24), image naming `<model-slug>-<colour>_<VIEW>.png`, and the
   Corsa-family and Fiesta-family worked examples (in-tree precedents you can read).
4. `New/ai/objects/citycar-parc-anchors.md` — why the car matters: the parc anchors and the
   remaining gaps.
5. `New/ai/graphics/ai-pipeline.md` — MCP pipeline stages and tooling.
6. `New/ai/graphics/blender-mcp.md` — MCP environment, execute_blender_code raciness retry
   loop, session recovery.
7. `New/ai/graphics/geometry-pitfalls.md` — recurring geometry faults and fixes.
8. `New/ai/graphics/photo-to-pak-pipeline.md` — recorded run rules and lessons.
9. `New/ai/translations-and-text.md` — translation texts are MANDATORY for every new object.

PIPELINE SUMMARY (docs above have the detail):
- Stage 0 Vision check: open a reference image and state what you see. If you cannot
  process images, STOP and report — a text-only model cannot do this job.
- Stage 1 Images and basic measurements: gather **1–3 reference images per vehicle**
  (photographs preferred; drawings where photographs are not available) covering the
  angles needed — for citycars the defining views (side profile plus the model's defining
  features). Establish the **basic measurements (length, width, height, wheelbase)** from
  the images; secondary dimensions (width, height) can often be inferred, especially for
  private cars. Published dimensions may calibrate scale only. Text sources NEVER define
  shape.
- Stage 2 Build in THIS session from those images — the agent that gathered them builds,
  images stay in context; never hand a spec to another session. Text sources supply
  numbers only (dates, paint names, colour shares — sections below). Deliverable: the
  low-poly model in its colourways (cars) or liveries (player vehicles).
- Stage 3/4 Stage A geometry in the live Blender 4.5 session through the MCP tools
  (`tools.blender.execute_blender_code` etc.), using the parametric builder
  `Git Blends/Pak128.Britain-blends/car_builder.py`: add one SPECS entry per generation
  (never modify existing entries), `build(name)` the ~15-object assembly in metres, then
  `export_pak_dae()` in a FRESH call — it applies the pak axis factors (X and Z 0.70942,
  Y 0.56754), writes the `.dae` at pak scale, and reloads the metres master. SCALE IN 4.5
  ONLY — never scale in Blender 2.79. Save the 4.5 `.blend` regularly under
  `Git Blends/Pak128.Britain-blends/citycars/4.5/`. CRITICAL quirk: build and save in one
  call, then export in a fresh call (save + collada_export in one call fails with
  "poll() failed, context is incorrect"). Wrap calls in the blender-mcp.md retry loop.
  Verify after every step by reading the scene (object lists, world bounding boxes).
- Stage 5 Stage B rendering in headless Blender 2.79
  (`C:\Program Files\Blender Foundation\Blender\blender.exe`): `stageB_car_prepare.py`
  (import pak-scale `.dae`; place: X centred, body front at Y -4.0, lowest point Z 0;
  attachment check; save working copy) and `stageB_car_render.py` (8 views per paint colour
  from a JSON colour list; render script `render_SimutransRender_pak128Britain-65.py`).
  Translate only; NEVER scale in 2.79. Pull renders into context and state what you see;
  AI visual checks are working tools, never acceptance evidence — the user judges appearance.
- Stage 6 Pak integration: rendered views to `New/citycars/images/` as
  `<model-slug>-<colour>_<VIEW>.png` (E, SE, S, SW, W, NW, N, NE); write
  `New/citycars/<model-slug>.dat` in the exact style of `New/citycars/ford-fiesta-mk1.dat`
  and `New/citycars/vauxhall-corsa-b.dat` (header comments with sources, paint names and
  share years; one `obj=citycar` per colour with name, copyright=JamesPetts,
  DistributionWeight, intro/retire month+year, speed, maximum_comfortable_journey_minutes,
  maximum_tolerable_journey_minutes, and the 8 Image lines with the offset table above).
  Compile and CHECK THE LOG: any `Entry ... ignored` warning means a key was dropped and the
  `.dat` is wrong.

MAKEOBJ INVOCATION (learned 2026-11-15): `New/makeobj-extended` has no extension, so
PowerShell/CreateProcess appends `.exe` and silently runs `New/Makeobj-Extended.exe`. Run the
makeobj through Git Bash (`../../New/makeobj-extended pak128 <out.pak> *.dat` from inside
`New/citycars`), or under PowerShell name `New\Makeobj-Extended-ex-15.exe` explicitly. Only
these two routes are reliable. Zero "ignored" warnings is the pass criterion.

REQUIRED VALUES AND RULES:
- Comfort (`maximum_comfortable_journey_minutes` / `maximum_tolerable_journey_minutes`;
  tolerable = 180 + 1.5 x comfortable, rounded to 5). Anchors: BMC Mini 40/240, Ford Sierra
  120/360. In-tree precedents: VauxhallNova 55/265, VauxhallCorsaB 65/280, VauxhallCorsaC
  80/300, VauxhallCorsaD 95/325, VauxhallCorsaE 105/340, VauxhallCorsaF 115/355,
  FordEscort-mk1 55/265, FordEscort-mk3 85/310, FordEscort-mk4 100/330, FordFocus 125/370,
  FordCortina 80/300, BMCMini 40/240, FordFiestaMk1 50/255 … FordFiestaMk7 115/355. Place
  each model at its contemporary peers' tier, give or take a reasoned step.
- DistributionWeight (provisional — a central rebase follows): for a model that is an era
  anchor (the most popular car on the road at its time), the colourways together carry 500,
  split across the colourways in proportion to measured colour shares (5 equal colourways
  would be 100 each). Non-anchor models are tiered below by their popularity relative to
  the era's anchor. Round to integers. Record the total in the `.dat` header comment as
  provisional pending the central rebase.
- Intro/retire: staggered per colour by observed road presence; long road tails for recent
  cars (Corsa precedent: 15-18 years from UK launch; future retire dates are estimates,
  marked as such in comments).
- TRANSLATION TEXTS ARE MANDATORY: every new `name=` value needs a two-line entry in
  `New/text/en.tab` in the "City cars" section (machine name line, then display name line;
  display name has no colour suffix and no generation markers). Insert beside peers.
  Verify every `name=` value you created has an entry before finishing.

WORKING FILES: scratch in `ai/temp/` only (cleared at session end; nothing irreplaceable
there). 4.5 master `.blend` and `.dae` interchange under
`Git Blends/Pak128.Britain-blends/citycars/4.5/`; 2.79 working copies under
`Git Blends/Pak128.Britain-blends/citycars/`. Untracked in the blends repo is fine.

FINAL REPORT must contain: the spec table (generation, dimensions + sources, colours + paint
names + share years, dates, comfort, weights), files created/modified, the makeobj compile
result with confirmation of zero "ignored" warnings, the en.tab check result, where the
renders are, and any deviations from this brief or the docs with reasons. If Blender 4.5 is
closed, follow the blender-mcp.md recovery note (reopen the 4.5 master file; the MCP
reconnects). If a step fails after retries, STOP, record the failure precisely, and report
rather than improvising around the documented procedure.
