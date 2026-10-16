#!/usr/bin/env python3
"""85: fresh graph-only gate, withheld prediction, one actual and four nulls."""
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
OUT=ROOT/'results/cubic_graph_study_20261016';GEN=OUT/'generated'
WT=Path('C:/Users/Vycto/.codex/worktrees/cubic-graph-predict/NoitaEyePuzzle')
BASE=ROOT/'scripts/cubic_graph_recovery.cpp';CPP=ROOT/'scripts/cubic_graph_predict.cpp'
NOTE=ROOT/'notes/CUBIC_GRAPH_PREDICTION_STUDY_20261016.md'
WIRE=ROOT/'data/derived/messages.json'
PACK=ROOT/'results/tier1_tablet_affine_20261016/generated/MODELS.json'
PIN_WIRE='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
PIN_PACK='d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86'
DEADLINE=datetime(2026,10,16,15,50,tzinfo=timezone.utc)
ALPHABETS=['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZ .']
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]

def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(obj):return (json.dumps(obj,ensure_ascii=True,indent=2)+'\n').encode()
def save(path,obj):
    assert not path.exists(),path;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(enc(obj))
def pin(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'SHA256':sha(raw)}
def allowed():return sorted(set(range(83))-{(x-pow(x,3,83))%83 for x in range(83)})
def edges(streams):return sorted({(a,b) for stream in streams for a,b in zip(stream,stream[1:])})
def split(streams):
    train=[];test=[]
    for u,v in edges(streams):
        (test if hashlib.sha256(b'cubic85edge/'+bytes([u,v])).digest()[0]%5==0 else train).append([u,v])
    return train,test
def export(cases,name):
    lines=[str(len(cases))]
    for case in cases:
        train=case['training'];lines.append(f"{case['id']} {len(train)}")
        lines.extend(f'{u} {v}' for u,v in train)
    raw=('\n'.join(lines)+'\n').encode('ascii')
    assert not (GEN/name).exists() and not (WT/'generated'/name).exists()
    (GEN/name).write_bytes(raw);(WT/'generated'/name).write_bytes(raw)
    return pin(GEN/name)
def frozen():
    receipt=json.loads((OUT/'FREEZE.json').read_bytes())
    for row in receipt['files']:assert sha(Path(row['path']).read_bytes())==row['SHA256'],row['path']
    return receipt
def predictions(r,test):
    if len(r)!=83:return {'status':'NO_COMPLETE_MAP','checked':0,'failures':[]}
    shifts=set(allowed());fail=[{'u':u,'v':v,'offset':(r[v]-pow(r[u],3,83))%83}
                              for u,v in test if (r[v]-pow(r[u],3,83))%83 not in shifts]
    return {'status':'PASS' if not fail else 'FAIL','checked':len(test),'failures':fail}
def meaning(r,streams,text,alphabet):
    table={};byaction={};source=streams[0]
    if not set(text)<=set(alphabet):return {'status':'SOURCE_OUTSIDE_INVENTORY'}
    for t,ch in enumerate(text[1:],1):
        b=(r[source[t]]-pow(r[source[t-1]],3,83))%83
        if ch in table and table[ch]!=b:return {'status':'SAME_LETTER_TWO_ACTIONS'}
        if b in byaction and byaction[b]!=ch:return {'status':'SAME_ACTION_TWO_LETTERS'}
        table[ch]=b;byaction[b]=ch
    support={(r[b]-pow(r[a],3,83))%83 for a,b in edges(streams)}
    if len(support)>len(alphabet):return {'status':'TOO_MANY_USED_ACTIONS','used':len(support)}
    initial=pow((r[source[0]]-table[text[0]])%83,55,83) if text[0] in table else None
    arrays=[];checks=full=0
    for stream in streams:
        first=None if initial is None else byaction.get((r[stream[0]]-pow(initial,3,83))%83)
        chars=[first]+[byaction.get((r[b]-pow(r[a],3,83))%83) for a,b in zip(stream,stream[1:])]
        for t,ch in enumerate(chars):
            if ch is None:continue
            previous=initial if t==0 else r[stream[t-1]]
            assert previous is not None and (pow(previous,3,83)+table[ch])%83==r[stream[t]];checks+=1
        if initial is not None and all(ch is not None for ch in chars):
            state=initial
            for label,ch in zip(stream,chars,strict=True):state=(pow(state,3,83)+table[ch])%83;assert state==r[label]
            full+=1
        arrays.append(chars)
    return {'status':'PARTIAL_MEANING_TABLE','table':table,'initial':initial,'known_meanings':len(table),
            'unused_letters':''.join(ch for ch in alphabet if ch not in table),'arrays':arrays,
            'conditional_known_event_checks':checks,'ordinary_full_message_reencryptions':full}
def spanrows(chars,mask):
    result=[];start=None
    for i in range(mask,len(chars)+1):
        ch=chars[i] if i<len(chars) else None
        if ch is not None and start is None:start=i
        if ch is None and start is not None:result.append({'start_c':start+1,'end_c':i,'text':''.join(chars[start:i])});start=None
    return result
def public_partial():
    shifts=allowed();r=list(range(83));table=dict(zip('ABCD',shifts));initial=2
    def code(text):
        state=initial;out=[]
        for ch in text:state=(pow(state,3,83)+table[ch])%83;out.append(state)
        return out
    a=meaning(r,[code('AABDCBA')],'AAB',ALPHABETS[0]);assert a['initial']==2
    assert a['arrays'][0]==['A','A','B',None,None,'B','A']
    b=meaning(r,[code('ABCDABC')],'ABC',ALPHABETS[0]);assert b['initial'] is None
    assert b['arrays'][0]==[None,'B','C',None,None,'B','C']
    return {'status':'PASS','partial_unknown_events_retained':True,'primer_unknown_retained':True,'known_state_resynchronization':True}
def prepare():
    assert not OUT.exists() and datetime.now(timezone.utc)<DEADLINE
    old=json.loads((ROOT/'results/cubic_graph_gate_20261016/FREEZE.json').read_bytes())
    oldbase=next(r for r in old['frozen_files'] if Path(r['path']).resolve()==BASE.resolve())
    assert sha(BASE.read_bytes())==oldbase['SHA256']
    assert {p.name for p in WT.iterdir()}=={'.git','AGENTS.md'}
    GEN.mkdir(parents=True)
    for p,name in [(Path(__file__),'EXECUTED_STUDY.py'),(CPP,'EXECUTED_WRAPPER.cpp'),(BASE,'FROZEN_BASE84.cpp'),(NOTE,'FROZEN_PROTOCOL.md')]:
        (GEN/name).write_bytes(p.read_bytes())
    compiler=shutil.which('clang++');assert compiler
    cmd=[compiler,'-O3','-std=c++17',str(CPP),'-o',str(GEN/'worker.exe')]
    subprocess.run(cmd,capture_output=True,text=True,check=True,timeout=60)
    run=subprocess.run([str(GEN/'worker.exe'),'--self-test'],capture_output=True,text=True,check=True,timeout=30)
    controls=[json.loads(line) for line in run.stdout.splitlines()];assert all(r['status']=='PASS' for r in controls)
    save(OUT/'PUBLIC_CONTROL.json',{'status':'PASS','timestamp':datetime.now(timezone.utc).isoformat(),
                                  'worker_controls':controls,'partial_controls':public_partial(),'compile_command':cmd,
                                  'compiler':subprocess.run([compiler,'--version'],capture_output=True,text=True,check=True).stdout,
                                  'base84_SHA256':oldbase['SHA256'],'fresh_recovery_credit':0,'Eye_payload_accesses':0})
    (WT/'.gitignore').write_text('generated/\n',encoding='ascii');(WT/'solver.cpp').write_bytes(CPP.read_bytes())
    (WT/'cubic_graph_recovery.cpp').write_bytes(BASE.read_bytes());(WT/'generated').mkdir()
    (WT/'generated/worker.exe').write_bytes((GEN/'worker.exe').read_bytes())
    paths=[Path(__file__),CPP,BASE,GEN/'EXECUTED_STUDY.py',GEN/'EXECUTED_WRAPPER.cpp',GEN/'FROZEN_BASE84.cpp',GEN/'FROZEN_PROTOCOL.md',GEN/'worker.exe',
           WT/'solver.cpp',WT/'cubic_graph_recovery.cpp',WT/'generated/worker.exe',OUT/'PUBLIC_CONTROL.json']
    save(OUT/'FREEZE.json',{'status':'FROZEN_BEFORE_FRESH_GATE','timestamp':datetime.now(timezone.utc).isoformat(),
                           'files':[pin(p) for p in paths],'nodes_per_case':250000,'seconds_per_case':120,
                           'gate_cases':4,'required_exact_keys_and_plaintexts_each':3,'actual_cases':1,'null_seeds':[85380,85381,85382,85383],
                           'physical_worker_input':'distinct training edge pairs only; no withheld/crib/fullmessages/answers'})
    print(json.dumps({'status':'FROZEN_BEFORE_FRESH_GATE','public_controls':'PASS','Eye_payload_accesses':0}))
def positives(seed):
    rng=random.Random(seed);cases=[];shifts=allowed()
    for i in range(4):
        alphabet=ALPHABETS[i%2];n=len(alphabet);r=list(range(83));rng.shuffle(r)
        assert len({(r[j+1]-r[j])%83 for j in range(82)})>1
        book=[r.index(x) for x in range(83)];table=rng.sample(shifts,n);initial=rng.randrange(83)
        pangram='THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG.'
        if n==27:pangram=pangram.replace('.','')
        cribtext=((pangram+' ')*4)[:98];crib=[alphabet.index(ch) for ch in cribtext]
        assert set(crib[1:])==set(range(n))
        plain=[[rng.randrange(n) for _ in range(length)] for length in LENGTHS];plain[0]=crib
        for j in range(1,9):plain[j][:15]=crib[:15]
        for j in (1,2):plain[j][:24]=crib[:24];plain[j][24]=rng.choice([p for p in range(n) if p!=crib[24]])
        plain[3][15]=rng.choice([p for p in range(n) if p!=crib[15]])
        for j in (7,8):plain[j][:20]=plain[6][:20];plain[j][20]=rng.choice([p for p in range(n) if p!=plain[6][20]])
        streams=[]
        for text in plain:
            state=initial;values=[]
            for p in text:state=(pow(state,3,83)+table[p])%83;values.append(book[state])
            assert all(a!=b for a,b in zip(values,values[1:]));streams.append(values)
        metadata=rng.sample([c for c in range(83) if c!=streams[0][0]],9)
        train,test=split(streams)
        cases.append({'id':f'H{i+1:02d}','alphabet':alphabet,'R':r,'actions':table,'initial':initial,'plaintext':plain,
                      'streams':streams,'metadata':metadata,'cribtext':cribtext,'training':train,'withheld':test})
    return cases
def summary(case):
    return {'id':case['id'],'training_edges':len(case['training']),
            'training_labels':len({c for pair in case['training'] for c in pair})}
def gate_generate():
    frozen();assert (DEADLINE-datetime.now(timezone.utc)).total_seconds()>1100
    assert not (GEN/'GATE_PRIVATE.json').exists()
    seed=secrets.randbits(256);cases=positives(seed)
    packet=export(cases,'GATE_TRAINING.txt');save(GEN/'GATE_PRIVATE.json',{'seed':seed,'cases':cases})
    save(OUT/'GATE_PACKET.json',{'status':'FRESH_NO_RESAMPLING','timestamp':datetime.now(timezone.utc).isoformat(),'packet':packet,
                              'cases':[summary(c) for c in cases],'Eye_payload_accesses':0})
    print(json.dumps({'status':'FRESH_GATE_EXPORTED','cases':[summary(c) for c in cases],'answers_disclosed':False}))
def seal(which):
    frozen();src=WT/'generated'/f'{which}_OUTPUT.json';rows=json.loads(src.read_bytes())
    expected=[f'H{i+1:02d}' for i in range(4)] if which=='GATE' else ['EYE','N0','N1','N2','N3']
    assert [r['id'] for r in rows]==expected
    dst=GEN/f'{which}_SEALED.json';assert not dst.exists();dst.write_bytes(src.read_bytes())
    save(OUT/f'{which}_SEAL.json',{'status':'ALL_OUTPUTS_SEALED_BEFORE_EVALUATION','timestamp':datetime.now(timezone.utc).isoformat(),
                                  'output':pin(dst),'summaries':[{k:r[k] for k in ['id','status','nodes','elapsed_seconds','training_edges']} for r in rows]})
    print(json.dumps({'status':which+'_SEALED','statuses':[r['status'] for r in rows]}))
def sealed(which):
    receipt=json.loads((OUT/f'{which}_SEAL.json').read_bytes());path=GEN/f'{which}_SEALED.json'
    assert sha(path.read_bytes())==receipt['output']['SHA256'];return json.loads(path.read_bytes())
def gate_evaluate():
    frozen();rows=sealed('GATE');truth=json.loads((GEN/'GATE_PRIVATE.json').read_bytes());results=[]
    for row,case in zip(rows,truth['cases'],strict=True):
        r=row['R'];pred=predictions(r,case['withheld']);model=meaning(r,case['streams'],case['cribtext'],case['alphabet']) if len(r)==83 and pred['status']=='PASS' else {}
        sign=None
        for s in (1,-1):
            if r==[s*x%83 for x in case['R']] and [model.get('table',{}).get(ch) for ch in case['alphabet']]==[s*b%83 for b in case['actions']] and model.get('initial')==s*case['initial']%83:sign=s
        expected=[[case['alphabet'][p] for p in text] for text in case['plaintext']]
        results.append({k:row[k] for k in ['id','status','nodes','elapsed_seconds','training_edges']}|{'prediction_status':pred['status'],
                        'withheld_edges_checked':pred['checked'],'exact_key_mod_sign':sign is not None,'sign':sign,'exact_allnine_plaintext':model.get('arrays')==expected})
    keys=sum(r['exact_key_mod_sign'] for r in results);texts=sum(r['exact_allnine_plaintext'] for r in results)
    save(OUT/'GATE_EVALUATION.json',{'status':'PASS_RECOVERY_GATE' if keys>=3 and texts>=3 else 'FAIL_STOP_BEFORE_ACTUAL',
                                   'timestamp':datetime.now(timezone.utc).isoformat(),'cases':results,'exact_keys':keys,'exact_plaintexts':texts,'required_each':3,
                                   'reproduction_seed_after_seal':truth['seed'],'Eye_payload_accesses':0,'SIGNAL':False})
    print((OUT/'GATE_EVALUATION.json').read_text())
def null_streams(seed):
    rng=random.Random(seed)
    def extend(prefix,length,avoidfirst=None):
        values=list(prefix)
        while len(values)<length:
            forbidden={values[-1]} if values else set()
            if len(values)==len(prefix) and avoidfirst is not None:forbidden.add(avoidfirst)
            values.append(rng.choice([c for c in range(83) if c not in forbidden]))
        return values
    streams=[extend([],98)]
    for i in range(1,9):
        if i in (1,2):prefix=streams[0][:24];avoid=streams[0][24]
        elif i in (7,8):prefix=streams[6][:20];avoid=streams[6][20]
        else:prefix=streams[0][:15];avoid=streams[0][15] if i==3 else None
        streams.append(extend(prefix,LENGTHS[i],avoid))
    assert all(all(a!=b for a,b in zip(s,s[1:])) for s in streams)
    return streams
def release():
    frozen();assert json.loads((OUT/'GATE_EVALUATION.json').read_bytes())['status']=='PASS_RECOVERY_GATE'
    assert (DEADLINE-datetime.now(timezone.utc)).total_seconds()>610
    raw=WIRE.read_bytes();assert sha(raw)==PIN_WIRE
    packet=json.loads(raw)['messages'];streams=[packet[n]['values'][1:] for n in NAMES];assert list(map(len,streams))==LENGTHS
    cases=[]
    for cid,data in [('EYE',streams)]+[(f'N{i}',null_streams(seed)) for i,seed in enumerate(range(85380,85384))]:
        train,test=split(data);cases.append({'id':cid,'streams':data,'training':train,'withheld':test})
    exported=export(cases,'STUDY_TRAINING.txt');save(GEN/'STUDY_EVALUATOR.json',{'cases':cases})
    save(OUT/'ACTUAL_RELEASE.json',{'status':'ONE_ACTUAL_FOUR_NULLS_RELEASED_AFTER_NEW_GATE_PASS','timestamp':datetime.now(timezone.utc).isoformat(),
                                  'wire_input':pin(WIRE),'packet':exported,'cases':[summary(c) for c in cases],
                                  'null_seeds':list(range(85380,85384)),'all_nine_previously_exposed':True,'fresh_message9_holdout_claim':False})
    print(json.dumps({'status':'STUDY_TRAINING_ONLY_EXPORTED','cases':[summary(c) for c in cases]}))
def study_evaluate():
    frozen();rows=sealed('STUDY');cases=json.loads((GEN/'STUDY_EVALUATOR.json').read_bytes())['cases']
    results=[];trials=[];reading=[];arrays=[];pack_input=None
    for row,case in zip(rows,cases,strict=True):
        r=row['R'];pred=predictions(r,case['withheld'])
        results.append({k:row[k] for k in ['id','status','nodes','elapsed_seconds','training_edges']}|{'withheld_prediction':pred})
        if case['id']!='EYE' or len(r)!=83 or pred['status']!='PASS':continue
        raw=PACK.read_bytes();assert sha(raw)==PIN_PACK;pack_input=pin(PACK);sources=json.loads(raw)
        for source in sources:
            for alphabet in ALPHABETS:
                model=meaning(r,case['streams'],source['text'],alphabet)
                trial={'source':source['id'],'alphabet':alphabet,'status':model['status']};trials.append(trial)
                if model['status']!='PARTIAL_MEANING_TABLE':continue
                trial.update({k:model[k] for k in ['known_meanings','unused_letters','initial','conditional_known_event_checks','ordinary_full_message_reencryptions']})
                for name,chars in zip(NAMES,model['arrays'],strict=True):
                    mask=98 if name=='east1' else 24 if name in ('west1','east2') else 15
                    spans=spanrows(chars,mask)
                    if spans:reading.append({'source':source['id'],'alphabet':alphabet,'message':name,'spans':spans})
                arrays.append({'source':source['id'],'alphabet':alphabet,'model':model})
    save(OUT/'PREDICTIONS.json',results);save(OUT/'SOURCE_TRIALS.json',trials);save(OUT/'READING_SPANS.json',reading)
    save(GEN/'ACTUAL_MEANING_ARRAYS.json',arrays)
    actual=results[0];status='CHECK_ACTUAL_READING' if reading else 'NO_READABLE_OUTPUT'
    if actual['status']=='EXHAUSTED_NO_EMBEDDING':status='EXACT_TRAINING_GRAPH_FAMILY_NEGATIVE'
    elif actual['status']!='FIRST_GRAPH_EMBEDDING':status='ACTUAL_RECOVERY_INCOMPLETE'
    elif actual['withheld_prediction']['status']!='PASS':status='ACTUAL_WITHHELD_PREDICTION_FAILED_UNKNOWN'
    save(OUT/'RESULT.json',{'status':status,'timestamp':datetime.now(timezone.utc).isoformat(),'actual_status':actual['status'],
                           'source_pack_input':pack_input,'source_trials':len(trials),'meaning_arrays':len(arrays),
                           'reading_items':len(reading),'reading_characters':sum(len(s['text']) for r in reading for s in r['spans']),
                           'nulls':len(results)-1,'SIGNAL':'PENDING_HUMAN_READING' if reading else False,'no_fresh_message9_claim':True})
    print((OUT/'RESULT.json').read_text())

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','gate-generate','gate-seal','gate-evaluate','release','study-seal','study-evaluate']);a=p.parse_args()
    {'prepare':prepare,'gate-generate':gate_generate,'gate-seal':lambda:seal('GATE'),'gate-evaluate':gate_evaluate,
     'release':release,'study-seal':lambda:seal('STUDY'),'study-evaluate':study_evaluate}[a.mode]()
