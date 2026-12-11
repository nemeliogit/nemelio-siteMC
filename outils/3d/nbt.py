import gzip, struct, sys
def lire(path):
    data = gzip.decompress(open(path,'rb').read()); p=[0]
    def rd(n): s=data[p[0]:p[0]+n]; p[0]+=n; return s
    def tag(t):
        if t==1: return struct.unpack('>b',rd(1))[0]
        if t==2: return struct.unpack('>h',rd(2))[0]
        if t==3: return struct.unpack('>i',rd(4))[0]
        if t==4: return struct.unpack('>q',rd(8))[0]
        if t==5: return struct.unpack('>f',rd(4))[0]
        if t==6: return struct.unpack('>d',rd(8))[0]
        if t==7: n=struct.unpack('>i',rd(4))[0]; return rd(n)
        if t==8: n=struct.unpack('>H',rd(2))[0]; return rd(n).decode('utf-8')
        if t==9:
            it=rd(1)[0]; n=struct.unpack('>i',rd(4))[0]; return [tag(it) for _ in range(n)]
        if t==10:
            d={}
            while True:
                it=rd(1)[0]
                if it==0: return d
                nl=struct.unpack('>H',rd(2))[0]; nm=rd(nl).decode('utf-8'); d[nm]=tag(it)
        if t==11: n=struct.unpack('>i',rd(4))[0]; return list(struct.unpack('>%di'%n, rd(4*n)))
        if t==12: n=struct.unpack('>i',rd(4))[0]; return list(struct.unpack('>%dq'%n, rd(8*n)))
        raise ValueError(t)
    t=rd(1)[0]; nl=struct.unpack('>H',rd(2))[0]; rd(nl); return tag(t)
if __name__=='__main__':
    d=lire(sys.argv[1])
    def show(d,ind=0):
        for k,v in d.items():
            if isinstance(v,dict): print(' '*ind+k+':'); show(v,ind+2)
            elif isinstance(v,(bytes,list)) and len(v)>20: print(' '*ind+k, type(v).__name__, len(v))
            else: print(' '*ind+k, v)
    show(d)
