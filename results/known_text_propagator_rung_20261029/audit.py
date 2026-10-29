"""Post-seal validation and compact closeout; no historical evaluator-key access."""
from __future__ import annotations
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import subprocess
import sys
import time
from collections import deque

OUT=Path(__file__).resolve().parent; ROOT=OUT.parents[1]; GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T16:41:22+00:00'); END=START+dt.timedelta(seconds=12600)
ENV=os.environ.copy()
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):ENV[v]='1'
ENV.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),PYTHONDONTWRITEBYTECODE='1')
def sha(b):return hashlib.sha256(b).hexdigest()
def save(name,o):(OUT/name).write_text(json.dumps(o,indent=2,allow_nan=False)+'\n')
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);charge=(now-START).total_seconds()
    row=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=charge,remaining_seconds=12600-charge,basis='UTC elapsed on owner-declared never-sleeping Mac')
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True);assert now<END
    return row
def run(cmd,timeout=90):
    t=time.monotonic();p=subprocess.run(cmd,cwd=ROOT,env=ENV,capture_output=True,text=True,timeout=timeout)
    assert p.returncode==0,(cmd,p.returncode,p.stderr[-2000:])
    return p.stdout,time.monotonic()-t
def inverse(p):
    q=[0]*len(p)
    for x,y in enumerate(p):q[y]=x
    return q
def encrypt(k,w):
    # Independent pull-deck encoder for the post-seal supplied-key fixtures.
    d=k['D'][:];out=[]
    for a in w:out.append(d[k['r'][a]]);d=[d[x] for x in k['U'][a]]
    return out
def distance(p):
    seen=set();cycles=0
    for x in range(len(p)):
        if x in seen:continue
        cycles+=1
        while x not in seen:seen.add(x);x=p[x]
    return len(p)-cycles
def canonical(k):
    g=k['D'];gi=inverse(g)
    conj=lambda u:[g[u[gi[x]]] for x in range(len(g))]
    return dict(D=list(range(len(g))),r=[g[x] for x in k['r']],S=conj(k['S']),U=[conj(u) for u in k['U']])
def equivalent(k,l):
    queue=deque(zip(k['r'],l['r']));seen=set(queue)
    while queue:
        x,y=queue.popleft()
        if k['D'][x]!=l['D'][y]:return False,len(seen)
        for u,v in zip(k['U'],l['U']):
            z=(u[x],v[y])
            if z not in seen:seen.add(z);queue.append(z)
    return True,len(seen)
def packet_text(p,cap=30,enum=False):
    out=f"{p['N']} {p['A']} {p['m']} {int(p['uniform'])} {cap} {int(enum)} 2048 {len(p['known'])}\n"
    for b in p['known']:out+=str(len(b['pt']))+'\n'+' '.join(map(str,b['pt']))+'\n'+' '.join(map(str,b['ct']))+'\n'
    return out
def full_control(i,A,uniform):
    rng=random.Random(0x187B170+i);n=83;m=8
    order=list(range(n));rng.shuffle(order);S=[0]*n
    for x,y in zip(order,order[1:]+order[:1]):S[x]=y
    r=order[::2][:A]
    if not uniform:r=rng.sample(range(n),A);rng.shuffle(S)
    U=[]
    for a in range(A):
        for attempt in range(10000):
            u=S[:]
            for _ in range(m):
                x,y=rng.sample(range(n),2);u[x],u[y]=u[y],u[x]
            if all(u[b]!=r[a] for b in r):break
        else:raise AssertionError('supplied-key generator rejection cap')
        U.append(u)
    D=list(range(n));rng.shuffle(D);old=dict(D=D,r=r,S=S,U=U);k=canonical(old)
    eq,pairs=equivalent(old,k);assert eq
    words=[[rng.randrange(A) for _ in range(L)] for L in (98,102,117,101,136,123,118,119,113)]
    known=[dict(pt=w,ct=encrypt(old,w)) for w in words]
    assert all(encrypt(k,b['pt'])==b['ct'] for b in known)
    p=dict(N=n,A=A,m=m,uniform=uniform,known=known)
    si=inverse(k['S']);distances=[distance([si[y] for y in u]) for u in k['U']]
    assert all(d<=8 and d%2==0 for d in distances)
    for a,u in enumerate(k['U']):assert all(u[b]!=k['r'][a] for b in k['r'])
    keyfile=GEN/f'fixed_{i}.key.txt';keyfile.write_text(' '.join(map(str,k['r']))+'\n'+' '.join(map(str,k['S']))+'\n'+'\n'.join(' '.join(map(str,u)) for u in k['U'])+'\n')
    rows=[]
    for label,packet,key,expected in [('valid',p,k,True),('last_ciphertext_corrupt',copy.deepcopy(p),k,False),('wrong_distance_parity',copy.deepcopy(p),copy.deepcopy(k),False)]:
        if label=='last_ciphertext_corrupt':packet['known'][-1]['ct'][-1]=(packet['known'][-1]['ct'][-1]+1)%n
        if label=='wrong_distance_parity':
            x,y=[q for q in range(n) if q not in key['r']][:2]
            key['U'][0][x],key['U'][0][y]=key['U'][0][y],key['U'][0][x]
            assert all(key['U'][0][b]!=key['r'][0] for b in key['r'])
            assert distance([si[v] for v in key['U'][0]])%2==1
            for b in packet['known']:b['ct']=encrypt(key,b['pt'])
        inp=GEN/f'fixed_{i}_{label}.txt';inp.write_text(packet_text(packet))
        kp=GEN/f'fixed_{i}_{label}.key.txt';kp.write_text(' '.join(map(str,key['r']))+'\n'+' '.join(map(str,key['S']))+'\n'+'\n'.join(' '.join(map(str,u)) for u in key['U'])+'\n')
        op=GEN/f'fixed_{i}_{label}.out.json';run([str(GEN/'diagnostic'),str(inp),str(kp),str(op)],35)
        result=json.loads(op.read_text());assert not result['timed_out'] and result['accepted']==expected
        if expected:assert result['replay']
        rows.append(dict(control=label,expected_accepted=expected,observed=result))
    return dict(id=i,N=83,A=A,m=8,uniform=uniform,characters=1027,seed=0x187B170+i,gauge_equivalent=True,paired_sites=pairs,distances=distances,checks=rows)
def generic_tiny():
    # Broader arbitrary-S audit after sealing; does not regrade the pre-batch gate.
    rows=[]
    for n,A in ((5,2),(7,2),(9,1)):
        for corrupt in (0,1):
            label=f'tiny_n{n}_a{A}_m1_{corrupt}'
            text=(GEN/(label+'.txt')).read_text();lines=text.splitlines();head=lines[0].split();head[3]='0';lines[0]=' '.join(head)
            inp=GEN/(label+'.generic.txt');inp.write_text('\n'.join(lines)+'\n')
            bp=GEN/(label+'.generic.brute.txt');sp=GEN/(label+'.generic.solver.txt');op=GEN/(label+'.generic.out.json');br=GEN/(label+'.generic.brute.json')
            _,bs=run([str(GEN/'tiny_oracle'),str(inp),str(bp),str(br)],120)
            _,ss=run([str(GEN/'solver'),str(inp),str(op),str(GEN/(label+'.generic.progress.json')),str(sp)],182)
            o=json.loads(op.read_text());b=json.loads(br.read_text());expected=bp.read_text().splitlines();actual=sp.read_text().splitlines()
            assert o['status'] in ('ENUMERATED','UNSAT') and len(actual)==len(set(actual)) and set(expected)==set(actual) and len(actual)==b['consistent_keys']
            rows.append(dict(id=label,arbitrary_S=True,oracle=b,exact_set_equality=True,oracle_seconds=bs,propagator_seconds=ss))
    return rows
def audit():
    clock('before post-seal validation')
    protocol=json.loads((OUT/'DEVELOPMENT_PROTOCOL.json').read_text())
    seal=json.loads((OUT/'DEVELOPMENT_PROTOCOL_SEAL.json').read_text());assert seal['sha256']==sha((OUT/'DEVELOPMENT_PROTOCOL.json').read_bytes())
    for pin in protocol['code_pins']:assert pin['sha256']==sha((OUT/pin['path']).read_bytes())
    for pin in protocol['inputs']:
        b=(ROOT/pin['path']).read_bytes();assert len(b)==pin['bytes'] and sha(b)==pin['sha256']
    dev=json.loads((OUT/'DEVELOPMENT.json').read_text());assert dev['complete'] and len(dev['cases'])==4
    outputseals=[json.loads(x) for x in (OUT/'OUTPUT_SEALS.jsonl').read_text().splitlines()]
    assert len(outputseals)==4
    for row,pin in zip(dev['cases'],outputseals):
        b=(GEN/(row['id']+'.out.json')).read_bytes();o=json.loads(b)
        assert row['id']==pin['id'] and len(b)==pin['bytes'] and sha(b)==pin['sha256']
        assert {k:v for k,v in o.items() if k!='key'}==row['search']
        assert sum(o['depth_histogram_width25'].values())==o['nodes']
    assert not dev['pass_gate'] and dev['solved']==0
    clock('before full-size supplied-key validation')
    run(['clang++','-std=c++17','-O3','-DNDEBUG','-Wno-unqualified-std-cast-call',str(OUT/'diagnostic.cpp'),'-o',str(GEN/'diagnostic')],90)
    full=[full_control(i,A,uniform) for i,(A,uniform) in enumerate(((27,True),(30,True),(30,False)))]
    clock('checkpoint full-size supplied-key validation')
    clock('before broader arbitrary-S tiny validation')
    generic=generic_tiny()
    clock('checkpoint broader arbitrary-S tiny validation')
    save('VALIDATION.json',dict(status='PASS',post_seal=True,frozen_code_pins_match=True,protocol_seal_matches=True,packet_pins_match=True,output_seals_match=4,depth_histograms_match=True,full_size_controls=full,arbitrary_S_tiny_audit=generic,read_historical_evaluator_keys=False,gate_credit=0))
    names=['injection','element/card path','exact-m distance','single cycle','indexed inequality','nogood']
    branch=['readers','S','U','T'];stalls=[]
    for r in dev['cases']:
        s=r['search'];mode=max(s['depth_histogram_width25'],key=lambda k:s['depth_histogram_width25'][k]);lo=int(mode)
        stalls.append(dict(id=r['id'],language=r['language'],seconds=r['process_seconds'],nodes=s['nodes'],failed_nodes=s['failed_nodes'],max_depth=s['max_depth'],modal_depth_bin=[lo,lo+24],modal_depth_nodes=s['depth_histogram_width25'][mode],branches=dict(zip(branch,s['branches_by_class'][:4])),prunes=dict(zip(names,s['prunes_by_class'])),learned_nogoods=s['learned_nogoods'],nogood_literals=s['nogood_literals'],nogood_prunes=s['nogood_prunes'],best_key_singletons=s['best_key_singletons'],key_variables=sum(s['key_counts_R_S_U_T']),root_key_singletons=s['root_key_singletons_R_S_U_T']))
    save('SEARCH_STALL.json',dict(cases=stalls,total_nodes=sum(x['nodes'] for x in stalls),complete_key_leaves=0,diagnosis='Partial action/permutation search, not encoding construction. U-image branching dominates; exact-m distance rejects most branches in three cases and element/card-path propagation in the other. Full-prefix nogoods fill the two-million-literal budget and record zero clause prunes. No causal component ablation is claimed.'))
    compiler,_=run(['clang++','--version']);base,_=run(['git','rev-parse','HEAD'])
    save('ENVIRONMENT.json',dict(python=sys.version,python_executable=sys.executable,machine=platform.machine(),platform=platform.platform(),compiler=compiler,base_repository_commit=base.strip(),worker_processes=1,worker_threads=1,priority_attempt='nice -n 10',priority_result='setpriority: Operation not permitted; below-normal priority unconfirmed',packages_installed=0))
    save('PREIMPLEMENTATION_CLOCKS.json',dict(basis='UTC readings observed in tool receipts, transcribed during closeout; not retrospective clock queries',start_utc='2026-10-29T16:41:22Z',design_written_before_code_checkpoint='2026-10-29T16:44:37Z',initial_compilation_checkpoint='2026-10-29T16:47:03Z',final_code_tiny_gate_checkpoint='2026-10-29T16:49:55.399215Z',development_freeze_utc=protocol['frozen_utc']))
    clock('checkpoint post-seal validation complete')
def manifest():
    clock('before manifest and delivery')
    files=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():b=p.read_bytes();files.append(dict(path=str(p.relative_to(OUT)),bytes=len(b),sha256=sha(b)))
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),generated_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    d=json.loads((OUT/'DEVELOPMENT.json').read_text());t=json.loads((OUT/'TINY.json').read_text());s=json.loads((OUT/'SEARCH_STALL.json').read_text())
    save('SUMMARY.json',dict(task='step187 known-text deck propagator version2',tiny_prebatch='10/10 exact complete solution sets',tiny_legal_key_evaluations=sum(x['oracle']['legal_gauge_keys'] for x in t['cases']),development_solved=d['solved'],development_planned=4,per_case_cap_seconds=2700,total_development_nodes=s['total_nodes'],fresh_rung='NOT_RUN_DEVELOPMENT_GATE_FAILURE',fresh_attempted=0,fresh_planned=4,held_out_accuracy=None,fresh_nulls_attempted=0,fresh_nulls_planned=2,m16_scaling='NOT_RUN_STOP_ON_FAILURE',readable_text_recovered=False,owner_recovery_gate_credit=0,Eye_reads=0,Eye_hashes=0,Eye_fits=0,next_task='Test the same m8 propagator on the four development packets with S and readers supplied.'))
    clock('checkpoint manifests and summary ready for delivery')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='manifest':manifest()
    else:audit()
