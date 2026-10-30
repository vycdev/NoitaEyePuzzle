"""Independent seed-to-coordinate and lag/literal counters for step 624."""
import hashlib,itertools

def mask_order(trial,body,length):
    groups=[list(range(x,min(x+16,length))) for x in range(25,length,16)]
    seed=f'624:{trial}:mask:{body}'; counter=0; buffer=b''; at=0
    for i in range(len(groups)-1,0,-1):
        n=i+1; limit=(2**32//n)*n
        while True:
            if at+4>len(buffer):
                buffer=hashlib.sha256(f'{seed}:{counter}'.encode()).digest();counter+=1;at=0
            value=int.from_bytes(buffer[at:at+4],'little');at+=4
            if value<limit:break
        j=value%n;groups[i],groups[j]=groups[j],groups[i]
    return list(itertools.chain.from_iterable(groups))

def source_check(b,books):
    book=books[b['trial']%9];seed=f"569000000:{b['trial']}:INDEP";counter=0;chunk=b'';at=0
    for i,(a,z) in enumerate(zip(b['nat'],b['indep'])):
        length=len(a)-25;n=len(book['text'])-length+1;limit=(2**32//n)*n
        while True:
            if at+4>len(chunk):chunk=hashlib.sha256(f'{seed}:{counter}'.encode()).digest();counter+=1;at=0
            value=int.from_bytes(chunk[at:at+4],'little');at+=4
            if value<limit:break
        start=value%n;assert start==b['starts'][i]
        assert z[25:]==[book['alphabet'].index(c) for c in book['text'][start:start+length]]
    assert book['language']==b['language']

def check_block(b):
    for i,(a,z) in enumerate(zip(b['nat'],b['indep'])):
        assert len(a)==len(z) and a[:25]==z[:25]
        order=mask_order(b['trial'],i,len(a));assert order==b['orders'][i]
        assert sorted(order)==list(range(25,len(a)))
        prev=set()
        for q in (0,40,60,70,80,90,100):
            selected=set(order[:q*(len(a)-25)//100]);assert prev<=selected and len(selected)==q*(len(a)-25)//100;prev=selected
            for c in b['carriers']:
                if c['dose']!=q:continue
                assert c['pt'][i]==[a[j] if j in selected else z[j] for j in range(len(a))]
    for q in (0,40,60,70,80,90,100):
        a,z=[c for c in b['carriers'] if c['dose']==q];assert a['pt']==z['pt']
    for fam in ('K0','LF4-TC6'):
        cs=[c for c in b['carriers'] if c['family']==fam];assert all(c['key']==cs[0]['key'] for c in cs)

def lag(seqs):
    hits=[0]*64; opp=[0]*64
    for x,y in itertools.combinations(seqs,2):
        n=min(len(x),len(y));d=next((i for i in range(n) if x[i]!=y[i]),n)
        if d==0 or d==n:continue
        for pos in range(d+1,min(n,d+65)):
            k=pos-d-1;opp[k]+=1;hits[k]+=int(x[pos]==y[pos])
    bins=[]
    for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]:
        h=sum(hits[a:b]);o=sum(opp[a:b]);bins.append({'count':h,'opportunities':o,'rate':h/o if o else None})
    s=sum(hits[:32]);return {'S2':s,'E8':sum(hits[:8])/s if s else None,'lag_counts':hits,'opportunities':opp,'bins':bins}

def coverage(seqs,k):
    total=covered=0
    for a,b in itertools.permutations(seqs,2):
        n=min(len(a),len(b));d=next((i for i in range(n) if a[i]!=b[i]),n)
        left=bytes(a[d:]);right=bytes(b[d:]); marks=bytearray(len(left));total+=len(left)
        for i in range(len(left)-k+1):
            if right.find(left[i:i+k])>=0:marks[i:i+k]=b'\1'*k
        covered+=sum(marks)
    return {'covered':covered,'denominator':total,'rate':covered/total if total else None}

FLOORS={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
FIVE=tuple(k for k in FLOORS if k!='max_offsets')
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def joint(h,names=FIVE):
    vals=[h[k] for k in names]
    return False if False in vals else None if None in vals else True

def graph(seqs,passages,cap=20000000):
    arcs=[]; maps=[]; extra=[];offsets={}
    for i,p in enumerate(passages):
        a,b=p['i'],p['j'];f=dict(p['arrows']);maps.append(f)
        extra.append((a,b,p['start'],p['other_start'],p['length']) not in ANCHORS)
        offsets.setdefault((a,b),set()).add(p['offset'])
        arcs.extend([(a,b,p['start'],p['end'],p['offset'],f,2*i),(b,a,p['other_start'],p['other_end'],-p['offset'],{v:k for k,v in f.items()},2*i+1)])
    non=0
    for i,j in itertools.combinations(range(len(maps)),2):
        if not (extra[i] or extra[j]):continue
        f,g=maps[i],maps[j]
        for x in set(f)&set(g):
            if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:non+=1
    adj={i:[] for i in range(len(seqs))}
    for e in arcs:adj[e[0]].append(e)
    best=conflicts=0
    for e in arcs:
        a,b,l,h,d,f,_=e
        for t in adj[b]:
            if t[1]==a:continue
            for u in adj[t[1]]:
                if u[1]!=a or d+t[4]+u[4]!=0:continue
                lo=max(l,t[2]-d,u[2]-d-t[4]); hi=min(h,t[3]-d,u[3]-d-t[4])
                if lo>=hi:continue
                values=set(seqs[a][lo:hi]);bad=sum(u[5][t[5][f[x]]]!=x for x in values);conflicts+=bad
                if bad==0:best=max(best,len(values))
    count=nodes=0;unknown=False
    for root in range(len(seqs)):
        stack=[(e,{root,e[1]},e[4],e[2],e[3],e[6],1) for e in reversed(adj[root]) if e[1]>root]
        while stack and count<70 and not unknown:
            edge,seen,delta,lo,hi,first,depth=stack.pop();nodes+=1
            if nodes>cap:unknown=True;break
            for e in reversed(adj[edge[1]]):
                if e[6]==(edge[6]^1):continue
                l=max(lo,e[2]-delta);h=min(hi,e[3]-delta)
                if l>=h:continue
                if e[1]==root:
                    if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):count+=1
                elif depth+1<8 and e[1]>root and e[1] not in seen:
                    stack.append((e,seen|{e[1]},delta+e[4],l,h,first,depth+1))
                if count>=70:break
        if count>=70 or unknown:break
    status='UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT'
    values={'passages':len(passages),'extras':sum(extra),'max_offsets':max((len(x) for x in offsets.values()),default=0),'closures':count,'noncommuting':non,'triangle_agreements':best}
    hits={k:(None if k=='closures' and status=='UNKNOWN' else v>=FLOORS[k] and (k!='triangle_agreements' or conflicts==0)) for k,v in values.items()}
    return {'graph':values|{'closure_status':status,'triangle_failures':conflicts},'hits':hits,'joint':joint(hits)}

def corner(h,s2,early,late,names):
    j=joint(h,names)
    if j is False:return False
    if j is None or s2 is None or early is None or late is None:return None
    return 45<=s2<=95 and early<=6/144 and late>=8/144

def row(b,c):
    tail=sum(len(a)-25 for a in b['nat']);q=c['dose'];out={'trial':b['trial'],'book':b['book'],'language':b['language'],'dose':q,'family':c['family']}
    out.update(lag(c['S']));out.update(graph(c['S'],c['H']))
    out['selected_count']=sum(q*(len(a)-25)//100 for a in b['nat']);out['tail_count']=tail
    for label,endpoint in [('literal_nat',b['nat']),('literal_indep',b['indep'])]:
        out[label]=sum(x==y for a,z in zip(c['pt'],endpoint) for x,y in zip(a[25:],z[25:]))/tail
    out['coverage']={str(k):coverage(c['pt'],k) for k in (16,24,32)}
    out['six_joint']=joint(out['hits'],tuple(FLOORS))
    a,b0=out['bins'][:2];out['corner5']=corner(out['hits'],out['S2'],a['rate'],b0['rate'],FIVE);out['corner6']=corner(out['hits'],out['S2'],a['rate'],b0['rate'],tuple(FLOORS))
    return out
