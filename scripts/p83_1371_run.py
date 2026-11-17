"""PREFIX83: timed synthetic practice-puzzle refill and unchanged annealer.
Regenerate: python -B scripts/p83_1371_run.py stage0|stage1|stage2|audit
Only the explicitly open DECK83 development packets are consumed.
"""
import os
import sys
sys.dont_write_bytecode = True
for _name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_name] = '1'
import datetime as dt
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import shutil
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/p83_1371'
R = ROOT/'results/prefix83_1371_20261117'
D = ROOT/'generated/d83_1366'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def read(p): return json.loads(Path(p).read_text())
def write(p, x): Path(p).write_text(json.dumps(x, indent=2, sort_keys=True, allow_nan=False)+'\n')
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def awake(): return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def pin(p):
    p=Path(p); z=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(z), sha256=hashlib.sha256(z).hexdigest())
def event(name, **x):
    with (R/(name+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def clock(stage, launch=False):
    e=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free
    event('CLOCK',stage=stage,awake_seconds=e,free_bytes=free)
    assert e<14400, 'FOUR_HOUR_LIMIT'
    if launch: assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return e
def checkpoint(stage, **x):
    write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
def wave(jobs):
    """At most two one-thread children; each deadline is separately enforced."""
    assert 1<=len(jobs)<=2
    live=[];results=[]
    try:
        for tag,args,cap in jobs:
            clock('launch_'+tag,True);beg=awake();fd=(G/'tmp'/(tag+'.log')).open('w')
            child=subprocess.Popen(list(map(str,args)),cwd=ROOT,stdout=fd,stderr=subprocess.STDOUT)
            live.append((tag,child,fd,beg,cap))
            event('CHILDREN',event='launch',tag=tag,pid=child.pid,cap=cap,args=list(map(str,args)))
        for tag,ch,fd,beg,cap in live:
            expired=False
            try: ch.wait(timeout=max(.01,cap-(awake()-beg)))
            except subprocess.TimeoutExpired: expired=True;ch.kill();ch.wait()
            fd.close();z=dict(tag=tag,seconds=awake()-beg,returncode=ch.returncode,timed_out=expired)
            event('CHILDREN',event='reap',pid=ch.pid,**z);results.append(z)
            assert ch.returncode==0,(z,(G/'tmp'/(tag+'.log')).read_text()[-3000:])
    finally:
        for tag,ch,fd,beg,cap in live:
            if ch.poll() is None:ch.kill();ch.wait();event('CHILDREN',event='cleanup_reap',tag=tag,pid=ch.pid)
            if not fd.closed:fd.close()
    clock('wave_finished');return results
def timed(args,tag,cap):return wave([(tag,args,cap)])[0]
def readers(n,a):return [3*x if n==83 else n*x//a for x in range(a)]
def legal(k,n,a):
    ix=list(range(n));rs=readers(n,a)
    if sorted(k['q'])!=ix or len(k['T'])!=a:return False
    for x,row in enumerate(k['T']):
        if sorted(row)!=ix or (x==0 and row!=ix):return False
        supp=sum(v!=r for r,v in enumerate(row))
        if supp not in (0,3,4):return False
        if supp==4 and any(row[row[r]]!=r for r in ix):return False
        if any((row[r]+1)%n==rs[x] for r in rs):return False
    return True
def encrypt(text,k,n,a):
    rs=readers(n,a);out=[]
    for body in text:
        d=k['q'][:];z=[]
        for x in body:
            z.append(d[rs[x]]);d=[d[(v+1)%n] for v in k['T'][x]]
        out.append(z)
    return out
def decode(ct,k,n,a,forced=None):
    lookup={r:x for x,r in enumerate(readers(n,a))};out=[];depth=0;perbody=[]
    for b,body in enumerate(ct):
        d=k['q'][:];z=[];alive=True;pd=0
        for t,g in enumerate(body):
            x=lookup.get(d.index(g));given=forced[b][t] if forced else None
            if alive and (x is None or (given is not None and x!=given)):alive=False
            if alive and given is not None:depth+=1;pd+=1
            if x is None:return None,depth,perbody+[pd]
            z.append(x);d=[d[(v+1)%n] for v in k['T'][x]]
        out.append(z);perbody.append(pd)
    return out,depth,perbody
def prefix_depth(p,k):
    # Each body stops at its first physical miss or wrong known letter.
    rs=p['readers'];look={r:x for x,r in enumerate(rs)};counts=[]
    for ct,cr in zip(p['ciphertext'],p['crib']):
        d=k['q'][:];z=0
        for g,want in zip(ct,cr):
            if want is None:break
            x=look.get(d.index(g))
            if x!=want:break
            z+=1;d=[d[(v+1)%p['n']] for v in k['T'][x]]
        counts.append(z)
    # Separate coordinate-only checks: permit any consistent shared naming.
    # Counts depend on scheduling, so retain body order and round-robin order.
    names={};where={};explained=0;conflict=None
    for b,(ct,cr) in enumerate(zip(p['ciphertext'],p['crib'])):
        d=list(range(p['n']))
        for t,(g,x) in enumerate(zip(ct,cr)):
            if x is None:break
            slot=d[rs[x]]
            if (slot in names and names[slot]!=g) or (g in where and where[g]!=slot):
                conflict=dict(body=b,position=t,slot=slot,glyph=g);break
            names[slot]=g;where[g]=slot;explained+=1
            d=[d[(v+1)%p['n']] for v in k['T'][x]]
        if conflict is not None:break
    body_explained,body_conflict=explained,conflict
    names={};where={};explained=0;conflict=None;decks=[list(range(p['n'])) for _ in p['ciphertext']]
    for t in range(max(map(len,p['crib']))):
        for b,(ct,cr) in enumerate(zip(p['ciphertext'],p['crib'])):
            if t>=len(cr) or cr[t] is None:continue
            g,x=ct[t],cr[t];slot=decks[b][rs[x]]
            if (slot in names and names[slot]!=g) or (g in where and where[g]!=slot):
                conflict=dict(body=b,position=t,slot=slot,glyph=g);break
            names[slot]=g;where[g]=slot;explained+=1
            decks[b]=[decks[b][(v+1)%p['n']] for v in k['T'][x]]
        if conflict is not None:break
    return dict(prefix_depth=sum(counts),per_body_prefix_depth=counts,naming_consistency_depth=explained,naming_conflict=conflict,body_order_naming_consistency_depth=body_explained,body_order_naming_conflict=body_conflict)
def prefix(p):
    trie={};states=1;edges=[];obs=[]
    for ct,cr in zip(p['ciphertext'],p['crib']):
        s=0
        for g,x in zip(ct,cr):
            if x is None:break
            obs.append((s,p['readers'][x],g))
            if (s,x) not in trie:
                trie[s,x]=states;edges.append((s,states,x));states+=1
            s=trie[s,x]
    return states,edges,obs
def serialize(p,tag,cap,key=None,seed=137100,allkeys=False):
    n=p['n'];a=p['a'];states,edges,obs=prefix(p)
    k=key or dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
    lines=[' '.join(map(str,[n,a,4,cap,0,seed,0])),' '.join(map(str,k['q']))]
    lines+=[' '.join(map(str,row)) for row in k['T']]
    lines += [f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,z)) for z in edges+obs]+['0',str(len(p['ciphertext']))]
    for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    lines += [str(D/f'lm_{p["language"]}.bin'),str(int(allkeys))]
    ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip
def refilljob(p,tag,cap,key=None,seed=137100,binary=None):
    ip=serialize(p,tag,cap,key,seed);op=G/'outputs'/(tag+'.json')
    assert not op.exists()
    return tag,[binary or G/'refill',ip,op,'keys'],cap+10
def randomkey(n,a,seed):
    rr=random.Random(seed);q=list(range(n));rr.shuffle(q);T=[];rs=readers(n,a)
    for x in range(a):
        while True:
            row=list(range(n))
            if x:
                for _ in range(2):u,v=rr.sample(range(n),2);row[u],row[v]=row[v],row[u]
            if all((row[r]+1)%n!=rs[x] for r in rs):break
        T.append(row)
    return dict(q=q,T=T)
def native_input(p,path):
    lines=[' '.join(map(str,[p['n'],p['a'],len(p['ciphertext'])])),' '.join(map(str,p['readers']))]
    for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    Path(path).write_text('\n'.join(lines)+'\n')
def parse_native(path):
    vals=iter(Path(path).read_text().split());assert next(vals)=='TQ1283';assert next(vals)=='1'
    n,a,m=[int(next(vals)) for _ in range(3)];z=[float(next(vals)) for _ in range(9)]
    k=dict(q=[int(next(vals)) for _ in range(n)],T=[[int(next(vals)) for _ in range(n)] for _ in range(a)])
    text=[[int(next(vals)) for _ in range(int(next(vals)))] for _ in range(m)]
    return dict(key=k,plaintext=text,native_seconds=z[0],selected_seconds=z[1],proposals=int(z[2]),objective=z[5],lm=z[6],reader_hits=int(z[7]),crib_hits=int(z[8]))
_LMS={}
def assess(p,k,text,answer=None):
    import numpy as np
    if p['language'] not in _LMS:_LMS[p['language']]=np.fromfile(D/f'lm_{p["language"]}.bin',dtype=np.float64)
    lm=_LMS[p['language']];suffix=0;full=0;unknown=0
    for body,cr in zip(text,p['crib']):
        for t,x in enumerate(body):
            order=min(t+1,4);off=sum(27**j for j in range(1,order));ix=0
            for v in body[max(0,t-3):t+1]:ix=27*ix+v
            v=float(lm[off+ix]);full+=v
            if cr[t] is None:suffix+=v;unknown+=1
    ok=legal(k,p['n'],p['a']);re=ok and encrypt(text,k,p['n'],p['a'])==p['ciphertext']
    cribs=all(x is None or x==y for cr,row in zip(p['crib'],text) for x,y in zip(cr,row))
    exacttext,_,_=decode(p['ciphertext'],k,p['n'],p['a']) if re else (None,0,[])
    cert=bool(ok and re and cribs and exacttext==text)
    z=dict(legal=ok,exact_reencrypt=re,known_match=cribs,certified=cert,suffix_mean=suffix/max(1,unknown),full_lm=full,unknown_characters=unknown,accepted=bool(cert and suffix/max(1,unknown)>=-2.46),**prefix_depth(p,k))
    if answer:
        assert legal(answer['key'],p['n'],p['a']) and encrypt(answer['plaintext'],answer['key'],p['n'],p['a'])==p['ciphertext']
        correct=sum(x==y for row,ar in zip(text,answer['plaintext']) for x,y in zip(row,ar))
        ur=sum(cr is None and x==y for row,ar,cv in zip(text,answer['plaintext'],p['crib']) for x,y,cr in zip(row,ar,cv))
        z.update(correct=correct,total=sum(map(len,text)),accuracy=correct/sum(map(len,text)),unknown_correct=ur,equivalence_certified=cert)
    return z
def verify_refill(tag,plant,answer=True):
    p=read(D/'inputs'/(plant+'.json'));ans=read(D/'answers'/(p['language']+'.json')) if answer else None
    op=G/'outputs'/(tag+'.json');raw=read(op);stream=Path(str(op)+'.texts.jsonl');rows=[];seen=set()
    if stream.exists():
        for line in stream.open():
            row=json.loads(line);k=row['witness'];v=assess(p,dict(q=k['q'],T=k['T']),k['plaintext'],ans)
            assert v['certified'] and abs(k['lm']-v['full_lm'])<1e-7
            finger=hashlib.sha256(json.dumps(k['plaintext']).encode()).hexdigest();assert finger not in seen;seen.add(finger)
            rows.append(dict(rank=row['rank'],seconds=row['seconds'],text_sha256=finger,**v))
    assert len(rows)==raw['distinct_texts']
    write(G/'outputs'/(tag+'_CERTIFICATES.json'),rows)
    accepted=[x for x in rows if x['accepted']];finished=raw['status'] in ('ALL','UNSAT')
    selected=rows[0] if finished and len(rows)==1 else accepted[0] if len(accepted)==1 else None
    z={k:raw[k] for k in ('status','elapsed_seconds','root_complete','root_consistent','root_seconds','nodes','failures','prefix_completions','certified_completions','distinct_texts','deepest_emissions','deepest_fixed_cells','deepest_fixed_rows','deepest_fixed_names')}
    z.update(tag=tag,plant=plant,enumeration_finished=finished,rule_pass_texts=len(accepted),decoder_accepted=selected is not None,selected=selected,best_correct=max((r.get('correct',0) for r in rows),default=None),worst_correct=min((r.get('correct',0) for r in rows),default=None),output=pin(op),certificates=pin(G/'outputs'/(tag+'_CERTIFICATES.json')))
    event('CALLS',**z);print(json.dumps(z),flush=True);return z
def verifyone():
    tag,plant=sys.argv[2:4]
    write(R/(tag+'_VERIFIED.json'),verify_refill(tag,plant,plant!='null75'))
def endpoint():
    tag,plant=sys.argv[2:4];o=parse_native(G/'outputs'/(tag+'.native'))
    write(G/'outputs'/(tag+'.json'),o)
    p=read(D/'inputs'/(plant+'.json'));ans=None if plant=='null75' else read(D/'answers'/(p['language']+'.json'))
    z=dict(tag=tag,plant=plant,**assess(p,o['key'],o['plaintext'],ans),native_seconds=o['native_seconds'],proposals=o['proposals'],output=pin(G/'outputs'/(tag+'.native')))
    write(R/(tag+'_VERIFIED.json'),z)
def replay0():
    textsets=[]
    for variant in ('old','new'):
        op=G/'outputs'/('toy_'+variant+'.json');data=read(op);assert data['status']=='ALL'
        textsets.append({tuple(map(tuple,json.loads(line)['witness']['plaintext'])) for line in Path(str(op)+'.texts.jsonl').open()})
    assert textsets[0]==textsets[1] and len(textsets[0])==2
    p83=read(D/'inputs/en75.json');ans=read(D/'answers/en.json')
    for n in (29,83):
        key=ans['key'] if n==83 else randomkey(29,27,13710029)
        op=read(G/'outputs'/f'oracle{n}.json');w=op['certified_best'];k=dict(q=w['q'],T=w['T'])
        assert op['status']=='ALL' and op['distinct_texts']==1 and legal(k,n,27)
        assert w['plaintext']==ans['plaintext'] and encrypt(w['plaintext'],k,n,27)==encrypt(ans['plaintext'],key,n,27)
        wrong=read(G/'outputs'/f'oracle{n}_wrong.json');assert wrong['status']=='UNSAT' and wrong['certified_completions']==0
    for lang in ('en','fi'):
        p=read(D/'inputs'/(lang+'75.json'));a=read(D/'answers'/(lang+'.json'))
        assert legal(a['key'],83,27) and encrypt(a['plaintext'],a['key'],83,27)==p['ciphertext']
        text,_,_=decode(p['ciphertext'],a['key'],83,27);assert text==a['plaintext']
    controls=[]
    for plant in ('en75','fi75','null75'):
        for rep in (1,2):
            p=read(D/'inputs'/(plant+'.json'));o=read(D/'outputs'/f'{plant}_r{rep}.json');ans=None if plant=='null75' else read(D/'answers'/(p['language']+'.json'))
            parsed=parse_native(D/'outputs'/f'{plant}_r{rep}.native_output')
            assert parsed['key']==o['key'] and parsed['plaintext']==o['plaintext'] and abs(parsed['lm']-o['lm'])<1e-7
            grade=assess(p,o['key'],o['plaintext'],ans);assert abs(grade['full_lm']-o['lm'])<1e-7
            controls.append(dict(tag=f'{plant}_r{rep}',**grade))
    write(R/'ORIGINAL_START_CONTROLS.json',controls)
    write(R/'TIMED_CORRECTNESS_REPLAY.json',dict(status='PASS',toy_distinct_texts=2,oracles=[29,83],wrong_prefixes_rejected=2,roundtrip_characters=2054))
def certify0():
    timed([sys.executable,'-B',__file__,'replay0'],'timed_correctness_replay',120)
def startcontrols():
    rows=[]
    for plant in ('en75','fi75','null75'):
        p=read(D/'inputs'/(plant+'.json'))
        for rep in (1,2):
            path=D/'outputs'/f'{plant}_r{rep}.warm';v=list(map(int,path.read_text().split()));n=p['n']
            k=dict(q=v[:n],T=[v[n+x*n:n+(x+1)*n] for x in range(p['a'])]);assert legal(k,n,p['a'])
            rows.append(dict(tag=f'{plant}_r{rep}',**prefix_depth(p,k),input=pin(path)))
    write(R/'ORIGINAL_WARM_CONTROLS.json',rows)
def stage0():
    beg=clock('stage0_start');f=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json');assert f['threshold']==-2.46
    pins=[pin(ROOT/'results/portfolio_1360_20261117/FREEZE.json')]
    for name in ('en75','fi75','null75'):pins.append(pin(D/'inputs'/(name+'.json')))
    for lang in ('en','fi'):
        pins += [pin(D/'answers'/(lang+'.json')),pin(D/f'lm_{lang}.bin')]
        expected=next(z for z in f['pins'] if z['path']==f'generated/pf1360/lm_{lang}.bin');assert pins[-1]['sha256']==expected['sha256']
    for src,dst in (('fb1367_refill.cpp','original_refill'),('p83_1371_refill.cpp','refill')):
        timed(['clang++','-O3','-std=c++17',ROOT/'scripts'/src,'-o',G/dst],'build_'+dst,120);pins += [pin(ROOT/'scripts'/src),pin(G/dst)]
    pins += [pin(ROOT/'scripts/tt1298_search.cpp'),pin(D/'search')]
    assert pins[-1]['sha256']==next(x for x in f['pins'] if x['path']=='generated/pf1360/search')['sha256']
    write(R/'PINS.json',dict(pins=pins,reader_rule='83:3*j; otherwise floor(n*j/a)',allowed_data='d83_1366 open en75/fi75/null75 only; no fresh or other-lane input',owned_paths=['generated/p83_1371','results/prefix83_1371_20261117','scripts/p83_1371_*','notes/PREFIX83_20261117.md','shared ledger']))
    # Exhaustive seven-card text-set comparison against the unchanged1367 code.
    k=randomkey(7,3,13710001);toy=dict(n=7,a=3,readers=readers(7,3),language='en')
    tt=[[1,2,1,2,1],[2,1,2,1]];toy.update(ciphertext=encrypt(tt,k,7,3),crib=[r[:3]+[None]*(len(r)-3) for r in tt])
    tk=dict(q=[-1 if r<3 else v for r,v in enumerate(k['q'])],T=[list(range(7)),[-1]*7,[-1]*7])
    jobs=[refilljob(toy,'toy_'+v,120,tk,binary=G/b) for v,b in [('old','original_refill'),('new','refill')]];wave(jobs)
    sets=[];counts=[]
    for v in ('old','new'):
        op=G/'outputs'/('toy_'+v+'.json');d=read(op);assert d['status']=='ALL'
        stream=Path(str(op)+'.texts.jsonl');texts=set()
        for line in stream.open() if stream.exists() else []:
            w=json.loads(line)['witness'];assert legal(dict(q=w['q'],T=w['T']),7,3);assert encrypt(w['plaintext'],dict(q=w['q'],T=w['T']),7,3)==toy['ciphertext'];texts.add(tuple(map(tuple,w['plaintext'])))
        sets.append(texts);counts.append(d['distinct_texts'])
    assert sets[0]==sets[1] and len(sets[0])>0
    checks=dict(toy=dict(status='PASS',distinct_texts=counts,exhaustive=True,sets_equal=True))
    p83=read(D/'inputs/en75.json');a83=read(D/'answers/en.json')
    for n in (29,83):
        clock('oracle_'+str(n));p=dict(p83,n=n,readers=readers(n,27));key=a83['key'] if n==83 else randomkey(29,27,13710029)
        p['ciphertext']=encrypt(a83['plaintext'],key,n,27);blank=dict(q=[-1]*n,T=key['T'])
        tag=f'oracle{n}';wave([refilljob(p,tag,180,blank)])
        d=read(G/'outputs'/(tag+'.json'));assert d['certified_best']['plaintext']==a83['plaintext'] and d['status']=='ALL'
        for r in (d['certified_best'],):assert encrypt(r['plaintext'],dict(q=r['q'],T=r['T']),n,27)==p['ciphertext']
        # Wrong first known letter conflicts with a second body's common opening.
        wrong=json.loads(json.dumps(p));wrong['crib'][0][0]=(wrong['crib'][0][0]+1)%27
        wave([refilljob(wrong,tag+'_wrong',180,blank)]);w=read(G/'outputs'/(tag+'_wrong.json'));assert w['status']=='UNSAT' and w['certified_completions']==0
        checks[f'oracle{n}']=dict(status='PASS',true_text=True,distinct_texts=d['distinct_texts'],wrong_prefix_status=w['status'],seconds=d['elapsed_seconds'])
    # Independent known-key physical inverse over all nine lengths, both languages.
    for lang in ('en','fi'):
        p=read(D/'inputs'/(lang+'75.json'));a=read(D/'answers'/(lang+'.json'));assert legal(a['key'],83,27)
        assert encrypt(a['plaintext'],a['key'],83,27)==p['ciphertext'];text,_,_=decode(p['ciphertext'],a['key'],83,27);assert text==a['plaintext']
        checks['roundtrip_'+lang]=dict(status='PASS',lengths=list(map(len,text)),correct=sum(map(len,text)))
    controls=[]
    for plant in ('en75','fi75','null75'):
        for rep in (1,2):
            p=read(D/'inputs'/(plant+'.json'));o=read(D/'outputs'/f'{plant}_r{rep}.json');ans=None if plant=='null75' else read(D/'answers'/(p['language']+'.json'))
            controls.append(dict(tag=f'{plant}_r{rep}',**assess(p,o['key'],o['plaintext'],ans)))
    write(R/'ORIGINAL_START_CONTROLS.json',controls);write(R/'CORRECTNESS.json',checks)
    assert clock('stage0_end')-beg<2700
    checkpoint('STAGE0',status='PASS',seconds=clock('stage0_elapsed')-beg,checks=checks)
def stage1():
    assert read(R/'STAGE0.json')['status']=='PASS';beg=clock('stage1_start')
    write(R/'STAGE1_FREEZE.json',dict(utc=utc(),calls=['en75','fi75','null75'],seconds=600,all_rows_blank=27,all_names_blank=83,decoder='finished enumeration and exactly one text, OR exactly one certified text passes frozen1360 legal/exact re-encryption/suffix_mean>=-2.46',seed=13711001,answer_use='open development accuracy only; no ranking or search choices',stage2_seed_rule='deepest explained prefixes; legal completion; no answer selection'))
    rows=[]
    for plants in (('en75','fi75'),('null75',)):
        wave([refilljob(read(D/'inputs'/(v+'.json')),'blank_'+v,600,seed=13711001) for v in plants])
        for v in plants:rows.append(verify_refill('blank_'+v,v,v!='null75'))
        checkpoint('STAGE1_PARTIAL',rows=rows)
    go=all(z['decoder_accepted'] and z['selected'].get('accuracy',0)>=.98 for z in rows if z['plant']!='null75')
    assert not rows[-1]['decoder_accepted'],'NULL_ACCEPTED'
    checkpoint('STAGE1',status='GO' if go else 'NO_GO',rows=rows,seconds=clock('stage1_elapsed')-beg)
def complete_partial(p,flat,seed):
    """Uniform legal remaining names; legal rows sampled from the identical family."""
    n=p['n'];a=p['a'];rr=random.Random(seed);assert len(flat)==(a+1)*n
    q=flat[a*n:];unused=list(set(range(n))-set(q));rr.shuffle(unused)
    q=[unused.pop() if v<0 else v for v in q];T=[]
    for x in range(a):
        row=flat[x*n:(x+1)*n];known={r:v for r,v in enumerate(row) if v>=0}
        if len(known)==n:T.append(row);continue
        # Random support sets include every forced moved site. Rejection sampling
        # covers identity, both3-cycle orientations and all disjoint-swap rows.
        forced=sorted({s for r,v in known.items() if r!=v for s in (r,v)})
        others=[r for r in range(n) if r not in forced]
        candidates=[]
        if not forced and all(r==v for r,v in known.items()):candidates.append(list(range(n)))
        attempts=0
        while len(candidates)<16 and attempts<100000:
            attempts+=1;size=rr.choice((3,4))
            if len(forced)>size:continue
            sites=sorted(forced+rr.sample(others,size-len(forced)));r=list(range(n))
            if size==3:
                images=sites[1:]+sites[:1] if rr.randrange(2) else sites[-1:]+sites[:-1]
            else:
                u,v,w,z=sites;images=rr.choice(((v,u,z,w),(w,z,u,v),(z,w,v,u)))
            for u,v in zip(sites,images):r[u]=v
            if all(r[u]==v for u,v in known.items()) and all((r[u]+1)%n!=p['readers'][x] for u in p['readers']):candidates.append(r)
        assert candidates,('NO_LEGAL_ROW_COMPLETION',x,known)
        T.append(rr.choice(candidates))
    k=dict(q=q,T=T);assert legal(k,n,a)
    assert all(v<0 or v==w for v,w in zip(flat,sum(T,[])+q))
    return k
def makewarm():
    tag,plant,source,seed=sys.argv[2:6];seed=int(seed)
    p=read(D/'inputs'/(plant+'.json'));raw=read(G/'outputs'/(source+'.json'))
    flat=raw['deepest_partial'];assert flat,('NO_PARTIAL',plant)
    warmkey=complete_partial(p,flat,seed);warm=G/'inputs'/(tag+'.warm')
    warm.write_text(' '.join(map(str,warmkey['q']+sum(warmkey['T'],[])))+'\n')
    depth=prefix_depth(p,warmkey)
    assert depth['prefix_depth']>=raw['deepest_emissions'],'PARTIAL_EXPORT_PHYSICAL_REPLAY_MISMATCH'
    write(G/'inputs'/(tag+'_WARM_META.json'),dict(tag=tag,plant=plant,seed=seed,refill_source=source,partial_emissions=raw['deepest_emissions'],partial_rows=raw['deepest_fixed_rows'],partial_names=raw['deepest_fixed_names'],initial_prefix_depth=depth,warm=pin(warm),seconds=1440))
def stage2():
    if read(R/'STAGE1.json')['status']=='GO':checkpoint('STAGE2',status='SKIPPED_RULE',reason='Stage1 accepted >=98% on both plants');return
    beg=clock('stage2_start');sources={}
    write(R/'STAGE2_FREEZE.json',dict(utc=utc(),solver=pin(D/'search'),refill=pin(G/'refill'),seconds_each=1440,restarts=dict(en75=2,fi75=2,null75=1),waves=[['fi75_1','en75_1'],['null75_1','fi75_2'],['en75_2']],accept='legal key, exact all-nine physical decode/re-encryption, all known prefixes, conditional suffix frozen4gram mean>=-2.46',go='any accepted plant >=98% by open answer; null unaccepted',source='Stage1 deepest explained emissions; if <=90 use best of three extra120s calls per plant, ties most singleton cells',completion='legal random rows preserving every singleton; uniform remaining name permutation; seeds13713000+100*wave_index+rep+(10FI/20null)',extra_seed_rule='13712000+j,j=0,1,2; unchanged distinct DFS is deterministic, so these are seeded repeated timed calls, not independent randomized search evidence'))
    for plant in ('en75','fi75','null75'):sources[plant]='blank_'+plant
    extras=[]
    extra_sources={}
    for plant in ('en75','fi75'):
        if read(G/'outputs'/(sources[plant]+'.json'))['deepest_emissions']<=90:
            for j in range(3):extras.append((plant,j))
    for i in range(0,len(extras),2):
        jobs=[]
        for plant,j in extras[i:i+2]:jobs.append(refilljob(read(D/'inputs'/(plant+'.json')),f'extra_{plant}_{j}',120,seed=13712000+j))
        wave(jobs)
        for plant,j in extras[i:i+2]:
            tag=f'extra_{plant}_{j}'
            timed([sys.executable,'-B',__file__,'verifyone',tag,plant],'certify_'+tag,120)
            key=lambda t:(read(G/'outputs'/(t+'.json'))['deepest_emissions'],read(G/'outputs'/(t+'.json'))['deepest_fixed_cells'])
            if plant not in extra_sources or key(tag)>key(extra_sources[plant]):extra_sources[plant]=tag
    sources.update(extra_sources)
    plans=[]
    for waveidx,pairs in enumerate(((('fi75',1),('en75',1)),(('null75',1),('fi75',2)),(('en75',2),))):
        jobs=[]
        for plant,rep in pairs:
            p=read(D/'inputs'/(plant+'.json'));raw=read(G/'outputs'/(sources[plant]+'.json'));tag=f'anneal_{plant}_{rep}';seed=13713000+100*waveidx+rep+(10 if plant=='fi75' else 20 if plant=='null75' else 0)
            # Empty fixed-point snapshot still has row0; preserve known singleton names.
            timed([sys.executable,'-B',__file__,'makewarm',tag,plant,sources[plant],seed],'complete_'+tag,120)
            warm=G/'inputs'/(tag+'.warm')
            ip=G/'inputs'/(tag+'.txt');native_input(p,ip);op=G/'outputs'/(tag+'.native')
            meta=read(G/'inputs'/(tag+'_WARM_META.json'))
            plans.append(meta);write(R/'STAGE2_PLANS.json',plans)
            jobs.append((tag,[D/'search',ip,D/f'lm_{p["language"]}.bin',op,1440,seed,warm],1450))
        assert clock('before_anneal_wave')+1440<12900,'CLOSE_RESERVE'
        wave(jobs)
        for plant,rep in pairs:
            tag=f'anneal_{plant}_{rep}'
            timed([sys.executable,'-B',__file__,'endpoint',tag,plant],'certify_'+tag,120)
            z=read(R/(tag+'_VERIFIED.json'))
            event('ANNEAL',**z);print(json.dumps(z),flush=True)
        checkpoint('STAGE2_PARTIAL',completed_waves=waveidx+1)
    rows=[json.loads(x) for x in (R/'ANNEAL.jsonl').read_text().splitlines()]
    go=any(z['accepted'] and z.get('accuracy',0)>=.98 for z in rows if z['plant']!='null75')
    assert all(not z['accepted'] for z in rows if z['plant']=='null75'),'NULL_ACCEPTED'
    checkpoint('STAGE2',status='GO' if go else 'NO_GO',rows=rows,seconds=clock('stage2_elapsed')-beg)
    assert clock('stage2_end')-beg<5100
def audit():
    for z in read(R/'PINS.json')['pins']:assert pin(ROOT/z['path'])==z,z['path']
    artifacts=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'BULK_MANIFEST.json',dict(utc=utc(),artifacts=artifacts,regenerate='python -B scripts/p83_1371_run.py stage0; stage1; stage2 (fresh empty generated/p83_1371 outputs)',dependencies='Python3.12,numpy,clang++17; one thread each; frozen1298 binary and LMs from d83_1366'))
    checkpoint('AUDIT',status='PASS',input_pins_preserved=True,bulk_files=len(artifacts))
if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as e:event('ERRORS',stage=sys.argv[1],error=repr(e));raise
