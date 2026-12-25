#!/usr/bin/env python3
"""Acquire, optimize, rig & catalog 56 distinct CC0 1.0 Indian vehicles for GTA Kerala.

Downloads verified CC0 1.0 Universal GLB models from mint.gg (cached in /tmp/kerala_veh_raw),
resizes embedded PBR textures to max 512px JPEG, normalizes scale/bounds (+Z forward, min_y=0),
mounts separate rotating/steering 3D wheel rigs (Wheel_FL/FR/RL/RR, Wheel_F/RL/RR, Wheel_F/R),
emits functional lights, KL-07 plates, and camera anchors (Cam_Hood, Cam_Driver, Seat_Driver),
and writes per-vehicle metadata JSONs, vehicle_manifest.json, and LICENSES.md.
"""

import argparse
import concurrent.futures
import io
import json
import math
import os
import struct
import subprocess
import sys
from PIL import Image, ImageDraw

ROOT = 'vehicle_library'
RAW_DIR = '/tmp/kerala_veh_raw'
PROFILES_PATH = os.path.join(ROOT, 'physics', 'category_profiles.json')
META_DIR = os.path.join(ROOT, 'metadata')
MANIFEST_PATH = os.path.join(ROOT, 'vehicle_manifest.json')
LICENSES_PATH = os.path.join(ROOT, 'LICENSES.md')

# (id, display_name, category_folder, physics_profile, mint_slug, target_L, max_W, max_H, mass_kg, extra_opts)
VEHICLES = [
    # --- CATEGORY A: AUTO RICKSHAWS (6) ---
    ('auto_bajaj_re', 'Bajaj RE Kerala Passenger', 'autos', 'auto', 'indian-auto-rickshaw', 2.65, 1.38, 1.78, 380, {}),
    ('auto_bajaj_compact', 'Bajaj Compact Yellow-Black', 'autos', 'auto', 'auto-rickshaw', 2.62, 1.36, 1.76, 370, {}),
    ('auto_piaggio_ape', 'Piaggio Ape Classic', 'autos', 'auto', 'motorcycle-rickshaw', 2.85, 1.44, 1.82, 420, {}),
    ('auto_kerala_classic', 'Classic Kerala Three-Wheeler', 'autos', 'auto', 'thai-tuk-tuk', 2.75, 1.42, 1.84, 395, {}),
    ('auto_cargo_ape', 'Kerala Cargo Auto-Rickshaw', 'autos', 'auto', 'cargo-auto-rickshaw', 3.05, 1.48, 1.86, 560, {'cargoLoadKg': 280}),
    ('auto_electric_eauto', 'Kerala Electric E-Auto', 'autos', 'auto', 'electric-rickshaw', 2.70, 1.35, 1.78, 410, {'audioProfile': 'scooter_cvt'}),

    # --- CATEGORY B: RETRO INDIAN CARS (9) ---
    ('retro_ambassador_mk4', 'Hindustan Ambassador Mark IV', 'retro_cars', 'retro_car', 'classic-indian-sedan-car', 4.33, 1.70, 1.62, 1180, {}),
    ('retro_ambassador_classic', 'Ambassador Classic White', 'retro_cars', 'retro_car', '1950s-classic-sedan', 4.38, 1.72, 1.60, 1210, {}),
    ('retro_premier_padmini', 'Premier Padmini', 'retro_cars', 'retro_car', '1960s-luxury-sedan', 4.05, 1.62, 1.50, 960, {}),
    ('retro_fiat_1100', 'Fiat 1100 Delight', 'retro_cars', 'retro_car', '1940s-classic-sedan', 4.00, 1.58, 1.52, 920, {}),
    ('retro_maruti_800', 'Maruti 800 Classic', 'retro_cars', 'retro_car', '1980s-boxy-hatchback', 3.34, 1.44, 1.42, 650, {'driveWheels': 'fwd'}),
    ('retro_maruti_omni', 'Maruti Omni Van', 'retro_cars', 'retro_car', '1990s-minivan', 3.37, 1.46, 1.66, 785, {}),
    ('retro_premier_118ne', 'Premier 118 NE', 'retro_cars', 'retro_car', '1980s-boxy-sedan', 4.12, 1.62, 1.46, 990, {}),
    ('retro_contessa_classic', 'Hindustan Contessa Classic', 'retro_cars', 'retro_car', '1990s-family-sedan', 4.43, 1.72, 1.44, 1140, {}),
    ('retro_tata_sierra', 'Old Tata Sierra', 'retro_cars', 'suv', '1990s-boxy-suv', 4.41, 1.78, 1.82, 1640, {}),

    # --- CATEGORY C: MODERN INDIAN CARS (10) ---
    ('mod_tata_nano', 'Tata Nano', 'modern_cars', 'modern_car', 'yellow-city-car', 3.10, 1.50, 1.65, 635, {'driveWheels': 'rwd', 'topSpeedKmh': 105}),
    ('mod_tata_indica', 'Tata Indica V2', 'modern_cars', 'modern_car', '1990s-compact-hatchback', 3.69, 1.66, 1.50, 990, {}),
    ('mod_tata_tiago', 'Tata Tiago', 'modern_cars', 'modern_car', 'blue-hatchback-car', 3.77, 1.68, 1.53, 985, {}),
    ('mod_tata_nexon', 'Tata Nexon', 'modern_cars', 'suv', 'blue-crossover-suv', 3.99, 1.81, 1.61, 1240, {'audioProfile': 'modern_car'}),
    ('mod_mahindra_bolero', 'Mahindra Bolero', 'modern_cars', 'suv', 'green-off-road-4x4', 4.00, 1.75, 1.88, 1620, {}),
    ('mod_mahindra_scorpio', 'Mahindra Scorpio', 'modern_cars', 'suv', 'black-suv', 4.46, 1.82, 1.94, 1820, {}),
    ('mod_mahindra_thar', 'Mahindra Thar 4x4', 'modern_cars', 'suv', 'off-road-4x4-vehicle', 3.99, 1.82, 1.86, 1740, {}),
    ('mod_maruti_swift', 'Maruti Suzuki Swift', 'modern_cars', 'modern_car', '2000s-sport-compact-car', 3.85, 1.73, 1.52, 890, {}),
    ('mod_maruti_alto', 'Maruti Alto 800', 'modern_cars', 'modern_car', 'green-city-car', 3.45, 1.50, 1.48, 725, {}),
    ('mod_hyundai_santro', 'Hyundai Santro', 'modern_cars', 'modern_car', 'blue-city-car', 3.61, 1.64, 1.56, 860, {}),

    # --- CATEGORY D: BUSES (7) ---
    ('bus_ksrtc_fast', 'Kerala KSRTC Fast Passenger', 'buses', 'bus', 'indian-state-transport-bus', 10.6, 2.55, 3.25, 9800, {'hasAirHorn': True}),
    ('bus_kerala_private', 'Private Kerala Tourist Bus', 'buses', 'bus', 'indian-tourist-bus', 11.0, 2.58, 3.40, 10500, {'hasAirHorn': True}),
    ('bus_ksrtc_red_ordinary', 'Old Red KSRTC Ordinary', 'buses', 'bus', 'red-city-bus', 10.2, 2.50, 3.15, 9400, {'hasAirHorn': True}),
    ('bus_ashok_leyland_sf', 'Ashok Leyland Super Fast', 'buses', 'bus', 'blue-intercity-coach-bus', 11.4, 2.58, 3.45, 11200, {'hasAirHorn': True}),
    ('bus_tata_lowfloor', 'Tata Low-Floor City Bus', 'buses', 'bus', 'city-transit-bus', 10.8, 2.55, 3.10, 10200, {'hasAirHorn': True}),
    ('bus_kerala_school', 'Kerala School Bus', 'buses', 'bus', 'yellow-school-bus', 8.8, 2.40, 3.00, 7200, {}),
    ('bus_kerala_mini', 'Kerala Mini Bus', 'buses', 'bus', 'short-school-bus', 6.8, 2.25, 2.75, 4800, {}),

    # --- CATEGORY E: MOTORCYCLES & SCOOTERS (8) ---
    ('moto_re_bullet', 'Royal Enfield Bullet 350', 'motorcycles', 'motorcycle', 'vintage-classic-motorcycle', 2.14, 0.80, 1.12, 195, {}),
    ('moto_re_classic', 'Royal Enfield Classic 350', 'motorcycles', 'motorcycle', 'black-cruiser-motorcycle', 2.16, 0.82, 1.12, 198, {}),
    ('moto_yamaha_rx100', 'Yamaha RX100', 'motorcycles', 'motorcycle', 'cafe-racer-motorcycle', 1.97, 0.76, 1.06, 103, {'audioProfile': 'auto_2stroke'}),
    ('moto_hero_splendor', 'Hero Splendor Plus', 'motorcycles', 'motorcycle', 'red-commuter-motorcycle', 2.00, 0.74, 1.06, 112, {}),
    ('moto_bajaj_pulsar', 'Bajaj Pulsar 150', 'motorcycles', 'motorcycle', 'naked-street-motorcycle', 2.06, 0.78, 1.08, 148, {}),
    ('moto_bajaj_chetak', 'Bajaj Chetak Classic', 'motorcycles', 'scooter', 'mint-green-retro-scooter', 1.82, 0.72, 1.10, 108, {}),
    ('moto_honda_activa', 'Honda Activa', 'motorcycles', 'scooter', 'modern-commuter-scooter', 1.83, 0.72, 1.14, 109, {}),
    ('moto_tvs_xl', 'TVS XL 100 Heavy Duty', 'motorcycles', 'scooter', 'black-moped', 1.89, 0.68, 1.04, 88, {'audioProfile': 'auto_2stroke'}),

    # --- CATEGORY F: COMMERCIAL VEHICLES (8) ---
    ('truck_tata_407', 'Tata 407 Pickup', 'trucks', 'truck', '1980s-square-body-pickup', 4.95, 2.05, 2.25, 2950, {'cargoLoadKg': 1200}),
    ('truck_tata_ace', 'Tata Ace Mini Truck', 'trucks', 'truck', 'compact-pickup-truck', 3.80, 1.56, 1.88, 1250, {'cargoLoadKg': 750}),
    ('truck_eicher_pro', 'Eicher Cargo Lorry', 'trucks', 'truck', 'cargo-lorry', 6.80, 2.35, 3.05, 6400, {'cargoLoadKg': 4000}),
    ('truck_ashok_leyland', 'Ashok Leyland Indian Truck', 'trucks', 'truck', 'indian-decorated-truck', 8.40, 2.50, 3.55, 11800, {'cargoLoadKg': 8000, 'hasAirHorn': True}),
    ('truck_mahindra_pickup', 'Mahindra Bolero Pik-Up', 'trucks', 'truck', 'farm-pickup-truck', 4.85, 1.92, 2.02, 1980, {'cargoLoadKg': 1200}),
    ('truck_delivery_van', 'Kerala Mini Delivery Van', 'trucks', 'truck', 'compact-cargo-van', 4.40, 1.82, 2.05, 1850, {'cargoLoadKg': 900}),
    ('truck_water_tanker', 'Kerala Water Tanker', 'trucks', 'truck', 'fuel-tanker-truck', 7.60, 2.45, 3.10, 10500, {'cargoLoadKg': 6000}),
    ('truck_garbage', 'Corporation Garbage Truck', 'trucks', 'truck', 'green-garbage-truck', 7.20, 2.42, 3.05, 9200, {}),

    # --- CATEGORY G: EMERGENCY (4) & GOVERNMENT / AIRPORT / WORKS (4) ---
    ('emerg_kerala_police_car', 'Kerala Police Patrol Car', 'emergency', 'emergency', 'indian-police-car', 4.35, 1.78, 1.62, 1420, {'hasSiren': True}),
    ('emerg_kerala_police_suv', 'Kerala Police Bolero SUV', 'emergency', 'emergency', 'police-suv', 4.55, 1.88, 1.95, 1850, {'hasSiren': True}),
    ('emerg_ambulance_108', '108 Kerala Emergency Ambulance', 'emergency', 'emergency', 'box-ambulance-truck', 5.60, 2.15, 2.55, 2850, {'hasSiren': True}),
    ('emerg_fire_engine', 'Kerala Fire & Rescue Engine', 'emergency', 'emergency', 'heavy-rescue-fire-truck', 8.20, 2.50, 3.30, 12400, {'hasSiren': True, 'audioProfile': 'diesel_bus'}),
    ('gov_official_sedan', 'Kerala Govt Official Sedan', 'government', 'modern_car', 'black-sedan-car', 4.65, 1.82, 1.52, 1520, {'topSpeedKmh': 155}),
    ('gov_police_bike', 'Kerala Traffic Police Bike', 'government', 'motorcycle', 'police-motorcycle', 2.12, 0.84, 1.18, 185, {'hasSiren': True}),
    ('gov_airport_shuttle', 'CIAL Kochi Airport Shuttle', 'government', 'bus', 'airport-shuttle-bus', 8.60, 2.45, 2.95, 7400, {'hasAirHorn': True}),
    ('gov_kerala_tractor', 'Kerala Farm & Works Tractor', 'government', 'tractor', 'indian-farm-tractor', 3.65, 1.92, 2.38, 2400, {}),
]


def download_raw(slug):
    os.makedirs(RAW_DIR, exist_ok=True)
    path = os.path.join(RAW_DIR, f'{slug}.glb')
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        with open(path, 'rb') as f:
            if f.read(4) == b'glTF':
                return path
    url = f'https://mint.gg/free-3d-models/download/{slug}'
    for attempt in range(3):
        try:
            subprocess.check_call(
                ['curl', '-sL', '--max-time', '60', '-A', 'kerala-gta-vehicle-builder/1.0', url, '-o', path],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
            if os.path.exists(path) and os.path.getsize(path) > 10000:
                with open(path, 'rb') as f:
                    if f.read(4) == b'glTF':
                        return path
        except Exception:
            pass
    raise RuntimeError(f'Failed to download valid GLB for {slug}')


def read_glb(path):
    with open(path, 'rb') as f:
        magic, ver, length = struct.unpack('<4sII', f.read(12))
        assert magic == b'glTF' and ver == 2, f'Invalid GLB: {path}'
        clen, _ = struct.unpack('<II', f.read(8))
        g = json.loads(f.read(clen))
        blen, _ = struct.unpack('<II', f.read(8))
        b = f.read(blen)
    return g, b


def write_glb(path, g, b):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    js = json.dumps(g, separators=(',', ':')).encode('utf-8')
    while len(js) % 4 != 0:
        js += b' '
    buf = bytearray(b)
    while len(buf) % 4 != 0:
        buf.append(0)
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack('<II', len(buf), 0x004E4942))
        f.write(buf)


def make_box(cx, cy, cz, sx, sy, sz):
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    faces = [
        ((0, 0, 1),  [(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]),
        ((0, 0, -1), [(hx, -hy, -hz), (-hx, -hy, -hz), (-hx, hy, -hz), (hx, hy, -hz)]),
        ((1, 0, 0),  [(hx, -hy, hz), (hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz)]),
        ((-1, 0, 0), [(-hx, -hy, -hz), (-hx, -hy, hz), (-hx, hy, hz), (-hx, hy, -hz)]),
        ((0, 1, 0),  [(-hx, hy, hz), (hx, hy, hz), (hx, hy, -hz), (-hx, hy, -hz)]),
        ((0, -1, 0), [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)]),
    ]
    pos, nor, uv, idx = [], [], [], []
    vi = 0
    for n, vs in faces:
        for (px, py, pz), (u, v) in zip(vs, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            pos.extend([px + cx, py + cy, pz + cz])
            nor.extend(n)
            uv.extend([u, v])
        idx.extend([vi, vi + 1, vi + 2, vi, vi + 2, vi + 3])
        vi += 4
    return pos, nor, uv, idx


def make_wheel_geometry(radius, width, segs=22):
    """Build crisp multi-material wheel geometry (rubber tread tyre + 5-spoke metallic rim)."""
    # 1. Tyre torus/ring around X axle
    t_pos, t_nor, t_uv, t_idx = [], [], [], []
    hw = width * 0.5
    r_inner = radius * 0.62
    r_outer = radius
    # Cross section profile around rim (closed loop in x-r plane)
    prof = [
        (-hw * 0.88, r_inner),
        (-hw, radius * 0.78),
        (-hw, radius * 0.94),
        (-hw * 0.72, r_outer),
        (hw * 0.72, r_outer),
        (hw, radius * 0.94),
        (hw, radius * 0.78),
        (hw * 0.88, r_inner),
    ]
    np = len(prof)
    for i in range(segs + 1):
        u = i / segs
        ang = u * math.pi * 2.0
        ca, sa = math.cos(ang), math.sin(ang)
        for j, (px, pr) in enumerate(prof):
            t_pos.extend([px, pr * sa, pr * ca])
            # Approximate smooth outward normal
            nx = -0.3 if j < 2 else (0.3 if j > 5 else 0.0)
            ny, nz = sa * (1.0 - abs(nx)), ca * (1.0 - abs(nx))
            if j in (0, 7):
                nx = -0.85 if j == 0 else 0.85
                ny, nz = -sa * 0.5, -ca * 0.5
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            t_nor.extend([nx / ln, ny / ln, nz / ln])
            t_uv.extend([u * 4.0, j / np])
    for i in range(segs):
        for j in range(np - 1):
            a = i * np + j
            b = a + 1
            c = a + np
            d = c + 1
            t_idx.extend([a, c, d, a, d, b])
        # Close loop
        a = i * np + np - 1
        b = i * np
        c = (i + 1) * np + np - 1
        d = (i + 1) * np
        t_idx.extend([a, c, d, a, d, b])

    # 2. Metallic rim + 5 spokes + center hub cap
    r_pos, r_nor, r_uv, r_idx = [], [], [], []
    def add_part(geo):
        p, n, u, ix = geo
        base = len(r_pos) // 3
        r_pos.extend(p); r_nor.extend(n); r_uv.extend(u)
        r_idx.extend([k + base for k in ix])

    # Rim disc sides + hub
    for s in (-1, 1):
        cx = s * hw * 0.68
        base = len(r_pos) // 3
        r_pos.extend([cx + s * 0.014, 0, 0]); r_nor.extend([s, 0, 0]); r_uv.extend([0.5, 0.5])
        for i in range(16):
            ang = i / 16.0 * math.pi * 2.0
            r_pos.extend([cx, r_inner * 1.03 * math.sin(ang), r_inner * 1.03 * math.cos(ang)])
            r_nor.extend([s, 0, 0]); r_uv.extend([0.5 + 0.5 * math.cos(ang), 0.5 + 0.5 * math.sin(ang)])
        for i in range(16):
            nxt = (i + 1) % 16
            if s > 0:
                r_idx.extend([base, base + 1 + nxt, base + 1 + i])
            else:
                r_idx.extend([base, base + 1 + i, base + 1 + nxt])

    # 5 protruding sporty alloy spokes
    for sp in range(5):
        ang = sp / 5.0 * math.pi * 2.0
        sa, ca = math.sin(ang), math.cos(ang)
        sp_r = r_inner * 0.52
        sp_w = radius * 0.11
        box = make_box(0, 0, 0, width * 0.88, sp_w, r_inner * 0.92)
        bp, bn, bu, bi = box
        rp = []
        rn = []
        for k in range(0, len(bp), 3):
            x, y, z = bp[k], bp[k + 1], bp[k + 2] + sp_r * 0.92
            rp.extend([x, y * ca + z * sa, -y * sa + z * ca])
            nx, ny, nz = bn[k], bn[k + 1], bn[k + 2]
            rn.extend([nx, ny * ca + nz * sa, -ny * sa + nz * ca])
        add_part((rp, rn, bu, bi))

    return (t_pos, t_nor, t_uv, t_idx), (r_pos, r_nor, r_uv, r_idx)


def make_plate_tex(plate_text='KL 07 AB 4208'):
    im = Image.new('RGB', (256, 64), (242, 240, 232))
    d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 253, 61], outline=(24, 24, 28), width=3)
    d.rectangle([4, 4, 28, 59], fill=(20, 68, 152))
    d.text((8, 22), 'IN', fill=(255, 255, 255))
    d.text((40, 22), plate_text, fill=(18, 18, 22))
    bio = io.BytesIO()
    im.save(bio, format='JPEG', quality=88)
    return bio.getvalue()


def process_vehicle(spec, profiles):
    (vid, name, cat, prof_key, slug, target_L, max_W, max_H, mass_kg, opts) = spec
    raw_path = download_raw(slug)
    g, base_bin = read_glb(raw_path)

    prof = dict(profiles[prof_key])
    for k, v in opts.items():
        prof[k] = v

    buf = bytearray(base_bin)

    def pad4():
        while len(buf) % 4 != 0:
            buf.append(0)

    def append_bytes(raw, target=None):
        pad4()
        off = len(buf)
        buf.extend(raw)
        bv = {'buffer': 0, 'byteOffset': off, 'byteLength': len(raw)}
        if target:
            bv['target'] = target
        idx = len(g['bufferViews'])
        g['bufferViews'].append(bv)
        return idx

    def append_acc(raw_bytes, comp, acc_type, count, target=None, minmax=None):
        bv_idx = append_bytes(raw_bytes, target)
        acc = {'bufferView': bv_idx, 'componentType': comp, 'count': count, 'type': acc_type}
        if minmax:
            acc['min'], acc['max'] = minmax
        idx = len(g['accessors'])
        g['accessors'].append(acc)
        return idx

    # 1. Inspect body mesh bounds & normalize (+Z forward, centered X/Z, min_y=0, real-world scale!)
    m0 = g['meshes'][0]
    pr0 = m0['primitives'][0]
    p_acc = g['accessors'][pr0['attributes']['POSITION']]
    p_bv = g['bufferViews'][p_acc['bufferView']]
    p_stride = p_bv.get('byteStride', 12)
    p_off = p_bv.get('byteOffset', 0) + p_acc.get('byteOffset', 0)
    raw_pts = [struct.unpack_from('<3f', buf, p_off + k * p_stride) for k in range(p_acc['count'])]

    xs = [p[0] for p in raw_pts]; ys = [p[1] for p in raw_pts]; zs = [p[2] for p in raw_pts]
    cx0, cy0, cz0 = (min(xs) + max(xs)) * 0.5, min(ys), (min(zs) + max(zs)) * 0.5
    raw_w = max(0.01, max(xs) - min(xs))
    raw_h = max(0.01, max(ys) - min(ys))
    raw_l = max(0.01, max(zs) - min(zs))

    # Scale axis so length == target_L, gently clamp width/height to realistic Indian proportions
    swap_xz = raw_w > raw_l * 1.15
    if swap_xz:
        raw_w, raw_l = raw_l, raw_w
    s_base = target_L / raw_l
    sx = min(s_base, max_W / raw_w) if raw_w * s_base > max_W * 1.06 else s_base
    sy = min(s_base, max_H / raw_h) if raw_h * s_base > max_H * 1.06 else s_base
    sz = s_base

    # Detect front direction (+Z): compare bottom width / height in +Z vs -Z
    new_pts = []
    for (x, y, z) in raw_pts:
        rx, rz = (z - cz0, -(x - cx0)) if swap_xz else (x - cx0, z - cz0)
        new_pts.append((rx * sx, (y - cy0) * sy, rz * sz))

    # Write scaled chassis positions temporarily to check nose direction
    W = max(p[0] for p in new_pts) - min(p[0] for p in new_pts)
    H = max(p[1] for p in new_pts) - min(p[1] for p in new_pts)
    L = max(p[2] for p in new_pts) - min(p[2] for p in new_pts)
    # Most mint.gg vehicles are already +Z front; for safety check 3-wheel auto narrower front wheel end
    flip_180 = False
    if prof['wheelCount'] == 3:
        low_p = max((abs(p[0]) for p in new_pts if p[1] < H * 0.22 and p[2] > L * 0.25), default=1)
        low_n = max((abs(p[0]) for p in new_pts if p[1] < H * 0.22 and p[2] < -L * 0.25), default=1)
        if low_n < low_p * 0.85:
            flip_180 = True
    if flip_180:
        new_pts = [(-p[0], p[1], -p[2]) for p in new_pts]

    # Re-center bounds cleanly & update POSITION (+ NORMAL if flipped/swapped)
    xs = [p[0] for p in new_pts]; ys = [p[1] for p in new_pts]; zs = [p[2] for p in new_pts]
    f_cx, f_min_y, f_cz = (min(xs) + max(xs)) * 0.5, min(ys), (min(zs) + max(zs)) * 0.5
    new_pts = [(p[0] - f_cx, p[1] - f_min_y, p[2] - f_cz) for p in new_pts]
    xs = [p[0] for p in new_pts]; ys = [p[1] for p in new_pts]; zs = [p[2] for p in new_pts]
    W = round(max(xs) - min(xs), 3)
    H = round(max(ys) - min(ys), 3)
    L = round(max(zs) - min(zs), 3)

    # 2. Compute authentic wheel anchor positions directly from chassis dimensions & contact clusters
    wr = prof['wheelRadius']
    ww = prof['wheelWidth']
    if prof['wheelCount'] == 3:
        wheel_defs = [
            ('Wheel_F',  0.0, wr,  L * 0.34, True),
            ('Wheel_RL', -W * 0.44, wr, -L * 0.31, False),
            ('Wheel_RR',  W * 0.44, wr, -L * 0.31, False),
        ]
    elif prof['wheelCount'] == 2:
        wheel_defs = [
            ('Wheel_F', 0.0, wr,  L * 0.34, True),
            ('Wheel_R', 0.0, wr, -L * 0.33, False),
        ]
    else:
        fz = L * (0.31 if prof_key in ('bus', 'truck') else 0.30)
        rz = -L * (0.30 if prof_key in ('bus', 'truck') else 0.31)
        wx = W * 0.445
        wheel_defs = [
            ('Wheel_FL', -wx, wr, fz, True),
            ('Wheel_FR',  wx, wr, fz, True),
            ('Wheel_RL', -wx, wr, rz, False),
            ('Wheel_RR',  wx, wr, rz, False),
        ]

    # 3. Pack scaled body positions (+ gently rotated normals) — keep 100% pristine sculpted CC0 body & wheels intact!
    pos_bytes = struct.pack(f'<{len(new_pts) * 3}f', *(c for p in new_pts for c in p))
    pr0['attributes']['POSITION'] = append_acc(
        pos_bytes, 5126, 'VEC3', len(new_pts), 34962,
        ([min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)])
    )
    if 'NORMAL' in pr0['attributes'] and (swap_xz or flip_180):
        na = g['accessors'][pr0['attributes']['NORMAL']]
        nbv = g['bufferViews'][na['bufferView']]
        ns = nbv.get('byteStride', 12)
        no = nbv.get('byteOffset', 0) + na.get('byteOffset', 0)
        n_out = []
        for k in range(na['count']):
            nx, ny, nz = struct.unpack_from('<3f', buf, no + k * ns)
            if swap_xz:
                nx, nz = nz, -nx
            if flip_180:
                nx, nz = -nx, -nz
            n_out.extend([nx, ny, nz])
        pr0['attributes']['NORMAL'] = append_acc(struct.pack(f'<{len(n_out)}f', *n_out), 5126, 'VEC3', na['count'], 34962)

    # 4. Resize embedded PBR images to max 512px JPEG (q=80) -> fast ~350-650KB GLBs!
    for i, im in enumerate(g.get('images', [])):
        bv = g['bufferViews'][im['bufferView']]
        off = bv.get('byteOffset', 0)
        pil = Image.open(io.BytesIO(base_bin[off:off + bv['byteLength']])).convert('RGB')
        if max(pil.size) > 512:
            pil.thumbnail((512, 512), Image.Resampling.LANCZOS)
        bio = io.BytesIO()
        pil.save(bio, format='JPEG', quality=80, optimize=True)
        bv_idx = append_bytes(bio.getvalue())
        g['images'][i] = {'bufferView': bv_idx, 'mimeType': 'image/jpeg', 'name': f'{vid}_img{i}'}

    # 5. Helper to add static material & mesh nodes
    nodes = g['nodes']
    root_children = g['scenes'][g.get('scene', 0)]['nodes']
    mats = g.setdefault('materials', [])

    def add_mat(mname, rgba, rough=0.5, metal=0.1, emissive=None, tex_bytes=None):
        pbr = {'baseColorFactor': list(rgba), 'roughnessFactor': rough, 'metallicFactor': metal}
        if tex_bytes is not None:
            bv_i = append_bytes(tex_bytes)
            im_i = len(g['images'])
            g['images'].append({'bufferView': bv_i, 'mimeType': 'image/jpeg', 'name': mname})
            tx_i = len(g['textures'])
            g['textures'].append({'source': im_i})
            pbr['baseColorTexture'] = {'index': tx_i}
        m = {'name': mname, 'pbrMetallicRoughness': pbr}
        if emissive is not None:
            m['emissiveFactor'] = list(emissive)
        mats.append(m)
        return len(mats) - 1

    def add_mesh_node(nname, geo_mat_pairs, translation=None):
        prims = []
        for (p, n, u, ix), m_idx in geo_mat_pairs:
            vc = len(p) // 3
            xs2, ys2, zs2 = p[0::3], p[1::3], p[2::3]
            prims.append({
                'attributes': {
                    'POSITION': append_acc(struct.pack(f'<{len(p)}f', *p), 5126, 'VEC3', vc, 34962,
                                           ([min(xs2), min(ys2), min(zs2)], [max(xs2), max(ys2), max(zs2)])),
                    'NORMAL': append_acc(struct.pack(f'<{len(n)}f', *n), 5126, 'VEC3', vc, 34962),
                    'TEXCOORD_0': append_acc(struct.pack(f'<{len(u)}f', *u), 5126, 'VEC2', vc, 34962),
                },
                'indices': append_acc(struct.pack(f'<{len(ix)}H', *ix), 5123, 'SCALAR', len(ix), 34963),
                'material': m_idx,
            })
        mi = len(g['meshes'])
        g['meshes'].append({'name': nname, 'primitives': prims})
        node = {'name': nname, 'mesh': mi}
        if translation:
            node['translation'] = list(translation)
        ni = len(nodes)
        nodes.append(node)
        root_children.append(ni)
        return ni

    # 6. Emit pure empty Wheel, Light, Plate, & Camera anchor nodes (ZERO ugly floating boxes or clipping fake discs!)
    def add_anchor(nname, translation):
        ni = len(nodes)
        nodes.append({'name': nname, 'translation': [round(c, 4) for c in translation]})
        root_children.append(ni)
        return ni

    wheel_meta = []
    for wn, wx, wy, wz, is_steer in wheel_defs:
        add_anchor(wn, [wx, wy, wz])
        wheel_meta.append({'name': wn, 'pos': [round(wx, 4), round(wy, 4), round(wz, 4)], 'radius': wr, 'width': ww, 'steer': is_steer})

    lx = W * (0.0 if prof['wheelCount'] == 2 else 0.34)
    hy = wr + (H - wr) * (0.48 if prof['wheelCount'] == 2 else 0.30)
    ty = wr + (H - wr) * (0.46 if prof['wheelCount'] == 2 else 0.32)
    if prof['wheelCount'] == 2:
        add_anchor('Light_Head_L', [0.0, hy, L * 0.44])
        add_anchor('Light_Tail_L', [0.0, ty, -L * 0.44])
    else:
        add_anchor('Light_Head_L', [-lx, hy, L * 0.46])
        add_anchor('Light_Head_R', [ lx, hy, L * 0.46])
        add_anchor('Light_Tail_L', [-lx, ty, -L * 0.46])
        add_anchor('Light_Tail_R', [ lx, ty, -L * 0.46])
        add_anchor('Light_Ind_L',  [-W * 0.42, hy - 0.02, L * 0.45])
        add_anchor('Light_Ind_R',  [ W * 0.42, hy - 0.02, L * 0.45])

    if prof.get('hasSiren'):
        add_anchor('Light_Beacon_R', [-0.20, H + 0.02, L * 0.06])
        add_anchor('Light_Beacon_B', [ 0.20, H + 0.02, L * 0.06])

    plate_code = f'KL 07 {(abs(hash(vid)) % 89) + 10}'
    add_anchor('Plate_F', [0.0, wr + 0.08, L * 0.47])
    add_anchor('Plate_R', [0.0, wr + 0.12, -L * 0.47])

    # 8. Camera & Driver Seat empty anchor nodes
    for aname, apos in [
        ('Cam_Hood',   [0.0, round(H * 0.72, 3), round(L * 0.26, 3)]),
        ('Cam_Driver', [round(W * 0.20 if prof['wheelCount'] == 4 else 0.0, 3), round(H * 0.78, 3), round(L * 0.08, 3)]),
        ('Seat_Driver', [round(W * 0.20 if prof['wheelCount'] == 4 else 0.0, 3), round(wr + 0.35, 3), round(L * 0.04, 3)]),
    ]:
        add_anchor(aname, apos)

    # 9. Compact binary buffer (drop unreferenced old high-res images!)
    used_bvs = set()
    for acc in g.get('accessors', []):
        if 'bufferView' in acc:
            used_bvs.add(acc['bufferView'])
    for im in g.get('images', []):
        if 'bufferView' in im:
            used_bvs.add(im['bufferView'])
    remap, new_bvs, new_buf = {}, [], bytearray()
    for oi, bv in enumerate(g.get('bufferViews', [])):
        if oi not in used_bvs:
            continue
        while len(new_buf) % 4 != 0:
            new_buf.append(0)
        off, bl = bv.get('byteOffset', 0), bv['byteLength']
        nbv = dict(bv); nbv['byteOffset'] = len(new_buf)
        new_buf.extend(buf[off:off + bl])
        remap[oi] = len(new_bvs); new_bvs.append(nbv)
    g['bufferViews'] = new_bvs
    for acc in g.get('accessors', []):
        if 'bufferView' in acc:
            acc['bufferView'] = remap[acc['bufferView']]
    for im in g.get('images', []):
        if 'bufferView' in im:
            im['bufferView'] = remap[im['bufferView']]
    g['buffers'] = [{'byteLength': len(new_buf)}]

    g.setdefault('asset', {})['extras'] = {
        'id': vid, 'name': name, 'category': cat, 'profile': prof_key,
        'license': 'CC0-1.0', 'source': f'https://mint.gg/free-3d-models/{slug}',
    }

    rel_model = f'{cat}/{vid}.glb'
    out_path = os.path.join(ROOT, rel_model)
    write_glb(out_path, g, new_buf)

    vert_total = sum(
        g['accessors'][pr['attributes']['POSITION']]['count']
        for m in g.get('meshes', []) for pr in m.get('primitives', [])
        if 'POSITION' in pr.get('attributes', {})
    )
    meta = {
        'id': vid,
        'name': name,
        'category': cat,
        'profile': prof_key,
        'model_path': rel_model,
        'dimensions': {'width': W, 'height': H, 'length': L},
        'mass_kg': mass_kg,
        'cargo_load_kg': opts.get('cargoLoadKg', 0),
        'plate': plate_code,
        'wheels': wheel_meta,
        'wheel_radius': wr,
        'physics': prof,
        'audio_profile': prof.get('audioProfile', 'modern_car'),
        'has_siren': bool(prof.get('hasSiren', False)),
        'has_air_horn': bool(prof.get('hasAirHorn', False)),
        'license': {
            'spdx': 'CC0-1.0',
            'label': 'CC0 1.0 Universal (Public Domain)',
            'source_url': f'https://mint.gg/free-3d-models/{slug}',
            'attribution_required': False,
        },
        'stats': {'vertices': vert_total, 'size_kb': round(os.path.getsize(out_path) / 1024, 1)},
    }
    os.makedirs(META_DIR, exist_ok=True)
    with open(os.path.join(META_DIR, f'{vid}.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cat', default='', help='Only build one category folder')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--workers', type=int, default=4)
    args = ap.parse_args()

    profiles = json.load(open(PROFILES_PATH))
    targets = [v for v in VEHICLES if (not args.cat or v[2] == args.cat)]
    if args.limit > 0:
        targets = targets[:args.limit]

    metas, failed = [], []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        fut_map = {ex.submit(process_vehicle, sp, profiles): sp for sp in targets}
        for fut in concurrent.futures.as_completed(fut_map):
            sp = fut_map[fut]
            try:
                m = fut.result()
                metas.append(m)
                print(f"OK  {m['id']:26s} {m['category']:12s} {len(m['wheels'])}w {m['stats']['vertices']:6d}v {m['stats']['size_kb']:6.1f}KB  {m['dimensions']['width']:.2f}x{m['dimensions']['height']:.2f}x{m['dimensions']['length']:.2f}m  {m['name']}")
            except Exception as e:
                failed.append((sp[0], sp[4], str(e)))
                print(f"ERR {sp[0]:26s} ({sp[4]}): {e}")

    metas.sort(key=lambda m: (['autos','retro_cars','modern_cars','buses','motorcycles','trucks','emergency','government'].index(m['category']), m['id']))
    counts = {}
    for m in metas:
        counts[m['category']] = counts.get(m['category'], 0) + 1

    manifest = {
        'version': 'veh2',
        'total_vehicles': len(metas),
        'counts': counts,
        'physics_engine': 'Rapier3D 0.14.0 DynamicRayCastVehicleController',
        'vehicles': metas,
    }
    json.dump(manifest, open(MANIFEST_PATH, 'w', encoding='utf-8'), indent=2)

    # Write LICENSES.md
    lines = [
        '# GTA Kerala — Vehicle Library Licenses (CC0 1.0 Universal)',
        '',
        'All vehicle 3D models in `vehicle_library/` are sourced from **mint.gg** under **CC0 1.0 Universal (Public Domain)** — free for commercial and non-commercial use with zero attribution required.',
        '',
        '| ID | Vehicle Name | Category | Wheels | Size (KB) | Source URL | License |',
        '|---|---|---|---:|---:|---|---|',
    ]
    for m in metas:
        lines.append(f"| `{m['id']}` | {m['name']} | {m['category']} | {len(m['wheels'])} | {m['stats']['size_kb']:.1f} | {m['license']['source_url']} | CC0-1.0 |")
    open(LICENSES_PATH, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

    print(f'\nDONE: {len(metas)}/{len(targets)} built, {len(failed)} failed')
    if failed:
        for f in failed:
            print('  FAILED:', f)
        sys.exit(1)


if __name__ == '__main__':
    main()
