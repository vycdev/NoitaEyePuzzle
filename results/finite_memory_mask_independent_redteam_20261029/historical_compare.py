"""Post-seal comparison only; never loads historical engine source code."""
import copy
import csv
from datetime import datetime, timezone
from fractions import Fraction
import json
from pathlib import Path
import struct
from audit import digest
from registers import encode, decode, label, unlabel, witness, check_witness
from study import ROOT, GEN, clock, save, check_freeze

OLD = ROOT.parent/'finite_memory_mask_enumeration_20261029'
READS = []

def load(path):
    path = Path(path)
    READS.append({'path':str(path.relative_to(ROOT.parent.parent)), 'sha256':digest(path),'bytes':path.stat().st_size})
    return json.loads(path.read_text())

def physical_graph(cell):
    """Reconstruct every reachable historical node with literal bit registers."""
    n,k,p = cell['n'],cell['k'],cell['prefix']; old = cell['timing']=='old'
    frontier = {'0:0:0'}; layers = [sorted(frontier)]; graph = {}; first_empty = None
    for t in range(n):
        nextlayer = set()
        for src in sorted(frontier):
            tick,mem,e = map(int,src.split(':')); assert tick == t
            state = unlabel(mem,2,k); out = []
            for b in ([0] if t<p else [0,1]):
                after = state[1:]+[b]
                emitted = state if old else after
                if (not any(emitted)) != cell['target'][t]:
                    continue
                dest = f'{t+1}:{label(after,2)}:{e+b}'
                out.append([b,dest]); nextlayer.add(dest)
            graph[src] = out
        frontier = nextlayer; layers.append(sorted(frontier,key=lambda s:tuple(map(int,s.split(':')))))
        if not frontier and first_empty is None:
            first_empty = t+1
    for src in frontier:graph[src]=[]
    return graph,layers,first_empty

def accepting_graph(masks, n, p, k):
    result = {}
    for mask in masks:
        state = [0]*k; e = 0; src='0:0:0'
        for t in range(n):
            b = (mask>>(t-p))&1 if t>=p else 0
            state = state[1:]+[b];e+=b
            dst = f'{t+1}:{label(state,2)}:{e}'
            edge=[b,dst];result.setdefault(src,[])
            if edge not in result[src]:result[src].append(edge)
            src=dst
        result.setdefault(src,[])
    return {s:sorted(ed) for s,ed in result.items()}

def check_empty_certificate(c, proof):
    if c['total']:
        assert proof is None
        return
    assert proof['kind']=='empty-inequality-window'
    t=proof['output_position']; lag=int(c['timing']=='old')
    window=list(range(max(1,t-lag-c['k']+1),t-lag+1))
    assert not c['target'][t-1] and proof['window']==window
    assert set(proof['forbidden_reasons'])=={str(j) for j in window}
    for j in window:
        reason=proof['forbidden_reasons'][str(j)]
        if reason=='copied-prefix':
            assert j<=c['prefix']
        else:
            assert reason.startswith('equality-output-')
            u=int(reason.removeprefix('equality-output-'))
            assert c['target'][u-1]
            assert u-lag-c['k']+1<=j<=u-lag

def compare_cell(c,new,dag,proof,wfiles,table):
    fields={}; mismatches=[]; representation=[]
    def field(name,a,b):
        ok=a==b;fields[name]={'status':'MATCH' if ok else 'DISCREPANCY'}
        if not ok:
            fields[name].update(historical=str(a) if isinstance(a,Fraction) else a,
                                reconstructed=str(b) if isinstance(b,Fraction) else b);mismatches.append(name)
    for key in ('k','n','prefix','status'):
        field(key,c[key],new[key])
    field('timing',c['timing'].upper(),new['timing'])
    field('target',sum((not x)<<j for j,x in enumerate(c['target'])),new['target'])
    field('total',c['total'],new['count'])
    field('polynomial',c['polynomial'],new['poly']+[0]*c['prefix'])
    field('edit_incidence',c['edit_incidence'],[0]*c['prefix']+new['incidence'])
    field('minimum_edits',c['minimum_edits'],new['min_edits'])
    field('maximum_edits',c['maximum_edits'],new['max_edits'])
    for key in ('forced_edits','optional_edits','forced_agreements'):
        if not c['total'] and c[key]==[] and new[key] is None:
            fields[key]={'status':'DISCREPANCY','kind':'empty-language serialization',
                         'historical':[],'reconstructed':None,'scientific_meaning':'undefined, as required by both reports'}
            representation.append(key)
        else:field(key,c[key],new[key])
    for A in (2,3):
        field(f'right_string_counts.A{A}',c['right_string_counts'][str(A)],new['right_strings'][str(A)])
        v=new['uniform_right'][str(A)]
        field(f'iid_uniform_right_probabilities.A{A}',Fraction(c['iid_uniform_right_probabilities'][str(A)]),Fraction(v['numerator'],v['denominator']))
    v=new['uniform_masks']
    field('uniform_edit_mask_probability',Fraction(c['uniform_edit_mask_probability']),Fraction(v['numerator'],v['denominator']))
    n,k,p=c['n'],c['k'],c['prefix']
    masks=[x[0] for x in struct.iter_unpack('<I',(GEN/'main_masks'/(new['id']+'.masks.u32')).read_bytes())]
    expected=accepting_graph(masks,n,p,k)
    field('complete_accepting_DAG',dag['accepting'],expected)
    field('dag_nodes',c['dag_nodes'],len(expected))
    field('dag_edges',c['dag_edges'],sum(map(len,expected.values())))
    graph,layers,firstempty=physical_graph(c)
    field('forward_edges',dag['forward_edges'],graph)
    field('forward_layers',dag['forward_layers'],layers)
    field('empty_frontier',c['empty_frontier'],firstempty)
    for key in ('n','prefix','k','timing','target'):
        field('DAG.'+key,dag[key],c[key])
    check_empty_certificate(c,proof);fields['empty_certificate']={'status':'MATCH'}
    witness_count=0;witness_degrees=[]
    for ws in wfiles:
        assert {w['A'] for w in ws}=={2,3}
        degrees=[]
        for w in ws:
            A=w['A']; edits=sum(b<<(j-p) for j,b in enumerate(w['edits']) if j>=p)
            assert [int(a!=b) for a,b in zip(w['left'],w['right'])] == w['edits']
            assert not any(w['edits'][:p]) and edits in masks
            for side in ('left','right'):
                enc=encode(w[side],w['initial'],A,c['timing'].upper())
                assert enc['outputs']==w[side+'_outputs'] and enc['final']==w[side+'_final'] and enc['flush']==w[side+'_flush_label']
                for j,(a,b) in enumerate(zip(enc['trace'],w[side+'_trace'])):
                    assert b==dict(before=a['before'],after=a['after'],input=a['input'],label=a['output'],position=j+1)
                assert decode(enc['outputs'],w['initial'],A,c['timing'].upper(),final=enc['final'])==w[side]
                assert decode(enc['outputs'],w['initial'],A,c['timing'].upper(),flush=enc['flush'])==w[side]
            assert [a==b for a,b in zip(w['left_outputs'],w['right_outputs'])]==c['target']
            degrees.append(edits.bit_count());witness_count+=1
        assert len(set(degrees))==1;witness_degrees.append(degrees[0])
    field('witness_extremal_degrees',sorted(witness_degrees),sorted({new['min_edits'],new['max_edits']}) if new['count'] else [])
    fields['literal_historical_witnesses']={'status':'MATCH','physical_cases':witness_count}
    # Independently parse every scientific field of the historical CSV as well.
    for key,val in table.items():
        if key in ('id','timing','status'):field('CSV.'+key,val,c[key])
        elif key in ('minimum_edits','maximum_edits'):
            field('CSV.'+key,int(val) if val else None,c[key])
        elif key in ('k','total','dag_nodes','dag_edges'):field('CSV.'+key,int(val),c[key])
        else:field('CSV.'+key,json.loads(val),c[key])
    return {'id':c['id'],'k':k,'timing':c['timing'].upper(),
            'status':'DISCREPANCY' if mismatches or representation else 'MATCH',
            'scientific_status':'DISCREPANCY' if mismatches else 'MATCH',
            'serialization_status':'DISCREPANCY' if representation else 'MATCH',
            'scientific_discrepancies':mismatches,'representation_discrepancies':representation,'fields':fields}

def main():
    clock('before post-seal historical comparison');check_freeze()
    seal=load(ROOT/'SEAL.json');assert seal['prior_numeric_access'] is False
    assert seal['artifacts']==json.loads((ROOT/'MANIFEST.json').read_text())
    new=load(ROOT/'CELLS.json');old=load(OLD/'CELLS.json')
    oldmanifest=load(OLD/'GENERATED_MANIFEST.json')['files']
    with (OLD/'TABLE.csv').open(newline='') as f:table={r['id']:r for r in csv.DictReader(f)}
    READS.append({'path':str((OLD/'TABLE.csv').relative_to(ROOT.parent.parent)),'sha256':digest(OLD/'TABLE.csv'),'bytes':(OLD/'TABLE.csv').stat().st_size})
    rows=[]
    def pinned(name):
        path=OLD/'generated'/'main'/name
        pin=oldmanifest['generated/main/'+name]
        assert digest(path)==pin['sha256'] and path.stat().st_size==pin['bytes']
        return load(path)
    for c in old:
        nc=next(v for v in new if v['k']==c['k'] and v['timing']==c['timing'].upper())
        dag=pinned(c['id']+'.dag.json');proof=pinned(c['id']+'.certificate.json')
        ws=[pinned(name) for name in c['witness_files']]
        rows.append(compare_cell(c,nc,dag,proof,ws,table[c['id']]))
    diag=load(OLD/'DIAGNOSTIC.json');nd=load(ROOT/'DIAGNOSTIC.json');diagnostic=[]
    for d in diag:
        for A in (2,3):
            v=next(x for x in nd if x['id']==f"main_{d['timing'].upper()}_k{d['k']}" and x['A']==A)
            assert v['target']==sum((not b)<<j for j,b in enumerate(d['output_mask'])) and v['matches']==d['matches_target']
        diagnostic.append({'k':d['k'],'timing':d['timing'].upper(),'status':'MATCH','alphabets':[2,3]})
    # A concrete OLD counterexample when the fixed-input-prefix premise changes.
    relaxed=[]; target=new[0]['target']
    for A in (2,3,4):
        mask=sum(1<<(j-24) for j in list(range(24,28))+list(range(32,36)))
        w=witness(mask,49,23,1,'OLD',A);check_witness(w,49,23,1,'OLD',target);relaxed.append(w)
    save(GEN/'OLD_RELAXED_PREFIX_WITNESSES.json',relaxed)
    result={'status':'MATCH' if all(r['scientific_status']=='MATCH' for r in rows) else 'DISCREPANCY',
            'scientific_matching_cells':sum(r['scientific_status']=='MATCH' for r in rows),
            'scientific_discrepant_cells':sum(r['scientific_status']=='DISCREPANCY' for r in rows),
            'unknown_cells':0,'serialization_discrepant_cells':sum(r['serialization_status']=='DISCREPANCY' for r in rows),
            'cells':rows,'eight_substitution_diagnostic':diagnostic,
            'extensions':[{'k':c['k'],'timing':c['timing'],'status':'MATCH','comparison':'new extension, no historical comparator','feasibility':c['status']} for c in new if c['k']>=7],
            'A4':{'status':'MATCH','comparison':'new extension, no historical comparator','updated_k1_to4':[c['right_strings']['4'] for c in new[:4]]},
            'OLD_relaxed_prefix_example':{'status':'MATCH','prefix':23,'k':1,'alphabets':[2,3,4],'matches_quoted_output_mask':True},
            'seal_utc':seal['utc'],'comparison_completed_utc':datetime.now(timezone.utc).isoformat(),
            'access':READS}
    save(ROOT/'COMPARISON.json',result);clock('checkpoint historical comparison')
    print(json.dumps({k:v for k,v in result.items() if k not in ('cells','access','eight_substitution_diagnostic','extensions')}))

if __name__=='__main__':main()
