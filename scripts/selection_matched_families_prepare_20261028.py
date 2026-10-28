"""Public-corpus capacity audit and independent null matching starts."""
import importlib.util
import json
import hashlib
import datetime as dt
import re
import sys
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from selection_matched_families_20261028 import ROOT, OUT, GEN, SEED, read, put, pin, clock

OPEN = [24,24,24,5,9,5,20,20,20]
MAPS = [(6,67,7,70,34),(7,33,8,32,33),(7,67,8,65,33),(1,28,2,33,28),(6,67,8,68,30)]

def normalize(s, lang):
    a = re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
    if a:
        s = s[a.end():]
    b = re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
    if b:
        s = s[:b.start()]
    return re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()

def sources():
    clock('stage2 source capacity audit before plants')
    spec = importlib.util.spec_from_file_location('old_natural_tree', ROOT/'scripts/anomaly_scan_20261025.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rows=[]
    for i,b in enumerate(read(OUT/'PROTOCOL.json')['source']['books']):
        assert pin(b['path'])['sha256']==b['sha256']
        text=normalize((ROOT/b['path']).read_text(),b['language'])
        tree,stats=mod.natural_tree(text)
        eligible24=set(p for n in tree['candidates'] for a in n['a24'] for p in tree['at24'][a])
        support=set(eligible24)
        for n in tree['candidates']:
            support.update(tree['at20'][n['b20']]);support.update(n['b9']);support.update(n['b5'])
        # Reserve all possible natural excerpts conservatively, including the 700-char
        # read horizon of unchanged R.source; P2 starts lie in disjoint 200-char slots.
        reserved=np.zeros(len(text),dtype=bool)
        for p in support:
            reserved[p:min(p+700,len(text))]=True
        slots=[p for p in range(0,len(text)-199,200) if not reserved[p:p+200].any()]
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' '
        put(GEN/f'BOOK_{b["book"]}.json',dict(text=text,alphabet=alphabet,tree=tree,slots=slots))
        rows.append(dict(book=b['book'],language=b['language'],normalized_chars=len(text),**stats,
                         eligible24_positions=len(eligible24),disjoint_case_upper_bound=len(eligible24)//3,
                         reserved_natural_positions=len(support),reserved_chars=int(reserved.sum()),
                         available_disjoint_P2_slots=len(slots),required_P2_slots=462 if i<5 else 461))
    upper=sum(x['disjoint_case_upper_bound'] for x in rows)
    p1= 'BLOCKED' if upper<4096 else 'REQUIRES_DISJOINT_ALLOCATION'
    p2=all(x['available_disjoint_P2_slots']>=x['required_P2_slots'] for x in rows)
    put(OUT/'SOURCE_CAPACITY.json',dict(utc=clock('stage2 source capacity checkpoint')['utc'],
        books=rows,P1_status=p1,P1_disjoint_case_upper_bound=upper,P1_requested_cases=4096,
        P1_reason='Every exact natural tree draw requires three distinct at24 occurrence starts; disjoint intervals imply distinct starts. The union bound already falls short, even ignoring every other branch and interval overlap.' if p1=='BLOCKED' else 'Upper bound alone does not establish feasible allocation.',
        P2_status='READY' if p2 else 'BLOCKED',source_law_not_changed=True))
    print(json.dumps(read(OUT/'SOURCE_CAPACITY.json')))

def starts():
    clock('stage1 independent matching starts')
    s=read(ROOT/'results/idea_marathon_5_20261028/generated/INPUT.json')
    opening=[set(range(o+1)) for o in OPEN]
    blocks=[set() for _ in s]
    for i,a,j,b,n in MAPS:
        blocks[i].update(range(a,a+n));blocks[j].update(range(b,b+n))
    total=np.array([np.bincount(x,minlength=83) for x in s])
    op=np.array([np.bincount([x[t] for t in opening[i]],minlength=83) for i,x in enumerate(s)])
    bc=np.array([np.bincount([x[t] for t in blocks[i]-opening[i]],minlength=83) for i,x in enumerate(s)])
    allowed=np.all(bc[:,:,None] <= (total-op)[:,None,:],axis=0)
    for i,x in enumerate(s):
        for t in range(1,len(x)):
            if t-1 in opening[i] and t in blocks[i]-opening[i]:
                allowed[x[t],x[t-1]]=False
            if t in opening[i] and t-1 in blocks[i]-opening[i]:
                allowed[x[t-1],x[t]]=False
    assert allowed.diagonal().all()
    starts=[list(range(83))]
    for chain in range(1,8):
        cost=np.random.default_rng(SEED+110000000+chain*1009).random((83,83))
        cost[~allowed]=-1e9
        a,b=linear_sum_assignment(cost,maximize=True)
        assert np.array_equal(a,np.arange(83)) and allowed[a,b].all()
        starts.append(b.tolist())
    put(GEN/'NULL_STARTS.json',dict(allowed=allowed.astype(int).tolist(),starts=starts))
    put(OUT/'NULL_DESIGN_AUDIT.json',dict(allowed_edges=int(allowed.sum()),
        start_distances=[[sum(a!=b for a,b in zip(x,y)) for y in starts] for x in starts],
        target='Uniform legal global block bijection followed by uniform no-double conditional residual; not uniform final packet.',
        chain_proof='All moves are symmetric cycles, so detailed balance holds for uniform legal bijections. Every two legal matchings differ by disjoint alternating cycles; each such cycle has positive proposal probability and feasible endpoints, proving irreducibility. Rejected/self proposals give aperiodicity. This does not bound finite-time mixing.',
        clock=clock('stage1 matching-start checkpoint')))
    print(json.dumps(dict(allowed_edges=int(allowed.sum()),start_min_distance=min(sum(a!=b for a,b in zip(x,y)) for i,x in enumerate(starts) for y in starts[i+1:]))))

def allocation():
    assert read(OUT/'SOURCE_CAPACITY.json')['P1_status']=='BLOCKED'
    assert not list(OUT.glob('COMPLETE_P2_*.json'))
    x=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_protocol_unchanged=True,before_any_new_plants=True,
       P1='BLOCKED: rigorous38-case support upper bound versus4096; no P1 main/power/control cases generated.',
       P2_sampling_clarification='Since no P1 draw can be made, reserve no hypothetical unused P1 intervals. P2 uses all complete200-character slots shuffled without replacement per book. All actual source excerpts remain disjoint. Preserve original protocol and source-capacity failure; disclose this executor-added sampling-frame correction.',
       interpretation='P2 mechanism,books,edit rate,endpoints,splits,counts,key laws and thresholds remain unchanged. Full two-prior validation is impossible; all P2 labels are descriptive only.',
       slots='book slots0,200,...; shuffle SEED+310000000+bookIndex*1009; trial i uses book i mod9, slot floor(i/9);4154distinct cases paired across11laws.',
       original_protocol_sha256=read(OUT/'FREEZE.json')['protocol_sha256'])
    put(OUT/'P2_ALLOCATION_CLARIFICATION.json',x)
    (OUT/'P2_ALLOCATION_CLARIFICATION.sha256').write_text(hashlib.sha256((OUT/'P2_ALLOCATION_CLARIFICATION.json').read_bytes()).hexdigest()+'\n')
    print('P2 disjoint allocation clarification recorded before plants')

if __name__=='__main__':
    {'sources':sources,'starts':starts,'allocation':allocation}[sys.argv[1]]()
