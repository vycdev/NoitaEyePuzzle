"""Step 249 candidate construction and scatter codec; saved fixtures only until preflight passes."""
import hashlib, itertools, json

class PRF:
    def __init__(self, namespace, *tags):
        raw=json.dumps([namespace,*tags],separators=(',',':'),ensure_ascii=False).encode()
        self.s=int.from_bytes(hashlib.sha256(raw).digest()[:4],'little')
    def below(self,n):
        mask=0xffffffff
        self.s=(self.s+0x6d2b79f5)&mask
        t=((self.s^(self.s>>15))*(1|self.s))&mask
        t ^= (t+(((t^(t>>7))*(61|t))&mask))&mask
        return (((t^(t>>14))&mask)*n)>>32
    def shuffle(self,values):
        out=list(values)
        for i in range(len(out)-1,0,-1):
            j=self.below(i+1);out[i],out[j]=out[j],out[i]
        return out

def make_key(arm,base,trial,control=False,namespace=249000000):
    A=len(base['read']); n=len(base['deck']); ident=list(range(A))
    if arm=='TB3':
        key={**base,'id':arm,'H':0,'pi':ident}
    else:
        F=list(base.get('regionF',base.get('F')));N=list(base.get('regionN',base.get('N')))
        rng=PRF(namespace,'core8',trial); actions=[];attempts=[];pairs=[]
        for a in range(A):
            if base.get('tiny'):
                actions.append(base['actions'][a][:]); attempts.append(0);pairs.append([]);continue
            for attempt in range(1,100001):
                T=list(range(n)); ps=[]
                for _ in range(8):
                    x=rng.below(n);cross=rng.below(1000000000)/1e9<.015673386
                    region=(N if cross else F) if x in F else (F if cross else N)
                    options=[y for y in region if y!=x];y=options[rng.below(len(options))]
                    ps.append([x,y]);T[x],T[y]=T[y],T[x]
                U=[base['S'][p] for p in T]
                if all(U[p]!=base['read'][a] for p in base['read']):break
            else:raise ValueError('core attempt limit')
            actions.append(U);attempts.append(attempt);pairs.append(ps)
        nf=[x for x in F if x not in base['read']];nn=[x for x in N if x not in base['read']]
        q=PRF(namespace,'quenched',trial)
        bf=q.shuffle(nf)[:3];bn=q.shuffle(nn)[:3]; alphabet=q.shuffle(ident)
        triples=[alphabet[t:min(t+3,A)] for t in range(0,min(9,A),3)]
        key=dict(id=arm,trial=trial,H=4,n=n,deck=base['deck'][:],read=base['read'][:],F=F,N=N,nonF=nf,nonN=nn,blockF=bf,blockN=bn,triples=triples,actions=actions,core_pairs=pairs,core_attempts=attempts,weights=[1+q.below(5) for _ in range(4)],offsetF=q.below(6),offsetN=q.below(6),pi=ident)
    if control:key['pi']=PRF(namespace,'null',trial).shuffle(ident)
    return key

class Scatter:
    def __init__(self,k,namespace=249000000):self.k=k;self.namespace=namespace;self.cache={}
    def alias(self,h):
        k=self.k;g=list(range(len(k['read'])))
        if k['id']=='LR4':
            z=sum(x*w for x,w in zip(h,k['weights']))%6
            for i,b in enumerate(k['triples']):
                p=list(itertools.permutations(range(len(b))));p=p[(z+(k['offsetN'] if i else k['offsetF']))%len(p)]
                for j,x in enumerate(b):g[x]=b[p[j]]
        return g
    def action(self,h,a):
        k=self.k
        if k['id'] in ('TB3','LR4'):return k['actions'][a]
        h=tuple(h)
        if h not in self.cache:
            V=list(range(len(k['deck'])));r=PRF(self.namespace,'context',k['id'],k['trial'],list(h))
            for pool in (k['nonF'],k['nonN']):
                v=r.shuffle(pool)
                for j in range(0,min(4,len(v)-1),2):
                    if r.below(2):V[v[j]],V[v[j+1]]=V[v[j+1]],V[v[j]]
            self.cache[h]=V
        return [k['actions'][a][p] for p in self.cache[h]]
    def codec(self,seq,decode=False,trace=False):
        k=self.k;pos={v:i for i,v in enumerate(k['deck'])}; A=len(k['read']);h=[A]*k['H'];out=[];states=[]
        for x in seq:
            g=self.alias(h);physical=k['read'].index(pos[x]) if decode else g[k['pi'][x]]
            a=k['pi'].index(g.index(physical)) if decode else x
            c=next(v for v,p in pos.items() if p==k['read'][physical]);U=self.action(h,physical)
            if trace:states.append(dict(deck=[next(v for v,p in pos.items() if p==i) for i in range(len(pos))],h=h[:],a=a,physical=physical,c=c,U=U[:]))
            inv={src:dst for dst,src in enumerate(U)};pos={v:inv[p] for v,p in pos.items()}
            out.append(a if decode else c)
            if k['H']:h=h[1:]+[k['pi'][a]]
        return out,states
