#!/usr/bin/env python3
"""Minimal asar tool.
  asar.py x <app.asar> <dir>                 extract (unpacked/link entries skipped)
  asar.py p <orig.asar> <dir> <out.asar>     repack <dir> using orig's header order; files changed in <dir>
                                             replace the old bytes, files new in <dir> are appended."""
import json, os, struct, sys
def read_header(path):
    with open(path, 'rb') as f:
        _, hsize, _, jlen = struct.unpack('<4I', f.read(16))
        return json.loads(f.read(jlen)), 8 + hsize
def extract(asar, out):
    h, base = read_header(asar)
    with open(asar, 'rb') as f:
        def walk(node, path):
            os.makedirs(path, exist_ok=True)
            for name, n in node['files'].items():
                p = os.path.join(path, name)
                if 'files' in n: walk(n, p)
                elif n.get('unpacked') or 'link' in n: continue
                else: f.seek(base + int(n['offset'])); open(p, 'wb').write(f.read(n['size']))
        walk(h, out)
def pack(orig, src, out):
    h, _ = read_header(orig); blobs = []; off = [0]
    def walk(node, path):
        new = {k: v for k, v in node.items() if k != 'files'}; new['files'] = {}
        for name, n in node['files'].items():
            p = os.path.join(path, name)
            if 'files' in n: new['files'][name] = walk(n, p)
            elif n.get('unpacked') or 'link' in n: new['files'][name] = n
            else: new['files'][name] = put(p, n)
        for name in sorted(os.listdir(path)):  # files added by the patch
            if name not in node['files']:
                p = os.path.join(path, name)
                new['files'][name] = walk({'files': {}}, p) if os.path.isdir(p) else put(p, {})
        return new
    def put(p, n):
        d = open(p, 'rb').read(); e = dict(n); e['size'] = len(d); e['offset'] = str(off[0]); e.pop('integrity', None)
        blobs.append(d); off[0] += len(d); return e
    nh = walk(h, src)
    j = json.dumps(nh, separators=(',', ':'), ensure_ascii=False).encode()
    pad = (4 - len(j) % 4) % 4
    body = struct.pack('<I', len(j)) + j + b'\0' * pad          # inner pickle: payload size + string
    hdr = struct.pack('<I', len(body)) + body                    # header pickle
    with open(out, 'wb') as f:
        f.write(struct.pack('<I', 4)); f.write(struct.pack('<I', len(hdr))); f.write(hdr)
        for b in blobs: f.write(b)
if __name__ == '__main__':
    if sys.argv[1] == 'x': extract(sys.argv[2], sys.argv[3])
    else: pack(sys.argv[2], sys.argv[3], sys.argv[4])
