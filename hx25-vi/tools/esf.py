"""Read-only walker for CA ESF files in ABCA format (startpos/saves), enough to locate and patch fixed-size values.
Node = dict(name, version, start, end, children=[...]) for records; values are (type, value, offset)."""
import struct

def cauleb(d, o):
    v = 0
    while True:
        b = d[o]; o += 1
        v = (v << 7) | (b & 0x7f)
        if not b & 0x80: return v, o

class Esf:
    def __init__(self, d):
        assert d[:4] == b'\xca\xab\x00\x00', d[:4]
        self.d = d
        off = struct.unpack_from('<I', d, 12)[0]
        o = off; n = struct.unpack_from('<H', d, o)[0]; o += 2; self.names = []
        for _ in range(n):
            l = struct.unpack_from('<H', d, o)[0]; self.names.append(d[o + 2:o + 2 + l].decode('latin1')); o += 2 + l
        self.u16 = {}; self.u16_order = []; n = struct.unpack_from('<I', d, o)[0]; o += 4
        for _ in range(n):
            l = struct.unpack_from('<H', d, o)[0]; s = d[o + 2:o + 2 + 2 * l].decode('utf-16-le'); o += 2 + 2 * l
            i_ = struct.unpack_from('<I', d, o)[0]; self.u16[i_] = s; self.u16_order.append(i_); o += 4
        self.asc = {}; self.asc_order = []; n = struct.unpack_from('<I', d, o)[0]; o += 4
        for _ in range(n):
            l = struct.unpack_from('<H', d, o)[0]; s = d[o + 2:o + 2 + l].decode('latin1'); o += 2 + l
            i_ = struct.unpack_from('<I', d, o)[0]; self.asc[i_] = s; self.asc_order.append(i_); o += 4
        self.data_end = off
        # the root record always uses the long header (u16 name index + version byte)
        d = self.d; ni = struct.unpack_from('<H', d, 17)[0]; ver = d[19]
        size, o = cauleb(d, 20); self._rootsz = d[20:o]; end = o + size; ch = []
        while o < end:
            c, o = self.node(o); ch.append(c)
        assert end == off, (end, off)
        self.root = {'name': self.names[ni], 'ver': ver, 'start': 16, 'hdr': 20, 'szlen': o - 20 - 0, 'end': end, 'children': ch}
        self.root['szlen'] = len(self._rootsz)

    def node(self, o):
        d = self.d; t = d[o]; start = o; o += 1
        if t & 0x80:
            if t & 0x20:
                ni = struct.unpack_from('<H', d, o)[0]; ver = d[o + 2]; o += 3
            else:
                ver = (t & 31) >> 1; ni = ((t & 1) << 8) + d[o]; o += 1
            name = self.names[ni]; hdr = o
            if t & 0x40:   # record block: list of items, each a list of children
                size, o = cauleb(d, o); szlen = o - hdr; o0 = o
                cnt, o = cauleb(d, o); cntlen = o - o0; end = o + size; items = []; iends = []; isz = []
                for _ in range(cnt):
                    o1 = o; sz, o = cauleb(d, o); isz.append(o - o1); iend = o + sz; ch = []
                    while o < iend:
                        c, o = self.node(o); ch.append(c)
                    assert o == iend, ('item overrun', start, o, iend)
                    items.append(ch); iends.append(iend)
                return {'name': name, 'ver': ver, 'start': start, 'hdr': hdr, 'szlen': szlen, 'cntlen': cntlen, 'end': end,
                        'items': items, 'iends': iends, 'iszlen': isz}, end
            size, o = cauleb(d, o); szlen = o - hdr; end = o + size; ch = []
            while o < end:
                c, o = self.node(o); ch.append(c)
            assert o == end, ('record overrun', name, start, o, end)
            return {'name': name, 'ver': ver, 'start': start, 'hdr': hdr, 'szlen': szlen, 'end': end, 'children': ch}, end
        if t in (0x21, 0x25): return ('asc', self.asc.get(struct.unpack_from('<I', d, o)[0]), start), o + 4   # newer ascii variants
        if t == 0x23: return ('u8x', d[o], start), o + 1
        if t == 0x24: return ('u16x', struct.unpack_from('<H', d, o)[0], start), o + 2
        if t == 0x26: return ('u64x', d[o:o + 8], start), o + 8
        if t == 0x00: return ('none', None, start), o
        if t & 0x40:   # arrays of values: skip by byte length
            size, o = cauleb(d, o)
            return ('arr%02x' % (t & 0x3f), d[o:o + size], start), o + size
        if t == 0x01: return ('bool', d[o] != 0, start), o + 1
        if t == 0x12: return ('bool', True, start), o
        if t == 0x13: return ('bool', False, start), o
        if t == 0x02: return ('i8', struct.unpack_from('<b', d, o)[0], start), o + 1
        if t == 0x03: return ('i16', struct.unpack_from('<h', d, o)[0], start), o + 2
        if t == 0x04: return ('i32', struct.unpack_from('<i', d, o)[0], start), o + 4
        if t == 0x05: return ('i64', struct.unpack_from('<q', d, o)[0], start), o + 8
        if t == 0x06: return ('u8', d[o], start), o + 1
        if t == 0x07: return ('u16', struct.unpack_from('<H', d, o)[0], start), o + 2
        if t == 0x08: return ('u32', struct.unpack_from('<I', d, o)[0], start), o + 4
        if t == 0x09: return ('u64', struct.unpack_from('<Q', d, o)[0], start), o + 8
        if t == 0x0a: return ('f32', struct.unpack_from('<f', d, o)[0], start), o + 4
        if t == 0x0b: return ('f64', struct.unpack_from('<d', d, o)[0], start), o + 8
        if t == 0x0c: return ('xy', struct.unpack_from('<2f', d, o), start), o + 8
        if t == 0x0d: return ('xyz', struct.unpack_from('<3f', d, o), start), o + 12
        if t == 0x0e: return ('u16s', self.u16.get(struct.unpack_from('<I', d, o)[0]), start), o + 4
        if t == 0x0f: return ('asc', self.asc.get(struct.unpack_from('<I', d, o)[0]), start), o + 4
        if t == 0x10: return ('angle', struct.unpack_from('<H', d, o)[0], start), o + 2
        if t == 0x14: return ('u32', 0, start), o
        if t == 0x15: return ('u32', 1, start), o
        if t == 0x16: return ('u32', d[o], start), o + 1
        if t == 0x17: return ('u32', struct.unpack_from('>H', d, o)[0], start), o + 2
        if t == 0x18: return ('u32', int.from_bytes(d[o:o + 3], 'big'), start), o + 3
        if t == 0x19: return ('i32', 0, start), o
        if t == 0x1a: return ('i32', struct.unpack_from('<b', d, o)[0], start), o + 1
        if t == 0x1b: return ('i32', struct.unpack_from('>h', d, o)[0], start), o + 2
        if t == 0x1c: v = int.from_bytes(d[o:o + 3], 'big', signed=True); return ('i32', v, start), o + 3
        if t == 0x1d: return ('f32', 0.0, start), o
        raise ValueError('type %02x at %d' % (t, start))

def walk(n, path=()):
    """yield (path, node) for every record (block items appear as name[i])"""
    p = path + (n['name'],)
    yield p, n
    for c in n.get('children', []):
        if isinstance(c, dict): yield from walk(c, p)
    for i, it in enumerate(n.get('items', [])):
        for c in it:
            if isinstance(c, dict): yield from walk(c, p + ('%s[%d]' % (n['name'], i),))

def values(n):
    return [c for c in n.get('children', []) if not isinstance(c, dict)]


def enc(v, width=0):
    """cauleb encode, padded with 0x80 continuation bytes to at least `width` bytes (matches CA's padding)"""
    g = [v & 0x7f]; v >>= 7
    while v: g.append(v & 0x7f); v >>= 7
    while len(g) < width: g.append(0)
    g.reverse()
    return bytes([b | 0x80 for b in g[:-1]] + [g[-1]])

def _children(d, ch, end):
    out = []
    for i, c in enumerate(ch):
        if isinstance(c, dict):
            out.append(c['raw'] if 'raw' in c else ser(d, c))
        else:
            if len(c) > 3: out.append(c[3]); continue           # replaced value: (type, val, start, rawbytes)
            nxt = end; j = i + 1
            while j < len(ch):
                c2 = ch[j]; j += 1
                if isinstance(c2, dict) and 'raw' in c2: continue
                nxt = c2['start'] if isinstance(c2, dict) else c2[2]; break
            out.append(d[c[2]:nxt])
    return b''.join(out)

def ser(d, n):
    if 'raw' in n: return n['raw']
    head = d[n['start']:n['hdr']]
    if 'items' in n:
        body = []
        for ch, iend, w in zip(n['items'], n['iends'], n['iszlen'] + [1] * (len(n['items']) - len(n['iszlen']))):
            b = _children(d, ch, iend); body.append(enc(len(b), w) + b)
        body = b''.join(body)
        return head + enc(len(body), n['szlen']) + enc(len(n['items']), n['cntlen']) + body
    body = _children(d, n['children'], n['end'])
    return head + enc(len(body), n['szlen']) + body

def dump(E, d):
    """serialise the whole file (root + string tables)"""
    import struct as S
    body = ser(d, E.root)
    out = [d[:12], S.pack('<I', 16 + len(body)), body]
    out.append(S.pack('<H', len(E.names)))
    for nm in E.names: b = nm.encode('latin1'); out.append(S.pack('<H', len(b)) + b)
    out.append(S.pack('<I', len(E.u16)))
    for i in E.u16_order + sorted(set(E.u16) - set(E.u16_order)):
        s_ = E.u16[i]; b = s_.encode('utf-16-le'); out.append(S.pack('<H', len(b) // 2) + b + S.pack('<I', i))
    out.append(S.pack('<I', len(E.asc)))
    for i in E.asc_order + sorted(set(E.asc) - set(E.asc_order)):
        s_ = E.asc[i]; b = s_.encode('latin1'); out.append(S.pack('<H', len(b)) + b + S.pack('<I', i))
    return b''.join(out)
