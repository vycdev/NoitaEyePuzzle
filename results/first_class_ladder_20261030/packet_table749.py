"""LATE_DESCRIPTIVE per-packet table and complete alphabet-invariant parity anatomy."""
import itertools,json,hashlib
from runtime749 import *
from consumers749 import split

def parity(truth,other,A,lengths):
    # Source738's text law is an alphabet-pair swap at odd local clocks.
    # Existential global naming also covers its equivalent even-clock presentation.
    cells=[];at=0
    for n in lengths:
        cells.extend((at+t,t) for t in range(n));at+=n
    full=[];root=[]
    for a,b in itertools.combinations(range(A),2):
        for perm in itertools.permutations(range(A)):
            good=True;goodroot=True
            for i,t in cells:
                x=truth[i];expected=(b if x==a else a if x==b else x) if t%2 else x
                if perm[other[i]]!=expected:
                    good=False
                    if t:goodroot=False
            if good and [a,b] not in full:full.append([a,b])
            if goodroot and [a,b] not in root:root.append([a,b])
    return dict(any_global_naming_period_two=full,any_global_naming_period_two_up_to_root=root)

def build(rows):
    data=[]
    for r in rows:
        g=r.get('grade',{});anatomy={}
        if g and g['changed']:
            p=read(f'generated/solver/packet{r["tag"]}.input.json');ans=read(f'generated/evaluator/packet{r["tag"]}.answer.json');out=read(r['output'])
            truth=canon(x for b in ans['plaintext'] for x in b)
            anatomy=parity(truth,out['classes'][0]['plaintext'],r['A'],r['lengths'])
        data.append(dict(tag=r['tag'],cell=r['cell'],status=r['status'],L=r['L'],first_wall=r.get('first_class'),first_cpu=r.get('first_class_cpu'),G=g.get('G'),G_r=g.get('G_r'),changed=g.get('changed'),root_only=bool(g.get('changed')) and all(t==0 for b,t in g['changed_cells']),classes=r.get('classes'),classes_kind='EXACT' if r.get('complete') else 'LOWER_BOUND' if r.get('output') else 'UNMEASURED',plant_membership='PRESENT' if r.get('plant_in_catalogue') else 'ABSENT_COMPLETE' if r.get('complete') else 'UNKNOWN',cnf_cpu=r.get('layers',{}).get('cnf_translation',{}).get('cpu'),solve_cpu=r.get('layers',{}).get('solving',{}).get('cpu'),**anatomy))
    return data

def render(data):
    s='|Cell/tag|Status|L|First wall/CPU s|G / G_r|Changed|738 parity pairs, any global naming|Classes|Plant|CNF/solve CPU s|\n|---|---|---:|---:|---|---:|---|---|---|---:|\n'
    def f(x):return '—' if x is None else f'{x:.3f}'
    for r in data:
        s+=f"|{r['cell']}/{r['tag']}|{r['status']}|{r['L']}|{f(r['first_wall'])}/{f(r['first_cpu'])}|{r['G'] or '—'} / {r['G_r'] or '—'}|{r['changed'] if r['changed'] is not None else '—'}|{r.get('any_global_naming_period_two',[])}|{r['classes']} {r['classes_kind']}|{r['plant_membership']}|{f(r['cnf_cpu'])}/{f(r['solve_cpu'])}|\n"
    return s+'\nParity is a descriptive text-shape match; legal alternative keys are independently replayed. UNKNOWN plant membership never means absence.\n'

def main():
    # Constructed parity and arbitrary global naming, including its even-clock form.
    truth=[0,1,2,0,1,2]*9;other=[(1 if x==0 else 0 if x==1 else x) if t%6%2 else x for t,x in enumerate(truth)]
    assert [0,1] in parity(truth,other,3,[6]*9)['any_global_naming_period_two']
    renamed=[(1 if x==0 else 0 if x==1 else x) for x in other]
    assert [0,1] in parity(truth,renamed,3,[6]*9)['any_global_naming_period_two']
    rows=read('ROWS.json');data=build(rows);md=render(data);save('PACKET_TABLE.json',data);(ROOT/'PACKET_TABLE.md').write_text(md)
    dest=ROOT/'generated/packet_table_rebuild';assert not dest.exists();dest.mkdir()
    (dest/'ROWS.json').write_text(json.dumps(rows,sort_keys=True));again=build(json.loads((dest/'ROWS.json').read_text()));assert json.dumps(again,sort_keys=True)==json.dumps(data,sort_keys=True);assert render(again)==md
    save('PACKET_TABLE_REBUILD.json',dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',initially_empty=True,canonical_json=True,markdown_bytes=True,parity_controls=True,sha256=digest(ROOT/'PACKET_TABLE.json')))
    # This receipt does not change any frozen grading, class choice, cap or label.
    checks=read('CONTROL_CHECKLIST.json');checks['entries'].append(dict(name='per_packet_catalogue_and_parity_table',role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',receipt='PACKET_TABLE_REBUILD.json',sha256=digest(ROOT/'PACKET_TABLE_REBUILD.json')));save('CONTROL_CHECKLIST.json',checks)
    print('Per-packet table and independent rebuild PASS',flush=True)
if __name__=='__main__':main()
