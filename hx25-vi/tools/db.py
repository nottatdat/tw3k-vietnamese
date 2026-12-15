"""Minimal Total War DB table reader/writer driven by RPFM's schema_3k.ron.
read(table_name, bytes) -> (header, version, fields, rows);  write(header, version, fields, rows) -> bytes"""
import re, struct, os

SCHEMA = os.environ.get('TW_SCHEMA', '/tmp/claude-1000/s/586907771909/scratchpad/schema/schema_3k.ron')
_defs = None

def _load():
    global _defs
    if _defs is not None: return _defs
    s = open(SCHEMA, encoding='utf8').read(); _defs = {}
    for m in re.finditer(r'\n        "([a-z0-9_]+_tables)": \[', s):
        name = m.group(1); start = m.end()
        end = s.find('\n        ],', start)
        body = s[start:end]; vers = {}
        for vm in re.finditer(r'\n            \(\n                version: (\d+),\n                fields: \[(.*?)\n                \],', body, re.S):
            fields = re.findall(r'name: "([^"]+)",\s*field_type: ([A-Za-z0-9]+)', vm.group(2))
            vers[int(vm.group(1))] = fields
        _defs[name] = vers
    return _defs

def _str8(d, o):
    n = struct.unpack_from('<H', d, o)[0]; return d[o + 2:o + 2 + n].decode('utf8'), o + 2 + n
def _str16(d, o):
    n = struct.unpack_from('<H', d, o)[0]; return d[o + 2:o + 2 + 2 * n].decode('utf-16-le'), o + 2 + 2 * n

def read(table, d):
    o = 0; header = b''
    if d[:4] == b'\xfd\xfe\xfc\xff':
        n = struct.unpack_from('<H', d, 4)[0]; o = 6 + 2 * n
    version = 0
    if d[o:o + 4] == b'\xfc\xfd\xfe\xff':
        version = struct.unpack_from('<i', d, o + 4)[0]; o += 8
    header = d[:o]
    assert d[o] == 1, 'unexpected table marker'
    count = struct.unpack_from('<I', d, o + 1)[0]; o += 5
    fields = _load()[table][version]
    rows = []
    for _ in range(count):
        r = []
        for _, t in fields:
            if t == 'Boolean': r.append(d[o] != 0); o += 1
            elif t == 'I32': r.append(struct.unpack_from('<i', d, o)[0]); o += 4
            elif t == 'I64': r.append(struct.unpack_from('<q', d, o)[0]); o += 8
            elif t == 'I16': r.append(struct.unpack_from('<h', d, o)[0]); o += 2
            elif t == 'F32': r.append(struct.unpack_from('<f', d, o)[0]); o += 4
            elif t == 'F64': r.append(struct.unpack_from('<d', d, o)[0]); o += 8
            elif t == 'ColourRGB': r.append(struct.unpack_from('<I', d, o)[0]); o += 4
            elif t == 'StringU8': v, o = _str8(d, o); r.append(v)
            elif t == 'StringU16': v, o = _str16(d, o); r.append(v)
            elif t == 'OptionalI32':
                if d[o]: r.append(struct.unpack_from('<i', d, o + 1)[0]); o += 5
                else: r.append(None); o += 1
            elif t == 'OptionalStringU8':
                if d[o]: v, o = _str8(d, o + 1); r.append(v)
                else: r.append(None); o += 1
            elif t == 'OptionalStringU16':
                if d[o]: v, o = _str16(d, o + 1); r.append(v)
                else: r.append(None); o += 1
            else: raise ValueError('field type ' + t)
        rows.append(r)
    assert o == len(d), f'{table}: decoded {o} of {len(d)} bytes'
    return header, version, fields, rows

def write(header, version, fields, rows):
    out = [header, b'\x01', struct.pack('<I', len(rows))]
    for r in rows:
        for (_, t), v in zip(fields, r):
            if t == 'Boolean': out.append(b'\x01' if v else b'\x00')
            elif t == 'I32': out.append(struct.pack('<i', v))
            elif t == 'I64': out.append(struct.pack('<q', v))
            elif t == 'I16': out.append(struct.pack('<h', v))
            elif t == 'F32': out.append(struct.pack('<f', v))
            elif t == 'F64': out.append(struct.pack('<d', v))
            elif t == 'ColourRGB': out.append(struct.pack('<I', v))
            elif t == 'OptionalI32':
                out.append(b'\x00' if v is None else b'\x01' + struct.pack('<i', v))
            elif t in ('StringU8', 'OptionalStringU8'):
                if t.startswith('Optional'): out.append(b'\x01' if v is not None else b'\x00')
                if v is not None or not t.startswith('Optional'):
                    b = v.encode('utf8'); out.append(struct.pack('<H', len(b)) + b)
            elif t in ('StringU16', 'OptionalStringU16'):
                if t.startswith('Optional'): out.append(b'\x01' if v is not None else b'\x00')
                if v is not None or not t.startswith('Optional'):
                    b = v.encode('utf-16-le'); out.append(struct.pack('<H', len(b) // 2) + b)
    return b''.join(out)
