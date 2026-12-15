import struct, sys
def read_pack(path):
    f=open(path,'rb'); h=f.read(28)
    magic,typ,pic,pis,fc,fis,ts=struct.unpack('<4s6I',h)
    assert magic==b'PFH5',magic
    flags=typ&~0xF
    if flags&0x100: f.read(20)
    f.read(pis)
    idx=f.read(fis); off=0; ents=[]
    for _ in range(fc):
        size,=struct.unpack_from('<I',idx,off); off+=4
        if flags&0x40: off+=4
        comp=idx[off]; off+=1
        end=idx.index(b'\0',off); name=idx[off:end].decode('latin1'); off=end+1
        ents.append([name,size,comp])
    pos=f.tell()
    for e in ents: e.append(pos); pos+=e[1]
    return typ,ents
def get(path,ent):
    with open(path,'rb') as f:
        f.seek(ent[3]); d=f.read(ent[1])
    assert not ent[2],'compressed'
    return d
def read_loc(d):
    assert d[:2]==b'\xff\xfe' and d[2:6]==b'LOC\0',d[:8]
    ver,n=struct.unpack_from('<II',d,6); o=14; out=[]
    def s():
        nonlocal o
        l,=struct.unpack_from('<H',d,o); o+=2; v=d[o:o+2*l].decode('utf-16le'); o+=2*l; return v
    for _ in range(n):
        k=s(); t=s(); tt=d[o]; o+=1; out.append((k,t,tt))
    return out
def write_loc(rows):
    b=bytearray(b'\xff\xfeLOC\0'+struct.pack('<II',1,len(rows)))
    for k,t,tt in rows:
        for v in (k,t):
            e=v.encode('utf-16le'); b+=struct.pack('<H',len(e)//2)+e
        b.append(tt)
    return bytes(b)
def write_pack(path,files,typ=3):
    files=sorted(files,key=lambda x:x[0].lower())
    idx=bytearray()
    for n,d in files: idx+=struct.pack('<I',len(d))+b'\0'+n.encode('latin1')+b'\0'
    with open(path,'wb') as f:
        f.write(struct.pack('<4s6I',b'PFH5',typ,0,0,len(files),len(idx),0)); f.write(idx)
        for n,d in files: f.write(d)
