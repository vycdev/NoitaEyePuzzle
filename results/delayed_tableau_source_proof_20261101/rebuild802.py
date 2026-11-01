print('ENTRY802 rebuild',flush=True)
import faulthandler
faulthandler.enable()
import itertools

def literal_support(p,x):
    """Second expression: independently factor early-column existential constraints, then visible motif copies."""
    if len(x)!=9 or [len(r) for r in x]!=p['lengths']:return False
    a=p['a'];op=[0]*9;k=0
    for i in range(9):
        for j in range(i+1,9):
            want=p['prefix'][k];k+=1;op[i]=max(op[i],want);op[j]=max(op[j],want)
            if x[i][:want]!=x[j][:want] or x[i][want]==x[j][want]:return False
    if any(not 0<=z<a for r in x for z in r):return False
    forks={t:ch for t,g,ch in p['forks']}
    assert p['block_length']==1 and sorted(forks)==[1,2,3,4,5]
    for t in range(6):
        allowed=False
        for overwritten in forks.get(t-1,[[]]):
            if len({x[i][t] for i in overwritten})>1:continue
            groups={};distinct=[]
            for i in range(9):
                if i in overwritten or t>op[i]:continue
                label=('base',0)
                for j,ch in enumerate(forks.get(t,[])):
                    if i in ch:label=('fork',j)
                groups.setdefault(label,set()).add(x[i][t])
            if any(len(v)>1 for v in groups.values()):continue
            distinct=[next(iter(v)) for k,v in groups.items() if k[0]=='fork']
            if len(set(distinct))!=len(distinct):continue
            allowed=True;break
        if not allowed:return False
    for m in range(p['motif_min'],p['motif_max']+1):
        ranges=[range(op[i]+1,len(x[i])-m-off+1) for i,off in zip((1,2),p['motif_offsets'])]
        for s1 in ranges[0]:
            for s2 in ranges[1]:
                for child in (0,1,2):
                    okay=True
                    for k in range(m):
                        observed=[]
                        for b,s,off in ((1,s1,p['motif_offsets'][0]),(2,s2,p['motif_offsets'][1])):
                            for pos in (s+k,s+off+k):
                                if (b,pos)!=(child,6):observed.append(x[b][pos])
                        if len(set(observed))>1:okay=False;break
                    if okay:return True
    return False

def queue_rows(a,m,d):
    """History-prefix representation, independent from explicit FIFO state generator."""
    result=[]
    for length in range(d+1):
        for history in itertools.product(range(a),repeat=length):
            for letter in range(a):
                before=sum(v+1 for v in history)%m
                after=(history+(letter,))[-d:] if d else ()
                result.append(((-1,)*(d-length)+history,letter,before,(before+letter)%m,sum(v+1 for v in after)%m,(-1 if length<d else history[0]) if d else letter))
    return sorted(result)

def parameters(n,a):
    lengths=[98,102,117,101,136,123,118,119,113];old=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
    groups=[(2,list(range(9)),[[0,1,2],[3,4,5,6,7,8]]),(5,[3,4,5,6,7,8],[[3],[4,6,7,8],[5]]),(9,[4,6,7,8],[[4],[6,7,8]]),(20,[6,7,8],[[6],[7],[8]]),(24,[0,1,2],[[0],[1],[2]])]
    mapping={};previous=0
    for t,g,ch in groups:previous=max(previous+1,round(t*n/83));mapping[t]=previous
    return dict(n=n,a=a,f=n//2,m=max(1,round(16*n/83)),c=.015673386,lengths=[max(mapping[24]+8,round(L*n/83)) for L in lengths],prefix=[mapping[t] for t in old],forks=[(mapping[t],g,ch) for t,g,ch in groups],block_length=max(1,round(3*n/83)),motif_min=max(2,round(24*n/83)),motif_max=max(2,round(30*n/83)),motif_offsets=[max(1,round(v*n/83)) for v in (30,35)])

def fresh_text(p,variant):
    a=p['a'];x=[[0 for t in range(L)] for L in p['lengths']]
    opens=[0]*9
    for want,(i,j) in zip(p['prefix'],itertools.combinations(range(9),2)):opens[i]=max(opens[i],want);opens[j]=max(opens[j],want)
    for t,g,children in p['forks']:
        for j,ch in enumerate(children):
            for i in ch:x[i][t]=j
    for i in range(9):
        for t in range(opens[i]+1,len(x[i])):x[i][t]=(i+t+variant)%a
    motif=[(k+variant)%a for k in range(p['motif_min'])]
    for i,off in zip((1,2),p['motif_offsets']):
        for start in (opens[i]+1,opens[i]+1+off):x[i][start:start+len(motif)]=motif
    picks=[0,0,0,0,variant%3]
    for h,((t,g,ch),pick) in enumerate(zip(p['forks'],picks)):
        for i in ch[pick]:x[i][t+1:t+1+p['block_length']]=[(h+k+variant)%a for k in range(p['block_length'])]
    return x

def fresh_key(p,law,variant):
    n=p['n'];a=p['a'];bank=list(range(0,n-1,2)) if law=='R' else list(range(0,2*a,2))
    if law=='I':v=variant%a;bank=bank[v:]+bank[:v]
    inside=sorted(bank);outside=[z for z in range(n) if z not in inside];pairs=[];actions=[]
    for j in range(a):
        ps=[(inside[j%len(inside)],inside[(j+1)%len(inside)]),(outside[j%len(outside)],outside[(j+1)%len(outside)])]
        def transposed(x):
            for u,v in ps:
                if x==u:return v
                if x==v:return u
            return x
        pairs.append(ps);actions.append([(transposed(x)+1)%n for x in range(n)])
    return dict(n=n,a=a,law=law,S=[(z+1)%n for z in range(n)],deck=list(range(n-1,-1,-1)),bank=bank,read=bank[:a],pairs=pairs,actions=actions)

def physical(key,text,d):
    n=key['n'];out=[]
    for body in text:
        card_at={site:label for site,label in enumerate(key['deck'])};pending=[];row=[]
        for t,letter in enumerate(body):
            history=body[max(0,t-d):t] if d else []
            offset=sum(history)+len(history);site=key['bank'][(letter+offset)%len(key['bank'])]
            row.append(card_at[site]);action=key['S'] if t<d else key['actions'][body[t-d]]
            card_at={site:card_at[action[site]] for site in range(n)}
        out.append(row)
    return out
