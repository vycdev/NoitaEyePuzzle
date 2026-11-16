#!/usr/bin/env python3
"""One-child synthetic feasibility pilot with exact replay and fixed controls."""
import os
import sys
sys.dont_write_bytecode=True
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[k]='1'
import collections
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import time
import unicodedata
import oc1342_model as model
from oc1342_sources import ROOT, OUT, CACHE, checkpoint

G=ROOT/'generated/oc1342'
PY='/Users/vycdev/eyeloop/venv/bin/python'
STAGE2_START=1794869321.0  # overridden by the frozen UTC protocol, never reset on resume

def dump(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')

def norm(s,space):
    s=unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
    return ' '.join(re.sub('[^a-z]+',' ',s).split()) if space else re.sub('[^a-z]','',s)

def call(tag,packet,cap):
    checkpoint('before_child',tag=tag,cap=cap)
    deadline=json.loads((OUT/'protocol.json').read_text())['stage2_deadline_epoch']
    if time.time()+cap+1>deadline:raise TimeoutError('Stage 2 sixty-minute budget cannot fit another full call')
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');log=G/'outputs'/(tag+'.log')
    packet=dict(packet,cap=cap)
    if ip.exists() and op.exists():
        assert json.loads(ip.read_text())==packet,('Resume input changed',tag)
        recorded=[json.loads(x) for x in (OUT/'calls.jsonl').read_text().splitlines()]
        row=next(r for r in recorded if r['tag']==tag)
        print(json.dumps(dict(resumed_immutable=True,tag=tag,status=row['status'])),flush=True)
        return json.loads(op.read_text()),row
    assert not ip.exists() and not op.exists(),tag
    dump(ip,packet);op.parent.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
    begin=time.monotonic();killed=False
    with log.open('w') as f:
        child=subprocess.Popen([PY,str(ROOT/'scripts/oc1342_model.py'),str(ip),str(op)],stdout=f,stderr=f,env=env)
        try:rc=child.wait(timeout=cap+.25)
        except subprocess.TimeoutExpired:
            killed=True;child.terminate()
            try:rc=child.wait(timeout=.25)
            except subprocess.TimeoutExpired:child.kill();rc=child.wait(timeout=2)
    seconds=time.monotonic()-begin
    if op.exists() and rc==0:result=json.loads(op.read_text())
    elif killed:result=dict(status='CAPPED',reason='parent wall deadline',seconds=seconds)
    else:raise RuntimeError((tag,rc,log.read_text()[-3000:]))
    row=dict(tag=tag,status=result['status'],wall_seconds=round(seconds,4),child_seconds=result.get('seconds'),build_seconds=result.get('build_seconds'),reaped=True,killed=killed,returncode=rc,witness_checked=result.get('witness_checked',False),reason=result.get('reason'))
    with (OUT/'calls.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    return result,row

def correctness():
    rows=[];rng=random.Random(13420001)
    for i in range(32):
        key=model.sample_key(4,2,13420100+i)
        pt=[[rng.randrange(2) for _ in range(6)],[rng.randrange(2) for _ in range(5)]]
        ct=model.encrypt(pt,key,4);assert ct==model.pull_encrypt(pt,key,4)
        crib=[row[:] for row in pt]
        for b in range(2):
            for t in range(i%3):crib[b][t]=None
        if i%4==1:crib[0][-2]=1-crib[0][-2]
        if i%4==2:ct[1][-1]=(ct[1][-1]+1)%4
        if i%4==3:ct=[[rng.randrange(4) for _ in row] for row in ct]
        p=dict(n=4,a=2,ciphertext=ct,crib=crib)
        want=model.brute(p);got,row=call('tiny_v2_%02d'%i,p,5)
        assert got['status']!='CAPPED' and (got['status']=='FEASIBLE')==want,(i,want,got)
        rows.append(row|dict(brute_feasible=want))
    physical=[]
    for i in range(100):
        a=26+i%2;key=model.sample_key(83,a,13421000+i)
        rng=random.Random(13422000+i);pt=[[rng.randrange(a) for _ in range(98+i%39)]]
        assert model.legal(key,83,a)
        assert model.encrypt(pt,key,83)==model.pull_encrypt(pt,key,83)
        physical.append(sum(map(len,pt)))
    dump(OUT/'correctness.json',dict(status='PASS',tiny=rows,physical_cases=100,physical_characters=sum(physical),scope='Tiny exhaustive feasibility, including latent prefixes and shared reset; two independent physical orientations; no owner recovery-gate credit'))
    checkpoint('correctness_complete',tiny_cases=len(rows),physical_cases=100)

def pilot():
    raw=(ROOT/'generated/os1341/candidates/seeker_comment_verbatim.txt').read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='f370ddaed1541f64d4c74f2d934b46091fb1d7acc3716375b94aee72d82467a4'
    books=json.loads((OUT/'control_books.json').read_text());allrows=[]
    letters={}
    for space in [False,True]:
        name='space' if space else 'letters';abc='abcdefghijklmnopqrstuvwxyz'+(' ' if space else '');a=len(abc)
        text=norm(raw.decode(),space);letters[name]=dict(length=len(text),sha256=hashlib.sha256(text.encode()).hexdigest())
        seq=[abc.index(c) for c in text]
        true_cases=[]
        for n,off in [(98,0),(136,0),(136,2),(136,5),(136,9),(136,20),(136,24)]:
            seed=13423000+(1000 if space else 0)+n+off
            key=model.sample_key(83,a,seed)
            pt=seq[-off:]+seq[:n-off] if off else seq[:n]
            ct=model.encrypt([pt],key,83);assert ct==model.pull_encrypt([pt],key,83)
            crib=[None]*off+seq[:n-off];p=dict(n=83,a=a,ciphertext=ct,crib=[crib])
            tag=f'{name}_single_true_{n}_o{off}'
            dump(G/'answers'/(tag+'.json'),dict(key=key,plaintext=[pt],seed=seed))
            got,row=call(tag+'_full_witness',dict(p,crib=[pt],fixed_key=key),10);assert got['status']=='FEASIBLE'
            got,row=call(tag,p,30);allrows.append(row|dict(mode='single',normalization=name,kind='true',offset=off,length=n))
            if n==136 and off==0:base=(ct,key)
        ct,key=base
        wrong=[('book'+str(i),[abc.index(c) for c in norm((ROOT/b['body_path']).read_text(),space)[:136]]) for i,b in enumerate(books)]
        shuffled=seq[:136];random.Random(13424000+space).shuffle(shuffled);wrong.append(('shuffled',shuffled))
        for label,w in wrong:
            got,row=call(f'{name}_single_wrong_{label}',dict(n=83,a=a,ciphertext=ct,crib=[w]),30)
            allrows.append(row|dict(mode='single',normalization=name,kind='wrong',control=label,offset=0,length=136))
        for off in [2,5,9,20,24]:
            got,row=call(f'{name}_single_wrong_offset{off}',dict(n=83,a=a,ciphertext=ct,crib=[[None]*off+seq[:136-off]]),30)
            allrows.append(row|dict(mode='single',normalization=name,kind='wrong',control='offset',offset=off,length=136))
    dump(OUT/'normalizations.json',letters)
    dump(OUT/'single.json',allrows)
    checkpoint('single_complete',rows=len(allrows))
    def rate(mode):
        rr=[r for r in allrows if r['mode']==mode]
        true=[r for r in rr if r['kind']=='true'];wrong=[r for r in rr if r['kind']=='wrong']
        tf=sum(r['status']=='FEASIBLE' for r in true);wr=sum(r['status']=='REJECTED' for r in wrong)
        return dict(true_feasible=tf,true_total=len(true),wrong_rejected=wr,wrong_total=len(wrong),GO=tf==len(true) and wr>=.9*len(wrong),statuses=dict(collections.Counter(r['status'] for r in rr)))
    single=rate('single')
    if not single['GO']:
        for space in [False,True]:
            name='space' if space else 'letters';abc='abcdefghijklmnopqrstuvwxyz'+(' ' if space else '');a=len(abc)
            seq=[abc.index(c) for c in norm(raw.decode(),space)]
            def split(s):return [s[:136],s[:5]+s[136:248]]
            pt=split(seq);assert list(map(len,pt))==[136,117]
            key=model.sample_key(83,a,13425000+space);ct=model.encrypt(pt,key,83);assert ct==model.pull_encrypt(pt,key,83)
            p=dict(n=83,a=a,ciphertext=ct,crib=pt);tag=name+'_pair_true'
            dump(G/'answers'/(tag+'.json'),dict(key=key,plaintext=pt))
            got,row=call(tag+'_full_witness',dict(p,fixed_key=key),10);assert got['status']=='FEASIBLE'
            got,row=call(tag,p,30);allrows.append(row|dict(mode='pair',normalization=name,kind='true',offset=0))
            wrong=[('book'+str(i),[abc.index(c) for c in norm((ROOT/b['body_path']).read_text(),space)[:248]]) for i,b in enumerate(books)]
            sh=seq[:248];random.Random(13426000+space).shuffle(sh);wrong.extend([('shuffled',sh),('offset',seq[1:249] if len(seq)>248 else seq[1:]+seq[:1])])
            for label,w in wrong:
                got,row=call(f'{name}_pair_wrong_{label}',dict(n=83,a=a,ciphertext=ct,crib=split(w)),30)
                allrows.append(row|dict(mode='pair',normalization=name,kind='wrong',control=label,offset=0))
        checkpoint('pair_complete',rows=sum(r['mode']=='pair' for r in allrows))
    dump(OUT/'pilot.json',dict(single=rate('single'),pair=rate('pair'),rows=allrows,Eye_cells=0))
    checkpoint('stage2_complete',single=rate('single'),pair=rate('pair'))

if __name__=='__main__':
    {'correctness':correctness,'pilot':pilot}[sys.argv[1]]()
