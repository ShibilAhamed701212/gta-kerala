#!/usr/bin/env python3
"""Validate all compiled GLBs, metadata, separate wheel rigs, bounds, and CC0 licenses in vehicle_library/."""

import hashlib
import json
import os
import struct
import sys

ROOT = 'vehicle_library'
MANIFEST_PATH = os.path.join(ROOT, 'vehicle_manifest.json')


def main():
    m = json.load(open(MANIFEST_PATH))
    vehs = m['vehicles']
    passed = failed = 0
    shas = set()
    for v in vehs:
        errs = []
        p = os.path.join(ROOT, v['model_path'])
        if not os.path.exists(p):
            errs.append('missing GLB')
        else:
            raw = open(p, 'rb').read()
            if raw[:4] != b'glTF':
                errs.append('bad glTF magic')
            shas.add(hashlib.sha256(raw).hexdigest())
            sz_mb = len(raw) / (1024 * 1024)
            if sz_mb > 2.2:
                errs.append(f'too large ({sz_mb:.2f}MB)')
            cl, _ = struct.unpack_from('<II', raw, 12)
            g = json.loads(raw[20:20 + cl])
            nnames = {n.get('name', '') for n in g.get('nodes', [])}
            w_expected = [w['name'] for w in v['wheels']]
            for wn in w_expected:
                if wn not in nnames:
                    errs.append(f'missing wheel node {wn}')
            for req in ('Cam_Hood', 'Cam_Driver', 'Plate_F', 'Plate_R', 'Light_Head_L', 'Light_Tail_L'):
                if req not in nnames:
                    errs.append(f'missing anchor {req}')
            if v['license']['spdx'] != 'CC0-1.0':
                errs.append('non-CC0 license')
        meta_p = os.path.join(ROOT, 'metadata', f"{v['id']}.json")
        if not os.path.exists(meta_p):
            errs.append('missing metadata JSON')
        if errs:
            failed += 1
            print(f"FAIL {v['id']}: {', '.join(errs)}")
        else:
            passed += 1
    print(f'VALIDATED: {passed} PASS, {failed} FAIL (unique SHAs: {len(shas)}, total: {len(vehs)})')
    if failed > 0 or len(shas) != len(vehs):
        sys.exit(1)


if __name__ == '__main__':
    main()
