"""Common-table comparison of the c16 overwrite versus W794 on the same book half."""
import json
from time import perf_counter
import sys
import numpy as np
from shared import B, F, C, T, rng, gen, OUT
from practice import Source, grid
from main import alternate, extra, SIZES, histogram


class Original(Source):
    def packet(self,g,record=False):
        return F['source'](g,self.lang,self.stats)


def couple(g,x,h,y,a,b,m):
    sl=slice(16,17+m)
    xx=np.concatenate((x[:,:,sl],a[:,:,sl]),axis=1)
    hh=np.concatenate((h[:,:,sl],b[:,:,sl]),axis=1)
    yy=np.concatenate((y[:,:,sl],g.integers(82,size=a[:,:,sl].shape,dtype=np.int16)),axis=1)
    for j in range(9,18):
        same=hh[:,:j]==hh[:,j:j+1]
        duplicate=same&(xx[:,:j]==xx[:,j:j+1])
        for k in range(j):
            np.copyto(yy[:,j],yy[:,k],where=duplicate[:,k])
        different=same&~duplicate
        i,c=np.where(((yy[:,:j]==yy[:,j:j+1])&different).any(1))
        while len(i):
            yy[i,j,c]=g.integers(82,size=len(i),dtype=np.int16)
            bad=((yy[i,:j,c]==yy[i,j,c,None])&different[i,:,c]).any(1)
            i,c=i[bad],c[bad]
    out=y.copy()
    out[:,:,sl]=yy[:,9:]
    return out


def draw(s,ref,m,role,n):
    s.clear()
    ref.clear()
    key=('primary','span',s.lang,m,role)
    g1,g2=[rng(*key,'text') for _ in range(2)]
    bg,tg,ug=[gen(*key,k) for k in ('bits','tables','extend')]
    vals,other=[],[]
    for lo in range(0,n,500):
        r=min(500,n-lo)
        a=grid([s.packet(g1) for _ in range(r)],None)
        x=ref.draws(g2,r)
        same=a.copy()
        same[:,[0,1,2,6,7,8],16]=len(s.alpha)-1
        assert np.array_equal(same,x) and g1.getstate()==g2.getstate()
        bits=bg.integers(2,size=(r,len(s.alpha)),dtype=np.int16)
        h=F['histories'](x,bits,m)
        b=B.C['hist'](a,'Hb'+str(m),1,bits,len(s.alpha))
        y=B.ranks(tg,x,h)
        z=couple(ug,x,h,y,a,b,m)
        if role=='own' and lo==0:
            B.audit_ranks(a[:100],b[:100],bits[:100],z[:100],m)
            B.roundtrip(z[:100],5)
        e=B.C['equal'](y)
        f=B.C['equal'](z)
        changed=(e[:,B.NEXT]&e[:,B.NEXT+1])^(f[:,B.NEXT]&f[:,B.NEXT+1])
        clocks=B.X.OC[B.NEXT]
        assert not changed[:,(clocks<15)|(clocks>16+m)].any()
        vals.append(B.count(y))
        other.append(B.count(z))
    v,w=np.vstack(vals),np.vstack(other)
    assert np.array_equal(v[:,0],w[:,0]) and ref.stats==s.stats
    return v,w


def run(lang):
    t=perf_counter()
    s=Original(lang,'span')
    ref=Source(lang,'span')
    F['BOOKS']={lang:s.right}
    base=json.loads((OUT/('span_'+lang+'.json')).read_text())
    alt,meta=alternate(s,'primary',require_space=False)
    assert meta==base['meta']
    alt.update(extra())
    data={}
    for m in B.DEPTH:
        diffs=[]
        samples={}
        for role,n in SIZES.items():
            v,w=draw(s,ref,m,role,n)
            assert histogram(v)==base['cells'][str(m)]['hist'][role]
            diffs.append(v[:,1]-w[:,1])
            samples[role]=w
        z=np.concatenate(diffs)
        train,cal,own=samples.values()
        args=T.model(train,cal)
        checks={}
        for role,x in dict(own=np.repeat(own[:,None,:],6,1),**alt).items():
            p=T.evaluate(x,*args)
            assert np.array_equal(p,T.by_frequency(x,train,cal))
            checks[role]=T.summarize(p)
        eye=C.inspect([B.E])[0][0]
        nums=T.evaluate(eye,*args)
        assert np.array_equal(nums,T.by_frequency(eye,train,cal))
        data[m]=dict(n=len(z),increase=int((z>0).sum()),decrease=int((z<0).sum()),
            difference_mean=z.mean(),se=z.std(ddof=1)/np.sqrt(len(z)),medians=np.median(train,axis=0),
            controls=checks,eye=nums,hist={k:histogram(a) for k,a in samples.items()})
        print(lang,m,len(z),z.mean(),(z!=0).sum(),checks['own']['flags'][0],checks['nc']['flags'][:3],nums,flush=True)
    B.dump('boundary_'+lang,dict(cells=data,seconds=perf_counter()-t))


if __name__=='__main__':
    run(sys.argv[1])
