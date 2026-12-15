"""Load/save a TW3K startpos.esf whose world lives in an LZMA COMPRESSED_DATA record."""
import lzma, struct
import esf


class Startpos:
    def __init__(self, d):
        self.d = d
        self.E = esf.Esf(d)
        self.cd = next(c for c in self.E.root['children'] if isinstance(c, dict) and c['name'] == 'COMPRESSED_DATA')
        self.bi = next(i for i, c in enumerate(self.cd['children']) if not isinstance(c, dict))
        self.info = next(c for c in self.cd['children'] if isinstance(c, dict) and c['name'] == 'COMPRESSED_DATA_INFO')
        v = esf.values(self.info)
        self.size, self.props = v[0][1], v[1][1]
        blob = self.cd['children'][self.bi][1]
        self.wd = lzma.decompress(self.props + struct.pack('<Q', self.size) + blob, format=lzma.FORMAT_ALONE)
        assert len(self.wd) == self.size
        self.W = esf.Esf(self.wd)

    def dump(self):
        w = esf.dump(self.W, self.wd)
        dict_size = struct.unpack_from('<I', self.props, 1)[0]
        p = self.props[0]; lc, lp, pb = p % 9, (p // 9) % 5, p // 45
        comp = lzma.compress(w, format=lzma.FORMAT_ALONE,
                             filters=[{'id': lzma.FILTER_LZMA1, 'dict_size': dict_size, 'lc': lc, 'lp': lp, 'pb': pb}])
        assert comp[:5] == self.props, (comp[:5].hex(), self.props.hex())
        comp = comp[13:]
        assert lzma.decompress(self.props + struct.pack('<Q', len(w)) + comp, format=lzma.FORMAT_ALONE) == w
        # blob value: keep the original type byte and size-field width
        t, _, start = self.cd['children'][self.bi][:3]
        _, o = esf.cauleb(self.d, start + 1)
        raw = self.d[start:start + 1] + esf.enc(len(comp), o - start - 1) + comp
        self.cd['children'][self.bi] = ('arr06', comp, start, raw)
        # uncompressed size value inside COMPRESSED_DATA_INFO
        ch = self.info['children']
        k = next(i for i, c in enumerate(ch) if not isinstance(c, dict))
        st = ch[k][2]; n = len(w)
        raw = bytes([0x18]) + n.to_bytes(3, 'big') if n < 1 << 24 else b'\x08' + struct.pack('<I', n)
        ch[k] = ('u32', n, st, raw)
        return esf.dump(self.E, self.d)
