"""Frozen generated controls; no actual, private, or reference-book input."""
import hashlib
import importlib.util
import itertools
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4']
LENGTHS=[98,102,117,101,136,123,118,119]
SEEDS=[202610071,202610072,202610073,202610074]
PATTERNS=[(0,), (0,0), (0,1), (0,1,0), (0,1,1,0), (0,1,0,1), (1,0,0,1,0)]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,d):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(d,f,indent=2);f.write('\n')
def load(name,p):
    spec=importlib.util.spec_from_file_location(name,p)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def oracle(body,text,key,width):
    starts=[]
    for start in range(len(text)+1):
        positions={start}
        for c in body:
            if c in key:
                unit=key[c]
                positions={p+len(unit) for p in positions if text.startswith(unit,p)}
            else:
                positions={p+w for p in positions for w in range(1,width+1) if p+w<=len(text)}
        if positions: starts.append(start)
    return sum(1<<s for s in starts)

def main():
    if sys.flags.optimize: raise ValueError('Assertions must be active')
    gate_path=OUT/'gate.py'
    baseline=ROOT/'scripts/variable_unit_source_search.py'
    motif_path=ROOT/'results/variable_unit_joint_motif_v2/joint_motif_gate.py'
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'source_sha256':sha(gate_path),
        'driver_sha256':sha(Path(__file__)),'baseline_sha256':sha(baseline),'motif_sha256':sha(motif_path),
        'hypothesis':'Whole-body literal placements combine assignments from different labels while relaxing equality of unassigned occurrences. This is necessary for a shared-key full source witness, not a full parser.',
        'menu':{'tiny_alphabet':'ab','tiny_source_lengths':list(range(7)),'patterns':PATTERNS,
            'widths':[1,2,3],'assigned_units':['a','b','aa','ab','ba','bb','aaa','bab'],
            'seeds':SEEDS,'plant_labels':83,'plant_body_lengths':LENGTHS,'source_length':100000,
            'partial_key_counts':[0,1,2,4,8,16,32,64,83],
            'wrong_map_counts':[2,4,8,16,32],'wrong_maps_per_count':4,
            'plant_generator':'One 100000-character abcde-space random source per seed; 83 independent width1,2,3 cyclic units; independent repeat-free labels with first body initially0..82; eight encoded bodies inserted at offsets(10+bi)*1000. Wrong maps bind shuffled labels and change exactly the first bound label to a cyclic next alphabet character of same width; same wrong map tested by assigned unary, local motif and whole-body gates.'},
        'decision':'Every true partial-key placement including the literal planted start must survive. Every tiny mask must equal the independent scalar relaxation. Compare all fixed wrong maps without claiming practical source recovery. No actual/books accessed.'})
    save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat()})
    begin=time.perf_counter()
    gate=load('fullbody_gate',gate_path).PlacementGate
    unary=load('unary_baseline',baseline)
    motif=load('motif_baseline',motif_path)
    count=0
    for width in (1,2,3):
        units=[None]+[s for s in ['a','b','aa','ab','ba','bb','aaa','bab'] if len(s)<=width]
        for n in range(7):
            for chars in itertools.product('ab',repeat=n):
                text=''.join(chars)
                for body in PATTERNS:
                    g=gate([body],[text],width)
                    for u,v in itertools.product(units,repeat=2):
                        key={c:x for c,x in enumerate((u,v)) if x is not None}
                        assert g.start_mask(0,key)==oracle(body,text,key,width)
                        count+=1
    # Boundary and cache semantics are tested without selected data.
    g=gate([[0,1,0,2]],['abac'])
    assert g.allowed({0:'a',1:'b'}) and not g.allowed({0:'a',1:'b',99:''})
    assert not g.allowed({0:'a',1:'b',99:''}) and g.allowed({0:'a',1:'b'})
    assert gate([[0,1,0]],['zzaba']).start_mask(0,{0:'a',1:'b'})==1<<2
    assert gate([[0,1,0]],['ababa']).start_mask(0,{0:'a',1:'b'})==(1<<0)|(1<<2)
    rows=[]
    for seed in SEEDS:
        rng=random.Random(seed);alphabet='abcde '
        key={i:''.join(rng.choice(alphabet) for _ in range(1+i%3)) for i in range(83)}
        bodies=[]
        for bi,n in enumerate(LENGTHS):
            body=list(range(83)) if bi==0 else []
            while len(body)<n:
                c=rng.randrange(83)
                if not body or c!=body[-1]:body.append(c)
            bodies.append(body)
        source=list(''.join(rng.choice(alphabet) for _ in range(100000)))
        starts=[(10+bi)*1000 for bi in range(8)]
        for start,body in zip(starts,bodies):
            plain=''.join(key[c] for c in body);source[start:start+len(plain)]=plain
        source=''.join(source);sources=[source]*8
        g=gate(bodies,sources)
        _,motif_allowed,motif_metrics=motif.make_gate(bodies,sources)
        index=unary.occurrence_index(source,3)
        positions=[{c:[i for i,x in enumerate(b) if x==c] for c in set(b)} for b in bodies]
        order=list(range(83));rng.shuffle(order)
        positive=[]
        for k in [0,1,2,4,8,16,32,64,83]:
            partial={c:key[c] for c in order[:k]}
            masks=[g.start_mask(bi,partial) for bi in range(8)]
            assert all((mask>>start)&1 for mask,start in zip(masks,starts))
            assert motif_allowed(partial)
            positive.append({'assigned':k,'starts_per_body':[m.bit_count() for m in masks]})
        wrong=[]
        for k in [2,4,8,16,32]:
            for trial in range(4):
                chosen=rng.sample(order,k);partial={c:key[c] for c in chosen}
                c=chosen[0];u=partial[c]
                partial[c]=alphabet[(alphabet.index(u[0])+1)%len(alphabet)]+u[1:]
                single=all(unary.chain_possible(pos[c],index.get(u,[]),len(u),len(bodies[bi]),len(source),3)
                    for c,u in partial.items() for bi,pos in enumerate(positions) if c in pos)
                local=motif_allowed(partial)
                t=time.perf_counter();whole=g.allowed(partial);elapsed=time.perf_counter()-t
                wrong.append({'assigned':k,'trial':trial,'unary':single,'local_motif':local,'fullbody':whole,'fullbody_seconds':elapsed})
        rows.append({'seed':seed,'labels':83,'events':sum(LENGTHS),'positive':positive,'wrong':wrong,'metrics':g.metrics})
    summary={'wrong_maps':sum(len(r['wrong']) for r in rows),
        'fullbody_rejects_after_unary_and_motif_pass':sum(w['unary'] and w['local_motif'] and not w['fullbody'] for r in rows for w in r['wrong']),
        'fullbody_passes_while_motif_rejects':sum(w['fullbody'] and not w['local_motif'] for r in rows for w in r['wrong'])}
    save('COMPLETION.json',{'status':'PASS','tiny_mask_comparisons':count,'plants':rows,'summary':summary,
        'elapsed_seconds':time.perf_counter()-begin,'scope':'Generated sources only. This gate relaxes unknown-label equality and is complementary to the motif gate. No solver search, real books, or actual data.'})
    print(json.dumps({'status':'PASS','tiny_mask_comparisons':count,**summary,'elapsed_seconds':time.perf_counter()-begin}))

if __name__=='__main__': main()
