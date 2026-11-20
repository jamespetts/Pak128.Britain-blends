# Ford Anglia 100E / 105E — photo-measured shape spec (Phase 1 deliverable)

Date: 2026-11-15. Run: Anglia rework, Phase 1 (reference photographs + spec). No geometry edited.
Gate: this document is the Gate A (reference gate) submission per
`New/ai/graphics/visual-asset-controls.md`.

Scope (user update, 2026-11-15): private cars are tiny at pak scale, so **defining views only**
are required — the side profile plus the rear (rear three-quarter for the 105E, rear for the
100E). Multi-view coverage is a requirement for large vehicles, not for these. The photo set
was therefore closed once those views were covered.

Shape source: photographs only. The only text numbers used are the published overall
dimensions, used solely to calibrate pixel scales:

- 105E: L 3.900, W 1.451, H 1.436, WB 2.299 m.
- 100E: L 3.854, W 1.537, H 1.454, WB 2.210 m.

Every shape/proportion number below was measured by me on a named photograph. No prose
description of either car's shape was used.

---

## 1. Photograph inventory

New set downloaded this run, `ai/temp/anglia-refs/` (Wikimedia Commons file title in
brackets, retrieved 2026-11-15). Prior-run material in `ai/temp/refs/` and `ai/temp/refs2/`
was inspected and is listed where used.

### 1.1 Ford Anglia 105E (1959–1967)

| ID | File | Commons source | Angle | Use |
|----|------|----------------|-------|-----|
| S1 | `anglia-refs/hi-1963_Ford_Anglia_105E_Saloon__15316029686_.jpg` | `1963 Ford Anglia 105E Saloon (15316029686).jpg` | full side profile, front to right, near-orthogonal | **primary** length/height/station source |
| R1 | `anglia-refs/hi-Ford_Anglia_105E_Deluxe__1960___49642434293_.jpg` | `Ford Anglia 105E Deluxe (1960) (49642434293).jpg` | straight rear, slightly above, boot lid open | **primary** rear panel, lamp, deck width source |
| R2 | `anglia-refs/1963_Ford_Anglia_Deluxe__6528157381_.jpg` | `1963 Ford Anglia Deluxe (6528157381).jpg` | rear three-quarter from left, slightly above | backlight shape, deck, lamps |
| R3 | `anglia-refs/hi-Ford_Anglia__41839735852_.jpg` | `Ford Anglia (41839735852).jpg` | close rear three-quarter from left, above | **primary** backlight rake / roof edge / fins |
| R4 | `refs/ref1-1963_Ford_Anglia_105E_1.0_Rear.jpg` | `1963 Ford Anglia 105E 1.0 Rear.jpg` | rear three-quarter | deck length confirmation |
| R5 | `refs/ref2-1965_Ford_Anglia_Rear.png` | `1965 Ford Anglia Rear.png` | rear three-quarter from left, low camera | backlight read at low angle |
| R6 | `anglia-refs/hi-1963_Ford_Anglia_105E_1.0_Rear.jpg` | same as R4, 3840 px | rear three-quarter | detail |
| F1 | `refs/ref5-...Zandvoort...AL-17-79_pic1.JPG` | `Nationale oldtimerdag Zandvoort 2010, 1960 FORD 105E ANGLIA, AL-17-79 pic1.JPG` | straight front | **primary** front source |
| F2 | `anglia-refs/105e-1963-front.jpg` | `1963 Ford Anglia 105E 1.0 Front.jpg` | front three-quarter right | front/lamp/grille |
| F3 | `refs/ref4-...AL-17-79_pic7.JPG` | same series, pic7 | side profile in motion | secondary (deck line, roof edge) |
| F4 | `anglia-refs/hi-1966_Ford_Anglia_105E__34901892890_.jpg` | `1966 Ford Anglia 105E (34901892890).jpg` | front three-quarter | front |
| F5 | `anglia-refs/1966_Ford_Anglia_De_Luxe.jpg` | `1966 Ford Anglia De Luxe.jpg` | front three-quarter | front, drip rail |
| F6 | `refs2/01–08.jpg` | prior-run 105E set | front 3/4 ×6, rear 3/4 ×1 | cross-check |
| F7 | `anglia-refs/105e-1960-al1779-pic2.jpg` | `1960 Ford 105E Anglia, licence AL-17-79, pic2.JPG` | near-rear, above | deck/lamp cross-check |

### 1.2 Ford Anglia 100E / 101E (1953–1959)

| ID | File | Commons source | Angle | Use |
|----|------|----------------|-------|-----|
| T1 | `anglia-refs/hi-Ford_Anglia_100E__1958___49383021388_.jpg` | `Ford Anglia 100E (1958) (49383021388).jpg` | full side profile, front to right | **primary** length/height/station source |
| T2 | `anglia-refs/1956_Ford_Anglia_100E_1.2_Rear__1_.jpg` | `1956 Ford Anglia 100E 1.2 Rear (1).jpg` | rear three-quarter from left | **primary** rear/deck/lamp source |
| T3 | `refs2/09.jpg` | prior run | rear three-quarter (EFL 318) | rear cross-check |
| T4 | `refs2/16.jpg` | prior run | rear three-quarter, near straight | rear width / lamp cross-check |
| T5 | `refs/ref7-1956_Ford_Anglia_100E_1.2_Rear.jpg` | `1956 Ford Anglia 100E 1.2 Rear.jpg` | rear three-quarter | rear cross-check |
| T6 | `refs/ref8-1959_Ford_Anglia_rear___side.jpg` | `1959 Ford Anglia rear & side.jpg` | rear + side, low res | rear cross-check |
| P1 | `anglia-refs/100e-1956-front.jpg` | `1956 Ford Anglia 100E 1.2 Front.jpg` | front three-quarter | front |
| P2 | `refs2/11.jpg`, `refs2/12.jpg` | prior run (101E ADA 078) | near-front | front, grille |
| P3 | `anglia-refs/100e-c.jpg` | `Ford Anglia 100E 03.jpg` | front three-quarter | front |
| P4 | `anglia-refs/100e-tuh257.jpg` | `Ford Anglia 100E (TUH 257) - 7 June 2026.jpg` | front three-quarter | front |
| P5 | `anglia-refs/100e-1956.jpg` | `1956 Ford Anglia 100E 1.2.jpg` | side, moving | secondary profile |

Coverage (scope per the user's 2026-11-15 update: private cars are tiny at pak scale, so the
DEFINING VIEWS ONLY are required — full multi-view coverage applies to large vehicles only):
for each model the defining views are the **side profile** and the **rear** — for the 105E the
rear three-quarter, which is where the famous rear shape reads, and for the 100E the rear.
Both models' defining views are covered: 105E = S1 + R1/R2/R3 (plus R4–R7 cross-checks);
100E = T1 + T2 (plus T3–T6 cross-checks). Front views were collected and measured because they
were already in hand, but neither car's front is a defining feature of the rejected renders,
so §3.4 and the front rows of §4.3 are supplementary, not gate-critical.

---

## 2. Method and uncertainty

For each primary photograph: pixels-per-metre was calibrated on the known overall dimensions
in that photograph (bumper face to bumper face for the horizontal, ground line to roof for the
vertical), cross-checked against the known wheelbase between the wheel centres. Landmarks were
read off magnified crops with a pixel grid (`ai/temp/ps-grid.ps1`), and boundaries where
possible confirmed by pixel-luminance scans (`ai/temp/ps-ascii.ps1`, `ps-profile.ps1`,
`ps-silh.ps1`).

Stations are given in the builder's frame used by `car_builder.py`: y = −L/2 at the front
bumper face, y = +L/2 at the rear bumper face, so the axles are at −WB/2 and +WB/2.

Uncertainty: ±0.03 m for lengths measured in the two side profiles (S1, T1); ±0.05 m for
stations that depend on identifying a panel edge in a three-quarter view; ±0.03 m for heights.
Where a value is below that confidence it is given as a range and marked `[range]`. The
stations of the 105E backlight are the least certain items (see §4.3); they must be settled by
Gate B overlay, because the angle at which the glass meets the roof cannot be measured to
better than about ±0.10 m from the photographs available.

---

## 3. Measured geometry — Ford Anglia 105E

Source S1 (`hi-1963_Ford_Anglia_105E_Saloon__15316029686_.jpg`, 3840×2560). Calibration:
overall length 2610 px → 669 px/m; roof height 970 px → 676 px/m; measured axle spacing
1546 px → 672 px/m. The three agree within 1 %, so S1 is effectively orthographic and a single
scale of 672 px/m is used for both axes.

### 3.1 Lengthwise stations (105E)

| Feature | Image x | y (m) | Note |
|---|---|---|---|
| front bumper face | 3400 | −1.950 | datum |
| front axle | 2916 | −1.230 | = −WB/2 |
| base of windscreen (cowl) | ~2720 | −0.94 [range −0.90…−0.98] | scuttle line meets the screen |
| roof front edge (screen top) | 2470 | −0.573 | |
| roof rear edge (greenhouse rear-most) | 1800 | +0.424 | the trailing edge of the roof |
| base of backlight (boot lid front edge) | 1500 | +0.871 [range +0.75…+0.87] | see §4.3 |
| boot deck rear edge (top of tail panel) | 880 | +1.794 | |
| tail panel bottom (body, above bumper) | 830 | +1.868 | |
| rear axle | 1370 | +1.069 | = +WB/2 |
| rear bumper face | 790 | +1.928 | ≈ +L/2 |

Derived: front overhang 0.720 m (matches the current spec); rear overhang 0.881 m (matches).
**The current spec's overhangs are correct.** The errors are all in the cabin and the rear.

Derived lengths: bonnet (nose→cowl) 1.01 m; windscreen run 0.37 m; roof 1.00 m; backlight run
0.45 m `[range 0.30…0.45]`; boot deck 0.92 m; tail panel 0.34 m.

### 3.2 Heights (105E), ground = 0

| Feature | Image y | z (m) |
|---|---|---|
| roof top | 1080 | 1.436 (calibration) |
| roof rear edge | ~1095 | 1.42 |
| backlight base / deck front | ~1300 | 1.11 |
| boot deck rear edge | ~1380 | 0.99 |
| waistline (chrome side moulding, mid-door) | ~1500 | 0.81 |
| tail panel bottom | ~1600 | 0.65 |
| rear bumper top / bottom | 1610 / 1700 | 0.65 / 0.52 |
| sill (lower body) | ~1800 | 0.37 |
| wheel centre | ~1880 | 0.25 (visible dia 0.50 m; arch-cut, so the tyre is ~0.57–0.60 m) |

The backlight therefore drops ~0.31 m over a run of 0.30–0.45 m: **44–55° from vertical**
`[range]` (atan(run/drop)), with the base rearward of the top. The angle is not the defining
feature — the shortness of the panel and the deck behind it are. See §8 for the direction
question.

### 3.3 Widths and rear detail (105E)

Source R1 (`hi-Ford_Anglia_105E_Deluxe__1960___49642434293_.jpg`, 3840×3170), straight rear.
Scale: rear wing outer faces 1050 px ↔ 1.451 m → 723 px/m.

| Feature | Measure |
|---|---|
| body width at the rear wings | 1.451 m (calibration) |
| roof width at the rear | 0.83 m |
| backlight: width at its top / at its base | 0.66 m / 0.47 m → base is 0.71 × top: a pronounced trapezoid, narrow at the base |
| boot aperture width | 0.48 m |
| tail lamp centres | ±0.45 m (0.90 m apart), i.e. outboard, on the ends of the rear wings |
| tail lamp size | 0.10 m wide × 0.20 m tall, vertical, amber over red in one lens, chrome bezel |
| tail lamp height | z 0.74–0.94 (tops immediately below the deck's rear edge) |
| number plate | centred on the tail panel, z ≈ 0.66 |
| rear bumper | full width, slim chrome bar, z 0.52–0.65 |

Sources R2, R3 confirm: the tail lamps stand on the fin, high and outboard, with the lens
divided amber/red; the boot lid carries the number-plate plinth on the tail panel; the rear
wings' top edges carry a chrome strip; the roof's rear edge carries a chrome drip moulding that
runs the full width and turns down the C-pillars.

### 3.4 Front (105E), source F1 (`refs/ref5-...pic1.JPG`, straight front) — supplementary

Scale: horizontal 462 px/m (body width), vertical 362 px/m (roof-to-ground); the two disagree
by 27 %, so these are `[range ±15 %]`.

| Feature | Measure |
|---|---|
| headlamps | round, Ø 0.18 m, centres ±0.49 m, centre height z 0.91 |
| grille | 0.67 m wide × 0.17 m tall, centred, centre height z 0.66 |
| bonnet leading edge | z 0.83 |
| bumper | full width, z 0.41–0.55 |
| roof width / body width at the screen | 0.78 / 1.451 m |

---

## 4. Measured geometry — Ford Anglia 100E

Source T1 (`hi-Ford_Anglia_100E__1958___49383021388_.jpg`, 3840×2560). Calibration:
overall length 2610 px → 677 px/m; roof height 1230 px → 846 px/m. The two disagree by 25 %,
so T1 has noticeable perspective; lengthwise **ratios** are reliable, absolute values carry
`[range ±8 %]`. I use the vertical scale from the roof/ground pair (846 px/m) for heights and
normals the lengths so that the derived overhangs sum to L − WB.

### 4.1 Lengthwise stations (100E)

| Feature | Image x | y (m) | Note |
|---|---|---|---|
| front bumper face | 3250 | −1.927 | datum |
| front axle | 2650 | −1.06 | |
| cowl / base of windscreen | 2450 | −0.77 | |
| roof front edge | 2200 | −0.40 | |
| roof rear edge | 1400 | +0.81 | rounded transition, ±0.06 |
| base of backlight / boot front edge | 1300 | +0.95 | |
| boot deck rear edge | 760 | +1.75 | |
| tail panel bottom | ~740 | +1.78 | |
| rear axle | 1080 | +1.28 | |
| rear bumper face | 640 | +1.928 | |

Derived and **normalised to the published L − WB = 1.644 m**: front overhang **0.94 m**,
rear overhang **0.70 m** (raw ratio 600 px : 440 px = 1.36). The published-wheelbase check
(2.210 m ↔ 1496 px predicted, 1570 px measured) confirms the direction of the asymmetry.
(After that normalisation the axle stations are −0.99 and +1.23; the table above uses the raw
677 px/m calibration, which is why its axle rows read −1.06/+1.28. The normalised values are
the ones to build: `front_overhang = 0.940`, rear = 0.704.)

**This reverses the current spec's assumption.** The current `front_overhang` of 0.700 m
implies a 0.944 m rear overhang. The photographs show the opposite: the 100E carries a long
front overhang and a short rear overhang — the front wheel sits well back from the nose and the
rear wheel sits close to the tail. This is the single largest profile error in the 100E model
and is visible in every side and three-quarter photograph (T1, P5, P1, P3).

Other derived lengths: bonnet (nose→cowl) 1.16 m; windscreen run 0.37 m; roof 1.21 m;
backlight run 0.14 m (the roof's rear edge curves into the backlight, so this is a rounded
transition, not a crease); boot deck 0.80 m; tail 0.04–0.08 m of panel below the deck's edge
before the heavily rounded tail turns under.

### 4.2 Heights (100E), ground = 0

| Feature | Image y | z (m) |
|---|---|---|
| roof top | 790 | 1.454 (calibration) |
| roof rear edge | ~830 | 1.40 |
| backlight base / deck front | 1130 | 1.05 |
| boot deck rear edge | 1150 | 1.03 |
| waistline (belt) | ~1225 | 0.94 |
| tail panel bottom | ~1560 | 0.54 |
| bumper centre | ~1620 | 0.47 |
| sill | ~1750 | 0.32 |
| wheel centre | ~1800 | 0.26 (visible dia 0.52 m) |

So the 100E's deck is high and nearly level (falls 0.02 m over its 0.80 m length) and then
turns down into a strongly rounded tail — a bustle, not a hatch. The 100E's backlight is
upright (~20° from vertical) and is not a separate creased panel: the roof's crown curves
continuously into the glass (T1, T5, T6).

### 4.3 Widths and rear detail (100E)

Sources T2 (`...1.2 Rear (1).jpg`), T3 (`refs2/09.jpg`), T4 (`refs2/16.jpg`), T5.

| Feature | Measure |
|---|---|
| body width | 1.537 m (published) |
| rear window | large, squarish, thin chrome surround, chrome-framed; base slightly narrower than top |
| boot deck | rounded, domed across its width; falls only ~0.02 m; the deck's side edges curve down into the rear wings |
| tail lamps | small vertical units on the rear wing's outer trailing face, 0.08 m wide × 0.18 m tall, amber above red, chrome bezel, centre z ≈ 0.62, at ±0.50 m |
| number plate | centred, on the tail panel below the deck's edge, z ≈ 0.60 |
| bumper | slim full-width chrome bar, z ≈ 0.42–0.55 |
| rear wings | rounded, no fin line; the wing's top edge continues the deck's curve |

---

## 5. Diagnosis: why the two models read as hatchbacks

Both masters were built from the `SPECS` entries `anglia_100e` and `anglia_105e` in
`Git Blends/Pak128.Britain-blends/car_builder.py` (lines 258–308). Reading the builder
(`build_cabin`, `_deck_z`, `build_hull`, and the lamp block) against the measurements above:

1. **The backlight is the cabin's last loft band, and that band ends at the rear cap.**
   `build_cabin` builds stations `[ws, a, mid, c, rs]` with `rs = L/2 − 0.02`, and paints the
   last band's roof faces (j = 3,4) as roof while making its side faces (j = 1,2,5,6) glass.
   For the 105E that last band runs from `c_y = 1.10` to `rs = 1.93` — 0.83 m — and for the
   100E from `c_y = 1.10` to `rs = 1.93` as well. The result is a roofline that slopes
   continuously from the roof to the rear bumper, with glass on the flanks: exactly a
   hatchback. The photographs show the roof ending at y ≈ +0.42 (105E) and +0.81 (100E), with
   a short, distinct backlight behind it and **0.80–0.92 m of flat boot deck** behind that.
2. **The glass is on the wrong faces.** A saloon backlight is a top-facing panel (like the
   windscreen band, which the builder already gets right with glass on j = 3,4). The builder
   currently puts the rear glass on the band's side faces, which produces the "wrap-around
   hatch" look at pak scale.
3. **The hull has no boot deck.** `_deck_z` runs a single straight line from `belt_front` at
   the cowl to `belt_rear` at `rs`, then drops 0.02 m to the cap. There is no deck plateau, no
   deck-to-tail-panel break and no tail panel: the hull's rear is a vertical flat cap at L/2.
   The photographs show a deck 0.99–1.11 m high running 0.92 m (105E) / 0.80 m (100E) and then
   a near-vertical tail panel 0.34 m tall (105E) with the plate and lamps on it.
4. **The tail lamps are derived from `belt_rear`,** not placed: `tail_cz = belt_rear −
   tail_h/2 − 0.01`. With `belt_rear = 0.900` the 105E's lamps sit at z ≈ 0.79 ± 0.10, i.e.
   mid-panel, and they are 0.13 m wide × 0.20 m tall. The photographs require vertical lamps
   0.10 × 0.20 m at ±0.45 m, their tops immediately below the deck's rear edge (z 0.74–0.94),
   standing on the fin — that high, outboard fin lamp is a large part of the car's identity.
5. **The 100E's overhangs are inverted** (§4.1), and its cabin is misplaced and its roof
   0.29 m too long: cowl −0.77 measured vs `ws_y = −0.72`; roof front edge −0.40 measured vs
   `a_y = −0.28`; roof rear edge +0.81 measured vs `c_y = +1.10`.
6. **The 105E's cabin is too far rearward and its roof too long**: `ws_y = −0.70 / a_y = −0.30`
   vs measured cowl −0.94 and roof front edge −0.573; `c_y = 1.10` vs measured roof rear
   edge +0.424.

None of this is a matter of pak-scale legibility: the measured station differences are 0.4–1.1 m
on a 3.9 m car, i.e. 10–28 % of the length. The escalation rule does not apply — the shape is
expressible; the builder simply has no field for it (see §7).

---

## 6. Target geometry: concrete changes

### 6.1 The 105E rear (the defining feature)

Measured target, all from S1 with R1/R2/R3:

- Roof runs from y = −0.573 to y = +0.424 at z 1.436 (0.02 crown), with a chrome drip moulding
  along its rear edge; the roof's rear edge is a hard transverse edge across the full roof
  width (0.83 m), not a curve into the glass.
- Backlight: a single panel from the roof's rear edge (y = +0.424, z ≈ 1.42) down to the boot
  lid's front edge (y = +0.871 ± 0.06, z = 1.11). Run 0.30–0.45 m, drop 0.31 m → **44–55° from
  vertical, base rearward of the top**. Trapezoid: 0.66 m wide at the top, 0.47 m at the base.
  Thick (≈0.03 m at pak scale) chrome surround on all four edges. C-pillars: thin body-colour
  sails outboard of the glass, carrying the drip moulding down to the deck.
- Boot deck: from y = +0.871 to y = +1.794, z 1.11 → 0.99 (5.7° down), flat across the width
  (1.451 m at the wings), with a chrome strip along each rear wing's top edge and a low fin
  rising towards the tail.
- Tail panel: from the deck's rear edge (y = +1.794, z 0.99) down to (y = +1.868, z 0.65),
  i.e. 12° off vertical, inset 0.07 m — a near-vertical panel carrying the plate (centre
  z 0.66) and the lamps.
- Tail lamps: vertical, 0.10 × 0.20 m, amber over red, chrome bezel, centres ±0.45 m, z
  0.74–0.94, standing proud of the fin's rear face.
- Rear bumper: slim chrome bar, full width, z 0.52–0.65.
- Rear window/screen band: **must not** be a loft band that reaches `rs`.

### 6.2 The 100E rear (its period shape)

- Roof from y = −0.40 to y = +0.81 at z 1.454, crowned (domed) across the width; the rear
  edge curves down into the backlight (no hard crease).
- Backlight: y +0.81 → +0.95, z 1.40 → 1.05 (≈20° from vertical), large, squarish, thin chrome
  surround.
- Boot deck: y +0.95 → +1.75, z 1.05 → 1.03 — high, long, nearly level, domed across its
  width, its side edges curving down into the rear wings.
- Tail: below the deck's rear edge the body turns under in a strong round (bustle) to the
  bumper; no vertical tail panel, no fin. Lamps: 0.08 × 0.18 m vertical, amber over red, at
  ±0.50 m, centre z 0.62. Plate centred, z 0.60. Slim chrome bumper, z 0.42–0.55.
- Overhangs: **front 0.94 m, rear 0.70 m** (replaces 0.700/0.944).
- Cabin: cowl y = −0.77, roof front edge −0.40, roof rear edge +0.81, backlight base +0.95.

### 6.3 Change list against the current masters

Rebuild both masters from revised `SPECS` entries (the masters are builder output; there is no
hand geometry to preserve). Required `SPECS` values:

| field | 105E now → target | 100E now → target |
|---|---|---|
| L, W, H, WB | unchanged | unchanged |
| front_overhang | 0.720 → 0.720 (confirmed) | 0.700 → **0.940** |
| ws_y | −0.70 → **−0.94** | −0.72 → **−0.77** |
| a_y (roof front edge) | −0.30 → **−0.573** | −0.28 → **−0.40** |
| c_y (roof rear edge) | 1.10 → **+0.424** | 1.10 → **+0.81** |
| backlight_base_y (new) | — → **+0.871** | — → **+0.95** |
| deck_front_z (new) | — → **1.11** | — → **1.05** |
| deck_rear_y (new) | — → **+1.794** | — → **+1.75** |
| deck_rear_z (new) | — → **0.99** | — → **1.03** |
| tail_y (new, panel bottom) | — → **+1.868** | — → ≈+1.79 (rounded under) |
| tail_z (new) | — → **0.65** | — → **0.54** |
| belt_front | 0.870 → **0.90** (cowl height) | 0.900 → **0.94** |
| belt_rear | 0.900 → superseded by deck_* | 0.920 → superseded by deck_* |
| nose_z | 0.830 → 0.830 (confirmed) | 0.845 → 0.845 (confirmed) |
| wheel_r | 0.282 → 0.285 (13 in + 5.60-13 ≈ 0.57 m dia) | 0.285 → 0.285 |
| sill_z | unchanged 0.235 (floor); the measured 0.37 is the body's lower edge, which the builder derives | unchanged |
| tumblehome | 0.895 → 0.93 (roof 0.83 m on a 1.451 m body) | 0.905 → 0.93 |
| lamp_w / lamp_h (head) | 0.26/0.16 → **0.18/0.18** (round lamp, Ø 0.18) | supplementary: 0.22/0.15 → round Ø 0.17 |
| grille_w / grille_h / grille_zoff | 0.55/0.10/0.02 → **0.50/0.17/0.085** (gives 0.67 m wide, 0.17 tall, centre z 0.66) | supplementary, unchanged |
| tail lamps | 0.13 × 0.20 at ±0.45, z 0.74–0.94, **vertical, fin-mounted** | 0.08 × 0.18 at ±0.50, z 0.53–0.71, vertical |
| tail_xf | 0.76 → 0.62 (= 0.45/0.7255) | 0.74 → 0.69 |
| bumper profile | slim chrome bar z 0.52–0.65 (scale the Z of the bumper by ≈0.52 about its centre as the existing chrome-bumper procedure does) | slim bar z 0.42–0.55 |

Height sanity check, both models: roof 1.436/1.454, deck front 1.11/1.05, deck rear 0.99/1.03,
waist 0.81/0.94, bumper centre 0.585/0.47, sill 0.37/0.32.

---

## 7. Builder capability required (for the orchestrator's decision)

The shape cannot be expressed by the current `car_builder.py`. These additions are required
and are small, explicit mesh features — not a redesign:

1. `build_cabin` gains a rear-cap panel instead of the last loft band running to `rs`:
   stations `[ws, a, mid, c_y]`, then close the cabin with a panel from the roof's rear edge
   `(c_y, H)` down to `(backlight_base_y, deck_front_z)`. Set the panel's top faces to glass and
   its side triangles to paint (the C-pillars) — the mirror image of how the windscreen band is
   already handled. Allow `backlight_base_y < c_y` (forward-leaning cap) and
   `backlight_base_y > c_y` (rearward-leaning cap).
2. `_deck_z` gains a boot-deck profile: `deck_front_z` at `backlight_base_y` →
   `deck_rear_z` at `deck_rear_y` → `tail_z` at `tail_y`, with the hull's last ring inset by
   `L/2 − tail_y` so the rear cap becomes the tail panel rather than a flat face at `L/2`.
3. `build()`'s tail-lamp block gains explicit `tail_lamp_z`, `tail_lamp_x`, `tail_lamp_w`,
   `tail_lamp_h`, with the lamps placed proud of the tail panel / fin, instead of
   `tail_cz = belt_rear − tail_h/2`.
4. Optional, for the fins: a `fin_z` field raising the hull's upper-side ridge over
   `[deck_rear_y − 0.5, deck_rear_y]`. At pak scale the fins read mainly through the tall
   outboard lamps (item 3), so this is a refinement, not a requirement.

The standing brief forbids modifying existing `SPECS` entries for *new* generations; this is a
rework of two existing entries, so `anglia_100e` and `anglia_105e` are revised in place (not
duplicated) and the comment blocks that record "the reverse-rake rear window is not
reproducible" (line 292-293) are replaced with the measured values and the photograph citations.

---

## 8. Escalations and open questions for the Gate A check

1. **Backlight rake of the 105E** — 44–55° from vertical, base rearward of the top (measured
   from S1), but the three-quarter views R2/R3 are consistent with a smaller angle or with the
   base slightly forward of the top. The photographs do not separate the C-pillar's edge from
   the glass's plane at better than ±0.10 m. **Resolution: Gate B overlay** of the rebuilt
   model on S1 at the same station and on R3 at the same angle. This is not a guess in the
   spec: the panel's position (top at the roof's rear edge, base at the boot lid's front edge,
   0.31 m drop, 0.66/0.47 m trapezoid) is measured; only the run is uncertain.
2. **Front views are supplementary.** Under the user's defining-views-only scope, no straight-on
   front is required for either car; the front measurements in §3.4 and the front rows of §4.3
   are recorded because the photographs were already in hand. If the orchestrator wants the
   fronts reworked, a straight-on 100E front is the one view not in the set (nearest P2, ~15°
   off axis).
3. **The 100E rear window of the 1953–56 cars is smaller** than the 1957–59 (101E) window in
   the photographs used. The pakset has one object for 1953–59; the spec follows the
   photographs of the later, larger-window cars because they are the majority of the reference
   set and the only ones with clear rear coverage. Flagged for the user to confirm the intended
   year form.
4. `tail_xf` is dead code in the builder (never read). Recorded so the rework does not waste
   effort on it.

---

## 9. Gate A compliance statement

Shape came from photographs only. Photographs used and named above: for the 105E — S1
(`1963 Ford Anglia 105E Saloon (15316029686).jpg`), R1 (`Ford Anglia 105E Deluxe (1960)
(49642434293).jpg`), R2 (`1963 Ford Anglia Deluxe (6528157381).jpg`), R3 (`Ford Anglia
(41839735852).jpg`), R4/R6 (`1963 Ford Anglia 105E 1.0 Rear.jpg`), R5 (`1965 Ford Anglia
Rear.png`), R7 (`1960 Ford 105E Anglia, licence AL-17-79, pic2.JPG`), F1 (`...AL-17-79 pic1.JPG`),
F2 (`1963 Ford Anglia 105E 1.0 Front.jpg`), F3 (`...AL-17-79 pic7.JPG`), F4 (`1966 Ford Anglia
105E (34901892890).jpg`), F5 (`1966 Ford Anglia De Luxe.jpg`); for the 100E — T1 (`Ford Anglia
100E (1958) (49383021388).jpg`), T2 (`1956 Ford Anglia 100E 1.2 Rear (1).jpg`), T3/T4 (prior
run), T5 (`1956 Ford Anglia 100E 1.2 Rear.jpg`), T6 (`1959 Ford Anglia rear & side.jpg`),
P1 (`1956 Ford Anglia 100E 1.2 Front.jpg`), P2 (`refs2/11-12`), P3 (`Ford Anglia 100E 03.jpg`),
P4 (`Ford Anglia 100E (TUH 257) - 7 June 2026.jpg`), P5 (`1956 Ford Anglia 100E 1.2.jpg`).

No prose shape description was used. Text numbers used only for scale calibration: the four
overall dimensions per model, listed at the head of this document.

Defining-view coverage under the 2026-11-15 scope update: 105E side S1 and rear three-quarter
R1/R2/R3 (with R4–R7 as cross-checks) — complete; 100E side T1 and rear T2 (with T3–T6 as
cross-checks) — complete. Fronts are supplementary only.

No geometry was edited in this phase. No git commit was run.
