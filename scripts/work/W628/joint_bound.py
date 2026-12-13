from functools import lru_cache
from panel_union import *
from native import encode
from tight import tight
import subprocess

class Family:
    def __init__(self,frame):
        self.x=[s[int(frame=='payload'):] for s in inputs()]
        d=json.loads((OUT/f'{frame}_strong.json').read_text())
        self.k,_,self.m,self.l,self.r,self.rows=tight(self.x,d)
        self.groups=allgroups(frame,self.x)
        self.frame=frame
    def model(self,part):
        # Optional extra occurrences, omitting redundant entries of forced fixed ranks.
        classes=self.rows
        areas=[]
        for mask in part:
            h=self.groups[mask]
            kind=1 if mask&16 else 2 if mask&32 else 0
            active=sum(1<<v for v in h)&~self.m
            if kind:
                active&=~(self.l if kind==1 else self.r)
                if size(mask)>1:
                    classes=[row for row in classes if all(not h[v]&(row[0]|row[kind]) for v in bits(row[kind]))]
            areas.append((kind,active,h))
        return classes,areas

    def solve(self,part):
        classes,areas=self.model(part)
        inp=f'{self.k} {len(classes)} {len(areas)}\n'+encode(self.m)+encode(self.l)+encode(self.r)
        for kind,active,h in areas:
            inp+=str(kind)+' '+encode(active)+''.join(encode(h[v]) for v in bits(active))
        inp+=''.join(encode(c)+encode(a)+encode(b) for c,a,b in classes)
        proc=subprocess.run([TMP/'joint_lp'],input=inp,text=True,capture_output=True,check=True)
        if len(part)==5:print(part,proc.stderr.splitlines()[-1],flush=True)
        if not proc.stdout:return None
        w=list(map(float,proc.stdout.split()))
        if max(map(abs,w))<1e-6:return None
        for scale in [1000000,1000000000]:
            z=[round(a*scale) for a in w]
            for i in range(83):
                if not self.m>>i&1:z[i]=min(0,z[i])
            if self.verify(part,z)>0:return z
        return None

    def verify(self,part,w):
        classes,areas=self.model(part)
        assert all(isinstance(z,int) for z in w)
        assert all(w[i]<=0 for i in range(83) if not self.m>>i&1)
        pos=iter(w)
        def weights(m):return {v:next(pos) for v in bits(m)}
        a,b,c=weights((1<<83)-1),weights(self.l),weights(self.r)
        def opt(h,z):
            @lru_cache(None)
            def dp(m):
                if not m:return 0
                u=m&-m;v=u.bit_length()-1
                return max(dp(m^u),z[v]+dp((m^u)&~h[v]))
            def extra(pinned):
                score=0
                m=0
                for v,y in z.items():
                    if pinned>>v&1:score+=y
                    elif y>0 and not h[v]&pinned:m|=1<<v
                return score+dp(m)
            return extra
        funcs=[(j,opt(h,weights(mask))) for j,mask,h in areas]
        assert next(pos,None) is None
        def value(row):
            return sum(z[v] for z,m in zip([a,b,c],row) for v in bits(m))+sum(f(row[0]|row[j]) for j,f in funcs)
        return sum(w)-self.k*max(map(value,classes))

if __name__=='__main__':
    f=Family(sys.argv[1])
    for arg in sys.argv[2:]:
        part=list(map(int,arg.split(',')))
        t=time.perf_counter()
        z=f.solve(part)
        print(part,f.verify(part,z) if z else None,round(time.perf_counter()-t,3),flush=True)
