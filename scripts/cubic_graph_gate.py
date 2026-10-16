#!/usr/bin/env python3
"""84 evaluator-separated fresh graph-recovery gate; never reads Eye data."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import random
import secrets
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/cubic_graph_gate_20261016'
GEN=OUT/'generated'
WT=Path('C:/Users/Vycto/.codex/worktrees/cubic-graph-gate/NoitaEyePuzzle')
SOLVER=ROOT/'scripts/cubic_graph_recovery.cpp'
NOTE=ROOT/'notes/CUBIC_GRAPH_RECOVERY_GATE_20261016.md'
DEADLINE=datetime(2026,10,16,15,35,tzinfo=timezone.utc)
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ .']
LENGTHS=[98,102,117,101,136,123,118,119,113]

def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return (json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode()
def save(path,value):
    assert not path.exists(),path;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(encoded(value))
def pin(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'SHA256':sha(raw)}
def check_frozen():
    freeze=json.loads((OUT/'FREEZE.json').read_bytes())
    for r in freeze['frozen_files']:
        assert sha(Path(r['path']).read_bytes())==r['SHA256'],r['path']
    return freeze
def prepare():
    assert datetime.now(timezone.utc)<DEADLINE and not OUT.exists()
    GEN.mkdir(parents=True)
    assert {p.name for p in WT.iterdir()}=={'.git','AGENTS.md'},'solver checkout must be sparse/input-free'
    for path,name in [(Path(__file__),'EXECUTED_GATE.py'),(SOLVER,'EXECUTED_SOLVER.cpp'),(NOTE,'FROZEN_PROTOCOL.md')]:
        (GEN/name).write_bytes(path.read_bytes())
    compiler=shutil.which('clang++');assert compiler
    version=subprocess.run([compiler,'--version'],capture_output=True,text=True,check=True).stdout
    cmd=[compiler,'-O3','-std=c++17',str(SOLVER),'-o',str(GEN/'solver.exe')]
    subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=60)
    public=subprocess.run([str(GEN/'solver.exe'),'--self-test'],capture_output=True,text=True,check=True,timeout=30)
    control=json.loads(public.stdout);assert control['status']=='PASS'
    save(OUT/'PUBLIC_CONTROL.json',{'timestamp':datetime.now(timezone.utc).isoformat(),'result':control,'compiler':version,'compile_command':cmd,'Eye_payload_accesses':0})
    (WT/'.gitignore').write_text('generated/\n',encoding='ascii')
    (WT/'solver.cpp').write_bytes(SOLVER.read_bytes());(WT/'generated').mkdir()
    (WT/'generated/solver.exe').write_bytes((GEN/'solver.exe').read_bytes())
    files=[Path(__file__),SOLVER,GEN/'EXECUTED_GATE.py',GEN/'EXECUTED_SOLVER.cpp',GEN/'FROZEN_PROTOCOL.md',
           GEN/'solver.exe',WT/'solver.cpp',WT/'generated/solver.exe',OUT/'PUBLIC_CONTROL.json']
    # Protocol snapshot, rather than later interpretation addenda, is authoritative.
    save(OUT/'FREEZE.json',{'status':'FROZEN_BEFORE_PACKET','timestamp':datetime.now(timezone.utc).isoformat(),
                           'frozen_files':[pin(p) for p in files],'solver_worktree':str(WT),
                           'nodes_per_case':250000,'seconds_per_case':120,'cases':4,'required_exact':3,
                           'equivalence':'simultaneous global sign onR/actions/initial; exact plaintext separately',
                           'physical_separation':'sparse checkout; solver input/source/binary only, evaluator outside; shared account/Git, not OS isolation',
                           'Eye_payload_accesses':0})
    print(json.dumps({'status':'FROZEN_BEFORE_PACKET','public_control':'PASS','solver_worktree':str(WT),'packet_exists':False}))
def generate():
    freeze=check_frozen();assert (DEADLINE-datetime.now(timezone.utc)).total_seconds()>500
    assert not (GEN/'EVALUATOR_PRIVATE.json').exists() and not (GEN/'INPUT_PACKET.txt').exists()
    assert {p.name for p in WT.iterdir()}=={'.git','AGENTS.md','.gitignore','solver.cpp','generated'}
    assert {p.name for p in (WT/'generated').iterdir()}=={'solver.exe'}
    seed=secrets.randbits(256);rng=random.Random(seed)
    shifts=sorted(set(range(83))-{(x-pow(x,3,83))%83 for x in range(83)});assert len(shifts)==28
    answers=[];lines=['4'];summaries=[]
    for index in range(4):
        alphabet=ALPHABETS[index%2];n=len(alphabet);cid=f'G{index+1:02d}'
        r=list(range(83));rng.shuffle(r);assert len({(r[i+1]-r[i])%83 for i in range(82)})>1
        book=[r.index(x) for x in range(83)];table=rng.sample(shifts,n);initial=rng.randrange(83)
        pangram='THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG.'
        if n==27:pangram=pangram.replace('.','')
        cribtext=((pangram+' ')*4)[:98];crib=[alphabet.index(ch) for ch in cribtext]
        assert set(crib)==set(range(n)) and set(crib[1:])==set(range(n))
        plain=[[rng.randrange(n) for _ in range(length)] for length in LENGTHS];plain[0]=crib
        for i in range(1,9):plain[i][:15]=crib[:15]
        for i in (1,2):plain[i][:24]=crib[:24];plain[i][24]=rng.choice([p for p in range(n) if p!=crib[24]])
        plain[3][15]=rng.choice([p for p in range(n) if p!=crib[15]])
        for i in (7,8):plain[i][:20]=plain[6][:20];plain[i][20]=rng.choice([p for p in range(n) if p!=plain[6][20]])
        streams=[]
        for text in plain:
            state=initial;cipher=[]
            for p in text:state=(pow(state,3,83)+table[p])%83;cipher.append(book[state])
            assert all(a!=b for a,b in zip(cipher,cipher[1:]));streams.append(cipher)
        assert len({stream[0] for stream in streams})==1
        metadata=rng.sample([c for c in range(83) if c!=streams[0][0]],9)
        lines.append(f'{cid} {n} 98 9');lines.append(' '.join(map(str,crib)))
        for meta,cipher in zip(metadata,streams,strict=True):lines.append(' '.join(map(str,[len(cipher),meta]+cipher)))
        answers.append({'id':cid,'alphabet':alphabet,'R':r,'actions':table,'initial':initial,'plaintext':plain})
        labels={c for s in streams for c in s};edges={(a,b) for s in streams for a,b in zip(s,s[1:])}
        summaries.append({'id':cid,'alphabet_size':n,'text_events':sum(LENGTHS),'labels_observed':len(labels),'distinct_edges':len(edges)})
    raw=('\n'.join(lines)+'\n').encode('ascii')
    (GEN/'INPUT_PACKET.txt').write_bytes(raw);(WT/'generated/INPUT_PACKET.txt').write_bytes(raw)
    save(GEN/'EVALUATOR_PRIVATE.json',{'seed':seed,'cases':answers})
    save(OUT/'PACKET_RECEIPT.json',{'status':'FRESH_PACKET_EXPORTED_NO_RESAMPLING','timestamp':datetime.now(timezone.utc).isoformat(),
                                  'input_packet_SHA256':sha(raw),'input_packet_bytes':len(raw),'cases':summaries,
                                  'freeze_SHA256':sha((OUT/'FREEZE.json').read_bytes()),'Eye_payload_accesses':0})
    print(json.dumps({'status':'FRESH_PACKET_EXPORTED','cases':summaries,'seed_or_answers_disclosed':False}))
def seal():
    check_frozen();path=WT/'generated/OUTPUT.json'
    outputs=json.loads(path.read_bytes());assert [r['id'] for r in outputs]==['G01','G02','G03','G04']
    assert not (GEN/'SEALED_OUTPUT.json').exists();(GEN/'SEALED_OUTPUT.json').write_bytes(path.read_bytes())
    save(OUT/'OUTPUT_SEAL.json',{'status':'ALL_FOUR_OUTPUTS_SEALED_BEFORE_EVALUATION','timestamp':datetime.now(timezone.utc).isoformat(),
                               'output':pin(GEN/'SEALED_OUTPUT.json'),'input_packet':pin(GEN/'INPUT_PACKET.txt'),
                               'summaries':[{k:r[k] for k in ['id','status','nodes','elapsed_seconds','distinct_edges']} for r in outputs]})
    print(json.dumps({'status':'ALL_FOUR_SEALED','states':[r['status'] for r in outputs]}))
def evaluate():
    check_frozen();seal=json.loads((OUT/'OUTPUT_SEAL.json').read_bytes())
    assert sha((GEN/'SEALED_OUTPUT.json').read_bytes())==seal['output']['SHA256']
    outputs=json.loads((GEN/'SEALED_OUTPUT.json').read_bytes())
    truth=json.loads((GEN/'EVALUATOR_PRIVATE.json').read_bytes()) # First evaluator answer access after seal.
    rows=[]
    for proposed,answer in zip(outputs,truth['cases'],strict=True):
        assert proposed['id']==answer['id'];sign=None
        for s in (1,-1):
            if proposed['R']==[s*x%83 for x in answer['R']] and proposed['actions']==[s*b%83 for b in answer['actions']] and proposed['initial']==s*answer['initial']%83:sign=s
        plain=proposed['plaintext']==answer['plaintext'];key=sign is not None
        rows.append({k:proposed[k] for k in ['id','status','nodes','elapsed_seconds','distinct_edges']}|{'exact_key_mod_sign':key,'sign':sign,'exact_allnine_plaintext':plain})
    keys=sum(r['exact_key_mod_sign'] for r in rows);texts=sum(r['exact_allnine_plaintext'] for r in rows)
    save(OUT/'EVALUATION.json',{'status':'PASS_RECOVERY_GATE' if keys>=3 and texts>=3 else 'FAIL_STOP_FITTER',
                               'timestamp':datetime.now(timezone.utc).isoformat(),'cases':rows,'exact_keys':keys,'exact_plaintexts':texts,'required_each':3,
                               'reproduction_seed_after_seal':truth['seed'],'source_changed_after_freeze':False,
                               'Eye_payload_accesses':0,'actual_campaign_authorized':False,'SIGNAL':False})
    print((OUT/'EVALUATION.json').read_text())

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','generate','seal','evaluate']);a=p.parse_args()
    {'prepare':prepare,'generate':generate,'seal':seal,'evaluate':evaluate}[a.mode]()
