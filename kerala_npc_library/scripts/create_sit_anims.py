#!/usr/bin/env python3
"""Generate verified seated idle animations (M_Sitting_Idle_001.glb, F_Sitting_Idle_001.glb)
by reading frame-0 rest quaternions from the real RPM Standing Idle GLBs and applying
smooth relative quaternion deltas for hips, spine, thighs, knees, feet, and arms."""

import json
import math
import os
import struct


def quat_from_axis_angle(ax, ay, az, rad):
    s = math.sin(rad * 0.5)
    c = math.cos(rad * 0.5)
    m = math.sqrt(ax * ax + ay * ay + az * az) or 1.0
    return (ax / m * s, ay / m * s, az / m * s, c)


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    )


def quat_norm(q):
    m = math.sqrt(sum(c * c for c in q)) or 1.0
    return tuple(c / m for c in q)


def read_glb(path):
    with open(path, 'rb') as f:
        magic, ver, length = struct.unpack('<4sII', f.read(12))
        assert magic == b'glTF', f'Bad magic in {path}'
        clen, _ = struct.unpack('<II', f.read(8))
        gltf = json.loads(f.read(clen))
        blen, _ = struct.unpack('<II', f.read(8))
        bin_data = f.read(blen)
    return gltf, bin_data


def write_glb(path, gltf, bin_data):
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


def extract_frame0(gltf, bin_data):
    nodes = gltf['nodes']
    anim = gltf['animations'][0]
    pos = {}
    rot = {}
    for ch in anim['channels']:
        nm = nodes[ch['target']['node']].get('name', '')
        s = anim['samplers'][ch['sampler']]
        acc = gltf['accessors'][s['output']]
        bv = gltf['bufferViews'][acc['bufferView']]
        off = bv.get('byteOffset', 0) + acc.get('byteOffset', 0)
        if ch['target']['path'] == 'translation':
            pos[nm] = struct.unpack_from('<3f', bin_data, off)
        elif ch['target']['path'] == 'rotation':
            rot[nm] = quat_norm(struct.unpack_from('<4f', bin_data, off))
    return pos, rot


def build_sitting_glb(src_path, dst_path, hip_drop=0.38, num_frames=60, duration=3.0):
    gltf, src_bin = read_glb(src_path)
    nodes = gltf.get('nodes', [])
    node_idx = {n.get('name', ''): i for i, n in enumerate(nodes)}
    f0_pos, f0_rot = extract_frame0(gltf, src_bin)

    buf = bytearray()
    buffer_views = []
    accessors = []

    def add_accessor(values, comp_type, acc_type, count, with_minmax=False):
        while len(buf) % 4 != 0:
            buf.append(0)
        offset = len(buf)
        raw = struct.pack('<' + ('f' * len(values)), *values)
        buf.extend(raw)
        bv_idx = len(buffer_views)
        buffer_views.append({'buffer': 0, 'byteOffset': offset, 'byteLength': len(raw)})
        acc = {'bufferView': bv_idx, 'componentType': comp_type, 'count': count, 'type': acc_type}
        if with_minmax:
            acc['min'] = [min(values)]
            acc['max'] = [max(values)]
        acc_idx = len(accessors)
        accessors.append(acc)
        return acc_idx

    times = [i * (duration / (num_frames - 1)) for i in range(num_frames)]
    t_acc = add_accessor(times, 5126, 'SCALAR', num_frames, with_minmax=True)

    samplers = []
    channels = []

    def add_rot_delta(name, delta_fn):
        if name not in node_idx:
            return
        base_q = f0_rot.get(name, tuple(nodes[node_idx[name]].get('rotation', [0, 0, 0, 1])))
        vals = []
        for i in range(num_frames):
            t = i / (num_frames - 1)
            q = quat_norm(quat_mul(base_q, delta_fn(t)))
            vals.extend(q)
        o_acc = add_accessor(vals, 5126, 'VEC4', num_frames)
        si = len(samplers)
        samplers.append({'input': t_acc, 'output': o_acc, 'interpolation': 'LINEAR'})
        channels.append({'sampler': si, 'target': {'node': node_idx[name], 'path': 'rotation'}})

    def add_pos_track(name, fn):
        if name not in node_idx:
            return
        vals = []
        for i in range(num_frames):
            t = i / (num_frames - 1)
            vals.extend(fn(t))
        o_acc = add_accessor(vals, 5126, 'VEC3', num_frames)
        si = len(samplers)
        samplers.append({'input': t_acc, 'output': o_acc, 'interpolation': 'LINEAR'})
        channels.append({'sampler': si, 'target': {'node': node_idx[name], 'path': 'translation'}})

    hb = f0_pos.get('Hips', (0.0, 0.99, 0.0))
    add_pos_track('Hips', lambda t: (
        hb[0],
        hb[1] - hip_drop + math.sin(t * math.pi * 2) * 0.004,
        hb[2],
    ))

    # Gentle breathing upper body using relative deltas over true standing idle pose
    add_rot_delta('Hips', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(-5)))
    add_rot_delta('Spine', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(3 + math.sin(t * math.pi * 2) * 1.4)))
    add_rot_delta('Spine1', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(2 + math.sin(t * math.pi * 2) * 1.6)))
    add_rot_delta('Spine2', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(1.5 + math.sin(t * math.pi * 2) * 1.1)))
    add_rot_delta('Neck', lambda t: quat_from_axis_angle(0, 1, 0, math.radians(math.sin(t * math.pi * 2) * 2.5)))
    add_rot_delta('Head', lambda t: quat_from_axis_angle(0, 1, 0, math.radians(math.sin(t * math.pi * 2 + 0.5) * 3.8)))

    # RPM UpLeg is flipped 180 deg around Z (rest ~ [0.04, 0, 0.997, 0]), so local +X rotates thigh FORWARD (-Z -> +Z)
    # Using relative X delta of +82 deg swings both knees forward into a clean chair sit!
    # RPM Leg local -X bends shin BACK/DOWN behind knee (+84 deg opposite thigh).
    add_rot_delta('LeftUpLeg', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(82)))
    add_rot_delta('RightUpLeg', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(82)))
    add_rot_delta('LeftLeg', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(-84)))
    add_rot_delta('RightLeg', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(-84)))
    add_rot_delta('LeftFoot', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(6)))
    add_rot_delta('RightFoot', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(6)))

    # Relaxed arms resting gently over lap
    add_rot_delta('LeftArm', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(-22)))
    add_rot_delta('RightArm', lambda t: quat_from_axis_angle(1, 0, 0, math.radians(-22)))
    add_rot_delta('LeftForeArm', lambda t: quat_from_axis_angle(0, 0, 1, math.radians(28)))
    add_rot_delta('RightForeArm', lambda t: quat_from_axis_angle(0, 0, 1, math.radians(-28)))

    out_gltf = {
        'asset': {'version': '2.0', 'generator': 'Kerala100 create_sit_anims.py'},
        'scene': gltf.get('scene', 0),
        'scenes': gltf.get('scenes', [{'nodes': [0]}]),
        'nodes': nodes,
        'buffers': [{'byteLength': len(buf)}],
        'bufferViews': buffer_views,
        'accessors': accessors,
        'animations': [{
            'name': 'Sitting_Idle',
            'samplers': samplers,
            'channels': channels,
        }],
    }
    write_glb(dst_path, out_gltf, buf)
    print(f'CREATED {dst_path}: {os.path.getsize(dst_path)} bytes, {len(channels)} channels')


def main():
    os.makedirs('kerala_npc_library/animations', exist_ok=True)
    build_sitting_glb(
        'kerala_npc_library/animations/M_Standing_Idle_001.glb',
        'kerala_npc_library/animations/M_Sitting_Idle_001.glb',
        hip_drop=0.38,
    )
    build_sitting_glb(
        'kerala_npc_library/animations/F_Standing_Idle_001.glb',
        'kerala_npc_library/animations/F_Sitting_Idle_001.glb',
        hip_drop=0.36,
    )


if __name__ == '__main__':
    main()
