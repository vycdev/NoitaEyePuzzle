print('800_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common800 import *
from independent800 import compute,rows,check_certificate
from validator800 import native_trivial_check,validate
entry('empty_rebuild',reserve=False);require_controls()
start_cpu=time.process_time();E=G/'empty_rebuild';assert not E.exists();E.mkdir()
finite=read(D/'FINITE.json');counts=dict(success=0,fail=0,unknown=0);n=0;checked=[]
with (E/'verdicts.jsonl').open('w') as fd:
    for w in range(4,13):
        for name in ['MIXED','ZERO','FULL']:
            folder=G/'full';q=read(folder/f'{w}_{name}_certificate.json');result=read(folder/f'{w}_{name}_result.json');f=q['frame']
            answers=compute(w,f);proof=check_certificate(q,answers,result);checked.append(dict(width=w,frame=name,**proof))
            for r in rows(w,name,f,result['cap'],answers):fd.write(canonical(r)+'\n');n+=1;counts[r['out']]+=1
assert n==finite['initial_states']
assert sha(E/'verdicts.jsonl')==finite['verdicts_sha256'] and (E/'verdicts.jsonl').stat().st_size==finite['verdicts_bytes']
fixtures={
 'zero':([set(),set()],3),
 'full':([set(range(4)),set(range(4))],3),
 'singleton':([{0},{1}],1),
 'rare_escape':([{3},{0}],4),
 'repeated_stride_class':([{0},{0}],4),
 'cap_wraparound':([{0},{1}],7),
 'correlated_disjoint':([{0,2},{1,3}],1),
 'correlated_repeated':([{0,2},{0,2}],1)}
for name,(sets,C) in fixtures.items():
    p=G/'controls'/name;q=read(p/'certificate.json');r=read(p/'result.json');truth=[[[j in a for j in range(4)] for a in sets] for _ in range(8)]
    assert C==r['cap'];validate(q,r,(p/'report.md').read_text(),truth)
    write(E/(name+'_control.json'),dict(cap=C,counts=r['counts']))
native=read(D/'NATIVE.json');q=read(G/'native/certificate.json');res=read(G/'native/result.json');text=(G/'native/report.md').read_text()
write(E/'native_certificate.json',q);write(E/'native_result.json',res);(E/'native_report.md').write_text(text)
independent_native=native_trivial_check(read(E/'native_certificate.json'),read(E/'native_result.json'),(E/'native_report.md').read_text())
ob=read(D/'ABSTRACTION_OBSTRUCTION.json');L=536870912;B=4294967296;multiplier=(3*1831565813)%L
assert multiplier==125988319==ob['phase_multiplier'] and ob['minimum_leaf_length']==4194304
assert (4194304-1)*125988319==ob['minimum_modular_span']>=L
# Independently check the phase-hull modular crossing on every saved node.
nodes=leaves=0
def visit(r,v):
    global nodes,leaves
    nodes+=1;lo=v['lo'];hi=v['hi']
    assert (multiplier*lo)//L!=(multiplier*(hi-1))//L
    lower=r;upper=r+8*(L-1);c=1831565813
    assert (lower+c)//B!=(upper+c)//B
    if 'children' in v:
        for x in v['children']:visit(r,x)
    else:leaves+=1
for r,v in enumerate(q['roots']):visit(r,v)
assert nodes==native['abstract_operations']['nodes']==2040 and leaves==native['certificate_leaves']==1024
assert nodes*24==native['abstract_operations']['abstract_words']==48960
assert res['counts']['unknown']==B and sum(v['hi']-v['lo'] for v in res['transfers'])==B
preserved=[]
for pin in read(D/'INPUTS.json')['pins']:
    assert sha(pin['path'])==pin['sha256'];preserved.append(pin['path'])
write(D/'VALIDATION.json',dict(passed=True,empty_storage=str(E.relative_to(ROOT)),initial_states=n,letter_predicates=2*n,counts=counts,rows=checked,independent_reduced_interpreter=True,independent_certificate_checker=True,verdicts_sha256=sha(E/'verdicts.jsonl'),byte_identical=True,controls_rechecked=len(fixtures),native_arithmetic=independent_native,all_native_nodes_arithmetic_checked=nodes,historical_pins_preserved=len(preserved),mismatches=0,cpu_s=time.process_time()-start_cpu))
checkpoint('empty_rebuild_complete',initial_states=n,mismatches=0,cpu_s=time.process_time()-start_cpu,historical_pins_preserved=len(preserved))
