"""Fresh rung/scaling driver. All outputs closed before answer comparison."""
import itertools,json,random,subprocess,sys,time
from common import ROOT,REPO,save,clock,digest,canon,history
from development270 import grade,seal
from solver270 import physical,aligned_distance

def run(packet_path,stem,seed):
    clock(stem+'_before')
    child=subprocess.run([sys.executable,'-B',str(ROOT/'solver270.py'),packet_path,stem,'--cap','60','--seed',str(seed)],capture_output=True,text=True,timeout=180)
    if child.returncode:raise RuntimeError(child.stderr)
    print(child.stdout.strip(),flush=True)

def frozen_null(plant,tag):
    """Preserve all first7 opening cells, then independent no-double labels."""
    r=random.Random(tag);ct=[];n=plant['params']['n']
    for row in plant['ciphertext']:
        out=row[:7]
        for _ in row[7:]:
            x=r.randrange(n-1);out.append(x+(x>=out[-1]))
        ct.append(out)
    return dict(tag=tag,params=plant['params'],ciphertext=ct)

def main():
    development=json.loads((ROOT/'DEVELOPMENT.json').read_text())
    assert development['status']=='PASS','Stage2 binding stop'
    clock('stage3_before');oracle=history()
    # Invariant search files were fixed before development scoring; reseal now.
    prior=json.loads((ROOT/'DEVELOPMENT_PROTOCOL.json').read_text())['initial_seal']
    assert all(digest(ROOT/x)==h for x,h in prior.items())
    save('FROZEN_PROTOCOL.json',dict(model='unchanged142/157/197 reduced TC source and actual nonuniform key prior; paramsN and scale4; common reset identity gauge',
        development_pass=development['successes'],native_seconds=60,whole_case_cap_seconds=180,
        seeds=dict(N7_plants=list(range(270200000,270200004)),N7_nulls=list(range(270300000,270300004)),N9=list(range(270400000,270400002)),N11=list(range(270500000,270500002))),
        solver_seed_base=270600000,null_seed_rule='Python Random(null_tag); preserve matching plant first7 cells in every body exactly, draw each tail label uniformly except the preceding label; retain lengths and opening tree. Full finite N7 key enumeration must certify no complete TC key, after output sealing; no null redraw.',
        acceptance='At least one discovered legal full-ciphertext key with positive EXACT rational142 source likelihood. This was fixed before development scoring; no fitted threshold.',
        success='>=3/4 plants with >=98% globally aligned characters, exact named-ciphertext re-encryption and two-witness residual-equivalence certificate;0/4 nulls accepted',
        scaling='same frozen solver/caps on2 N9 and2 N11 at scale4, descriptive only; exact posterior unavailable',
        owner_gate_credit=0,Eye_run=False,checkpoint=clock('stage3_freeze_checkpoint')))
    pins=[ROOT/x for x in ('search270.cpp','solver270.py','common.py','rung270.py','prior270.py','FROZEN_PROTOCOL.json')]
    pins += [REPO/'results/full_partition_scaling_20261029'/x for x in ('source_probability.py','source_bounds.py','prefix.py','posterior.py')]
    pins += [REPO/'results/differential_crib_solver_20261029/model.py']
    save('SOLVER_FREEZE.json',dict(files={str(p.relative_to(REPO)):digest(p) for p in pins},checkpoint=clock('stage3_code_sealed_before_draw')))
    for i in range(4):
        tag=270200000+i;p,ct,answer=oracle.make_case(7,4,tag)
        packet=dict(tag=tag,params=p,ciphertext=ct);save(f'generated/solver/fresh{tag}.input.json',packet)
        save(f'generated/evaluator/fresh{tag}.answer.json',answer)
        null=frozen_null(packet,270300000+i);save(f'generated/solver/fresh{null["tag"]}.input.json',null)
    inputs=[ROOT/f'generated/solver/fresh{tag}.input.json' for base in (270200000,270300000) for tag in range(base,base+4)]
    seal('RUNG_INPUT_SEAL',inputs)
    order=[base+i for i in range(4) for base in (270200000,270300000)]
    for i,tag in enumerate(order):run(f'generated/solver/fresh{tag}.input.json',f'fresh{tag}',270600000+i)
    seal('RUNG_OUTPUT_SEAL',[ROOT/f'generated/solver/fresh{tag}.output.json' for tag in order])
    rows=[];nulls=[]
    for i in range(4):
        tag=270200000+i;packet=json.loads((ROOT/f'generated/solver/fresh{tag}.input.json').read_text())
        result=json.loads((ROOT/f'generated/solver/fresh{tag}.output.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/fresh{tag}.answer.json').read_text())
        post=oracle.posterior(packet['params'],packet['ciphertext'],f'fresh{tag}',180)
        rows.append(grade(packet,result,answer,post))
        ntag=270300000+i;null=json.loads((ROOT/f'generated/solver/fresh{ntag}.input.json').read_text())
        nr=json.loads((ROOT/f'generated/solver/fresh{ntag}.output.json').read_text())
        assert oracle.old.tree(null['ciphertext'])==packet['params']['prefix']
        assert all(a!=b for row in null['ciphertext'] for a,b in zip(row,row[1:]))
        assert [row[:7] for row in packet['ciphertext']]==[row[:7] for row in null['ciphertext']]
        flat=canon(x for row in null['ciphertext'] for x in row);q=oracle.split(flat,packet['params']['lengths'])
        path=ROOT/f'generated/solver/null{ntag}.oracle.input';target=path.with_suffix('.tsv')
        path.write_text('7\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in q)+'\n')
        child=subprocess.run([str(ROOT/'generated/posterior_enumerator'),str(path),str(target)],capture_output=True,text=True,timeout=180,check=True)
        timing=json.loads(child.stderr);assert timing['complete_keys']==0 and not target.read_text()
        nulls.append(dict(tag=ntag,accepted=nr['accepted'],seconds=nr['seconds'],stats=nr['stats'],
            no_TC_key_certified=True,finite_physical_key_census=timing,opening_and_no_double_replay=True))
    k=sum(r['success'] for r in rows);na=sum(r['accepted'] for r in nulls)
    save('RUNG.json',dict(status='PASS' if k>=3 and na==0 else 'FAIL',plants=k,of_plants=4,nulls_accepted=na,of_nulls=4,rows=rows,nulls=nulls,checkpoint=clock('stage3_checkpoint')))
    # Stage4 runs because Stage3 ran; its execution is not gated on rung PASS.
    clock('stage4_before');cases=[]
    for n,base in ((9,270400000),(11,270500000)):
        for i in range(2):
            tag=base+i;p,ct,answer=oracle.make_case(n,4,tag)
            packet=dict(tag=tag,params=p,ciphertext=ct);save(f'generated/solver/scale{tag}.input.json',packet)
            save(f'generated/evaluator/scale{tag}.answer.json',answer);cases.append(tag)
    seal('SCALING_INPUT_SEAL',[ROOT/f'generated/solver/scale{tag}.input.json' for tag in cases])
    for i,tag in enumerate(cases):run(f'generated/solver/scale{tag}.input.json',f'scale{tag}',270700000+i)
    seal('SCALING_OUTPUT_SEAL',[ROOT/f'generated/solver/scale{tag}.output.json' for tag in cases])
    rows=[]
    for tag in cases:
        packet=json.loads((ROOT/f'generated/solver/scale{tag}.input.json').read_text());p=packet['params'];ct=packet['ciphertext']
        result=json.loads((ROOT/f'generated/solver/scale{tag}.output.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/scale{tag}.answer.json').read_text());assert physical(answer['key'],answer['plaintext'])==ct
        output=result['selected_text'];accuracy=0.;reencrypt=False
        if output is not None:
            reencrypt=physical(result['selected_key'],output)==ct
            true=[x for row in answer['plaintext'] for x in row];ret=[x for row in output for x in row]
            accuracy=1-aligned_distance(true,ret,p['a'])/len(true)
        scores=None;cause='search: no complete positive-source witness'
        if output is not None:
            from prior270 import score
            planted=score(answer['key'],answer['plaintext'],p);returned=score(result['selected_key'],output,p)
            from fractions import Fraction as Q
            scores=dict(planted=planted,returned=returned)
            cause=None if accuracy>=.98 else ('information: alternative annotated recipe score >= planted' if Q(returned['exact'])>=Q(planted['exact']) else 'search: returned annotated recipe score < planted')
        rows.append(dict(tag=tag,N=p['n'],L=sum(p['lengths']),accuracy=accuracy,returned_key=output is not None,exact_reencryption=reencrypt,
            seconds=result['seconds'],stats=result['stats'],cause=cause,scores=scores,oracle='unavailable; annotated recipe comparisons do not give a full class posterior'))
    save('SCALING.json',dict(rows=rows,checkpoint=clock('stage4_checkpoint')))
    print(json.dumps(dict(rung_plants=k,nulls_accepted=na,scaling=rows)),flush=True)
if __name__=='__main__':main()
