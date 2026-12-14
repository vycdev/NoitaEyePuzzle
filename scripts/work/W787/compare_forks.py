"""X4 with two switch-selected column tables, paired with Follow-up 4."""
from memory import lib, forks
from common import *
from double import column_pair_plant
import resource


def main():
    resource.setrlimit(resource.RLIMIT_CPU,(90,90))
    lib.returns_two.argtypes=lib.returns.argtypes
    lib.returns_two.restype=None
    for lang,src in books().items():
        result={}
        for k in range(1,5):
            x,y,initial,free=forks.sample(lang,k,src)
            r=rng('extra:'+lang+':'+str(k))
            n,A=initial.shape
            other=np.array([r.sample(range(82),A) for _ in range(n)],np.uint8)
            cols=np.stack((initial,other),axis=1)
            assert cols.flags.c_contiguous
            for c in CELLS:
                prev=0 if c.start==1 else c.B.index(5)
                fixed=np.tile(np.frombuffer(ROWS[c.name][1],np.uint8),(n,1))
                for j,m in enumerate(src[2]):
                    for arm,bits in [('fixed',fixed),('free',free)]:
                        out=np.empty_like(x)
                        lib.returns_two(n,A,prev,x.ctypes.data,y.ctypes.data,cols.ctypes.data,
                                        m,bits.ctypes.data,b''.join(c.rows),out.ctypes.data)
                        tag=f'{lang}/{c.name}/{j}/{arm}/{k}'
                        depth=(k+17*j+11*CELLS.index(c)+int(arm=='free'))%64
                        cell=c._replace(width=depth)
                        a,b=[column_pair_plant(cell,s[0],m,cols[0],bits[0])[c.start+20:]
                             for s in (x,y)]
                        assert out[0,depth]==next((t for t in range(40)
                                                   if a[t:t+4]==b[t:t+4]),40)
                        result[tag]=[(2*np.median(out,axis=0)).astype(int).tolist(),
                                     (out<=4).sum(0).tolist()]
            print(lang,k,round(time.process_time(),2),flush=True)
        save('returns_two_'+lang,dict(cells=result,cpu_s_cumulative=time.process_time()))


if __name__=='__main__':
    main()
