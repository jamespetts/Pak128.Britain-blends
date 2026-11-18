# car_builder.py -- parametric low-poly private-car builder for the Pak128.Britain AI
# asset pipeline.
#
# Role: Stage A geometry construction in a live Blender 4.5 session driven through MCP.
# Builds one car per call in real metres, front at -Y, left at +X, ground at Z=0.
# Geometry is built from per-generation dimension/shape tables in SPECS; no hand
# modelling is required. The 4.5 master is saved by the caller; export_pak_dae()
# applies the pakset axis factors, writes the .dae, and reloads the metres master.
#
# Tracked pipeline tooling (AGENTS.md hard rule 7): the script performs the mesh
# operations; the caller supplies only spec identifiers and paths.
#
# Conventions:
#   - Object origins are at the world origin; all vertices are in world coordinates.
#     This makes the Stage A scale atomic (no position-carrying parts left behind).
#   - All parts are closed meshes; normals are recalculated outward.
#   - Object names: <Prefix>_Hull, _Cabin, _Wheel_FL/FR/RL/RR, _Headlamp_L/R,
#     _Taillamp_L/R, _Grille, _Bumper_F/R, _Plate_F/R.

import bpy
import bmesh
import math
import os

FX = 0.70942   # pak units per metre, X
FY = 0.56754   # pak units per metre, Y (length)
FZ = 0.70942   # pak units per metre, Z


# ---------------------------------------------------------------------------
# Generation table. Corsa dimensions from the Opel/Vauxhall Corsa Wikipedia
# article (Corsa A/Nova, B, C, D, E, F dimension boxes). Fiesta dimensions from
# the Ford Fiesta generation Wikipedia dimension boxes (Mk2 from the German
# 'Ford Fiesta '84' box, whose English counterpart repeats the Mk1 figures).
# Shape fields are the model interpretation of the reference photographs and
# the visible proportions.
# ---------------------------------------------------------------------------
SPECS = {
    'rover_400_hhr': {
        'prefix': 'Rover400HHR', 'slug': 'rover-400-hhr',
        'title': 'Rover 400 HH-R four-door saloon (1995)',
        'L': 4.320, 'W': 1.695, 'H': 1.390, 'WB': 2.620,
        'front_overhang': .880, 'wheel_r': .290, 'wheel_w': .175,
    },
    'jaguar_s_type_x200': {
        'prefix': 'JaguarSTypeX200', 'slug': 'jaguar-s-type-x200',
        'title': 'Jaguar S-Type X200 launch saloon',
        'L': 4.808, 'W': 1.819, 'H': 1.415, 'WB': 2.908,
        'front_overhang': .710, 'wheel_r': .326, 'wheel_w': .225,
    },
    'jaguar_s_type_1963': {
        'prefix': 'JaguarSType', 'slug': 'jaguar-s-type-1963',
        'title': 'Jaguar S-Type 3.8 (1963)',
        'L': 4.750, 'W': 1.683, 'H': 1.416, 'WB': 2.730,
        'front_overhang': .840, 'wheel_r': .325, 'wheel_w': .185,
    },
    'rover_75': {
        'prefix': 'Rover75', 'slug': 'rover-75',
        'title': 'Rover 75 pre-facelift four-door saloon (1999)',
        'L': 4.747, 'W': 1.778, 'H': 1.424, 'WB': 2.746,
        'front_overhang': .960, 'wheel_r': .316, 'wheel_w': .205,
    },
    'rover_800_xx': {
        'prefix': 'Rover800XX', 'slug': 'rover-800-xx',
        'title': 'Rover 800 XX five-door fastback (1988 body)',
        'L': 4.694, 'W': 1.730, 'H': 1.398, 'WB': 2.760,
        'front_overhang': .940, 'wheel_r': .302, 'wheel_w': .195,
        # Shape from xx-2/xx-3 photographs; 1.946 m infobox width rejected
        # in the approved brief in favour of 1.730 m body width.
        'roof_stations': [(-1.050,.950,.802),(-.480,1.386,.710),
                          (.650,1.386,.710),(2.040,.985,.790)],
    },
    'rover_200_r8': {
        'prefix': 'Rover200R8', 'slug': 'rover-200-r8',
        'title': 'Rover 200 R8 pre-facelift five-door hatchback',
        'L': 4.220, 'W': 1.680, 'H': 1.400, 'WB': 2.550,
        'front_overhang': 0.850, 'wheel_r': 0.285, 'wheel_w': 0.175,
        # Photo-derived stations, metres; separate builder preserves rounded
        # shoulders, grey cladding, hatch quarter glass and shallow nose slit.
        'body_stations': [(-2.090, .735, .790), (-2.020, .790, .830),
                          (-1.800, .820, .855), (-1.350, .840, .900),
                          (-1.000, .840, .940), (0.000, .840, .955),
                          (1.300, .835, .985), (1.850, .815, .990),
                          (2.030, .780, .940), (2.090, .750, .865)],
        'roof_stations': [(-1.000, .940, .775), (-.470, 1.370, .688),
                          (-.200, 1.390, .695), (.650, 1.390, .695),
                          (1.050, 1.365, .690), (1.860, .990, .770)],
    },
    'rover_200_sd3': {
        'prefix': 'Rover200SD3', 'slug': 'rover-200-sd3',
        'title': 'Rover 200 SD3 pre-1987 four-door saloon',
        'L': 4.156, 'W': 1.623, 'H': 1.378,
        'WB': 2.450, 'front_overhang': 0.800,
        'belt_front': 0.915, 'belt_rear': 0.975, 'nose_z': 0.825,
        'ws_y': -0.940, 'a_y': -0.430, 'c_y': 0.650,
        'backlight_base_y': 1.160,
        'deck_front_z': 0.975, 'deck_rear_y': 2.035, 'deck_rear_z': 0.940,
        'tail_y': 2.055, 'tail_z': 0.460,
        'wheel_r': 0.280, 'wheel_w': 0.165, 'sill_z': 0.235, 'arch_h': 0.100,
        'tumblehome': 0.890,
        'taper': [(-1.0, 0.945), (-0.80, 0.99), (-0.40, 1.0),
                  (0.0, 1.0), (0.55, 1.0), (0.85, 0.99), (1.0, 0.955)],
        'bumper': 'black', 'bumper_z': 0.510, 'bumper_scale_z': 0.64,
        'lamp_w': 0.400, 'lamp_h': 0.155, 'lamp_d': 0.060,
        'lamp_xf': 0.68, 'tail_w': 0.345, 'tail_h': 0.255, 'tail_d': 0.060,
        'tail_xf': 0.73, 'grille_w': 0.47, 'grille_h': 0.130,
        'grille_zoff': 0.020, 'rear_plate_z': 0.705,
    },
    'austin_metro_mk2': {
        'prefix': 'AustinMetroMk2', 'slug': 'austin-metro-mk2',
        'title': 'Austin Metro Mk2 three-door',
        'L': 3.403, 'W': 1.546, 'H': 1.359,
        'WB': 2.251, 'front_overhang': 0.595,
        'belt_front': 0.905, 'belt_rear': 0.895, 'nose_z': 0.855,
        'ws_y': -0.740, 'a_y': -0.365, 'c_y': 1.200,
        'wheel_r': 0.255, 'wheel_w': 0.155, 'sill_z': 0.235, 'arch_h': 0.100,
        'tumblehome': 0.915,
        'taper': [(-1.0, 0.945), (-0.80, 0.99), (-0.40, 1.0),
                  (0.0, 1.0), (0.45, 1.0), (0.80, 0.985), (1.0, 0.94)],
        'bumper': 'black', 'bumper_z': 0.560, 'bumper_scale_z': 0.52,
        'lamp_w': 0.255, 'lamp_h': 0.180, 'lamp_d': 0.060,
        'lamp_xf': 0.70, 'tail_w': 0.230, 'tail_h': 0.205, 'tail_d': 0.060,
        'tail_xf': 0.74, 'grille_w': 0.605, 'grille_h': 0.150,
        'grille_zoff': 0.030, 'rear_plate_z': 0.415,
    },
    'nova': {
        'prefix': 'VauxhallNova', 'slug': 'vauxhall-nova',
        'title': 'Vauxhall Nova (Corsa A), 1983-1993',
        'L': 3.622, 'W': 1.540, 'H': 1.365,
        'WB': 2.343, 'front_overhang': 0.700,
        'belt_front': 0.950, 'belt_rear': 0.960, 'nose_z': 0.880,
        'ws_y': -0.55, 'a_y': -0.28, 'c_y': 1.45,
        'wheel_r': 0.285, 'wheel_w': 0.165, 'sill_z': 0.270, 'arch_h': 0.100,
        'tumblehome': 0.880,
        'taper': [(-1.0, 0.91), (-0.80, 0.97), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.97), (1.0, 0.91)],
        'bumper': 'black', 'lamp_w': 0.30, 'lamp_h': 0.11, 'lamp_d': 0.07,
        'lamp_xf': 0.62, 'tail_w': 0.18, 'tail_h': 0.28, 'tail_d': 0.06,
        'tail_xf': 0.74, 'grille_w': 0.48, 'grille_h': 0.10, 'grille_zoff': 0.02,
    },
    'corsa_b': {
        'prefix': 'VauxhallCorsaB', 'slug': 'vauxhall-corsa-b',
        'title': 'Vauxhall Corsa B, 1993-2000',
        'L': 3.729, 'W': 1.610, 'H': 1.440,
        'WB': 2.443, 'front_overhang': 0.720,
        'belt_front': 0.965, 'belt_rear': 0.975, 'nose_z': 0.900,
        'ws_y': -0.58, 'a_y': -0.23, 'c_y': 1.42,
        'wheel_r': 0.290, 'wheel_w': 0.175, 'sill_z': 0.275, 'arch_h': 0.100,
        'tumblehome': 0.870,
        'taper': [(-1.0, 0.90), (-0.80, 0.96), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.96), (1.0, 0.90)],
        'bumper': 'black', 'lamp_w': 0.31, 'lamp_h': 0.13, 'lamp_d': 0.07,
        'lamp_xf': 0.63, 'tail_w': 0.19, 'tail_h': 0.24, 'tail_d': 0.06,
        'tail_xf': 0.73, 'grille_w': 0.48, 'grille_h': 0.09, 'grille_zoff': 0.02,
    },
    'corsa_c': {
        'prefix': 'VauxhallCorsaC', 'slug': 'vauxhall-corsa-c',
        'title': 'Vauxhall Corsa C, 2000-2006',
        'L': 3.817, 'W': 1.645, 'H': 1.440,
        'WB': 2.491, 'front_overhang': 0.760,
        'belt_front': 0.985, 'belt_rear': 1.000, 'nose_z': 0.920,
        'ws_y': -0.60, 'a_y': -0.20, 'c_y': 1.44,
        'wheel_r': 0.300, 'wheel_w': 0.185, 'sill_z': 0.280, 'arch_h': 0.100,
        'tumblehome': 0.860,
        'taper': [(-1.0, 0.89), (-0.80, 0.95), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.95), (1.0, 0.89)],
        'bumper': 'black', 'lamp_w': 0.33, 'lamp_h': 0.14, 'lamp_d': 0.08,
        'lamp_xf': 0.63, 'tail_w': 0.20, 'tail_h': 0.22, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.48, 'grille_h': 0.09, 'grille_zoff': 0.02,
    },
    'corsa_d': {
        'prefix': 'VauxhallCorsaD', 'slug': 'vauxhall-corsa-d',
        'title': 'Vauxhall Corsa D, 2006-2014',
        'L': 3.999, 'W': 1.737, 'H': 1.488,
        'WB': 2.511, 'front_overhang': 0.790,
        'belt_front': 1.015, 'belt_rear': 1.075, 'nose_z': 0.945,
        'ws_y': -0.63, 'a_y': -0.13, 'c_y': 1.50,
        'wheel_r': 0.315, 'wheel_w': 0.200, 'sill_z': 0.295, 'arch_h': 0.100,
        'tumblehome': 0.835,
        'taper': [(-1.0, 0.88), (-0.80, 0.94), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.95), (1.0, 0.89)],
        'bumper': 'paint', 'lamp_w': 0.36, 'lamp_h': 0.14, 'lamp_d': 0.09,
        'lamp_xf': 0.66, 'tail_w': 0.22, 'tail_h': 0.22, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.48, 'grille_h': 0.13, 'grille_zoff': 0.03,
    },
    'corsa_e': {
        'prefix': 'VauxhallCorsaE', 'slug': 'vauxhall-corsa-e',
        'title': 'Vauxhall Corsa E, 2014-2019',
        'L': 4.021, 'W': 1.746, 'H': 1.480,
        'WB': 2.510, 'front_overhang': 0.800,
        'belt_front': 1.020, 'belt_rear': 1.090, 'nose_z': 0.940,
        'ws_y': -0.66, 'a_y': -0.15, 'c_y': 1.52,
        'wheel_r': 0.315, 'wheel_w': 0.205, 'sill_z': 0.295, 'arch_h': 0.100,
        'tumblehome': 0.830,
        'taper': [(-1.0, 0.87), (-0.80, 0.94), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.95), (1.0, 0.89)],
        'bumper': 'paint', 'lamp_w': 0.35, 'lamp_h': 0.14, 'lamp_d': 0.09,
        'lamp_xf': 0.66, 'tail_w': 0.22, 'tail_h': 0.23, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.48, 'grille_h': 0.12, 'grille_zoff': 0.03,
    },
    'corsa_f': {
        'prefix': 'VauxhallCorsaF', 'slug': 'vauxhall-corsa-f',
        'title': 'Vauxhall Corsa F, 2019-present',
        'L': 4.060, 'W': 1.765, 'H': 1.435,
        'WB': 2.538, 'front_overhang': 0.790,
        'belt_front': 0.995, 'belt_rear': 1.095, 'nose_z': 0.930,
        'ws_y': -0.80, 'a_y': -0.18, 'c_y': 1.70,
        'wheel_r': 0.320, 'wheel_w': 0.205, 'sill_z': 0.300, 'arch_h': 0.100,
        'tumblehome': 0.825,
        'taper': [(-1.0, 0.86), (-0.80, 0.93), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.95), (1.0, 0.89)],
        'bumper': 'paint', 'lamp_w': 0.34, 'lamp_h': 0.14, 'lamp_d': 0.09,
        'lamp_xf': 0.67, 'tail_w': 0.22, 'tail_h': 0.24, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.50, 'grille_h': 0.16, 'grille_zoff': 0.04,
    },
    'fiesta_mk1': {
        'prefix': 'FordFiestaMk1', 'slug': 'ford-fiesta-mk1',
        'title': 'Ford Fiesta Mk1, 1976-1983',
        'L': 3.565, 'W': 1.567, 'H': 1.360,
        'WB': 2.286, 'front_overhang': 0.680,
        'belt_front': 0.920, 'belt_rear': 0.945, 'nose_z': 0.810,
        'ws_y': -0.50, 'a_y': -0.20, 'c_y': 1.32,
        'wheel_r': 0.265, 'wheel_w': 0.155, 'sill_z': 0.245, 'arch_h': 0.100,
        'tumblehome': 0.890,
        'taper': [(-1.0, 0.93), (-0.80, 0.98), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.98), (1.0, 0.93)],
        'bumper': 'black', 'lamp_w': 0.26, 'lamp_h': 0.10, 'lamp_d': 0.06,
        'lamp_xf': 0.62, 'tail_w': 0.17, 'tail_h': 0.26, 'tail_d': 0.06,
        'tail_xf': 0.74, 'grille_w': 0.44, 'grille_h': 0.09, 'grille_zoff': 0.02,
    },
    'fiesta_mk2': {
        'prefix': 'FordFiestaMk2', 'slug': 'ford-fiesta-mk2',
        'title': 'Ford Fiesta Mk2, 1983-1989',
        'L': 3.648, 'W': 1.590, 'H': 1.360,
        'WB': 2.292, 'front_overhang': 0.680,
        'belt_front': 0.930, 'belt_rear': 0.955, 'nose_z': 0.825,
        'ws_y': -0.52, 'a_y': -0.18, 'c_y': 1.36,
        'wheel_r': 0.270, 'wheel_w': 0.160, 'sill_z': 0.250, 'arch_h': 0.100,
        'tumblehome': 0.885,
        'taper': [(-1.0, 0.92), (-0.80, 0.97), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.97), (1.0, 0.92)],
        'bumper': 'black', 'lamp_w': 0.29, 'lamp_h': 0.11, 'lamp_d': 0.06,
        'lamp_xf': 0.63, 'tail_w': 0.18, 'tail_h': 0.24, 'tail_d': 0.06,
        'tail_xf': 0.73, 'grille_w': 0.46, 'grille_h': 0.08, 'grille_zoff': 0.02,
    },
    'fiesta_mk3': {
        'prefix': 'FordFiestaMk3', 'slug': 'ford-fiesta-mk3',
        'title': 'Ford Fiesta Mk3, 1989-1997',
        'L': 3.743, 'W': 1.606, 'H': 1.321,
        'WB': 2.446, 'front_overhang': 0.720,
        'belt_front': 0.910, 'belt_rear': 0.950, 'nose_z': 0.820,
        'ws_y': -0.60, 'a_y': -0.16, 'c_y': 1.42,
        'wheel_r': 0.280, 'wheel_w': 0.170, 'sill_z': 0.255, 'arch_h': 0.100,
        'tumblehome': 0.875,
        'taper': [(-1.0, 0.91), (-0.80, 0.96), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.96), (1.0, 0.91)],
        'bumper': 'black', 'lamp_w': 0.32, 'lamp_h': 0.11, 'lamp_d': 0.07,
        'lamp_xf': 0.63, 'tail_w': 0.19, 'tail_h': 0.22, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.46, 'grille_h': 0.08, 'grille_zoff': 0.02,
    },
    'fiesta_mk4': {
        'prefix': 'FordFiestaMk4', 'slug': 'ford-fiesta-mk4',
        'title': 'Ford Fiesta Mk4, 1995-2002',
        'L': 3.828, 'W': 1.634, 'H': 1.334,
        'WB': 2.446, 'front_overhang': 0.730,
        'belt_front': 0.930, 'belt_rear': 0.975, 'nose_z': 0.840,
        'ws_y': -0.62, 'a_y': -0.17, 'c_y': 1.45,
        'wheel_r': 0.285, 'wheel_w': 0.175, 'sill_z': 0.260, 'arch_h': 0.100,
        'tumblehome': 0.870,
        'taper': [(-1.0, 0.90), (-0.80, 0.96), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.96), (1.0, 0.90)],
        'bumper': 'black', 'lamp_w': 0.33, 'lamp_h': 0.12, 'lamp_d': 0.07,
        'lamp_xf': 0.64, 'tail_w': 0.20, 'tail_h': 0.22, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.46, 'grille_h': 0.09, 'grille_zoff': 0.02,
    },
    'fiesta_mk5': {
        'prefix': 'FordFiestaMk5', 'slug': 'ford-fiesta-mk5',
        'title': 'Ford Fiesta Mk5, 2002-2008',
        'L': 3.918, 'W': 1.685, 'H': 1.464,
        'WB': 2.486, 'front_overhang': 0.760,
        'belt_front': 0.975, 'belt_rear': 1.030, 'nose_z': 0.900,
        'ws_y': -0.66, 'a_y': -0.14, 'c_y': 1.50,
        'wheel_r': 0.305, 'wheel_w': 0.190, 'sill_z': 0.280, 'arch_h': 0.100,
        'tumblehome': 0.855,
        'taper': [(-1.0, 0.88), (-0.80, 0.95), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.95), (1.0, 0.89)],
        'bumper': 'paint', 'lamp_w': 0.34, 'lamp_h': 0.13, 'lamp_d': 0.08,
        'lamp_xf': 0.65, 'tail_w': 0.21, 'tail_h': 0.22, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.48, 'grille_h': 0.10, 'grille_zoff': 0.02,
    },
    'fiesta_mk6': {
        'prefix': 'FordFiestaMk6', 'slug': 'ford-fiesta-mk6',
        'title': 'Ford Fiesta Mk6, 2008-2017',
        'L': 3.950, 'W': 1.722, 'H': 1.475,
        'WB': 2.489, 'front_overhang': 0.780,
        'belt_front': 0.995, 'belt_rear': 1.060, 'nose_z': 0.915,
        'ws_y': -0.72, 'a_y': -0.13, 'c_y': 1.56,
        'wheel_r': 0.310, 'wheel_w': 0.200, 'sill_z': 0.285, 'arch_h': 0.100,
        'tumblehome': 0.850,
        'taper': [(-1.0, 0.87), (-0.80, 0.94), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.95), (1.0, 0.89)],
        'bumper': 'paint', 'lamp_w': 0.35, 'lamp_h': 0.13, 'lamp_d': 0.09,
        'lamp_xf': 0.66, 'tail_w': 0.22, 'tail_h': 0.22, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.48, 'grille_h': 0.12, 'grille_zoff': 0.03,
    },
    'fiesta_mk7': {
        'prefix': 'FordFiestaMk7', 'slug': 'ford-fiesta-mk7',
        'title': 'Ford Fiesta Mk7, 2017-2023',
        'L': 4.040, 'W': 1.734, 'H': 1.483,
        'WB': 2.493, 'front_overhang': 0.790,
        'belt_front': 1.005, 'belt_rear': 1.075, 'nose_z': 0.920,
        'ws_y': -0.80, 'a_y': -0.16, 'c_y': 1.66,
        'wheel_r': 0.315, 'wheel_w': 0.205, 'sill_z': 0.290, 'arch_h': 0.100,
        'tumblehome': 0.840,
        'taper': [(-1.0, 0.86), (-0.80, 0.93), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.95), (1.0, 0.89)],
        'bumper': 'paint', 'lamp_w': 0.35, 'lamp_h': 0.13, 'lamp_d': 0.09,
        'lamp_xf': 0.66, 'tail_w': 0.22, 'tail_h': 0.23, 'tail_d': 0.06,
        'tail_xf': 0.72, 'grille_w': 0.50, 'grille_h': 0.14, 'grille_zoff': 0.03,
    },
    # BMC 1100/1300 (ADO16), the Austin/Morris 1100/1300 volume cars. Dimensions:
    # Wikipedia BMC ADO16 infobox (L 3,725, W 1,534, H 1,346, wheelbase 2,375 mm).
    # Front overhang, belt/nose heights, cabin stations and wheel size are the
    # model interpretation of the reference photographs and the visible
    # proportions of the Mk.I saloon (short bonnet, forward-set cabin, low
    # waistline, small 12 in wheels). The front end is the Mk.I form: round
    # headlamps with a narrow central grille and a chrome bumper. The bumper
    # material is overridden to chrome by the caller before export; no other
    # SPECS entry is affected.
    'bmc1100': {
        'prefix': 'BMC1100', 'slug': 'bmc1100',
        'title': 'BMC 1100/1300 (ADO16), 1962-1974',
        'L': 3.725, 'W': 1.534, 'H': 1.346,
        'WB': 2.375, 'front_overhang': 0.630,
        'belt_front': 0.920, 'belt_rear': 0.940, 'nose_z': 0.800,
        'ws_y': -0.88, 'a_y': -0.42, 'c_y': 1.35,
        'wheel_r': 0.275, 'wheel_w': 0.155, 'sill_z': 0.245, 'arch_h': 0.100,
        'tumblehome': 0.885,
        'taper': [(-1.0, 0.93), (-0.80, 0.98), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.98), (1.0, 0.93)],
        'bumper': 'black', 'lamp_w': 0.22, 'lamp_h': 0.15, 'lamp_d': 0.07,
        'lamp_xf': 0.62, 'tail_w': 0.17, 'tail_h': 0.22, 'tail_d': 0.06,
        'tail_xf': 0.74, 'grille_w': 0.45, 'grille_h': 0.10, 'grille_zoff': 0.03,
    },
    # Ford Anglia 100E (1953-1959). Dimensions: the Wikipedia Ford Anglia 100E
    # infobox (L 151.75 in = 3,854 mm; W 60.5 in = 1,537 mm and H 57.25 in =
    # 1,454 mm from The Motor, 1954; wheelbase 87 in = 2,210 mm from Culshaw and
    # Horrobin). Shape measured 2026-11-15 from Wikimedia Commons photographs and
    # recorded in ai/temp/anglia-shape-spec.md: side profile "Ford Anglia 100E
    # (1958) (49383021388).jpg"; rear three-quarter "1956 Ford Anglia 100E 1.2
    # Rear (1).jpg", with prior-run references for cross-checking. The photographed
    # form is the 1957-59 (101E) larger-window body, which shares the 1953-59
    # body shell.
    # Measured: long front overhang (0.94 m) and short rear overhang (0.70 m) —
    # the reverse of this entry's original 0.700 m assumption; cabin set far
    # forward (cowl 0.22 m behind the front axle); high roof to y +0.81; a large
    # upright backlight to the boot-lid front edge at y +0.95; a high, long,
    # nearly level boot deck (1.05 m down to 1.03 m) ending at y +1.75; a
    # strongly rounded tail turning under to the bumper. Small vertical lamps
    # low on the rear wing's trailing face.
    # bumper 'chrome': the builder builds the slim chromed bar of the period
    # (bumper_z 0.470, section scaled 0.45 in Z).
    'anglia_100e': {
        'prefix': 'FordAnglia100E', 'slug': 'ford-anglia-100e',
        'title': 'Ford Anglia 100E, 1953-1959',
        'L': 3.854, 'W': 1.537, 'H': 1.454,
        'WB': 2.210, 'front_overhang': 0.940,
        'belt_front': 0.940, 'belt_rear': 1.030, 'nose_z': 0.845,
        'ws_y': -0.770, 'a_y': -0.400, 'c_y': 0.810,
        'backlight_base_y': 0.950,
        'deck_front_z': 1.050, 'deck_rear_y': 1.750, 'deck_rear_z': 1.030,
        'tail_y': 1.850, 'tail_z': 0.420,
        'wheel_r': 0.285, 'wheel_w': 0.155, 'sill_z': 0.235, 'arch_h': 0.100,
        'tumblehome': 0.930,
        'taper': [(-1.0, 0.93), (-0.80, 0.98), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.98), (1.0, 0.93)],
        'bumper': 'chrome', 'bumper_z': 0.470, 'bumper_scale_z': 0.45,
        'lamp_w': 0.17, 'lamp_h': 0.17, 'lamp_d': 0.07, 'lamp_xf': 0.62,
        'tail_w': 0.08, 'tail_h': 0.18, 'tail_xf': 0.69,
        'tail_lamp_x': 0.500, 'tail_lamp_z': 0.620, 'tail_lamp_w': 0.080,
        'tail_lamp_h': 0.180, 'tail_d': 0.05, 'rear_plate_z': 0.600,
        'grille_w': 0.55, 'grille_h': 0.13, 'grille_zoff': 0.090,
    },
    # Ford Anglia 105E (1959-1967). Dimensions: the Ford Anglia 105E Saloon
    # Instruction Book general specification (wheelbase 7 ft 6 1/2 in = 2,299 mm;
    # overall length 12 ft 9 1/2 in = 3,900 mm; overall width 4 ft 9 1/8 in =
    # 1,451 mm; overall height unladen 4 ft 8 5/8 in = 1,436 mm). The Motor's
    # 1959 road test gives 154 x 56 x 56 in (3,912 x 1,422 x 1,422 mm), which is
    # what the Wikipedia infobox carries; the maker's figures are used here.
    # Shape measured 2026-11-15 from Wikimedia Commons photographs and recorded
    # in ai/temp/anglia-shape-spec.md: side profile "1963 Ford Anglia 105E Saloon
    # (15316029686).jpg"; rear three-quarter "1963 Ford Anglia Deluxe
    # (6528157381).jpg" and "Ford Anglia (41839735852).jpg"; straight rear "Ford
    # Anglia 105E Deluxe (1960) (49642434293).jpg".
    # Measured rear: the roof ends at y +0.424 with a hard trailing edge; a single
    # backlight panel drops 0.31 m to the boot-lid front edge at y +0.871 (44-55
    # degrees from vertical, base rearward; the run is the spec's one residual
    # uncertainty, settled by Gate B overlay); a flat boot deck then runs from
    # y +0.871 to +1.794, falling 1.11 m to 0.99 m, with a low fin ridge along the
    # rear wings; a near-vertical tail panel to y +1.868 at z 0.65 with the plate
    # and tall outboard lamps on it. This replaces the earlier cabin whose last
    # loft band reached the rear cap (which read as a hatchback).
    # bumper 'chrome': the builder builds the slim chromed bar (bumper_z 0.585).
    'anglia_105e': {
        'prefix': 'FordAnglia105E', 'slug': 'ford-anglia-105e',
        'title': 'Ford Anglia 105E, 1959-1967',
        'L': 3.900, 'W': 1.451, 'H': 1.436,
        'WB': 2.299, 'front_overhang': 0.720,
        'belt_front': 0.900, 'belt_rear': 0.990, 'nose_z': 0.830,
        'ws_y': -0.940, 'a_y': -0.573, 'c_y': 1.280,
        'backlight_base_y': 1.400,
        'deck_front_z': 1.150, 'deck_rear_y': 1.794, 'deck_rear_z': 1.000,
        'tail_y': 1.868, 'tail_z': 0.650,
        'fin_h': 0.030, 'fin_len': 0.55,
        'wheel_r': 0.285, 'wheel_w': 0.155, 'sill_z': 0.235, 'arch_h': 0.100,
        'tumblehome': 0.930,
        'taper': [(-1.0, 0.92), (-0.80, 0.97), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.98), (1.0, 0.92)],
        'bumper': 'chrome', 'bumper_z': 0.585, 'bumper_scale_z': 0.45,
        'lamp_w': 0.18, 'lamp_h': 0.18, 'lamp_d': 0.07, 'lamp_xf': 0.62,
        'tail_w': 0.10, 'tail_h': 0.20, 'tail_xf': 0.62,
        'tail_lamp_x': 0.450, 'tail_lamp_z': 0.840, 'tail_lamp_w': 0.100,
        'tail_lamp_h': 0.200, 'tail_d': 0.05, 'rear_plate_z': 0.660,
        'grille_w': 0.50, 'grille_h': 0.17, 'grille_zoff': 0.085,
    },
    # Ford Escort Mk2 (1975-1980). Dimensions: the Wikipedia 'Ford Escort
    # (Europe)' second-generation infobox, whose figures are referenced to
    # Autocar, 1975: wheelbase 94.5 in = 2,400 mm; overall length 156.5 in =
    # 3,975 mm (saloon; the estate is 163 in = 4,140 mm); width 61.8 in =
    # 1,570 mm; height 55.65 in = 1,414 mm; kerb weight 1,940 lb = 880 kg.
    # Shape fields are the model interpretation of period front/side
    # photographs: a squared-off three-box saloon, much flatter-sided and
    # more upright than the Mk1, with a long boot, a high scuttle, a wide
    # shallow grille between rectangular headlamps and 12-13 in wheels.
    # bumper 'black': the caller overrides the bumper material to chrome and
    # scales the bumper bars down in Z (period chromed bumper), as for bmc1100
    # and the Anglias.
    'escort_mk2': {
        'prefix': 'FordEscortMk2', 'slug': 'ford-escort-mk2',
        'title': 'Ford Escort Mk2, 1975-1980',
        'L': 3.975, 'W': 1.570, 'H': 1.414,
        'WB': 2.400, 'front_overhang': 0.700,
        'belt_front': 0.930, 'belt_rear': 0.960, 'nose_z': 0.830,
        'ws_y': -0.72, 'a_y': -0.32, 'c_y': 1.25,
        'wheel_r': 0.280, 'wheel_w': 0.165, 'sill_z': 0.245, 'arch_h': 0.100,
        'tumblehome': 0.895,
        'taper': [(-1.0, 0.94), (-0.80, 0.98), (-0.40, 1.0), (0.0, 1.0),
                  (0.45, 1.0), (0.80, 0.98), (1.0, 0.94)],
        'bumper': 'black', 'lamp_w': 0.30, 'lamp_h': 0.14, 'lamp_d': 0.07,
        'lamp_xf': 0.64, 'tail_w': 0.15, 'tail_h': 0.28, 'tail_d': 0.06,
        'tail_xf': 0.75, 'grille_w': 0.52, 'grille_h': 0.09, 'grille_zoff': 0.02,
    },
}


def _rgb(r, g, b):
    return (r, g, b, 1.0)


COLOURS = {
    'paint': _rgb(0.75, 0.03, 0.04),
    'glass': _rgb(0.008, 0.010, 0.014),
    'tyre': _rgb(0.012, 0.012, 0.012),
    'hub': _rgb(0.55, 0.55, 0.57),
    'lamp': _rgb(1.0, 0.97, 0.86),
    'tail': _rgb(0.70, 0.02, 0.02),
    'grille': _rgb(0.035, 0.035, 0.040),
    'bumper': _rgb(0.045, 0.045, 0.048),
    'chrome': _rgb(0.62, 0.62, 0.65),
    'plate': _rgb(0.88, 0.88, 0.84),
}


def clear():
    """Remove every object and orphaned datablock from the live scene."""
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras,
                 bpy.data.lights, bpy.data.curves):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)
    scn = bpy.context.scene
    scn.unit_settings.system = 'METRIC'
    scn.unit_settings.scale_length = 1.0


def material(name, rgba, roughness=0.45, metallic=0.0):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    bsdf = next((n for n in nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if bsdf is not None:
        bsdf.inputs['Base Color'].default_value = rgba
        bsdf.inputs['Roughness'].default_value = roughness
        bsdf.inputs['Metallic'].default_value = metallic
    mat.diffuse_color = rgba
    return mat


def add_mesh(name, verts, faces, mats, face_mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    if len(face_mats) != len(me.polygons):
        raise RuntimeError('%s: %d face materials for %d faces' %
                           (name, len(face_mats), len(me.polygons)))
    for i, p in enumerate(me.polygons):
        p.material_index = face_mats[i]
        p.use_smooth = False
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return ob


def box(cx, cy, cz, sx, sy, sz):
    """Axis-aligned box: returns (verts, faces) with faces in a fixed order."""
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy - sy / 2, cy + sy / 2
    z0, z1 = cz - sz / 2, cz + sz / 2
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
         (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1),
         (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return v, f


def add_boxes(name, boxes, mats):
    """boxes: list of (box_args, material_index)."""
    verts, faces, fm = [], [], []
    for args, mi in boxes:
        v, f = box(*args)
        off = len(verts)
        verts.extend(v)
        faces.extend(tuple(i + off for i in face) for face in f)
        fm.extend([mi] * len(f))
    return add_mesh(name, verts, faces, mats, fm)


def _smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def _interp(points, t):
    if t <= points[0][0]:
        return points[0][1]
    for i in range(len(points) - 1):
        a, b = points[i], points[i + 1]
        if a[0] <= t <= b[0]:
            f = _smoothstep((t - a[0]) / (b[0] - a[0]))
            return a[1] + (b[1] - a[1]) * f
    return points[-1][1]


def _taper(s, y):
    return _interp(s['taper'], 2.0 * y / s['L'])


def _fa(s):
    return -s['L'] / 2.0 + s['front_overhang']


def _ra(s):
    return _fa(s) + s['WB']


def _rs(s):
    return s['L'] / 2.0 - 0.02


def _tail_y(s):
    """Station of the body's rear panel (the tail panel's bottom edge).

    Cars with a boot-deck profile (SPECS key deck_front_z) end their hull at
    tail_y and close it with a tail panel; every other car keeps the old
    rear cap at L/2 - 0.02 (see _deck_z).
    """
    return s.get('tail_y', _rs(s))


def _deck_z(s, y):
    belt_front = s['belt_front']
    nose_z = s['nose_z']
    if y <= s['ws_y']:
        f = _smoothstep((y + s['L'] / 2.0) / (s['ws_y'] + s['L'] / 2.0))
        return nose_z + (belt_front - nose_z) * f
    if 'deck_front_z' not in s:
        belt_rear = s['belt_rear']
        if y <= _rs(s):
            f = (y - s['ws_y']) / (_rs(s) - s['ws_y'])
            return belt_front + (belt_rear - belt_front) * f
        f = (y - _rs(s)) / (s['L'] / 2.0 - _rs(s))
        return belt_rear + (belt_rear - 0.02 - belt_rear) * f
    # Boot-deck profile: scuttle -> deck front (boot-lid front edge) ->
    # deck rear (tail-panel top) -> tail-panel bottom at tail_y.
    b = s['backlight_base_y']
    df = s['deck_front_z']
    dr_y, dr_z = s['deck_rear_y'], s['deck_rear_z']
    t_z = s['tail_z']
    if y <= b:
        f = _smoothstep((y - s['ws_y']) / max(1e-6, (b - s['ws_y'])))
        return belt_front + (df - belt_front) * f
    if y <= dr_y:
        f = (y - b) / max(1e-6, (dr_y - b))
        return df + (dr_z - df) * f
    if y <= s['tail_y']:
        f = (y - dr_y) / max(1e-6, (s['tail_y'] - dr_y))
        return dr_z + (t_z - dr_z) * f
    return t_z


def _fin_rise(s, y):
    """Height of the rear-wing top ridge above the deck (0 unless fin_h is set)."""
    h = s.get('fin_h', 0.0)
    if h <= 0.0:
        return 0.0
    y0 = s['deck_rear_y'] - s.get('fin_len', 0.55)
    if y <= y0:
        return 0.0
    f = (y - y0) / max(1e-6, s['deck_rear_y'] - y0)
    return h * _smoothstep(min(1.0, f))


def _under_z(s, y):
    z = s['sill_z']
    for cy in (_fa(s), _ra(s)):
        d = abs(y - cy) / 0.42
        if d < 1.0:
            z = max(z, s['sill_z'] + s['arch_h'] * (1.0 - d * d))
    return z


def _hull_stations(s):
    L = s['L']
    fa, ra = _fa(s), _ra(s)
    rs = _rs(s)
    ys = [-L / 2.0, -L / 2.0 + 0.04, -L / 2.0 + 0.14,
          fa - 0.42, fa, fa + 0.42,
          s['ws_y'] - 0.15, s['ws_y'],
          (s['ws_y'] + s['a_y']) / 2.0, s['a_y'],
          (s['a_y'] + s['c_y']) / 2.0, s['c_y'],
          rs - 0.15, rs,
          ra - 0.42, ra, ra + 0.42,
          L / 2.0 - 0.10, L / 2.0]
    if 'deck_front_z' in s:
        # Boot-deck profile: the hull ends at the tail panel, with explicit
        # stations at the boot-lid front edge, mid-deck and the tail-panel top.
        b, dr_y, t_y = (s['backlight_base_y'], s['deck_rear_y'], s['tail_y'])
        ys = [y for y in ys if y < t_y - 1e-6]
        ys += [b, (b + dr_y) / 2.0, dr_y, t_y - 0.006, t_y]
    out = []
    for y in sorted(ys):
        if not out or y - out[-1] > 1e-5:
            out.append(y)
    return out


def build_hull(s, mats, pref):
    ys = _hull_stations(s)
    verts, faces, fm = [], [], []
    rings = []
    for y in ys:
        z0 = _under_z(s, y)
        z1 = _deck_z(s, y)
        z1o = z1 + _fin_rise(s, y)
        hwmax = s['W'] / 2.0 * _taper(s, y)
        hw0 = hwmax * 0.97
        hwtop = hwmax * 0.965
        zlow = z0 + 0.22 * (z1 - z0)
        ring = [
            (0.0, y, z0),
            (0.55 * hw0, y, z0),
            (hw0, y, z0 + 0.02),
            (hwmax, y, zlow),
            (hwtop, y, z1o),
            (0.0, y, z1),
            (-hwtop, y, z1o),
            (-hwmax, y, zlow),
            (-hw0, y, z0 + 0.02),
            (-0.55 * hw0, y, z0),
        ]
        rings.append(ring)
    for ring in rings:
        verts.extend(ring)
    n = len(rings[0])
    for i in range(len(rings) - 1):
        a = i * n
        b = (i + 1) * n
        for j in range(n):
            k = (j + 1) % n
            faces.append((a + j, b + j, b + k, a + k))
            # underside (edges 9-0-1 and 8-9) dark, everything else paint
            if j in (8, 9, 0):
                fm.append(1)
            else:
                fm.append(0)
    # caps
    faces.append(tuple(range(n - 1, -1, -1)))
    fm.append(0)
    base = (len(rings) - 1) * n
    faces.append(tuple(base + j for j in range(n)))
    fm.append(0)
    return add_mesh(pref + '_Hull', verts, faces, mats, fm)


def build_cabin(s, mats, pref):
    ws, a, c = s['ws_y'], s['a_y'], s['c_y']
    bl = s.get('backlight_base_y')
    if bl is None:
        ys = [ws, a, (a + c) / 2.0, c, _rs(s)]
    else:
        ys = [ws, a, (a + c) / 2.0, c]
    ring_z = []
    for y in ys:
        zb = _deck_z(s, y) - 0.012
        if y <= ws + 1e-6:
            zt = zb + 0.004
        elif bl is None and y >= _rs(s) - 1e-6:
            zt = zb + 0.004
        else:
            # roof edge follows a shallow arc along the roof
            f = (y - a) / max(1e-6, (c - a))
            arc = math.sin(math.pi * max(0.0, min(1.0, f))) * 0.006
            zt = s['H'] - 0.015 + arc
        ring_z.append((zb, zt))

    def section(y, zb, zt):
        hb = s['W'] / 2.0 * _taper(s, y) * 0.965 - 0.030
        if zt - zb < 0.01:
            ht = hb
        else:
            ht = hb * s['tumblehome']
        hm = (hb + ht) / 2.0 * 0.995
        zm = (zb + zt) / 2.0
        crown = 0.009 if (a - 1e-6) < y < (c + 1e-6) else 0.0
        return [(0.0, y, zb), (hb, y, zb), (hm, y, zm), (ht, y, zt),
                (0.0, y, zt + crown), (-ht, y, zt), (-hm, y, zm), (-hb, y, zb)]

    verts, faces, fm = [], [], []
    rings = []
    for y, (zb, zt) in zip(ys, ring_z):
        rings.append(section(y, zb, zt))
    for ring in rings:
        verts.extend(ring)
    n = 8
    # face order per band: right lower, right upper, roof right, roof left,
    # left upper, left lower, base right, base left
    for i in range(len(rings) - 1):
        a0 = i * n
        b0 = (i + 1) * n
        if bl is None:
            screen = (i == 0 or i == len(rings) - 2)
        else:
            # only the windscreen band is a screen band; the roof band behind
            # it carries side glass and a painted roof
            screen = (i == 0)
        for j in range(n):
            k = (j + 1) % n
            faces.append((a0 + j, b0 + j, b0 + k, a0 + k))
            if j in (3, 4):
                fm.append(1 if screen else 0)      # screen glass, roof paint
            elif j in (1, 2, 5, 6):
                fm.append(0 if screen else 1)      # pillars paint, side glass
            else:
                fm.append(0)
    faces.append(tuple(range(n - 1, -1, -1)))
    fm.append(0)
    if bl is None:
        base = (len(rings) - 1) * n
        faces.append(tuple(base + j for j in range(n)))
        fm.append(0)
    else:
        # Backlight cap: bridge the roof's rear edge (station c, roof height) to
        # the boot-lid front edge (station backlight_base_y, deck height). The
        # cap's top faces are glass; its side triangles are the C-pillars.
        # backlight_base_y < c gives a reverse-rake (forward-leaning) screen;
        # backlight_base_y > c gives a conventional one.
        zb_b = _deck_z(s, bl) - 0.012
        base_ring = section(bl, zb_b, zb_b + 0.001)
        off = len(verts)
        verts.extend(base_ring)
        last = (len(rings) - 1) * n
        for j in range(n):
            k = (j + 1) % n
            faces.append((last + j, off + j, off + k, last + k))
            fm.append(1 if j in (3, 4) else 0)
        faces.append(tuple(off + j for j in range(n)))
        fm.append(0)
    return add_mesh(pref + '_Cabin', verts, faces, mats, fm)


def build_wheel(name, cx, cy, cz, r, w, mats):
    """Wheel with axis along X; outer face at cx (signed), hubcap proud of it."""
    seg = 16
    xo = cx
    xi = cx - math.copysign(w, cx)
    rh = r * 0.55
    xh = xo + math.copysign(0.008, cx)
    verts = []
    for x in (xo, xi):
        for i in range(seg):
            th = 2.0 * math.pi * i / seg
            verts.append((x, cy + r * math.cos(th), cz + r * math.sin(th)))
    hub0 = len(verts)
    for x in (xo, xh):
        for i in range(seg):
            th = 2.0 * math.pi * i / seg
            verts.append((x, cy + rh * math.cos(th), cz + rh * math.sin(th)))
    faces, fm = [], []
    for i in range(seg):
        j = (i + 1) % seg
        faces.append((i, j, seg + j, seg + i))                      # tread
        fm.append(0)
        faces.append((hub0 + i, hub0 + j, hub0 + seg + j, hub0 + seg + i))
        fm.append(1)                                                # hub rim
        faces.append((i, hub0 + i, hub0 + j, j))
        fm.append(0)                                                # outer annulus
    faces.append(tuple(range(seg, 2 * seg)))                        # inner wall
    fm.append(0)
    faces.append(tuple(hub0 + seg + i for i in range(seg)))          # hub face
    fm.append(1)
    return add_mesh(name, verts, faces, mats, fm)


def build(spec_name):
    s = SPECS[spec_name]
    clear()
    p = s['prefix']

    mats = [
        material(p + 'Paint', COLOURS['paint']),
        material(p + 'Glass', COLOURS['glass'], roughness=0.15),
        material(p + 'Tyre', COLOURS['tyre'], roughness=0.9),
        material(p + 'Hub', COLOURS['hub'], roughness=0.35, metallic=0.4),
        material(p + 'Lamp', COLOURS['lamp'], roughness=0.2),
        material(p + 'Tail', COLOURS['tail'], roughness=0.25),
        material(p + 'Grille', COLOURS['grille'], roughness=0.7),
        material(p + 'Bumper', COLOURS['bumper'], roughness=0.75),
        material(p + 'Plate', COLOURS['plate'], roughness=0.6),
        material(p + 'Chrome', COLOURS['chrome'], roughness=0.18, metallic=0.9),
    ]
    paint, glass, tyre, hub, lamp, tail, grille, bumper, plate, chrome = range(10)

    build_hull(s, [mats[0], mats[7]], p)
    build_cabin(s, [mats[0], mats[1]], p)

    L, W = s['L'], s['W']
    fa, ra = _fa(s), _ra(s)
    wx = W / 2.0 - 0.045
    for tag, cy, sx in (('FL', fa, 1), ('FR', fa, -1),
                        ('RL', ra, 1), ('RR', ra, -1)):
        build_wheel('%s_Wheel_%s' % (p, tag), sx * wx, cy, s['wheel_r'],
                    s['wheel_r'], s['wheel_w'], [mats[2], mats[3]])

    # Lamps, grille, bumpers, plates.
    # Every attached detail protrudes at least 6 mm beyond the body face it
    # covers, and its back face sits inside the body. Coplanar faces at the
    # nose/tail cap are what produced z-fighting in the first Corsa F build.
    LAMP_PROUD = 0.006
    lamp_y = -L / 2.0 - LAMP_PROUD + s['lamp_d'] / 2.0
    hw_lamp = W / 2.0 * _taper(s, -L / 2.0 + s['lamp_d'] / 2.0)
    lamp_outer = hw_lamp * 0.96
    lamp_w = min(s['lamp_w'], 2.0 * lamp_outer * 0.47)
    lamp_cx = lamp_outer - lamp_w / 2.0
    lamp_cz = s['nose_z'] - 0.01 - s['lamp_h'] / 2.0
    add_boxes(p + '_Headlamp_L', [((lamp_cx, lamp_y,
                                    lamp_cz, lamp_w, s['lamp_d'],
                                    s['lamp_h']), 0)], [mats[lamp]])
    add_boxes(p + '_Headlamp_R', [((-lamp_cx, lamp_y,
                                    lamp_cz, lamp_w, s['lamp_d'],
                                    s['lamp_h']), 0)], [mats[lamp]])

    ty = _tail_y(s)
    if 'tail_lamp_z' in s:
        # Explicitly placed lamps (high, outboard, on the tail panel/fin).
        tail_y = ty + LAMP_PROUD - s['tail_d'] / 2.0
        tail_cx = s['tail_lamp_x']
        tail_w = s['tail_lamp_w']
        tail_cz = s['tail_lamp_z']
        tail_h = s['tail_lamp_h']
    else:
        tail_y = L / 2.0 + LAMP_PROUD - s['tail_d'] / 2.0
        hw_tail = W / 2.0 * _taper(s, L / 2.0 - s['tail_d'] / 2.0)
        tail_outer = hw_tail * 0.94
        tail_w = min(s['tail_w'], 2.0 * tail_outer * 0.40)
        tail_cx = tail_outer - tail_w / 2.0
        tail_cz = s['belt_rear'] - s['tail_h'] / 2.0 - 0.01
        tail_h = s['tail_h']
    add_boxes(p + '_Taillamp_L', [((tail_cx, tail_y,
                                    tail_cz, tail_w, s['tail_d'],
                                    tail_h), 0)], [mats[tail]])
    add_boxes(p + '_Taillamp_R', [((-tail_cx, tail_y,
                                    tail_cz, tail_w, s['tail_d'],
                                    tail_h), 0)], [mats[tail]])

    gz = s['nose_z'] - s['grille_zoff'] - s['grille_h'] / 2.0
    gw = s['grille_w'] * 2.0 * (W / 2.0 * _taper(s, -L / 2.0 + 0.03))
    add_boxes(p + '_Grille', [((0.0, -L / 2.0 - 0.008 + 0.025, gz,
                                gw, 0.05, s['grille_h']), 0)],
              [mats[grille]])

    # Bumpers: body-colour or black upper section plus a black lower lip.
    # Width is taken from the inner end of the bumper, where the body is widest:
    # the bumper then wraps the corner and is visible as a band on the side,
    # instead of being hidden inside the body and appearing as a detached blob.
    # The two boxes overlap in Z so no horizontal faces are coplanar.
    bz = s.get('bumper_z', 0.475)
    bsz = s.get('bumper_scale_z', 1.0)
    if s['bumper'] == 'chrome':
        upper = 2
        lower = 2
    elif s['bumper'] == 'paint':
        upper = 0
        lower = 1
    else:
        upper = 1
        lower = 1
    for end, sy in (('F', -1), ('R', 1)):
        if end == 'R' and 'tail_y' in s:
            # The rear bar rides just behind the tail panel (a body ending
            # forward of L/2 must not leave the bumper floating).
            yc = s['tail_y'] + 0.008
        else:
            yc = sy * (L / 2.0 - 0.05)
        y_inner = yc - sy * 0.05
        bw = 2.0 * (W / 2.0 * _taper(s, y_inner)) * 1.01
        add_boxes(p + '_Bumper_' + end, [
            ((0.0, yc, bz, bw, 0.10, 0.25 * bsz), upper),
            ((0.0, yc, bz - 0.175 * bsz, bw * 0.985, 0.10, 0.14 * bsz), lower),
        ], [mats[paint], mats[bumper], mats[chrome]])
        # shift the bumper forward/back so its outer face is 12 mm proud
        ob = bpy.data.objects[p + '_Bumper_' + end]
        for v in ob.data.vertices:
            v.co.y += sy * 0.012

    add_boxes(p + '_Plate_F', [((0.0, -L / 2.0 - 0.014, 0.40,
                                0.30, 0.016, 0.07), 0)], [mats[plate]])
    add_boxes(p + '_Plate_R', [((0.0, ty + 0.014, s.get('rear_plate_z', 0.40),
                                0.30, 0.016, 0.07), 0)], [mats[plate]])

    return report()


def world_bbox(ob):
    xs, ys, zs = [], [], []
    for v in ob.data.vertices:
        w = ob.matrix_world @ v.co
        xs.append(w.x)
        ys.append(w.y)
        zs.append(w.z)
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def report():
    rows = []
    gmin = [1e9, -1e9, 1e9, -1e9, 1e9, -1e9]
    for ob in sorted([o for o in bpy.data.objects if o.type == 'MESH'],
                     key=lambda o: o.name):
        b = world_bbox(ob)
        rows.append('%s verts=%d faces=%d x[%.3f..%.3f] y[%.3f..%.3f] z[%.3f..%.3f]'
                    % (ob.name, len(ob.data.vertices), len(ob.data.polygons),
                       b[0], b[1], b[2], b[3], b[4], b[5]))
        gmin[0] = min(gmin[0], b[0]); gmin[1] = max(gmin[1], b[1])
        gmin[2] = min(gmin[2], b[2]); gmin[3] = max(gmin[3], b[3])
        gmin[4] = min(gmin[4], b[4]); gmin[5] = max(gmin[5], b[5])
    rows.append('TOTAL objects=%d x[%.3f..%.3f] y[%.3f..%.3f] z[%.3f..%.3f]'
                % (len([o for o in bpy.data.objects if o.type == 'MESH']),
                   gmin[0], gmin[1], gmin[2], gmin[3], gmin[4], gmin[5]))
    text = '\n'.join(rows)
    print(text)
    return text


def export_pak_dae(dae_path, master_path):
    """Scale the current (metres) scene to pak units, export .dae, reload master."""
    if not os.path.isabs(dae_path):
        raise RuntimeError('dae path must be absolute')
    objs = [o for o in bpy.data.objects if o.type == 'MESH']
    if not objs:
        raise RuntimeError('no mesh objects to export')
    for ob in objs:
        for v in ob.data.vertices:
            v.co.x *= FX
            v.co.y *= FY
            v.co.z *= FZ
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for ob in objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    # Run this in a fresh execute_blender_code call: the operator's poll needs a
    # window/3D-view context, which is absent in the same call as a file save
    # (observed 2026-11-15: 'context is incorrect' / window is None).
    bpy.ops.wm.collada_export(filepath=dae_path, selected=True,
                              check_existing=False)
    print('EXPORTED %s objects=%d' % (dae_path, len(objs)))
    bpy.ops.wm.open_mainfile(filepath=master_path)
    print('RELOADED %s' % master_path)
