"""Independent literal constraints, supplied-key physics, and lag/corner reduction.
No import from generator, producer counters, or graph reducer.
"""
import itertools,collections,math,pathlib,json,re,functools
PAIRS=list(itertools.combinations(range(9),2))
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
def role(i,j):return 24 if j<3 else 20 if i>=6 else 9 if i==4 and j>=6 else 5 if i>=3 else 2
def get(pt,v):return pt[v//1000][v%1000]
def constraints(ref,entries):
    eq=[];neq=[]
    for i,j,start,stop,same in [(0,1,0,24,1),(0,1,24,28,0),(0,1,28,32,1),(0,1,32,36,0),(0,1,36,49,1),(6,8,0,20,1),(6,8,20,22,0),(6,8,22,53,1)]:
        for k in range(start,stop): (eq if same else neq).append((1000*i+k,1000*j+k))
    for i,j in PAIRS:
        d=role(i,j)
        neq.append((1000*i+d,1000*j+d))
    for e in entries:
        eq.extend((1000*e['i']+e['start']+k,1000*e['j']+e['other_start']+k) for k in range(e['length']))
    fixed={1000*i+k:ref[i][k] for i in range(9) for k in range(25)}
    return eq,neq,fixed

def components(eq,vertices):
    adjacent=collections.defaultdict(set)
    for a,b in eq:adjacent[a].add(b);adjacent[b].add(a)
    groups=[];seen=set();index={}
    for v in vertices:
        if v in seen:continue
        stack=[v];seen.add(v);group=[]
        while stack:
            x=stack.pop();group.append(x)
            for y in adjacent[x]:
                if y not in seen:seen.add(y);stack.append(y)
        for x in group:index[x]=len(groups)
        groups.append(sorted(group))
    return groups,index

def certificate(c,cert):
    def path(steps,a,b):
        at=a
        for s in steps:
            e=c['equality'][s['equality_index']]
            assert s['from']==at and {s['from'],s['to']}=={e['a'],e['b']}
            at=s['to']
        assert at==b
    ty=cert['type']
    if ty=='inequality_conflict':
        e=c['inequality'][cert['inequality_index']];path(cert['path'],e['a'],e['b'])
    elif ty=='fixed_conflict':
        a,b=cert['left'],cert['right'];assert a in c['fixed'] and b in c['fixed'] and a['value']!=b['value'];path(cert['path'],a['at'],b['at'])
    elif ty=='fixed_inequality_conflict':
        e=c['inequality'][cert['inequality_index']];a,b=cert['left'],cert['right'];assert a in c['fixed'] and b in c['fixed'] and a['value']==b['value'];path(cert['left_path'],e['a'],a['at']);path(cert['right_path'],e['b'],b['at'])
    else:raise AssertionError(ty)
    return True

def source(q):
    pt=q['pt'];ref=q['kin_reference'];arm=q['arm'];entries=q.get('placement',[])
    if arm=='NAT':return {'status':'PASS','built_in':'TB3 opening tree and edits','links_required':0,'links_retained':0,'links_omitted':0}
    eq,neq,fixed=constraints(ref,entries if '-U-' in arm else [])
    assert all(get(pt,a)==get(pt,b) for a,b in eq)
    assert all(get(pt,a)!=get(pt,b) for a,b in neq)
    assert all(get(pt,a)==v for a,v in fixed.items())
    protected=lambda i,k:k<25 or i in (0,1) and 24<=k<49 or i in (6,8) and 20<=k<53
    omissions=[];keep=0
    for e in entries:
        miss=[]
        for k in range(e['length']):
            drop='-U-' not in arm and (protected(e['i'],e['start']+k) or protected(e['j'],e['other_start']+k))
            if drop:miss.append(k)
            else:assert pt[e['i']][e['start']+k]==pt[e['j']][e['other_start']+k];keep+=1
        assert e['clipped_links']==len(miss) and e['retained_links']==e['length']-len(miss)
        omissions.append(miss)
        if '-U-' not in arm:
            eq.extend((1000*e['i']+e['start']+k,1000*e['j']+e['other_start']+k) for k in range(e['length']) if k not in miss)
    vs=[1000*i+k for i in range(9) for k in range(len(pt[i]))]
    groups,_=components(eq,vs);sizes=sorted(map(len,groups),reverse=True)
    unique=len({tuple(sorted(e)) for e in eq})
    rejected_layouts=q.get('planning',{}).get('rejected',[])
    for rejection in rejected_layouts:
        ee,nn,ff=constraints(ref,rejection['entries']);c={'equality':[{'a':a,'b':b} for a,b in ee],'inequality':[{'a':a,'b':b} for a,b in nn],'fixed':[{'at':a,'value':v} for a,v in ff.items()]};certificate(c,rejection['certificate'])
    out={'status':'PASS','links_required':sum(e['length'] for e in entries),'links_retained':keep,'links_omitted':sum(map(len,omissions)),'omitted_offsets':omissions,'component_sizes':sizes,'implied_extra_equalities':sum(s*(s-1)//2 for s in sizes)-unique,'changed_positions':sum(a!=b for a,b in zip(sum(pt,[]),sum(ref,[]))),'built_in':'kin mask and all passage links' if '-U-' in arm else 'kin mask; clipped passage links'}
    if '-U-' in arm:
        assert out['links_required']==515 and keep==515
        donor_check(q,eq,neq,fixed,groups)
        for k in ('component_sizes','implied_extra_equalities','changed_positions'):assert out[k]==q['constraint_audit'][k],k
    return out

def physics(q):
    k=q['key'];A=len(k['read']);N=len(k['deck']);characters=0
    for p,c in zip(q['pt'],q['S']):
        assert len(p)==len(c) and all(c[j]!=c[j-1] for j in range(1,len(c)))
        for decode,seq,want in [(False,p,c),(True,c,p)]:
            cards=dict(enumerate(k['deck']));history=collections.deque(maxlen=k['H'] or None);last=None;out=[]
            for v in seq:
                phase=sum(history) if k['H'] else 0
                reader=[k['read'][a if k['id']=='K0' else (phase-a)%A] for a in range(A)]
                values=[cards[x] for x in reader]
                if last in values:values[values.index(last)]=cards[next(i for i in range(N) if i not in k['read'])]
                letter=values.index(v) if decode else v;emitted=values[letter];out.append(letter if decode else emitted)
                cards={pos:cards[src] for pos,src in enumerate(k['actions'][letter])}
                if k['H']:history.append(letter)
                last=emitted
            assert out==want
        characters+=len(p)
    return characters

def lag(bodies):
    counts=[0]*64;ops=[0]*64;prs=[];longest=0
    for i,j in itertools.combinations(range(len(bodies)),2):
        a,b=bodies[i],bodies[j];common=0
        for x,y in zip(a,b):
            if x!=y:break
            common+=1
        matches=[];run=0
        for offset in range(1,65):
            good=0<common<min(len(a),len(b)) and common+offset<min(len(a),len(b))
            hit=good and a[common+offset]==b[common+offset]
            counts[offset-1]+=int(hit);ops[offset-1]+=int(good);matches.append(int(hit));run=run+1 if hit else 0;longest=max(longest,run)
        prs.append(dict(i=i,j=j,lcp=common,hits=sum(matches[:32]),opportunities=sum(int(0<common<min(len(a),len(b)) and common+k<min(len(a),len(b))) for k in range(1,33))))
    s=sum(counts[:32]);design=[next((p['hits'] for p in prs if (p['i'],p['j'])==ij),0) for ij in ((0,1),(6,8))];desops=sum(p['opportunities'] for p in prs if (p['i'],p['j']) in ((0,1),(6,8)));den=sum(ops[:32])-desops
    fraction=lambda a,b:a/b if b else None
    bins=[(0,4),(4,8),(8,16),(16,32),(32,64)]
    return dict(S2=s,lag_counts=counts,opportunities=ops,pairs=prs,background=fraction(s-sum(design),den),designated_share=fraction(sum(design),s),role_E1W1_share=fraction(design[0],s),role_E4E5_share=fraction(design[1],s),long_share=fraction(sum(p['hits'] for p in prs if role(p['i'],p['j'])>=20),s),E8=fraction(sum(counts[:8]),s),occ_1_4=fraction(sum(counts[:4]),sum(ops[:4])),occ_5_8=fraction(sum(counts[4:8]),sum(ops[4:8])),occupancy_counts=[sum(counts[a:b]) for a,b in bins],occupancy_denominators=[sum(ops[a:b]) for a,b in bins],occupancy_rates=[fraction(sum(counts[a:b]),sum(ops[a:b])) for a,b in bins],Lmax=longest)

def joint(v):return False if False in v else None if None in v else True

def corners(r):
    g=r['graph'];floors={name:(None if name=='closures' and g['closure_status']=='UNKNOWN' and g[name]<threshold else g[name]>=threshold and (name!='triangle_agreements' or g['triangle_failures']==0)) for name,threshold in FLOORS.items()}
    sixth=g['max_offsets']>=4
    criteria={'S2':45<=r['S2']<=95,'designated_share':r['designated_share'] is not None and r['designated_share']>=.25,'background':r['background'] is not None and r['background']<=.05,'E8':r['E8'] is not None and r['E8']<=.3,'occ_1_4':r['occ_1_4'] is not None and r['occ_1_4']<=6/144,'occ_5_8':r['occ_5_8'] is not None and r['occ_5_8']>=8/144}
    five=joint(list(floors.values()));six=joint(list(floors.values())+[sixth]);ret=all(criteria.values())
    return dict(floor_hits=floors|{'max_offsets':sixth},five_floor_joint=five,six_floor_joint=six,return_criteria=criteria,return_corner=ret,corner_five=joint([ret,five]),corner_six=joint([ret,six]))

def producer_lag_agreement(q,r):
    # Different vectorized pair-clock formulation, without producer imports.
    import numpy as np
    hits=np.zeros((len(q['S']),len(q['S']),64),dtype=int);op=hits.copy()
    for i,j in itertools.combinations(range(len(q['S'])),2):
        n=min(len(q['S'][i]),len(q['S'][j]));a=np.asarray(q['S'][i][:n]);b=np.asarray(q['S'][j][:n]);ix=np.flatnonzero(a!=b)
        if not len(ix) or ix[0]==0:continue
        at=int(ix[0])+np.arange(1,65);valid=at<n;op[i,j]=valid;hits[i,j,valid]=(a[at[valid]]==b[at[valid]])
    assert hits.sum(axis=(0,1)).tolist()==r['lag_counts'] and op.sum(axis=(0,1)).tolist()==r['opportunities']

@functools.lru_cache(maxsize=9)
def book_tokens(bookid):
    P=pathlib.Path(__file__).resolve().parent;F=P/'generated/factory'
    books=json.loads((F/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
    b=next(b for b in books if b['book']==bookid);text=(F/b['path']).read_text();start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
    if start:text=text[start.end():]
    end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
    if end:text=text[:end.start()]
    alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if b['language']=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
    text=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip()
    return [alphabet.index(c) for c in text]

def donor_check(q,eq,neq,fixed,groups):
    tokens=book_tokens(q['book']['id']);index={v:i for i,g in enumerate(groups) for v in g};assigned={index[v]:value for v,value in fixed.items()};neighbor=collections.defaultdict(set)
    for a,b in neq:neighbor[index[a]].add(index[b]);neighbor[index[b]].add(index[a])
    reject=q.get('donor_rejections',[]);assert sum(a['rejected'] for a in q['assignment'])==len(reject);used=0
    for receipt in q['assignment']:
        comp=index[receipt['component']];assert comp not in assigned
        for r in reject[used:used+receipt['rejected']]:
            assert index[r['component']]==comp and tokens[r['at']+r['offset']]==r['value']
            assert r['value'] in [assigned[v] for v in neighbor[comp] if v in assigned]
        used+=receipt['rejected'];assert tokens[receipt['at']+receipt['offset']]==receipt['value']
        assert receipt['value'] not in [assigned[v] for v in neighbor[comp] if v in assigned]
        assigned[comp]=receipt['value']
    for i,value in assigned.items():assert all(get(q['pt'],v)==value for v in groups[i])
    return True
