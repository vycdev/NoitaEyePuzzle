from replay import BIN,read,subprocess,np,t,OUT,perf_counter
from nodes import NODES


def grade(src,rows):
    a,b=np.triu_indices(116,1)
    u,v=np.array(NODES)[a],np.array(NODES)[b]
    bits=(src[u,None]==src[v,None])!=(rows[:,u].T==rows[:,v].T)
    buf=np.packbits(bits,axis=1)
    width=(len(rows)+63)//64
    padded=np.pad(buf,((0,0),(0,width*8-buf.shape[1])))
    out=subprocess.check_output([BIN.with_name('four')],input=bytes([width])+padded.tobytes())
    return list(map(int,out.split()))


if __name__=='__main__':
    start=perf_counter()
    results={}
    for which in ['train','test']:
        for row in t.load(OUT/(which+'.json'))['records']:
            st,src,rows=read(row['index'])
            hits=grade(src,rows)
            assert hits[0]==t.load(OUT/('curve_'+which+'.json'))['records'][row['index']%100]['oracle'][2]
            results[row['rune']]=hits
            print(row['rune'],hits,len(rows),flush=True)
    t.save(OUT/'four.json',dict(records=results,seconds=perf_counter()-start))
