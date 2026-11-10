"""Pinned narrow TC law, selected repaired S3 branch, fresh copied prose."""
from pt1270_common import *
import functools, types, importlib.util, unicodedata
# Historical modules receive task-owned bookkeeping; no historical runtime
# imports or writes. Their model and exact solver bytes are unchanged.
fc=types.ModuleType('tc1245_common')
fc.__dict__.update({k:v for k,v in globals().copy().items() if not k.startswith('__')})
sys.modules['tc1245_common']=fc
import tc1245_model as model

@functools.lru_cache(None)
def contract():
    s=read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']['S3']
    assert s['best_edit_cells']==[[6,70],[7,83]]
    edits=set(map(tuple,s['best_edit_cells']))
    copies=[(tuple(a),tuple(b)) for a,b in s['source_equalities']]
    bg=[(tuple(a),tuple(b)) for a,b in s['background']]
    es=list(dict.fromkeys(bg+copies))
    # This selected branch has no edited cell in fixed background either.
    assert not edits & {c for e in es for c in e}
    assert len(copies)==360 and len(bg)==126
    return s,es,bg,edits

def fold(s):
    return re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip()

@functools.lru_cache(None)
def corpus(lang):
    out=[]
    for b in read(R/'SOURCES.json')['books']:
        if b['language']!=lang: continue
        assert pin(ROOT/b['body']['path'])==b['body']
        ps=[fold(v) for v in read(ROOT/b['body']['path'])]
        out.append((b['id'],[v for v in ps if len(v)>=140]))
    assert out
    return out

def plant(lang,seed,fraction=.75):
    rng=random.Random(seed); bs=corpus(lang); bid,ps=bs[seed%len(bs)]; pt=[]; sources=[]
    for length in L:
        i,s=rng.choice([(i,s) for i,s in enumerate(ps) if len(s)>=length+2])
        off=rng.randrange(1,len(s)-length)
        pt.append([ABC.index(c) for c in s[off:off+length]])
        sources.append(dict(book=bid,paragraph=i,offset=off,length=length))
    s,es,bg,edits=contract()
    # Establish the unpunctured copies, then change the two selected cells.
    full=bg+[((w['i'],w['s']+i),(w['j'],w['t']+i)) for w in s['original_windows'] for i in range(w['n'])]
    for g in model.union_source([],extra=full):
        value=pt[g[0][0]][g[0][1]]
        for b,t in g: pt[b][t]=value
    changed=[]
    for b,t in sorted(edits):
        old=pt[b][t]; pt[b][t]=(old+rng.randrange(1,27))%27
        changed.append(dict(cell=[b,t],before=old,after=pt[b][t]))
    assert all(pt[b][t]==pt[c][u] for (b,t),(c,u) in es)
    key=model.uniform_key(seed+10000)
    ct=model.physical(pt,key['T'],key['q'])
    assert ct==model.encode(pt,model.pulls(key['T']),key['q'])
    assert model.decode(ct,model.pulls(key['T']),key['q'])==pt
    counts=[math.floor(fraction*n) for n in L]
    crib=[[v if t<counts[b] else None for t,v in enumerate(row)] for b,row in enumerate(pt)]
    p=dict(ciphertext=ct,crib=crib,copies=[[b,t,c,u,1] for (b,t),(c,u) in es],fixed_q=key['q'],fixed_actions={'0':list(range(83))},cap=600,fold_words=True,soft_seed=1270)
    a=dict(seed=seed,language=lang,plaintext=pt,T=key['T'],q=key['q'],source=sources,changed=changed,known_counts=counts,source_prior='Independent A27-folded within-paragraph windows, projected to opening/full-window equalities then exactly two selected physical edits; artificial copied prose.')
    return p,a

def condition(p,kind,seed):
    z=json.loads(json.dumps(p)); s,es,bg,edits=contract()
    if kind=='none': z['copies']=[]
    elif kind=='wrong':
        rng=random.Random(seed); wrong=[]; full_ties=set(es)
        for w in s['original_windows']:
            while True:
                b,c=w['i'],w['j'];x=rng.randrange(L[b]-w['n']+1);y=rng.randrange(L[c]-w['n']+1)
                pairs=[((b,x+i),(c,y+i)) for i in range(w['n']) if (b,w['s']+i) not in edits and (c,w['t']+i) not in edits]
                pairs=[(v,u) for v,u in pairs if v not in edits and u not in edits]
                if not any((v,u) in full_ties or (u,v) in full_ties for v,u in pairs):break
            wrong.extend(pairs)
        z['copies']=[[b,t,c,u,1] for (b,t),(c,u) in bg+wrong]
    else: assert kind=='true'
    z['condition']=kind
    return z

def verify(p,k): return model.verify(p,k)
