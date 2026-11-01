print('ENTRY802 independent',flush=True)
import faulthandler
faulthandler.enable()
import itertools, math

LENGTHS=(98,102,117,101,136,123,118,119,113)
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
FORKS=((2,tuple(range(9)),((0,1,2),(3,4,5,6,7,8))),
       (5,(3,4,5,6,7,8),((3,),(4,6,7,8),(5,))),
       (9,(4,6,7,8),((4,),(6,7,8))),
       (20,(6,7,8),((6,),(7,),(8,))),
       (24,(0,1,2),((0,),(1,),(2,))))

def parameters(n,a):
    times={};last=0
    for t,_,_ in FORKS:
        last=max(last+1,round(t*n/83));times[t]=last
    return dict(n=n,a=a,f=n//2,m=max(1,round(16*n/83)),c=.015673386,
        lengths=[max(times[24]+8,round(z*n/83)) for z in LENGTHS],
        prefix=[times[t] for t in PREFIX],
        forks=[(times[t],list(g),[list(c) for c in ch]) for t,g,ch in FORKS],
        block_length=max(1,round(3*n/83)),motif_min=max(2,round(24*n/83)),
        motif_max=max(2,round(30*n/83)),motif_offsets=[max(1,round(t*n/83)) for t in (30,35)])

def openings(p):
    out=[0]*9
    for v,(i,j) in zip(p['prefix'],itertools.combinations(range(9),2)):
        out[i]=max(out[i],v);out[j]=max(out[j],v)
    return out

def tree(text):
    return [next((t for t,(x,y) in enumerate(zip(text[i],text[j])) if x!=y),min(len(text[i]),len(text[j])))
            for i,j in itertools.combinations(range(9),2)]

def valid_source_parameters(p):
    a=p['a'];op=openings(p)
    return (isinstance(a,int) and a>=3 and len(p['lengths'])==9 and len(p['prefix'])==36
       and p['block_length']>=1 and 1<=p['motif_min']<=p['motif_max']
       and len(p['motif_offsets'])==2 and min(p['motif_offsets'])>=1
       and all(len(ch)<=a and len(set(sum(ch,[])))==len(g) and set(sum(ch,[]))==set(g)
               and all(t+1+p['block_length']<=p['lengths'][i] for i in g) for t,g,ch in p['forks'])
       and len({t for t,g,ch in p['forks']})==len(p['forks'])
       and all(p['lengths'][i]-p['motif_max']-off>=op[i]+1 for i,off in zip((1,2),p['motif_offsets'])))

def symbolic_source(p,m,starts,choices):
    """Literal last-writer source map. IDs denote independent uniform latent tokens."""
    a=p['a'];op=openings(p)
    cells=[[('base',t) for t in range(L)] for L in p['lengths']]
    cliques=[]
    for h,(t,g,ch) in enumerate(p['forks']):
        ids=[('fork',h,j) for j in range(len(ch))];cliques.append(ids)
        for j,c in enumerate(ch):
            for i in c:cells[i][t]=ids[j]
    for i,row in enumerate(cells):
        for t in range(op[i]+1,len(row)):row[t]=('noise',i,t)
    # This order preserves overlapping writes, including self overlaps.
    for i,s,off in zip((1,2),starts,p['motif_offsets']):
        for pos in (s,s+off):
            for k in range(m):cells[i][pos+k]=('motif',k)
    for h,((t,g,ch),choice) in enumerate(zip(p['forks'],choices)):
        for i in ch[choice]:
            for k in range(p['block_length']):cells[i][t+1+k]=('edit',h,k)
    return cells,cliques

def source_member(p,text,with_blocks=True,return_witness=False):
    if not valid_source_parameters(p):raise ValueError('outside written source domain')
    if len(text)!=9 or any(len(r)!=L or any(type(x)!=int or not 0<=x<p['a'] for x in r) for r,L in zip(text,p['lengths'])):return None if return_witness else False
    if tree(text)!=list(p['prefix']):return None if return_witness else False
    op=openings(p)
    choices=itertools.product(*(range(len(ch)) for t,g,ch in p['forks'])) if with_blocks else [None]
    choice_rows=list(choices)
    for m in range(p['motif_min'],p['motif_max']+1):
        starts=[range(op[i]+1,p['lengths'][i]-m-off+1) for i,off in zip((1,2),p['motif_offsets'])]
        for ss in itertools.product(*starts):
            for cc in choice_rows:
                cells,cliques=symbolic_source(p,m,ss,cc if cc is not None else [])
                fixed={};okay=True
                for row,vals in zip(cells,text):
                    for var,val in zip(row,vals):
                        if var in fixed and fixed[var]!=val:okay=False;break
                        fixed[var]=val
                    if not okay:break
                if okay and all(len([fixed[x] for x in c if x in fixed])==len({fixed[x] for x in c if x in fixed}) for c in cliques):
                    w=dict(m=m,starts=ss,choices=cc)
                    return w if return_witness else True
    return None if return_witness else False

def instantiate(p,variant=0):
    """Fresh deterministic latent assignment, no fitted key or rejection campaign."""
    m=p['motif_min'];op=openings(p);starts=(op[1]+1,op[2]+1)
    # The fixed original tree with adjacent small-N forks survives these choices.
    choice=(0,0,0,0,variant%3)
    cells,cliques=symbolic_source(p,m,starts,choice)
    vals={}
    for c in cliques:
        for j,v in enumerate(c):vals[v]=j
    for row in cells:
        for v in row:
            if v not in vals:
                if v[0]=='base':vals[v]=0
                elif v[0]=='edit':vals[v]=(v[1]+v[2]+variant)%p['a']
                elif v[0]=='motif':vals[v]=(v[1]+variant)%p['a']
                else:vals[v]=(v[1]+v[2]+variant)%p['a']
    return [[vals[v] for v in row] for row in cells]

def legal_key(key,p):
    n,a=p['n'],p['a'];S=list(range(1,n))+[0]
    if key['n']!=n or key['a']!=a or sorted(key['deck'])!=list(range(n)) or key['S']!=S:return False
    if key['law']=='R':
        X=list(range(0,n-1,2));bank=X
        if key['bank']!=bank or key['read']!=bank[:a]:return False
    elif key['law']=='I':
        bank=key['bank'];X=sorted(bank)
        if len(bank)!=a or len(set(bank))!=a or any(not 0<=x<n for x in bank):return False
        if any((x+1)%n in X for x in X):return False
        ordered=sorted(X);at=ordered.index(bank[0])
        if bank!=ordered[at:]+ordered[:at] or key['read']!=bank:return False
    else:return False
    Y=sorted(set(range(n))-set(X))
    if a>len(X) or min(len(X),len(Y))<2 or len(key['pairs'])!=a:return False
    for ps,U in zip(key['pairs'],key['actions']):
        if len(ps)!=2 or len(set(sum((list(z) for z in ps),[])))!=4:return False
        if not any(set(ps[0])<=set(pool) and set(ps[1])<=set(other) for pool,other in ((X,Y),(Y,X))):return False
        T=list(range(n))
        for x,y in ps:
            if x==y:return False
            T[x],T[y]=T[y],T[x]
        if U!=[S[T[x]] for x in range(n)]:return False
    return len(key['actions'])==a

def make_key(p,law,origin=0):
    n,a=p['n'],p['a'];S=list(range(1,n))+[0]
    bank=list(range(0,n-1,2)) if law=='R' else list(range(0,2*a,2))
    if law=='I':bank=bank[origin:]+bank[:origin]
    X=sorted(bank);Y=sorted(set(range(n))-set(X));pairs=[];actions=[]
    for j in range(a):
        ps=[(X[j%len(X)],X[(j+1)%len(X)]),(Y[j%len(Y)],Y[(j+1)%len(Y)])]
        T=list(range(n))
        for x,y in ps:T[x],T[y]=T[y],T[x]
        pairs.append(ps);actions.append([S[T[x]] for x in range(n)])
    return dict(n=n,a=a,law=law,S=S,deck=list(reversed(range(n))),bank=bank,read=bank[:a],pairs=pairs,actions=actions)

def gather(key,text,delay):
    result=[];traces=[];B=len(key['bank'])
    for body in text:
        deck=key['deck'][:];queue=[None]*delay;out=[];trace=[]
        for x in body:
            shift=sum(v+1 for v in queue if v is not None)%B
            pos=key['bank'][(x+shift)%B];out.append(deck[pos])
            old=queue[0] if delay else x;U=key['S'] if old is None else key['actions'][old]
            trace.append((shift,pos,old))
            deck=[deck[U[z]] for z in range(key['n'])]
            if delay:queue=queue[1:]+[x]
        result.append(out);traces.append(trace)
    return result,traces

def push(key,text,delay):
    outputs=[];B=len(key['bank']);n=key['n']
    for body in text:
        locations=[key['deck'].index(c) for c in range(n)];out=[]
        for t,x in enumerate(body):
            window=body[max(0,t-delay):t] if delay else []
            shift=sum(v+1 for v in window)%B
            site=key['bank'][(x+shift)%B]
            out.append(locations.index(site))
            old=None if t<delay else body[t-delay]
            U=key['S'] if old is None else key['actions'][old]
            inverse=[U.index(z) for z in range(n)]
            locations=[inverse[z] for z in locations]
        outputs.append(out)
    return outputs
