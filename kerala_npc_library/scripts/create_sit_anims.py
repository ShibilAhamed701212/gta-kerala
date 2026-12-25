#!/usr/bin/env python3
"""Generate verified seated idle animations (M_Sitting_Idle_001.glb, F_Sitting_Idle_001.glb)
by cloning the exact node hierarchy and track targets from RPM Standing Idle GLBs,
lowering Hips.y by -0.38m, bending thighs/knees into a natural seated pose, and adding
gentle breathing spine sway across 60 keyframes."""

import json
import math
import os
import struct


def quat_from_euler_xyz(rx, ry, rz):
    cx, sx = math.cos(rx * 0.5), math.sin(rx * 0.5)
    cy, sy = math.cos(ry * 0.5), math.sin(ry * 0.5)
    cz, sz = math.cos(rz * 0.5), math.sin(rz * 0.5)
    return (
        sx * cy * cz + cx * sy * sz,
        cx * sy * cz - sx * cy * sz,
        cx * cy * sz + sx * sy * cz,
        cx * cy * cz - sx * sy * sz,
    )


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
        clen, ctype = struct.unpack('<II', f.read(8))
        gltf = json.loads(f.read(clen))
        blen, btype = struct.unpack('<II', f.read(8))
        bin_data = bytearray(f.read(blen))
    return gltf, bin_data


def write_glb(path, gltf, bin_data):
    # Pad JSON with spaces to 4-byte boundary
    js = json.dumps(gltf, separators=(',', ':')).encode('utf-8')
    while len(js) % 4 != 0:
        js += b' '
    while len(bin_data) % 4 != 0:
        bin_data += b'\x00'
    total = 12 + 8 + len(js) + 8 + len(bin_data)
    with open(path, 'wb') as f:
        f.write(struct.pack('<4sII', b'glTF', 2, total))
        f.write(struct.pack('<II', len(js), 0x4E4F534A))
        f.write(js)
        f.write(struct.pack('<II', len(bin_data), 0x004E4942))
        f.write(bin_data)


def build_sitting_glb(src_path, dst_path, hip_drop=0.38, num_frames=60, duration=3.0):
    gltf, _ = read_glb(src_path)
    nodes = gltf.get('nodes', [])
    node_idx = {n.get('name', ''): i for i, n in enumerate(nodes)}

    # Build clean binary buffer containing ONLY our animation samplers
    buf = bytearray()
    buffer_views = []
    accessors = []

    def add_accessor(values, comp_type, acc_type, count, with_minmax=False):
        while len(buf) % 4 != 0:
            buf.append(0)
        offset = len(buf)
        fmt = '<' + ('f' * len(values))
        raw = struct.pack(fmt, *values)
        buf.extend(raw)
        bv_idx = len(buffer_views)
        buffer_views.append({'buffer': 0, 'byteOffset': offset, 'byteLength': len(raw)})
        acc = {
            'bufferView': bv_idx,
            'componentType': comp_type,
            'count': count,
            'type': acc_type,
        }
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

    def add_rot_track(name, fn):
        if name not in node_idx:
            return
        vals = []
        for i in range(num_frames):
            t = i / (num_frames - 1)
            q = quat_norm(fn(t))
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

    # Base hip position from source node
    hips_base = list(nodes[node_idx['Hips']].get('translation', [0.0, 0.99, 0.0]))
    add_pos_track('Hips', lambda t: (
        hips_base[0],
        hips_base[1] - hip_drop + math.sin(t * math.pi * 2) * 0.004,
        hips_base[2] - 0.04,
    ))
    add_rot_track('Hips', lambda t: quat_from_euler_xyz(math.radians(-6), 0, 0))

    # Gentle breathing upper body
    add_rot_track('Spine', lambda t: quat_from_euler_xyz(math.radians(4 + math.sin(t * math.pi * 2) * 1.4), 0, 0))
    add_rot_track('Spine1', lambda t: quat_from_euler_xyz(math.radians(3 + math.sin(t * math.pi * 2) * 1.8), 0, 0))
    add_rot_track('Spine2', lambda t: quat_from_euler_xyz(math.radians(2 + math.sin(t * math.pi * 2) * 1.2), 0, 0))
    add_rot_track('Neck', lambda t: quat_from_euler_xyz(math.radians(-2), math.radians(math.sin(t * math.pi * 2) * 2.5), 0))
    add_rot_track('Head', lambda t: quat_from_euler_xyz(math.radians(math.sin(t * math.pi * 2) * 1.2), math.radians(math.sin(t * math.pi * 2 + 0.4) * 3.8), 0))

    # Seated legs: RPM UpLeg local +Z forward; pitch ~ -82 deg lifts thigh forward, Leg ~ +86 deg bends knee down
    add_rot_track('LeftUpLeg', lambda t: quat_from_euler_xyz(math.radians(-82), math.radians(6), math.radians(180)))
    add_rot_track('RightUpLeg', lambda t: quat_from_euler_xyz(math.radians(-82), math.radians(-6), math.radians(180)))
    add_rot_track('LeftLeg', lambda t: quat_from_euler_xyz(math.radians(86), 0, 0))
    add_rot_track('RightLeg', lambda t: quat_from_euler_xyz(math.radians(86), 0, 0))
    add_rot_track('LeftFoot', lambda t: quat_from_euler_xyz(math.radians(-4), 0, 0))
    add_rot_track('RightFoot', lambda t: quat_from_euler_xyz(math.radians(-4), 0, 0))

    # Relaxed resting arms on lap
    add_rot_track('LeftShoulder', lambda t: quat_from_euler_xyz(math.radians(4), 0, math.radians(-80)))
    add_rot_track('RightShoulder', lambda t: quat_from_euler_xyz(math.radians(4), 0, math.radians(80)))
    add_rot_track('LeftArm', lambda t: quat_from_euler_xyz(math.radians(24), math.radians(6), math.radians(26)))
    add_rot_track('RightArm', lambda t: quat_from_euler_xyz(math.radians(24), math.radians(-6), math.radians(-26)))
    add_rot_track('LeftForeArm', lambda t: quat_from_euler_xyz(math.radians(38), math.radians(-16), math.radians(12)))
    add_rot_track('RightForeArm', lambda t: quat_from_euler_xyz(math.radians(38), math.radians(16), math.radians(-12)))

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
