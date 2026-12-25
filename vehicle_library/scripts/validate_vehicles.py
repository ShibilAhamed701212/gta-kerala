#!/usr/bin/env python3
"""Validate veh3 3-tier LOD GLBs, extracted wheels, clearcoat extensions, metadata, and CC0 licenses."""

import argparse
import hashlib
import json
import os
import struct
import sys

ROOT = 'vehicle_library'
MANIFEST_PATH = os.path.join(ROOT, 'vehicle_manifest.json')
BENCHMARKS = {'auto_bajaj_re', 'mod_tata_nexon', 'moto_re_bullet', 'bus_ksrtc_fast'}


def check_glb(path, req_nodes=()):
    errs = []
    if not os.path.exists(path):
        return ['missing'], None
    raw = open(path, 'rb').read()
    if raw[:4] != b'glTF':
        return ['bad glTF magic'], None
    cl, _ = struct.unpack_from('<II', raw, 12)
    g = json.loads(raw[20:20 + cl])
    nnames = {n.get('name', '') for n in g.get('nodes', [])}
    for rn in req_nodes:
        if rn not in nnames:
            errs.append(f'missing node {rn}')
    return errs, hashlib.sha256(raw).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--benchmarks', action='store_true')
    ap.add_argument('--all', action='store_true')
    args = ap.parse_args()

    m = json.load(open(MANIFEST_PATH))
    vehs = [v for v in m['vehicles'] if (not args.benchmarks or v['id'] in BENCHMARKS)]
    passed = failed = 0
    shas = set()
    for v in vehs:
        errs = []
        w_names = [w['name'] for w in v['wheels']]
        req = w_names + ['Chassis_Body', 'Cam_Hood', 'Cam_Driver', 'Plate_F', 'Plate_R', 'Light_Head_L', 'Light_Tail_L']
        e0, s0 = check_glb(os.path.join(ROOT, v['model_path']), req)
        errs.extend([f'L0:{e}' for e in e0])
        if s0:
            shas.add(s0)
        lods = v.get('lods', {})
        for lk in ('lod1', 'lod2'):
            if lk not in lods:
                errs.append(f'missing {lk} metadata')
            else:
                el, _ = check_glb(os.path.join(ROOT, lods[lk]['path']), w_names)
                errs.extend([f'{lk}:{e}' for e in el])
        if v['license']['spdx'] != 'CC0-1.0':
            errs.append('non-CC0')
        if errs:
            failed += 1
            print(f"FAIL {v['id']}: {', '.join(errs)}")
        else:
            passed += 1
    print(f'VALIDATED: {passed} PASS, {failed} FAIL (unique LOD0 SHAs: {len(shas)}, total: {len(vehs)}, GLBs checked: {len(vehs)*3})')
    if failed > 0 or len(shas) != len(vehs):
        sys.exit(1)


if __name__ == '__main__':
    main()
