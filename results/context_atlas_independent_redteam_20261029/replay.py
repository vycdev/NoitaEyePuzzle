#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent supplied-key developmental replay; not a gated production run."""
import hashlib, json, itertools, pathlib, sys, time
N=83
NS=258000000
MASK=2**32-1

def stream(*parts, namespace=NS):
    s=int.from_bytes(hashlib.sha256(json.dumps([namespace,*parts],separators=(',',':')).encode()).digest()[:4],'little')
    while True:
        s=(s+0x6d2b79f5)&MASK
        x=((s^(s>>15))*(s|1))&MASK
        x=(x^((x+(((x^(x>>7))*(x|61))&MASK))&MASK))&MASK
        yield (x^(x>>14))&MASK

def shuffle(g,n):
    p=list(range(n))
    for i in range(n-1,0,-1):
        j=next(g)*(i+1)//2**32
        p[j],p[i]=p[i],p[j]
    return p

class Actions:
    def __init__(self,k,namespace=NS):
        self.namespace=namespace;self.k=k;self.cache={};self.charts={};self.rejections=0
    def get(self,h,a):
        tag=(*h,a)
        if tag in self.cache:return self.cache[tag]
        if h not in self.charts:
            p=shuffle(stream('chart',self.k['id'],self.k['trial'],list(h),namespace=self.namespace),N)
            inv=[p.index(x) for x in range(N)]
            self.charts[h]=(p,inv)
        p,inv=self.charts[h];g=stream('action',self.k['id'],self.k['trial'],list(h),a,namespace=self.namespace)
        for _ in range(100000):
            v=next(g)
            alpha=1+v*82//2**32 if self.k['id']=='AC3' else (1 if v*2//2**32 else 82)
            beta=next(g)*83//2**32
            u=[p[(alpha*inv[x]+beta)%N] for x in range(N)]
            if self.k['read'][a] not in [u[x] for x in self.k['read']]:
                self.cache[tag]=u;return u
            self.rejections+=1
        raise RuntimeError('proposal cap')

def run(k,seq,decode=False,location=False,actions=None):
    A=len(k['read']);pi=k.get('pi',list(range(A)));read=k['read']
    assert sorted(k['deck'])==list(range(N)) and len(set(read))==A and all(0<=v<N for v in read)
    assert sorted(pi)==list(range(A))
    atlas=k['id'] in ('AC3','DC3');act=actions if actions is not None else Actions(k)
    state=k['deck'][:]
    if location: state=[state.index(i) for i in range(N)]
    hist=(A,A,A);out=[]
    for value in seq:
        if location:
            if decode:
                assert 0<=value<N
                choices=[i for i in range(A) if state[value]==read[pi[i]]]
                if len(choices)!=1: raise ValueError('ciphertext outside reader bank')
                a=choices[0]
            else:a=value
            assert 0<=a<A
            phys=pi[a]; c=state.index(read[phys])
            u=act.get(hist,phys) if atlas else k['actions'][phys]
            inv=[0]*N
            for j,x in enumerate(u):inv[x]=j
            state=[inv[x] for x in state]
        else:
            if decode:
                choices=[i for i in range(A) if state[read[pi[i]]]==value]
                if len(choices)!=1:raise ValueError('ciphertext outside reader bank')
                a=choices[0]
            else:a=value
            assert 0<=a<A
            phys=pi[a];c=state[read[phys]]
            u=act.get(hist,phys) if atlas else k['actions'][phys]
            state=[state[x] for x in u]
        out.append(a if decode else c);hist=(*hist[1:],phys)
    return out

def scalar(s):
    cut=(24,24,24,5,9,5,20,20,20); ct=[[row[cut[i]:].count(j) for j in range(N)] for i,row in enumerate(s)]
    lens=[sum(row) for row in ct];den=sum(lens)
    b=N*sum(sum(row[j] for row in ct)**2 for j in range(N))-den*den
    c=2*N*sum(ct[i][k]*ct[j][k] for i,j in itertools.combinations(range(9),2) for k in range(N))-2*sum(lens[i]*lens[j] for i,j in itertools.combinations(range(9),2))
    hits=[0]*32;opp=[0]*32;pair_rows=[]
    for i,j in itertools.combinations(range(9),2):
        a,z=s[i],s[j];end=min(len(a),len(z));d=0
        while d<end and a[d]==z[d]: d+=1
        ph=[0]*32;po=[0]*32
        if d!=0 and d!=end:
            for pos in range(d+1,min(d+33,end)):
                po[pos-d-1]=1;ph[pos-d-1]=int(a[pos]==z[pos]);opp[pos-d-1]+=1;hits[pos-d-1]+=ph[pos-d-1]
        pair_rows.append({'i':i,'j':j,'divergence':d if d<end else None,'prefix':d,'hits':ph,'opportunities':po})
    total=sum(hits);early=sum(hits[:8])
    return {'b_num':b,'C6_num':c,'den':den,'S2':total,'early':early,'hits':hits,'opportunities':opp,'pair_rows':pair_rows,'E8':early/total if total else None}

def pilot(path):
    rows=[json.loads(x) for x in path.open()];assert len(rows)==48
    counts={'packets':0,'characters':0,'residuals':0,'doubles':0,'action_rejections':0,'by_arm':{}}
    start=time.monotonic()
    for packet in rows:
        k=packet['key']; action=Actions(k)
        for pt,ct in zip(packet['pt'],packet['S']):
            e=run(k,pt,actions=action); loc=run(k,pt,location=True,actions=action)
            dec=run(k,ct,decode=True,location=True,actions=action)
            counts['residuals']+=sum(a!=b for a,b in zip(e,ct))+sum(a!=b for a,b in zip(loc,ct))+sum(a!=b for a,b in zip(dec,pt))
            counts['characters']+=len(pt);counts['doubles']+=sum(a==b for a,b in zip(ct,ct[1:]))
        counts['action_rejections']+=action.rejections
        name=packet['model']+(' control' if packet['control'] else '')
        counts['by_arm'][name]=counts['by_arm'].get(name,0)+1
        scalar(packet['S']);counts['packets']+=1
    counts['seconds']=time.monotonic()-start
    print(json.dumps(counts,indent=2))
    assert counts['residuals']==0 and counts['doubles']==0

if __name__=='__main__':pilot(pathlib.Path(sys.argv[1]))
