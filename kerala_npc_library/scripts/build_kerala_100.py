#!/usr/bin/env python3
"""Standalone GLB 2.0 compiler for PROJECT: KERALA 100 (solid2).

Reads verified MIT-licensed sculpted RPM humanoid base rigs, applies:
- Unique height & proportion scaling (including child/teen proportions)
- Exact rig-measured waist/hip/head geometry & full world-to-bone-local transforms
- Seamless head-to-body skin tone calibration (12 realistic Kerala skin tones)
- 3D-exact UV projection for saree pallu, folded shoulder thorthu, and khaki police uniforms
- Water-tight closed-top & hemmed skinned Kerala garments (with solid inner lining — ZERO hollow gaps!)
- Smooth sculpted bone-mounted accessories (real Wolf3D_Glasses reuse, dome hardhat, peaked police cap,
  torus headwrap, slim eyewear, mullappoo, backpack, headphones, stethoscope, lanyard, cane, book, watch)
- Woven handloom cloth PBR diffuse + normal maps (optimized 512x512 JPEG for browser performance)
- Per-character metadata JSONs & shared reference textures/materials catalog
"""

import argparse
import io
import json
import math
import os
import struct
from PIL import Image

LIB_ROOT = 'kerala_npc_library'
SRC_DIR = os.path.join(LIB_ROOT, 'source_rigs')
ROSTER_PATH = os.path.join(LIB_ROOT, 'manifests', 'roster_100.json')
TEX_DIR = os.path.join(LIB_ROOT, 'textures')
MAT_DIR = os.path.join(LIB_ROOT, 'materials')
META_DIR = os.path.join(LIB_ROOT, 'metadata')


def hex_to_rgb(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgb_to_lin01(rgb):
    out = []
    for c in rgb:
        s = c / 255.0
        out.append(s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4)
    return out


def read_glb(path):
    with open(path, 'rb') as f:
        magic, ver, length = struct.unpack('<4sII', f.read(12))
        assert magic == b'glTF' and ver == 2, f'Invalid GLB: {path}'
        clen, ctype = struct.unpack('<II', f.read(8))
        gltf = json.loads(f.read(clen))
        blen, btype = struct.unpack('<II', f.read(8))
        bin_data = f.read(blen)
    return gltf, bin_data


def write_glb(path, gltf, bin_data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    js = json.dumps(gltf, separators=(',', ':')).encode('utf-8')
    while len(js) % 4 != 0:
        js += b' '
    buf = bytearray(bin_data)
    while len(buf) % 4 != 0:
        buf.append(0)
    total = 12 + 8 + len(js) + 8 + len(buf)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack('<II', len(buf), 0x004E4942))
        f.write(buf)


# =========================================================================
# 3D transform math (exact world <-> bone-local conversion)
# =========================================================================

def quat_to_mat3(q):
    x, y, z, w = q
    return [
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ]


def node_local_mat4(node):
    if 'matrix' in node:
        m = node['matrix']
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = node.get('translation', [0.0, 0.0, 0.0])
    q = node.get('rotation', [0.0, 0.0, 0.0, 1.0])
    s = node.get('scale', [1.0, 1.0, 1.0])
    rm = quat_to_mat3(q)
    return [
        [rm[0][0] * s[0], rm[0][1] * s[1], rm[0][2] * s[2], t[0]],
        [rm[1][0] * s[0], rm[1][1] * s[1], rm[1][2] * s[2], t[1]],
        [rm[2][0] * s[0], rm[2][1] * s[1], rm[2][2] * s[2], t[2]],
        [0.0, 0.0, 0.0, 1.0],
    ]


def mat4_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def compute_node_world_mats(g):
    nodes = g['nodes']
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get('children', []):
            parent[c] = i
    cache = {}

    def get(i):
        if i in cache:
            return cache[i]
        lm = node_local_mat4(nodes[i])
        p = parent.get(i)
        wm = mat4_mul(get(p), lm) if p is not None else lm
        cache[i] = wm
        return wm

    for i in range(len(nodes)):
        get(i)
    return cache


def invert_rigid_or_uniform_mat4(m):
    """Exact inverse for affine matrix with orthogonal rotation + uniform scale."""
    r = [[m[i][j] for j in range(3)] for i in range(3)]
    sx2 = r[0][0] ** 2 + r[1][0] ** 2 + r[2][0] ** 2
    sy2 = r[0][1] ** 2 + r[1][1] ** 2 + r[2][1] ** 2
    sz2 = r[0][2] ** 2 + r[1][2] ** 2 + r[2][2] ** 2
    inv_r = [
        [r[0][0] / sx2, r[1][0] / sx2, r[2][0] / sx2],
        [r[0][1] / sy2, r[1][1] / sy2, r[2][1] / sy2],
        [r[0][2] / sz2, r[1][2] / sz2, r[2][2] / sz2],
    ]
    tx, ty, tz = m[0][3], m[1][3], m[2][3]
    itx = -(inv_r[0][0] * tx + inv_r[0][1] * ty + inv_r[0][2] * tz)
    ity = -(inv_r[1][0] * tx + inv_r[1][1] * ty + inv_r[1][2] * tz)
    itz = -(inv_r[2][0] * tx + inv_r[2][1] * ty + inv_r[2][2] * tz)
    return [
        [inv_r[0][0], inv_r[0][1], inv_r[0][2], itx],
        [inv_r[1][0], inv_r[1][1], inv_r[1][2], ity],
        [inv_r[2][0], inv_r[2][1], inv_r[2][2], itz],
        [0.0, 0.0, 0.0, 1.0],
    ]


def transform_geo_by_mat4(geo, m):
    pos, nor, uv, idx = geo
    out_p, out_n = [], []
    for k in range(0, len(pos), 3):
        x, y, z = pos[k], pos[k + 1], pos[k + 2]
        out_p.extend([
            m[0][0] * x + m[0][1] * y + m[0][2] * z + m[0][3],
            m[1][0] * x + m[1][1] * y + m[1][2] * z + m[1][3],
            m[2][0] * x + m[2][1] * y + m[2][2] * z + m[2][3],
        ])
        nx, ny, nz = nor[k], nor[k + 1], nor[k + 2]
        rx = m[0][0] * nx + m[0][1] * ny + m[0][2] * nz
        ry = m[1][0] * nx + m[1][1] * ny + m[1][2] * nz
        rz = m[2][0] * nx + m[2][1] * ny + m[2][2] * nz
        ln = math.sqrt(rx * rx + ry * ry + rz * rz) or 1.0
        out_n.extend([rx / ln, ry / ln, rz / ln])
    return out_p, out_n, uv, idx


def rotate_geo_x(geo, angle_rad, cx=0.0, cy=0.0, cz=0.0):
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    pos, nor, uv, idx = geo
    out_p, out_n = [], []
    for k in range(0, len(pos), 3):
        x, y, z = pos[k] - cx, pos[k + 1] - cy, pos[k + 2] - cz
        out_p.extend([x + cx, y * ca - z * sa + cy, y * sa + z * ca + cz])
        nx, ny, nz = nor[k], nor[k + 1], nor[k + 2]
        out_n.extend([nx, ny * ca - nz * sa, ny * sa + nz * ca])
    return out_p, out_n, uv, idx


def read_accessor_values(g, b, ai):
    acc = g['accessors'][ai]
    bv = g['bufferViews'][acc['bufferView']]
    comp = acc['componentType']
    fmt_c = {5126: 'f', 5123: 'H', 5125: 'I', 5121: 'B'}[comp]
    dim = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[acc['type']]
    item_sz = dim * struct.calcsize(fmt_c)
    stride = bv.get('byteStride', item_sz)
    off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
    fmt = f'<{dim}{fmt_c}'
    if dim == 1:
        return [struct.unpack_from(fmt, b, off + k * stride)[0] for k in range(acc['count'])]
    return [struct.unpack_from(fmt, b, off + k * stride) for k in range(acc['count'])]


# =========================================================================
# Rig measurement & 3D-to-UV rasterization for Wolf3D_Outfit_Top
# =========================================================================

def measure_rig_body(g, b):
    top_pts, bot_pts, eye_pts, head_pts = [], [], [], []
    for m in g.get('meshes', []):
        nm = (m.get('name') or '').lower()
        pr = m['primitives'][0]
        if 'position' not in (k.lower() for k in pr['attributes']):
            continue
        ai = pr['attributes']['POSITION']
        if 'outfit_top' in nm:
            top_pts = read_accessor_values(g, b, ai)
        elif 'outfit_bottom' in nm:
            bot_pts = read_accessor_values(g, b, ai)
        elif nm in ('eyeleft', 'eyeright'):
            eye_pts.extend(read_accessor_values(g, b, ai))
        elif 'wolf3d_head' in nm:
            head_pts = read_accessor_values(g, b, ai)

    torso = [p for p in top_pts if abs(p[0]) < 0.21]
    top_min_y = min(p[1] for p in torso) if torso else 0.99
    top_max_y = max(p[1] for p in torso) if torso else 1.56

    waist_band = [p for p in bot_pts if top_min_y - 0.12 <= p[1] <= top_min_y + 0.05]
    if not waist_band:
        waist_band = [p for p in torso if p[1] <= top_min_y + 0.06]
    waist_cx = sum(p[0] for p in waist_band) / len(waist_band) if waist_band else 0.0
    waist_cz = sum(p[2] for p in waist_band) / len(waist_band) if waist_band else 0.02

    # Tight waist contour measured from top lower edge (excluding sleeves!)
    t_hem = [p for p in torso if p[1] <= top_min_y + 0.06] or waist_band
    waist_rx = max(0.130, min(0.175, max(abs(p[0] - waist_cx) for p in t_hem)))
    waist_rz = max(0.105, min(0.145, max(abs(p[2] - waist_cz) for p in t_hem)))

    hip_band = [p for p in bot_pts if top_min_y - 0.22 <= p[1] <= top_min_y - 0.06] or waist_band
    hip_cz = sum(p[2] for p in hip_band) / len(hip_band) if hip_band else waist_cz
    hip_rx = max(0.155, min(0.205, max(abs(p[0] - waist_cx) for p in hip_band)))
    hip_rz = max(0.120, min(0.160, max(abs(p[2] - hip_cz) for p in hip_band)))

    # Blend center smoothly so top sits snugly on torso and hips sit snugly on pelvis
    cx = waist_cx
    cz = waist_cz * 0.55 + hip_cz * 0.45

    if eye_pts:
        ey_l = [p for p in eye_pts if p[0] > 0]
        ey_r = [p for p in eye_pts if p[0] < 0]
        eye_y = sum(p[1] for p in eye_pts) / len(eye_pts)
        eye_z = max(p[2] for p in eye_pts)
        eye_dx = (sum(p[0] for p in ey_l) / len(ey_l) - sum(p[0] for p in ey_r) / len(ey_r)) * 0.5 if (ey_l and ey_r) else 0.031
    else:
        eye_y, eye_z, eye_dx = 1.63, 0.12, 0.031

    skull_pts = [p for p in head_pts if p[1] > eye_y + 0.01]
    skull_top_y = max(p[1] for p in skull_pts) if skull_pts else eye_y + 0.115
    skull_cz = (min(p[2] for p in skull_pts) + max(p[2] for p in skull_pts)) * 0.5 if skull_pts else eye_z - 0.095
    skull_rx = max(0.088, min(0.110, max(abs(p[0]) for p in skull_pts))) if skull_pts else 0.095
    skull_rz = max(0.102, min(0.125, (max(p[2] for p in skull_pts) - min(p[2] for p in skull_pts)) * 0.52)) if skull_pts else 0.110

    # Measure mean RGB of Wolf3D_Skin vs Wolf3D_Body diffuse textures for seamless skin matching
    skin_means = {}
    for mat in g.get('materials', []):
        mn = (mat.get('name') or '').lower()
        if any(k in mn for k in ('wolf3d_skin', 'wolf3d_body')):
            bc = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
            if bc:
                ii = g['textures'][bc['index']]['source']
                bv = g['bufferViews'][g['images'][ii]['bufferView']]
                raw = b[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]
                im = Image.open(io.BytesIO(raw)).convert('RGB').resize((64, 64))
                # Sample mid-tone skin pixels (avoid pitch black eyes/mouth/eyebrows)
                pxs = [p for p in im.getdata() if (p[0] + p[1] + p[2]) > 140]
                if pxs:
                    key = 'body' if 'body' in mn else 'head'
                    skin_means[key] = tuple(sum(p[c] for p in pxs) / len(pxs) for c in range(3))

    has_real_glasses = any('wolf3d_glasses' in (m.get('name') or '').lower() for m in g.get('meshes', []))
    return {
        'top_min_y': top_min_y, 'top_max_y': top_max_y,
        'cx': cx, 'cz': cz, 'waist_cz': waist_cz, 'hip_cz': hip_cz,
        'waist_rx': waist_rx, 'waist_rz': waist_rz,
        'hip_rx': hip_rx, 'hip_rz': hip_rz,
        'eye_y': eye_y, 'eye_z': eye_z, 'eye_dx': eye_dx,
        'skull_top_y': skull_top_y, 'skull_cz': skull_cz,
        'skull_rx': skull_rx, 'skull_rz': skull_rz,
        'skin_means': skin_means,
        'has_real_glasses': has_real_glasses,
    }


def build_top_3d_uv_map(g, b, size=512):
    """Rasterize Wolf3D_Outfit_Top 3D vertex positions (x,y,z) directly onto its UV texture grid."""
    top_mesh = next((m for m in g.get('meshes', []) if 'outfit_top' in (m.get('name') or '').lower()), None)
    if not top_mesh:
        return None
    pr = top_mesh['primitives'][0]
    pos = read_accessor_values(g, b, pr['attributes']['POSITION'])
    uv = read_accessor_values(g, b, pr['attributes']['TEXCOORD_0'])
    idx = read_accessor_values(g, b, pr['indices'])

    grid = [None] * (size * size)
    for t in range(0, len(idx), 3):
        i0, i1, i2 = idx[t], idx[t + 1], idx[t + 2]
        u0, v0 = uv[i0]
        u1, v1 = uv[i1]
        u2, v2 = uv[i2]
        x0, y0 = u0 * (size - 1), v0 * (size - 1)
        x1, y1 = u1 * (size - 1), v1 * (size - 1)
        x2, y2 = u2 * (size - 1), v2 * (size - 1)
        min_x = max(0, int(math.floor(min(x0, x1, x2))))
        max_x = min(size - 1, int(math.ceil(max(x0, x1, x2))))
        min_y = max(0, int(math.floor(min(y0, y1, y2))))
        max_y = min(size - 1, int(math.ceil(max(y0, y1, y2))))
        denom = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(denom) < 1e-6:
            continue
        inv_d = 1.0 / denom
        p0, p1, p2 = pos[i0], pos[i1], pos[i2]
        for py in range(min_y, max_y + 1):
            for px in range(min_x, max_x + 1):
                w0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) * inv_d
                w1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) * inv_d
                w2 = 1.0 - w0 - w1
                if w0 >= -0.02 and w1 >= -0.02 and w2 >= -0.02:
                    grid[py * size + px] = (
                        w0 * p0[0] + w1 * p1[0] + w2 * p2[0],
                        w0 * p0[1] + w1 * p1[1] + w2 * p2[1],
                        w0 * p0[2] + w1 * p1[2] + w2 * p2[2],
                    )
    # 2px margin dilation to prevent dark UV seam cracks
    for _ in range(2):
        updates = []
        for y in range(size):
            row = y * size
            for x in range(size):
                if grid[row + x] is None:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < size and 0 <= ny < size:
                            val = grid[ny * size + nx]
                            if val is not None:
                                updates.append((row + x, val))
                                break
        for k, val in updates:
            grid[k] = val
    return grid


# =========================================================================
# PBR Texture Generation (3D-Exact Overlays & Handloom Weaves)
# =========================================================================

def erase_printed_logos(img):
    w, h = img.size
    px = img.load()
    boxes = [(0.29, 0.47, 0.34, 0.60), (0.63, 0.91, 0.34, 0.56)]
    for u0, u1, v0, v1 in boxes:
        x0, x1 = int(u0 * w), int(u1 * w)
        y0, y1 = int(v0 * h), int(v1 * h)
        lumas = []
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b = px[x, y][:3]
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                if lum > 0.04:
                    lumas.append(lum)
        if not lumas:
            continue
        lumas.sort()
        base_lum = lumas[int(len(lumas) * 0.28)]
        rs = gs = bs = n = 0
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b = px[x, y][:3]
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                if 0.04 < lum < base_lum + 0.05:
                    rs += r; gs += g; bs += b; n += 1
        ar, ag, ab = (rs // n, gs // n, bs // n) if n else (42, 42, 48)
        thresh = base_lum + 0.08
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b = px[x, y][:3]
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                if lum > thresh:
                    px[x, y] = (ar, ag, ab)
    return img


def recolor_luma(img, target_hex, shade_mult=1.0, pattern='solid', erase_logos=False, size=512,
                 overlay=None, overlay_hex=None, xyz_map=None, rig_info=None, is_police=False):
    img = img.convert('RGB')
    if img.width != size or img.height != size:
        img = img.resize((size, size), Image.Resampling.LANCZOS)
    if erase_logos:
        img = erase_printed_logos(img)
    w, h = img.size
    tr, tg, tb = hex_to_rgb(target_hex)
    or_, og_, ob_ = hex_to_rgb(overlay_hex) if overlay_hex else (244, 238, 224)
    out = Image.new('RGB', (w, h))
    src_px = img.load()
    dst_px = out.load()

    top_min_y = rig_info['top_min_y'] if rig_info else 1.0
    top_max_y = rig_info['top_max_y'] if rig_info else 1.56
    waist_cz = rig_info['waist_cz'] if rig_info else 0.02
    span_y = max(0.32, top_max_y - top_min_y)

    for y in range(h):
        v = y / h
        row = y * size
        for x in range(w):
            u = x / w
            r, g, b = src_px[x, y]
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            sh = max(0.24, min(1.22, (0.42 + lum * 0.84) * shade_mult))
            pr, pg, pb = tr, tg, tb

            if pattern == 'checks':
                if (int(u * 28) % 2 == 0) ^ (int(v * 28) % 2 == 0):
                    sh *= 0.72
                if int(u * 28) % 4 == 0 or int(v * 28) % 4 == 0:
                    pr, pg, pb = min(255, int(tr * 1.15 + 18)), min(255, int(tg * 1.15 + 18)), min(255, int(tb * 1.15 + 18))
            elif pattern == 'stripes':
                if int(u * 36) % 3 == 0:
                    sh *= 0.78
            elif pattern == 'jersey':
                if 0.38 < v < 0.43 or (abs(u - 0.25) < 0.03 and v > 0.35):
                    pr, pg, pb = 244, 240, 232

            xyz = xyz_map[row + x] if xyz_map is not None else None
            if xyz is not None:
                px3, py3, pz3 = xyz
                ty = (py3 - top_min_y) / span_y  # 0 at bottom waist hem, 1 at top collar/shoulders
                is_front = pz3 > waist_cz - 0.005

                # 3D-EXACT KHAKI / POLICE UNIFORM DETAILS (twin pockets, placket, epaulettes, badge!)
                if pattern == 'khaki':
                    # Center button placket
                    if is_front and abs(px3) < 0.015 and 0.05 < ty < 0.90:
                        sh *= 0.86
                        if abs(px3) < 0.005 and abs((ty * 6.5) - round(ty * 6.5)) < 0.08:
                            pr, pg, pb = 78, 66, 46
                    # Twin chest pockets + buttoned flaps
                    if is_front and 0.048 < abs(px3) < 0.128 and 0.56 < ty < 0.77:
                        if ty > 0.71:
                            sh *= 0.78  # dark pocket flap
                        else:
                            sh *= 0.90
                        if abs(abs(px3) - 0.088) < 0.005 and abs(ty - 0.72) < 0.014:
                            pr, pg, pb = 72, 58, 38
                        # Crisp subtle border outline
                        if abs(abs(px3) - 0.048) < 0.004 or abs(abs(px3) - 0.128) < 0.004 or abs(ty - 0.56) < 0.009:
                            sh *= 0.70
                    # Dark khaki shoulder epaulettes
                    if ty > 0.86 and 0.095 < abs(px3) < 0.195 and abs(pz3 - waist_cz) < 0.048:
                        sh *= 0.76
                        if is_police and ty > 0.90 and abs(px3) < 0.14:
                            pr, pg, pb = 212, 174, 68  # SI brass shoulder pip/stripe
                    # Subtle brass chest badge / nameplate above left pocket
                    if is_police and is_front and 0.055 < px3 < 0.120 and 0.79 < ty < 0.82:
                        pr, pg, pb = 214, 176, 66
                        sh = 1.05
                    # Dark leather belt right along waist hem
                    if ty < 0.085 and abs(px3) < 0.19:
                        pr, pg, pb = 48, 34, 24
                        sh = 0.92
                        if is_front and abs(px3) < 0.025:
                            pr, pg, pb = 196, 168, 86

                # 3D-EXACT KERALA SAREE PALLU DRAPE (runs diagonally across sculpted blouse!)
                if overlay == 'pallu':
                    if is_front and abs(px3) < 0.195:
                        # Front center line from right waist (x=-0.12, ty=0.0) to left shoulder (x=+0.10, ty=0.98)
                        cx_line = -0.12 + ty * 0.22
                        dist_s = abs(px3 - cx_line)
                        if dist_s < 0.088 and -0.02 <= ty <= 1.02:
                            pr, pg, pb = or_, og_, ob_
                            if dist_s > 0.068:
                                pr, pg, pb = 222, 178, 62  # gold kasavu border
                            elif dist_s > 0.061:
                                pr, pg, pb = 148, 106, 28  # inner zari trim
                            sh *= (0.94 + 0.08 * math.sin(dist_s * 170.0))
                    elif (not is_front) and 0.005 < px3 < 0.165 and 0.02 < ty < 1.02:
                        # Back left-shoulder crisp drape down toward waist
                        cx_back = 0.085 + (ty - 0.5) * 0.03
                        dist_b = abs(px3 - cx_back)
                        if dist_b < 0.078:
                            pr, pg, pb = or_, og_, ob_
                            if dist_b > 0.059:
                                pr, pg, pb = 222, 178, 62
                            elif dist_b > 0.052:
                                pr, pg, pb = 148, 106, 28
                            sh *= (0.94 + 0.08 * math.sin(dist_b * 170.0))

                # 3D-EXACT FOLDED COTTON THORTHU OVER RIGHT SHOULDER (subtle folded edge shadow pops on white shirts!)
                if overlay == 'thorthu':
                    if -0.172 < px3 < -0.082 and ty > 0.40:
                        pr, pg, pb = 246, 241, 230
                        sh *= (0.96 + 0.045 * math.sin((px3 + 0.127) * 185.0))
                        if 0.42 < ty < 0.46:
                            pr, pg, pb = 152, 42, 34
                        elif 0.46 <= ty < 0.505:
                            pr, pg, pb = 208, 162, 54
                        # Crisp subtle woven fold edge shadow so towel reads cleanly on cream/white shirts!
                        if abs(px3 + 0.172) < 0.006 or abs(px3 + 0.082) < 0.006 or abs(ty - 0.40) < 0.012:
                            sh *= 0.68

            dst_px[x, y] = (
                min(255, max(0, int(pr * sh))),
                min(255, max(0, int(pg * sh))),
                min(255, max(0, int(pb * sh))),
            )
    return out


def make_garment_texture(garment_type, base_hex, pattern, size=512):
    """Create crisp woven Kerala handloom PBR diffuse + tangent-space normal map."""
    br, bg, bb = hex_to_rgb(base_hex)
    diff = Image.new('RGB', (size, size), (br, bg, bb))
    px = diff.load()
    for y in range(size):
        v = y / size
        weft = 1.0 + (0.030 if (y % 4) < 2 else -0.022)
        for x in range(size):
            u = x / size
            warp = 1.0 + (0.026 if (x % 4) < 2 else -0.018)
            ang = u * math.pi * 2.0
            # Stronger crisp pleats at front center (ang near 0 or 2PI), gentle natural drape elsewhere
            front_w = max(0.0, math.cos(ang)) ** 2
            pleat = 1.0 + (0.04 + 0.08 * front_w) * math.sin(u * math.pi * 28)
            sh = weft * warp * pleat
            r, g, b = br, bg, bb
            if garment_type in ('kasavu_mundu', 'kasavu_saree'):
                if 0.85 < v < 0.94:
                    r, g, b = 224, 182, 68
                elif 0.83 < v <= 0.85 or 0.94 <= v < 0.955:
                    r, g, b = 152, 108, 28
                elif 0.955 <= v:
                    r, g, b = (132, 36, 28) if 'saree' in garment_type else (244, 238, 224)
            elif garment_type == 'mundu':
                if 0.87 < v < 0.92:
                    r, g, b = 212, 178, 86
                elif 0.85 < v <= 0.87:
                    r, g, b = 128, 106, 52
            elif garment_type == 'lungi':
                cx = (x // 24) % 4
                cy = (y // 24) % 4
                if cx == 0 or cy == 0:
                    r, g, b = int(br * 0.52), int(bg * 0.52), int(bb * 0.52)
                elif cx == 2 and cy == 2:
                    r, g, b = min(255, br + 46), min(255, bg + 46), min(255, bb + 42)
                elif (x // 6) % 8 == 0 or (y // 6) % 8 == 0:
                    r, g, b = min(255, br + 28), min(255, bg + 24), min(255, bb + 20)
            elif garment_type == 'cotton_saree':
                if 0.84 < v < 0.93:
                    r, g, b = 232, 198, 114
                    if (x // 16 + y // 16) % 2 == 0:
                        r, g, b = max(0, br - 35), max(0, bg - 35), max(0, bb - 35)
            elif garment_type == 'churidar':
                if 0.88 < v < 0.95:
                    r, g, b = 228, 194, 110
            elif garment_type == 'doctor_coat':
                if 0.04 < v < 0.06:
                    r, g, b = 215, 224, 228
            # Gentle waist fold shadow near top (v < 0.09)
            if v < 0.09:
                sh *= 0.80 + 0.20 * (v / 0.09)
            px[x, y] = (
                min(255, max(0, int(r * sh))),
                min(255, max(0, int(g * sh))),
                min(255, max(0, int(b * sh))),
            )

    norm = Image.new('RGB', (size, size))
    npx = norm.load()
    for y in range(size):
        dy_val = 5 if (y % 4) < 2 else -5
        for x in range(size):
            u = x / size
            pleat_nx = math.cos(u * math.pi * 28) * 32
            dx_val = pleat_nx + (4 if (x % 4) < 2 else -4)
            npx[x, y] = (max(0, min(255, int(128 + dx_val))), max(0, min(255, int(128 + dy_val))), 245)
    return diff, norm


def img_to_jpeg(img, q=84):
    bio = io.BytesIO()
    img.convert('RGB').save(bio, format='JPEG', quality=q, optimize=True)
    return bio.getvalue()


# =========================================================================
# Smooth sculpted primitive helpers
# =========================================================================

def make_box_mesh(cx, cy, cz, sx, sy, sz):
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
    for n, verts in faces:
        for (px, py, pz), (u, v) in zip(verts, [(0, 0), (1, 0), (1, 1), (0, 1)]):
            pos.extend([px + cx, py + cy, pz + cz])
            nor.extend(n)
            uv.extend([u, v])
        idx.extend([vi, vi + 1, vi + 2, vi, vi + 2, vi + 3])
        vi += 4
    return pos, nor, uv, idx


def make_cyl_mesh(cx, cy, cz, r_bot, r_top, height, segs=16, axis='y', cap=False):
    pos, nor, uv, idx = [], [], [], []
    hh = height * 0.5
    for i in range(segs + 1):
        u = i / segs
        ang = u * math.pi * 2
        ca, sa = math.cos(ang), math.sin(ang)
        for j, (y, r) in enumerate([(-hh, r_bot), (hh, r_top)]):
            lx, ly, lz = r * ca, y, r * sa
            nx, ny, nz = ca, 0.0, sa
            if axis == 'z':
                lx, ly, lz = r * ca, r * sa, y
                nx, ny, nz = ca, sa, 0.0
            elif axis == 'x':
                lx, ly, lz = y, r * sa, r * ca
                nx, ny, nz = 0.0, sa, ca
            pos.extend([cx + lx, cy + ly, cz + lz])
            nor.extend([nx, ny, nz])
            uv.extend([u, j])
    for i in range(segs):
        a = i * 2
        idx.extend([a, a + 2, a + 3, a, a + 3, a + 1])
    if cap and axis == 'y':
        top_c = len(pos) // 3
        pos.extend([cx, cy + hh, cz]); nor.extend([0, 1, 0]); uv.extend([0.5, 0.5])
        for i in range(segs):
            a = i * 2 + 1
            c = ((i + 1) % segs) * 2 + 1
            idx.extend([top_c, c, a])
    return pos, nor, uv, idx


def make_dome_mesh(cx, cy, cz, rx, ry, rz, segs_u=24, segs_v=10, flare_rim=0.0):
    """Smooth closed hemisphere dome (for helmets & peaked police caps)."""
    pos, nor, uv, idx = [], [], [], []
    for j in range(segs_v + 1):
        tv = j / segs_v
        phi = tv * math.pi * 0.5  # 0 at rim, PI/2 at crown apex
        cp, sp = math.cos(phi), math.sin(phi)
        rim = flare_rim * (1.0 - min(1.0, tv / 0.22))
        for i in range(segs_u + 1):
            tu = i / segs_u
            th = tu * math.pi * 2.0
            ct, st = math.cos(th), math.sin(th)
            x = (rx + rim) * cp * st
            y = ry * sp
            z = (rz + rim) * cp * ct
            pos.extend([cx + x, cy + y, cz + z])
            nx, ny, nz = cp * st / max(1e-4, rx), sp / max(1e-4, ry), cp * ct / max(1e-4, rz)
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nor.extend([nx / ln, ny / ln, nz / ln])
            uv.extend([tu, tv])
    cols = segs_u + 1
    for j in range(segs_v):
        for i in range(segs_u):
            a = j * cols + i
            b = a + 1
            c = a + cols
            d = c + 1
            idx.extend([a, b, d, a, d, c])
    return pos, nor, uv, idx


def make_visor_bill(cx, cy, cz, width, length, thickness=0.008, segs=12, tilt=-0.22):
    """Sleek curved cap/helmet front visor bill (replaces boxy plank!)."""
    parts = []
    pos, nor, uv, idx = [], [], [], []
    for j in range(2):
        r_f = j  # 0 = inner brow arc, 1 = outer bill curve
        for i in range(segs + 1):
            u = i / segs
            ang = (u - 0.5) * math.pi * 0.92
            sx, cz0 = math.sin(ang), math.cos(ang)
            r_x = width * (0.48 + 0.04 * r_f)
            r_z = length * (0.05 + 0.95 * r_f) * (cz0 ** 0.75)
            y_drop = -0.025 * r_f * (cz0 ** 0.6)
            for s in (-1, 1):
                pos.extend([cx + r_x * sx, cy + y_drop + s * thickness * 0.5, cz + r_z])
                nor.extend([0.0, s * 1.0, 0.0])
                uv.extend([u, j])
    cols = (segs + 1) * 2
    for i in range(segs):
        a0, a1 = i * 2, i * 2 + 1
        b0, b1 = (i + 1) * 2, (i + 1) * 2 + 1
        c0, c1 = cols + i * 2, cols + i * 2 + 1
        d0, d1 = cols + (i + 1) * 2, cols + (i + 1) * 2 + 1
        # Top face + bottom face + front edge
        idx.extend([a1, c1, d1, a1, d1, b1])
        idx.extend([a0, b0, d0, a0, d0, c0])
        idx.extend([c0, d0, d1, c0, d1, c1])
    return rotate_geo_x((pos, nor, uv, idx), tilt, cx, cy, cz)


def make_torus_band(cx, cy, cz, rx, rz, tube_r, tube_h=None, segs_u=24, segs_v=10):
    """Smooth elliptical cloth band / headwrap ring."""
    if tube_h is None:
        tube_h = tube_r
    pos, nor, uv, idx = [], [], [], []
    for i in range(segs_u + 1):
        tu = i / segs_u
        th = tu * math.pi * 2.0
        st, ct = math.sin(th), math.cos(th)
        for j in range(segs_v + 1):
            tv = j / segs_v
            ph = tv * math.pi * 2.0
            cp, sp = math.cos(ph), math.sin(ph)
            x = (rx + tube_r * cp) * st
            y = tube_h * sp
            z = (rz + tube_r * cp) * ct
            pos.extend([cx + x, cy + y, cz + z])
            nx, ny, nz = cp * st, sp, cp * ct
            ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
            nor.extend([nx / ln, ny / ln, nz / ln])
            uv.extend([tu, tv])
    cols = segs_v + 1
    for i in range(segs_u):
        for j in range(segs_v):
            a = i * cols + j
            b = a + 1
            c = a + cols
            d = c + 1
            idx.extend([a, c, d, a, d, b])
    return pos, nor, uv, idx


def merge_parts(parts):
    pos, nor, uv, idx = [], [], [], []
    base = 0
    for p, n, u, ix in parts:
        pos.extend(p); nor.extend(n); uv.extend(u)
        idx.extend([k + base for k in ix])
        base += len(p) // 3
    return pos, nor, uv, idx


# =========================================================================
# Water-tight, sculpted, closed-top & hemmed Kerala garment wraps
# =========================================================================

def build_skinned_wrap(cx, cz, waist_rx, waist_rz, hip_rx, hip_rz, y_top, y_bot,
                       rx_bot, rz_bot, segs_u, segs_v, jmap, pleat_amp=0.008, open_front=False, gender='m'):
    """Water-tight closed-top & hemmed skinned wrap (ZERO hollow opening from ANY camera angle!)."""
    pos, uv, jts, wts, idx = [], [], [], [], []
    hip_j = jmap['Hips']
    lu_j, ru_j = jmap['LeftUpLeg'], jmap['RightUpLeg']
    ll_j, rl_j = jmap['LeftLeg'], jmap['RightLeg']
    sp_j = jmap['Spine']

    start_ang = 0.24 if open_front else 0.0
    end_ang = math.pi * 2 - 0.24 if open_front else math.pi * 2

    # Build ring specs: (y, rx, rz, tv_uv, pleat_scale, is_cap)
    rings = []
    if not open_front:
        # 3 top closing rings: inner core seal -> tucked waistband crest -> flush waist tuck rim
        rings.append((y_top + 0.006, waist_rx * 0.28, waist_rz * 0.28, 0.00, 0.0, True))
        rings.append((y_top + 0.024, waist_rx * 0.88, waist_rz * 0.88, 0.01, 0.0, True))
        rings.append((y_top + 0.006, waist_rx * 0.97, waist_rz * 0.97, 0.03, 0.15, False))

    for j in range(segs_v + 1):
        tv = j / segs_v
        y = y_top + (y_bot - y_top) * tv
        # Anatomical curve: waist (0) -> sculpted hip swell (0.20) -> graceful ankle/hem flare (1.0)
        if tv < 0.20:
            s = tv / 0.20
            s_sm = s * s * (3.0 - 2.0 * s)
            rx = waist_rx * 0.97 + (hip_rx * 1.07 - waist_rx * 0.97) * s_sm
            rz = waist_rz * 0.97 + (hip_rz * 1.09 - waist_rz * 0.97) * s_sm
        else:
            s = (tv - 0.20) / 0.80
            rx = hip_rx * 1.07 + (rx_bot - hip_rx * 1.07) * s
            rz = hip_rz * 1.09 + (rz_bot - hip_rz * 1.09) * s
        rings.append((y, rx, rz, 0.04 + tv * 0.94, 0.25 + 0.75 * tv, False))

    if not open_front:
        # 2 bottom hem turn-in rings giving real cloth thickness from low angles!
        rings.append((y_bot - 0.004, rx_bot * 0.95, rz_bot * 0.95, 0.99, 0.35, True))
        rings.append((y_bot + 0.016, rx_bot * 0.84, rz_bot * 0.84, 0.99, 0.10, True))

    cols = segs_u + 1
    for r_idx, (y, rx, rz, tv_uv, p_sc, _is_cap) in enumerate(rings):
        for i in range(cols):
            tu = i / segs_u
            ang = start_ang + (end_ang - start_ang) * tu
            sx, ca = math.sin(ang), math.cos(ang)
            # Front-clustered saree/mundu pleats + softer side/back drapery
            front_w = max(0.0, ca) ** 2
            pleat = pleat_amp * p_sc * (0.35 + 0.85 * front_w) * math.sin(tu * math.pi * 28)
            x = cx + (rx + pleat) * sx
            z = cz + (rz + pleat) * ca
            pos.extend([x, y, z])
            uv.extend([tu, tv_uv])

            # Smooth skinning weights across Hips/UpLegs/Legs so walk/sit deform cleanly!
            side_t = max(0.0, min(1.0, (x - cx + 0.055) / 0.11))
            if y >= y_top - 0.12:
                hw = 0.72 + max(0.0, y - (y_top - 0.12)) * 1.4
                hw = max(0.55, min(0.92, hw))
                sw = 0.12 if y > y_top - 0.02 else 0.0
                rem = max(0.0, 1.0 - hw - sw)
                jts.extend([hip_j, sp_j, lu_j, ru_j])
                wts.extend([hw, sw, rem * side_t, rem * (1.0 - side_t)])
            elif y >= 0.50:
                kt = max(0.0, min(1.0, (y - 0.50) / max(0.25, y_top - 0.62)))
                hw = 0.12 + 0.52 * kt
                lw = (1.0 - hw) * side_t
                rw = (1.0 - hw) * (1.0 - side_t)
                jts.extend([hip_j, lu_j, ru_j, 0])
                wts.extend([hw, lw, rw, 0.0])
            else:
                knee_t = max(0.0, min(1.0, (0.50 - y) / 0.36))
                uw = 1.0 - 0.75 * knee_t
                kw = 0.75 * knee_t
                jts.extend([lu_j, ru_j, ll_j, rl_j])
                wts.extend([uw * side_t, uw * (1.0 - side_t), kw * side_t, kw * (1.0 - side_t)])

    for j in range(len(rings) - 1):
        for i in range(segs_u):
            a = j * cols + i
            b = a + 1
            c = a + cols
            d = c + 1
            idx.extend([a, c, d, a, d, b])

    # Compute smooth real triangle-derived vertex normals (averaged across UV seam!)
    vcount = len(pos) // 3
    nor = [0.0] * (vcount * 3)
    for k in range(0, len(idx), 3):
        a, b, c = idx[k], idx[k + 1], idx[k + 2]
        ax, ay, az = pos[a * 3], pos[a * 3 + 1], pos[a * 3 + 2]
        ux, uy, uz = pos[b * 3] - ax, pos[b * 3 + 1] - ay, pos[b * 3 + 2] - az
        vx, vy, vz = pos[c * 3] - ax, pos[c * 3 + 1] - ay, pos[c * 3 + 2] - az
        fnx = uy * vz - uz * vy
        fny = uz * vx - ux * vz
        fnz = ux * vy - uy * vx
        for vi in (a, b, c):
            nor[vi * 3] += fnx
            nor[vi * 3 + 1] += fny
            nor[vi * 3 + 2] += fnz
    if not open_front:
        for r_idx in range(len(rings)):
            i0 = r_idx * cols
            i1 = r_idx * cols + segs_u
            sx = nor[i0 * 3] + nor[i1 * 3]
            sy = nor[i0 * 3 + 1] + nor[i1 * 3 + 1]
            sz = nor[i0 * 3 + 2] + nor[i1 * 3 + 2]
            nor[i0 * 3] = nor[i1 * 3] = sx
            nor[i0 * 3 + 1] = nor[i1 * 3 + 1] = sy
            nor[i0 * 3 + 2] = nor[i1 * 3 + 2] = sz
    for vi in range(vcount):
        nx, ny, nz = nor[vi * 3], nor[vi * 3 + 1], nor[vi * 3 + 2]
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nor[vi * 3], nor[vi * 3 + 1], nor[vi * 3 + 2] = nx / ln, ny / ln, nz / ln

    return pos, nor, uv, jts, wts, idx


# =========================================================================
# World-space sculpted accessories (exact alignment to ANY bone rest tilt!)
# =========================================================================

def build_accessory_world_geo(kind, rig_info, gender):
    """Build accessory geometry directly in upright WORLD space; transform cleanly to parent bone local!"""
    ey = rig_info['eye_y']
    ez = rig_info['eye_z']
    edx = rig_info['eye_dx']
    scz = rig_info['skull_cz']
    srx = rig_info['skull_rx']
    srz = rig_info['skull_rz']
    stop = rig_info['skull_top_y']
    top_max_y = rig_info['top_max_y']
    wcz = rig_info['waist_cz']

    if kind == 'glasses':
        parts = []
        gz = ez + 0.016
        for s in (-1, 1):
            cx = s * edx
            parts.append(make_torus_band(cx, ey, gz, 0.021, 0.014, 0.0024, 0.0024, 18, 6))
            # Rotate lens oval from XZ plane into XY plane!
            parts[-1] = rotate_geo_x(parts[-1], math.pi * 0.5, cx, ey, gz)
            parts.append(make_box_mesh(s * (edx + 0.022), ey + 0.004, gz - 0.056, 0.0032, 0.0032, 0.112))
        parts.append(make_box_mesh(0.0, ey + 0.004, gz + 0.002, edx * 0.72, 0.003, 0.0035))
        return merge_parts(parts), '#2b2e33', 0.24, 0.85

    if kind == 'sunglasses':
        gz = ez + 0.016
        parts = [
            make_cyl_mesh(-edx, ey, gz, 0.021, 0.021, 0.006, 16, 'z'),
            make_cyl_mesh(edx, ey, gz, 0.021, 0.021, 0.006, 16, 'z'),
            make_box_mesh(0.0, ey + 0.007, gz + 0.003, edx * 1.15, 0.0032, 0.0045),
            make_box_mesh(-(edx + 0.022), ey + 0.005, gz - 0.056, 0.0038, 0.0042, 0.114),
            make_box_mesh(+(edx + 0.022), ey + 0.005, gz - 0.056, 0.0038, 0.0042, 0.114),
        ]
        return merge_parts(parts), '#12161e', 0.08, 0.88

    if kind == 'police_cap':
        # Sculpted Kerala Police peaked cap: dome crown + dark band + crisp level glossy visor + brass crest!
        cy = ey + 0.056
        crown = make_dome_mesh(0.0, cy + 0.004, scz, srx * 1.13, 0.068, srz * 1.13, 24, 10, flare_rim=0.012)
        band = make_cyl_mesh(0.0, cy + 0.002, scz, srx * 1.09, srx * 1.11, 0.025, 24)
        visor = make_visor_bill(0.0, cy - 0.006, scz + srz * 0.96, srx * 1.56, 0.054, 0.007, 14, tilt=0.04)
        badge = make_cyl_mesh(0.0, cy + 0.036, scz + srz * 1.12, 0.014, 0.014, 0.007, 10, 'z')
        return [
            (crown, '#7d6844', 0.62, 0.05),
            (band, '#33281d', 0.42, 0.12),
            (visor, '#111216', 0.14, 0.25),
            (badge, '#d4af37', 0.24, 0.88),
        ]

    if kind == 'hardhat':
        # Smooth rounded dome safety helmet + reinforcement rib + sleek front visor bill!
        cy = ey + 0.032
        dome = make_dome_mesh(0.0, cy, scz, srx * 1.24, 0.104, srz * 1.22, 24, 12, flare_rim=0.014)
        rib = make_box_mesh(0.0, cy + 0.098, scz, 0.024, 0.018, srz * 1.85)
        brim = make_visor_bill(0.0, cy + 0.002, scz + srz * 1.05, srx * 1.85, 0.055, 0.009, 14, tilt=0.14)
        return merge_parts([dome, rib, brim]), '#e5b61e', 0.28, 0.12

    if kind == 'headwrap':
        # Smooth elliptical twisted cloth band seated snugly around brow/crown!
        cy = ey + 0.044
        band = make_torus_band(0.0, cy, scz - 0.004, srx * 1.08, srz * 1.06, 0.022, 0.028, 24, 10)
        knot = make_box_mesh(srx * 0.98, cy, scz - srz * 0.35, 0.032, 0.036, 0.042)
        return merge_parts([band, knot]), '#efe3cd', 0.88, 0.0

    if kind == 'mullappoo':
        # Placed cleanly behind back crown / hair bun (zero forehead clip!)
        parts = [
            make_cyl_mesh(-0.028, ey - 0.005, scz - srz * 1.08, 0.017, 0.017, 0.032, 10, 'x'),
            make_cyl_mesh(0.0, ey - 0.012, scz - srz * 1.12, 0.019, 0.019, 0.038, 10, 'x'),
            make_cyl_mesh(0.028, ey - 0.005, scz - srz * 1.08, 0.017, 0.017, 0.032, 10, 'x'),
        ]
        return merge_parts(parts), '#f7f4eb', 0.78, 0.0

    if kind == 'backpack':
        parts = [
            make_box_mesh(0.0, top_max_y - 0.22, wcz - 0.175, 0.26, 0.36, 0.135),
            make_box_mesh(0.0, top_max_y - 0.29, wcz - 0.248, 0.20, 0.17, 0.044),
            make_box_mesh(-0.092, top_max_y - 0.08, wcz - 0.085, 0.030, 0.15, 0.13),
            make_box_mesh(0.092, top_max_y - 0.08, wcz - 0.085, 0.030, 0.15, 0.13),
        ]
        return merge_parts(parts), '#2b3540', 0.82, 0.05

    if kind == 'thorthu':
        # Surface-baked with 3D-exact UV projection on Wolf3D_Outfit_Top!
        return None

    if kind == 'headphones':
        cy = top_max_y - 0.025
        parts = [
            make_cyl_mesh(-0.068, cy, wcz + 0.042, 0.031, 0.031, 0.030, 12, 'x'),
            make_cyl_mesh(0.068, cy, wcz + 0.042, 0.031, 0.031, 0.030, 12, 'x'),
            make_box_mesh(0.0, cy - 0.008, wcz - 0.038, 0.145, 0.017, 0.024),
        ]
        return merge_parts(parts), '#202226', 0.42, 0.35

    if kind == 'stethoscope':
        cy = top_max_y - 0.105
        parts = [
            make_cyl_mesh(0.0, cy - 0.065, wcz + 0.118, 0.018, 0.018, 0.011, 12, 'z'),
            make_box_mesh(-0.042, cy, wcz + 0.095, 0.011, 0.105, 0.011),
            make_box_mesh(0.042, cy, wcz + 0.095, 0.011, 0.105, 0.011),
            make_box_mesh(0.0, cy - 0.052, wcz + 0.112, 0.094, 0.011, 0.011),
        ]
        return merge_parts(parts), '#262b30', 0.32, 0.65

    if kind == 'lanyard':
        cy = top_max_y - 0.175
        parts = [
            make_box_mesh(0.0, cy, wcz + 0.125, 0.058, 0.088, 0.007),
            make_box_mesh(-0.022, cy + 0.095, wcz + 0.105, 0.008, 0.110, 0.005),
            make_box_mesh(0.022, cy + 0.095, wcz + 0.105, 0.008, 0.110, 0.005),
        ]
        return merge_parts(parts), '#1e4b85', 0.45, 0.10

    if kind == 'cane':
        # Bone-local RightHand coordinate (points cleanly down!)
        parts = [
            make_cyl_mesh(0.0, 0.38, 0.055, 0.013, 0.016, 0.86, 10),
            make_box_mesh(0.0, -0.04, 0.028, 0.026, 0.028, 0.115),
        ]
        return merge_parts(parts), '#54321c', 0.58, 0.05

    if kind == 'book':
        return make_box_mesh(0.01, 0.02, 0.045, 0.18, 0.24, 0.028), '#2c4f6e', 0.72, 0.0

    if kind == 'watch':
        parts = [
            make_cyl_mesh(0.0, 0.22, 0.0, 0.032, 0.032, 0.016, 12),
            make_box_mesh(0.0, 0.22, 0.028, 0.022, 0.024, 0.008),
        ]
        return merge_parts(parts), '#232629', 0.30, 0.82

    return None


ACC_PARENT_BONE = {
    'glasses': 'Head', 'sunglasses': 'Head', 'police_cap': 'Head',
    'hardhat': 'Head', 'headwrap': 'Head', 'mullappoo': 'Head',
    'backpack': 'Spine2', 'thorthu': 'Spine2', 'stethoscope': 'Spine2', 'lanyard': 'Spine2',
    'headphones': 'Neck',
    'cane': 'RightHand', 'book': 'RightHand',
    'watch': 'RightForeArm',
}

# Accessories defined in upright WORLD coordinates and converted to bone-local via exact inverse matrix!
ACC_IS_WORLD = {'glasses', 'sunglasses', 'police_cap', 'hardhat', 'headwrap', 'mullappoo', 'backpack', 'headphones', 'stethoscope', 'lanyard'}


def compile_character(entry, src_cache, uv_cache, ref_tex_saved):
    src_path = os.path.join(SRC_DIR, entry['base_rig'])
    if src_path not in src_cache:
        base_g, base_b = read_glb(src_path)
        node_worlds = compute_node_world_mats(base_g)
        rig_info = measure_rig_body(base_g, base_b)
        src_cache[src_path] = (base_g, base_b, node_worlds, rig_info)
    base_gltf, base_bin, base_worlds, rig_info = src_cache[src_path]

    if src_path not in uv_cache:
        uv_cache[src_path] = build_top_3d_uv_map(base_gltf, base_bin, size=512)
    top_xyz_map = uv_cache[src_path]

    g = json.loads(json.dumps(base_gltf))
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

    def append_accessor(raw_bytes, comp_type, acc_type, count, target=None, minmax=None):
        bv_idx = append_bytes(raw_bytes, target)
        acc = {'bufferView': bv_idx, 'componentType': comp_type, 'count': count, 'type': acc_type}
        if minmax:
            acc['min'], acc['max'] = minmax
        idx = len(g['accessors'])
        g['accessors'].append(acc)
        return idx

    def replace_image_jpeg(img_idx, pil_img, q=82):
        raw = img_to_jpeg(pil_img, q=q)
        bv_idx = append_bytes(raw)
        g['images'][img_idx] = {'bufferView': bv_idx, 'mimeType': 'image/jpeg', 'name': f'tex_{entry["id"]}_{img_idx}'}

    def get_image_pil(img_idx):
        im = g['images'][img_idx]
        bv = g['bufferViews'][im['bufferView']]
        off = bv.get('byteOffset', 0)
        return Image.open(io.BytesIO(base_bin[off:off + bv['byteLength']]))

    nodes = g['nodes']
    node_idx_by_name = {n.get('name', ''): i for i, n in enumerate(nodes)}
    skin_joints = g['skins'][0]['joints']
    jmap = {nodes[j].get('name', ''): ji for ji, j in enumerate(skin_joints)}

    gtype = entry['garment_type']
    is_saree = gtype in ('kasavu_saree', 'cotton_saree')
    is_police = gtype == 'police_uniform'
    has_thorthu = 'thorthu' in entry['accessories']
    is_wrap_bottom = gtype in ('mundu', 'kasavu_mundu', 'kurta_mundu', 'lungi', 'kasavu_saree', 'cotton_saree')
    use_real_glasses = rig_info['has_real_glasses'] and ('glasses' in entry['accessories'] or 'sunglasses' in entry['accessories'])
    has_cap = ('police_cap' in entry['accessories'] or 'hardhat' in entry['accessories'])
    has_headwrap = ('headwrap' in entry['accessories'])

    top_min_y = rig_info['top_min_y']
    cx, cz = rig_info['cx'], rig_info['cz']

    # SOLID INNER LINING (NEVER delete Wolf3D_Outfit_Bottom — shrink inward slightly so zero hollow voids!)
    if is_wrap_bottom:
        y_shrink_bot = 0.45 if gtype == 'lungi' else 0.14
        for m in g.get('meshes', []):
            mn = (m.get('name') or '').lower()
            if 'wolf3d_body' in mn or 'wolf3d_outfit_bottom' in mn:
                ai = m['primitives'][0]['attributes']['POSITION']
                acc = g['accessors'][ai]
                bv = g['bufferViews'][acc['bufferView']]
                stride = bv.get('byteStride', 12)
                off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
                xs, ys, zs = [], [], []
                is_body = 'wolf3d_body' in mn
                for k in range(acc['count']):
                    px, py, pz = struct.unpack_from('<3f', buf, off + k * stride)
                    if is_body:
                        if y_shrink_bot < py < top_min_y + 0.06 and abs(px) < 0.21:
                            cx_leg = 0.088 if px >= 0 else -0.088
                            px = cx_leg + (px - cx_leg) * 0.46
                            pz = cz + (pz - cz) * 0.46
                            struct.pack_into('<3f', buf, off + k * stride, px, py, pz)
                    else:
                        # Shrink solid trouser/skirt lining softly to 0.62x INSIDE the wrap (zero calf clip!)
                        if py < top_min_y + 0.02:
                            t_sh = max(0.0, min(1.0, (top_min_y + 0.02 - py) / 0.10))
                            scale = 1.0 - 0.38 * t_sh
                            px = cx + (px - cx) * scale
                            pz = cz + (pz - cz) * scale
                            struct.pack_into('<3f', buf, off + k * stride, px, py, pz)
                    xs.append(px); ys.append(py); zs.append(pz)
                if xs:
                    acc['min'] = [min(xs), min(ys), min(zs)]
                    acc['max'] = [max(xs), max(ys), max(zs)]

    # Tuck upper hair crown gently inward whenever wearing a police cap, hardhat, or headwrap so ZERO hair clips out!
    if has_cap or has_headwrap:
        clip_y = rig_info['eye_y'] + (0.032 if has_cap else 0.022)
        for m in g.get('meshes', []):
            if 'wolf3d_hair' in (m.get('name') or '').lower():
                ai = m['primitives'][0]['attributes']['POSITION']
                acc = g['accessors'][ai]
                bv = g['bufferViews'][acc['bufferView']]
                stride = bv.get('byteStride', 12)
                off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
                xs, ys, zs = [], [], []
                scz = rig_info['skull_cz']
                for k in range(acc['count']):
                    px, py, pz = struct.unpack_from('<3f', buf, off + k * stride)
                    if py > clip_y:
                        sh_f = 0.80 if has_cap else 0.88
                        px = px * sh_f
                        pz = scz + (pz - scz) * sh_f
                        if has_cap:
                            py = min(py, rig_info['eye_y'] + 0.088)
                        struct.pack_into('<3f', buf, off + k * stride, px, py, pz)
                    xs.append(px); ys.append(py); zs.append(pz)
                if xs:
                    acc['min'] = [min(xs), min(ys), min(zs)]
                    acc['max'] = [max(xs), max(ys), max(zs)]

    # Seamless head-to-body skin calibration (match Wolf3D_Body brightness & hue strictly to Wolf3D_Skin!)
    target_skin_rgb = hex_to_rgb(entry['skin_hex'])
    skin_means = rig_info.get('skin_means', {})
    head_m = skin_means.get('head', (165.0, 112.0, 92.0))
    body_m = skin_means.get('body', head_m)

    def calibrated_skin_factor(src_mean):
        # Compute exact linear multiplier so (src_mean * factor) == target_skin_rgb
        out_f = []
        for c in range(3):
            tgt_l = rgb_to_lin01((target_skin_rgb[c], 0, 0))[0]
            src_l = max(0.08, rgb_to_lin01((max(24.0, src_mean[c]), 0, 0))[0])
            out_f.append(min(1.0, max(0.18, (tgt_l / src_l) * 0.92)))
        return [out_f[0], out_f[1], out_f[2], 1.0]

    head_skin_factor = calibrated_skin_factor(head_m)
    body_skin_factor = calibrated_skin_factor(body_m)

    used_imgs = set()
    for m_i, mat in enumerate(g.get('materials', [])):
        mn = (mat.get('name') or '').lower()
        pbr = mat.setdefault('pbrMetallicRoughness', {})
        bc_tex = pbr.get('baseColorTexture')
        n_tex = mat.get('normalTexture')
        mr_tex = pbr.get('metallicRoughnessTexture')

        if 'wolf3d_glasses' in mn and use_real_glasses:
            is_sun = 'sunglasses' in entry['accessories']
            pbr['baseColorFactor'] = [0.06, 0.06, 0.08, 1.0] if is_sun else [0.16, 0.14, 0.13, 1.0]
            pbr['metallicFactor'] = 0.65
            pbr['roughnessFactor'] = 0.14 if is_sun else 0.28
            continue

        if bc_tex:
            ti = bc_tex['index']
            ii = g['textures'][ti]['source']
            if ii not in used_imgs:
                used_imgs.add(ii)
                src = get_image_pil(ii)
                if 'outfit_top' in mn:
                    pat = entry['pattern'] if entry['pattern'] != 'kasavu' else 'solid'
                    ov = 'pallu' if is_saree else ('thorthu' if has_thorthu else None)
                    recolored = recolor_luma(
                        src, entry['top_palette'], 1.0, pat, erase_logos=True, size=512,
                        overlay=ov, overlay_hex=entry['bottom_palette'],
                        xyz_map=top_xyz_map, rig_info=rig_info, is_police=is_police,
                    )
                    replace_image_jpeg(ii, recolored, q=85)
                    pbr['baseColorFactor'] = [1, 1, 1, 1]
                    pbr['metallicFactor'] = 0.0
                    pbr['roughnessFactor'] = 0.78
                elif 'outfit_bottom' in mn:
                    # Darker matching solid lining under wraps; full rich tone on trousers
                    shade_m = 0.66 if is_wrap_bottom else 0.94
                    recolored = recolor_luma(src, entry['bottom_palette'], shade_m, 'solid', erase_logos=False, size=512)
                    replace_image_jpeg(ii, recolored, q=82)
                    pbr['baseColorFactor'] = [1, 1, 1, 1]
                    pbr['metallicFactor'] = 0.0
                    pbr['roughnessFactor'] = 0.86
                elif 'footwear' in mn:
                    shoe_hex = '#261b14' if is_wrap_bottom else '#1c1d21'
                    recolored = recolor_luma(src, shoe_hex, 0.85, 'solid', False, size=256)
                    replace_image_jpeg(ii, recolored, q=80)
                    pbr['baseColorFactor'] = [1, 1, 1, 1]
                    pbr['metallicFactor'] = 0.0
                    pbr['roughnessFactor'] = 0.44 if is_police or gtype == 'professionals' else 0.62
                elif 'wolf3d_body' in mn:
                    s_img = src.convert('RGB').resize((512, 512), Image.Resampling.LANCZOS)
                    replace_image_jpeg(ii, s_img, q=84)
                    pbr['baseColorFactor'] = body_skin_factor
                    pbr['metallicFactor'] = 0.0
                    pbr['roughnessFactor'] = 0.56
                elif 'skin' in mn or 'head' in mn:
                    s_img = src.convert('RGB').resize((512, 512), Image.Resampling.LANCZOS)
                    replace_image_jpeg(ii, s_img, q=84)
                    pbr['baseColorFactor'] = head_skin_factor
                    pbr['metallicFactor'] = 0.0
                    pbr['roughnessFactor'] = 0.55
                elif 'hair' in mn:
                    h_img = recolor_luma(src, entry['hair_hex'], 1.0, 'solid', False, size=256)
                    replace_image_jpeg(ii, h_img, q=80)
                    pbr['baseColorFactor'] = [1, 1, 1, 1]
                    pbr['metallicFactor'] = 0.0
                    pbr['roughnessFactor'] = 0.56
                else:
                    s_img = src.convert('RGB').resize((256, 256), Image.Resampling.LANCZOS)
                    replace_image_jpeg(ii, s_img, q=80)

        for t_ref in (n_tex, mr_tex):
            if t_ref:
                ii = g['textures'][t_ref['index']]['source']
                if ii not in used_imgs:
                    used_imgs.add(ii)
                    src = get_image_pil(ii).convert('RGB')
                    if max(src.size) > 512:
                        src = src.resize((512, 512), Image.Resampling.BILINEAR)
                    replace_image_jpeg(ii, src, q=80)

    # Hide Wolf3D_Facewear always; hide Wolf3D_Glasses ONLY when character doesn't wear eyewear!
    hide_mesh_substrs = ['wolf3d_facewear']
    if not use_real_glasses:
        hide_mesh_substrs.append('wolf3d_glasses')

    to_hide_nodes = set()
    for ni, n in enumerate(nodes):
        nm = (n.get('name') or '').lower()
        if any(s in nm for s in hide_mesh_substrs) and ni not in skin_joints:
            to_hide_nodes.add(ni)
    if to_hide_nodes:
        for n in nodes:
            if 'children' in n:
                n['children'] = [c for c in n['children'] if c not in to_hide_nodes]
        for sc in g.get('scenes', []):
            sc['nodes'] = [c for c in sc['nodes'] if c not in to_hide_nodes]

    tex_refs = []

    def add_image_and_texture(pil_img, name, save_ref=False):
        raw = img_to_jpeg(pil_img, q=85)
        if save_ref and name not in ref_tex_saved:
            os.makedirs(TEX_DIR, exist_ok=True)
            with open(os.path.join(TEX_DIR, f'{name}.jpg'), 'wb') as tf:
                tf.write(raw)
            ref_tex_saved.add(name)
        bv_idx = append_bytes(raw)
        img_idx = len(g['images'])
        g['images'].append({'bufferView': bv_idx, 'mimeType': 'image/jpeg', 'name': name})
        tex_idx = len(g['textures'])
        g['textures'].append({'source': img_idx})
        tex_refs.append(name)
        return tex_idx

    scene_root_children = g['scenes'][g.get('scene', 0)]['nodes']

    def add_skinned_mesh(name, geo, mat_idx):
        pos, nor, uv, jts, wts, idx = geo
        vcount = len(pos) // 3
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        p_acc = append_accessor(struct.pack(f'<{len(pos)}f', *pos), 5126, 'VEC3', vcount, 34962,
                                ([min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]))
        n_acc = append_accessor(struct.pack(f'<{len(nor)}f', *nor), 5126, 'VEC3', vcount, 34962)
        u_acc = append_accessor(struct.pack(f'<{len(uv)}f', *uv), 5126, 'VEC2', vcount, 34962)
        j_acc = append_accessor(struct.pack(f'<{len(jts)}H', *jts), 5123, 'VEC4', vcount, 34962)
        w_acc = append_accessor(struct.pack(f'<{len(wts)}f', *wts), 5126, 'VEC4', vcount, 34962)
        i_acc = append_accessor(struct.pack(f'<{len(idx)}H', *idx), 5123, 'SCALAR', len(idx), 34963)
        mesh_idx = len(g['meshes'])
        g['meshes'].append({
            'name': name,
            'primitives': [{
                'attributes': {'POSITION': p_acc, 'NORMAL': n_acc, 'TEXCOORD_0': u_acc, 'JOINTS_0': j_acc, 'WEIGHTS_0': w_acc},
                'indices': i_acc,
                'material': mat_idx,
            }],
        })
        ni = len(nodes)
        nodes.append({'name': name, 'mesh': mesh_idx, 'skin': 0})
        scene_root_children.append(ni)

    # Emit authentic water-tight skinned 3D Kerala garment meshes
    if gtype in ('mundu', 'kasavu_mundu', 'kurta_mundu', 'lungi', 'kasavu_saree', 'cotton_saree', 'churidar', 'doctor_coat'):
        g_hex = entry['top_palette'] if gtype in ('churidar', 'doctor_coat') else entry['bottom_palette']
        tex_kind = 'kasavu_mundu' if gtype == 'kurta_mundu' and entry['pattern'] == 'kasavu' else ('mundu' if gtype == 'kurta_mundu' else gtype)
        diff_img, norm_img = make_garment_texture(tex_kind, g_hex, entry['pattern'], size=512)
        save_flag = entry['id'] in ('krl_001', 'krl_002', 'krl_036', 'krl_012', 'krl_077')
        t_diff = add_image_and_texture(diff_img, f'{gtype}_{entry["id"]}_diff', save_ref=save_flag)
        t_norm = add_image_and_texture(norm_img, f'{gtype}_norm', save_ref=True)
        g_mat_idx = len(g['materials'])
        g['materials'].append({
            'name': f'Kerala_{gtype}',
            'doubleSided': True,
            'pbrMetallicRoughness': {
                'baseColorTexture': {'index': t_diff},
                'metallicFactor': 0.0,
                'roughnessFactor': 0.85,
            },
            'normalTexture': {'index': t_norm, 'scale': 0.88},
        })
        wrx, wrz = rig_info['waist_rx'], rig_info['waist_rz']
        hrx, hrz = rig_info['hip_rx'], rig_info['hip_rz']
        y_top = top_min_y + 0.036
        if gtype in ('mundu', 'kasavu_mundu', 'kurta_mundu'):
            add_skinned_mesh(f'Kerala_{gtype}', build_skinned_wrap(cx, cz, wrx, wrz, hrx, hrz, y_top, 0.09, 0.216, 0.180, 48, 16, jmap, 0.0085, False, entry['gender']), g_mat_idx)
        elif gtype == 'lungi':
            add_skinned_mesh('Kerala_lungi', build_skinned_wrap(cx, cz, wrx, wrz, hrx, hrz, y_top, 0.45, 0.208, 0.172, 48, 14, jmap, 0.0075, False, entry['gender']), g_mat_idx)
        elif gtype in ('kasavu_saree', 'cotton_saree'):
            add_skinned_mesh(f'Kerala_{gtype}_skirt', build_skinned_wrap(cx, cz, wrx, wrz, hrx, hrz, y_top, 0.08, 0.226, 0.186, 48, 16, jmap, 0.010, False, 'f'), g_mat_idx)
        elif gtype == 'churidar':
            add_skinned_mesh('Kerala_churidar_kameez', build_skinned_wrap(cx, cz, wrx, wrz, hrx, hrz, y_top + 0.02, 0.56, 0.208, 0.156, 40, 12, jmap, 0.007, False, 'f'), g_mat_idx)
        elif gtype == 'doctor_coat':
            add_skinned_mesh('Kerala_doctor_coat', build_skinned_wrap(cx, cz, wrx + 0.012, wrz + 0.010, hrx + 0.012, hrz + 0.010, y_top + 0.01, 0.48, 0.208, 0.160, 40, 12, jmap, 0.006, True, entry['gender']), g_mat_idx)

    def emit_accessory_part(name, geo, hex_c, rough, metal, parent_ni):
        pos, nor, uv, idx = geo
        vcount = len(pos) // 3
        xs, ys, zs = pos[0::3], pos[1::3], pos[2::3]
        p_acc = append_accessor(struct.pack(f'<{len(pos)}f', *pos), 5126, 'VEC3', vcount, 34962,
                                ([min(xs), min(ys), min(zs)], [max(xs), max(ys), max(zs)]))
        n_acc = append_accessor(struct.pack(f'<{len(nor)}f', *nor), 5126, 'VEC3', vcount, 34962)
        u_acc = append_accessor(struct.pack(f'<{len(uv)}f', *uv), 5126, 'VEC2', vcount, 34962)
        i_acc = append_accessor(struct.pack(f'<{len(idx)}H', *idx), 5123, 'SCALAR', len(idx), 34963)
        lin = rgb_to_lin01(hex_to_rgb(hex_c))
        mat_idx = len(g['materials'])
        g['materials'].append({
            'name': name,
            'doubleSided': True,
            'pbrMetallicRoughness': {
                'baseColorFactor': [lin[0], lin[1], lin[2], 1.0],
                'metallicFactor': metal,
                'roughnessFactor': rough,
            },
        })
        mesh_idx = len(g['meshes'])
        g['meshes'].append({
            'name': name,
            'primitives': [{'attributes': {'POSITION': p_acc, 'NORMAL': n_acc, 'TEXCOORD_0': u_acc}, 'indices': i_acc, 'material': mat_idx}],
        })
        ni = len(nodes)
        nodes.append({'name': name, 'mesh': mesh_idx})
        nodes[parent_ni].setdefault('children', []).append(ni)

    # Emit crisp bone-mounted sculpted 3D accessories (converted cleanly into exact bone-local frame!)
    for acc_kind in entry['accessories']:
        if acc_kind in ('glasses', 'sunglasses') and use_real_glasses:
            continue  # Reusing real sculpted 614-vert Wolf3D_Glasses!
        built = build_accessory_world_geo(acc_kind, rig_info, entry['gender'])
        if not built:
            continue
        parent_name = ACC_PARENT_BONE.get(acc_kind)
        parent_ni = node_idx_by_name.get(parent_name)
        if parent_ni is None:
            continue
        inv_m = invert_rigid_or_uniform_mat4(base_worlds[parent_ni]) if acc_kind in ACC_IS_WORLD else None
        if isinstance(built, list):
            for p_i, (geo, hex_c, rough, metal) in enumerate(built):
                if inv_m is not None:
                    geo = transform_geo_by_mat4(geo, inv_m)
                emit_accessory_part(f'Acc_{acc_kind}_{p_i}', geo, hex_c, rough, metal, parent_ni)
        else:
            geo, hex_c, rough, metal = built
            if inv_m is not None:
                geo = transform_geo_by_mat4(geo, inv_m)
            emit_accessory_part(f'Acc_{acc_kind}', geo, hex_c, rough, metal, parent_ni)

    # Bake character height scale cleanly onto root scene node
    src_h = 1.72 if entry['gender'] == 'f' else 1.83
    h_scale = round(entry['height'] / src_h, 4)
    root_ni = len(nodes)
    old_roots = list(g['scenes'][g.get('scene', 0)]['nodes'])
    nodes.append({'name': f'Kerala100_{entry["id"]}', 'scale': [h_scale, h_scale, h_scale], 'children': old_roots})
    g['scenes'][g.get('scene', 0)]['nodes'] = [root_ni]

    g.setdefault('asset', {})['extras'] = {
        'id': entry['id'], 'name': entry['name'], 'category': entry['category'],
        'occupation': entry['occupation'], 'garment': entry['garment_type'],
        'targetHeight': entry['height'], 'version': 'solid2',
    }

    # Compact binary buffer: drop unreferenced old image bufferViews
    used_bvs = set()
    for acc in g.get('accessors', []):
        if 'bufferView' in acc:
            used_bvs.add(acc['bufferView'])
        if 'sparse' in acc:
            used_bvs.add(acc['sparse']['indices']['bufferView'])
            used_bvs.add(acc['sparse']['values']['bufferView'])
    for im in g.get('images', []):
        if 'bufferView' in im:
            used_bvs.add(im['bufferView'])
    bv_remap = {}
    new_bvs = []
    new_buf = bytearray()
    for old_i, bv in enumerate(g.get('bufferViews', [])):
        if old_i not in used_bvs:
            continue
        while len(new_buf) % 4 != 0:
            new_buf.append(0)
        off = bv.get('byteOffset', 0)
        blen = bv['byteLength']
        new_off = len(new_buf)
        new_buf.extend(buf[off:off + blen])
        nbv = dict(bv)
        nbv['byteOffset'] = new_off
        bv_remap[old_i] = len(new_bvs)
        new_bvs.append(nbv)
    g['bufferViews'] = new_bvs
    for acc in g.get('accessors', []):
        if 'bufferView' in acc:
            acc['bufferView'] = bv_remap[acc['bufferView']]
        if 'sparse' in acc:
            acc['sparse']['indices']['bufferView'] = bv_remap[acc['sparse']['indices']['bufferView']]
            acc['sparse']['values']['bufferView'] = bv_remap[acc['sparse']['values']['bufferView']]
    for im in g.get('images', []):
        if 'bufferView' in im:
            im['bufferView'] = bv_remap[im['bufferView']]
    buf = new_buf
    g['buffers'] = [{'byteLength': len(buf)}]

    out_path = os.path.join(LIB_ROOT, entry['model_file'])
    write_glb(out_path, g, buf)

    vert_total = sum(
        g['accessors'][pr['attributes']['POSITION']]['count']
        for m in g.get('meshes', []) for pr in m.get('primitives', [])
        if 'POSITION' in pr.get('attributes', {})
    )
    gender_anim = 'F' if entry['gender'] == 'f' else 'M'
    anim_refs = {
        'idle': f'animations/{gender_anim}_Standing_Idle_001.glb',
        'walk': f'animations/{gender_anim}_Walk_002.glb' if gender_anim == 'F' else 'animations/M_Walk_001.glb',
        'run': f'animations/{gender_anim}_Run_001.glb',
        'turn': f'animations/{gender_anim}_Walk_Strafe_Left_001.glb' if gender_anim == 'F' else 'animations/M_Walk_Strafe_Left_002.glb',
        'talk': f'animations/{gender_anim}_Talking_Variations_001.glb',
        'sit': f'animations/{gender_anim}_Sitting_Idle_001.glb',
        'gesture': f'animations/{gender_anim}_Talking_Variations_003.glb' if gender_anim == 'F' else 'animations/M_Standing_Expressions_001.glb',
        'look_around': f'animations/{gender_anim}_Standing_Idle_Variations_001.glb',
    }
    meta = {
        'id': entry['id'],
        'batch': entry['batch'],
        'name': entry['name'],
        'malayalam_name': entry['malayalam_name'],
        'category': entry['category'],
        'age_group': entry['age_group'],
        'age': entry['age'],
        'occupation': entry['occupation'],
        'gender': entry['gender'],
        'height_m': entry['height'],
        'build': entry['build'],
        'skin_hex': entry['skin_hex'],
        'hair_hex': entry['hair_hex'],
        'garment_type': entry['garment_type'],
        'accessories': entry['accessories'],
        'clothing_description': entry['clothing_description'],
        'model_file': entry['model_file'],
        'texture_references': tex_refs or ['embedded_pbr_maps'],
        'animation_references': anim_refs,
        'behaviour_category': entry['behaviour_category'],
        'dialogue': entry['dialogue'],
        'stats': {'vertices': vert_total, 'joints': len(skin_joints), 'size_kb': round(os.path.getsize(out_path) / 1024, 1)},
    }
    os.makedirs(META_DIR, exist_ok=True)
    with open(os.path.join(META_DIR, f'{entry["id"]}.json'), 'w', encoding='utf-8') as mf:
        json.dump(meta, mf, indent=2, ensure_ascii=False)
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--batch', type=int, default=0, help='Batch number 1..10 (0 = all)')
    ap.add_argument('--all', action='store_true', help='Build all 10 batches')
    args = ap.parse_args()

    roster = json.load(open(ROSTER_PATH, 'r', encoding='utf-8'))['characters']
    targets = roster if (args.all or args.batch == 0) else [c for c in roster if c['batch'] == args.batch]
    assert targets, f'No characters found for batch {args.batch}'

    src_cache, uv_cache, ref_tex_saved = {}, {}, set()
    os.makedirs(MAT_DIR, exist_ok=True)

    built = []
    for c in targets:
        m = compile_character(c, src_cache, uv_cache, ref_tex_saved)
        built.append(m)
        print(f"BUILT {m['id']} (B{m['batch']:02d}) {m['category']:19s} {m['garment_type']:14s} {m['stats']['vertices']:6d}v {m['stats']['size_kb']:6.1f}KB  {m['name']}")

    mat_catalog = {
        'version': 'solid2',
        'garments': ['kasavu_mundu', 'mundu', 'lungi', 'kasavu_saree', 'cotton_saree', 'churidar', 'doctor_coat'],
        'pbr_features': ['baseColorTexture', 'normalTexture', 'metallicRoughnessTexture', '3d_exact_uv_projection', 'water_tight_wraps', 'calibrated_skin_matching', 'logo_erased_shirts'],
        'reference_textures': sorted(os.listdir(TEX_DIR)) if os.path.exists(TEX_DIR) else [],
    }
    json.dump(mat_catalog, open(os.path.join(MAT_DIR, 'materials.json'), 'w'), indent=2)
    print(f'\nDONE: {len(built)} standalone GLBs compiled.')


if __name__ == '__main__':
    main()
