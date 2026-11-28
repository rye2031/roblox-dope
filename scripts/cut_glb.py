#!/usr/bin/env python3
# Cut a stand/base off a Meshy GLB: drops every triangle whose centroid is below ycut (model
# space; optional xmin keeps triangles left of it). Used for Phoenara (2026-11-27) and Bellowhale.
# Usage: python3 -I scripts/cut_glb.py in.glb out.glb ycut [xmin]  (run from the repo root)
import sys, json, struct, importlib.util
spec=importlib.util.spec_from_file_location('m','scripts/mesh_to_luau.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
src, dst, ycut = sys.argv[1], sys.argv[2], float(sys.argv[3])
xmin = float(sys.argv[4]) if len(sys.argv) > 4 else -99
js, binc = m.read_glb(src)
prim = js['meshes'][0]['primitives'][0]
pos = m.accessor(js, binc, prim['attributes']['POSITION'])
idx = m.accessor(js, binc, prim['indices'])
keep = []
dropped = 0
for t in range(0, len(idx), 3):
    v = [pos[i] for i in idx[t:t+3]]
    cy = sum(p[1] for p in v) / 3
    cx = sum(p[0] for p in v) / 3
    if cy < ycut and cx > xmin:
        dropped += 1
        continue
    keep += idx[t:t+3]
binc = bytearray(binc)
while len(binc) % 4:
    binc.append(0)
off = len(binc)
binc += struct.pack('<%dI' % len(keep), *keep)
js['bufferViews'].append({'buffer': 0, 'byteOffset': off, 'byteLength': len(keep) * 4, 'target': 34963})
js['accessors'].append({'bufferView': len(js['bufferViews']) - 1, 'componentType': 5125, 'count': len(keep), 'type': 'SCALAR'})
prim['indices'] = len(js['accessors']) - 1
js['buffers'][0]['byteLength'] = len(binc)
jb = json.dumps(js, separators=(',', ':')).encode()
while len(jb) % 4:
    jb += b' '
while len(binc) % 4:
    binc.append(0)
out = struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(jb) + 8 + len(binc)) + struct.pack('<I4s', len(jb), b'JSON') + jb + struct.pack('<I4s', len(binc), b'BIN\x00') + bytes(binc)
open(dst, 'wb').write(out)
print('dropped', dropped, 'kept', len(keep) // 3)
