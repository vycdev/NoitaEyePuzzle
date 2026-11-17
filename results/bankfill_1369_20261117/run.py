"""BANKFILL1369 synthetic practice puzzles. Writes only task-owned storage.
Run from the repository: venv/bin/python -B results/bankfill_1369_20261117/run.py STAGE
STAGE is init, setup, checks, replay, oracles, diagnose, pilot, or manifest.
No fresh packet or Eye input is read. Definitions are extracted to avoid imports
that create or modify historical task directories.
"""
import os, sys
sys.dont_write_bytecode = True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v] = '1'
import ast, collections, csv, datetime as dt, hashlib, itertools, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
G = ROOT/'generated/bf1369'
R = ROOT/'results/bankfill_1369_20261117'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def awake(): return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def pin(p):
    p=Path(p);h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=h.hexdigest())
def event(name,**x):
    with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def clock(stage,launch=False):
    elapsed=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free
    event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
    assert elapsed<12600,'3.5_HOUR_CAP'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**x):write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
def defs(path,names):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/ln1350_run.py',{'prefix','asout'})
import numpy as np
_TABLES={}
defs(ROOT/'scripts/pf1360_common.py',{'tables_for','assess'})
def physical(text,key,n):
    # Independent push-location replay, valid for the seven-card toy too.
    rs=readers(n,len(key['T']));pushes=[inverse([(v+1)%n for v in row]) for row in key['T']];out=[]
    for row in text:
        pos=inverse(key['q']);body=[]
        for x in row:body.append(pos.index(rs[x]));pos=[pushes[x][v] for v in pos]
        out.append(body)
    return out
def answer_path(tag):
    if tag in ('EN_a','FI_a'):return ROOT/f'generated/rw1351/answers/{tag}.json'
    return ROOT/f'generated/rp1348/answers/{dict(EN1="en1",FI0="fi0")[tag]}_r38.json'
def bankwrite(path,banks,n):
    with Path(path).open('w') as f:
        f.write(f'{n} {len(banks)}\n')
        for bank in banks:
            f.write(str(len(bank))+'\n')
            for row in bank:f.write(' '.join(map(str,row))+'\n')
def bankread(path):
    it=iter(map(int,Path(path).read_text().split()));n=next(it);a=next(it);banks=[]
    for x in range(a):banks.append([tuple(next(it) for _ in range(n)) for j in range(next(it))])
    assert next(it,None) is None
    return banks
def init():
    for sub in ('tmp','cache','inputs','outputs','banks'):(G/sub).mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n');R.mkdir(parents=True,exist_ok=True)
    if not (R/'START.json').exists():write(R/'START.json',dict(start_utc=utc(),start_awake=awake(),hard_cap_seconds=12600,stage0_cap_seconds=1800,workers=2))
def serialize(packet,tag,cap,bank=None,key=None,blank_rows=None,blank_names=None,keepall=False):
    p=read(packet);n=p['n'];a=p['a'];states,edges,obs=prefix(p)
    k=key or dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
    q=[-1 if blank_names is not None and r in blank_names else v for r,v in enumerate(k['q'])]
    T=[[-1]*n if blank_rows is not None and x in blank_rows else row for x,row in enumerate(k['T'])]
    lines=[' '.join(map(str,[n,a,4,cap,0,1350,0])),' '.join(map(str,q))]
    lines+=[' '.join(map(str,row)) for row in T]
    lines+=[f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,row)) for row in edges+obs]+['0',str(len(p['ciphertext']))]
    for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    lines+=[str(G/f'lm_{p["language"]}.bin'),str(int(keepall))]
    if bank:lines.append(str(bank))
    ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip
def wave(configs):
    """At most two single-thread workers, idle controller; seal before grading."""
    assert 1<=len(configs)<=2
    active=[];records=[]
    try:
        for cfg in configs:
            tag=cfg['tag'];clock('launch_'+tag,True);op=G/'outputs'/(tag+'.json');assert not op.exists()
            ip=serialize(**{k:v for k,v in cfg.items() if k not in ('plant','arm','binary')})
            argv=[str(cfg.get('binary',G/'refill')),str(ip),str(op),'keys']
            fd=(G/'tmp'/(tag+'.log')).open('w');beg=awake();p=subprocess.Popen(argv,stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT)
            active.append((p,cfg,fd,beg,op,ip));event('CHILDREN',event='launch',tag=tag,pid=p.pid,argv=argv,cap=cfg['cap'])
        while active:
            for item in active[:]:
                p,cfg,fd,beg,op,ip=item
                if p.poll() is None and awake()-beg>cfg['cap']+15:p.kill()
                if p.poll() is None:continue
                p.wait();fd.close();active.remove(item)
                event('CHILDREN',event='reap',tag=cfg['tag'],pid=p.pid,returncode=p.returncode,seconds=awake()-beg)
                assert p.returncode==0,(cfg['tag'],(G/'tmp'/(cfg['tag']+'.log')).read_text()[-2000:])
                d=read(op);record={k:v for k,v in d.items() if k not in ('best','certified_best','root_domains','solutions')}
                record.update(tag=cfg['tag'],plant=cfg.get('plant'),arm=cfg.get('arm'),cap=cfg['cap'],input=pin(ip),output=pin(op),packet=pin(cfg['packet']))
                stream=Path(str(op)+'.texts.jsonl');record['stream']=pin(stream) if stream.exists() else None
                write(R/('SEAL_'+cfg['tag']+'.json'),dict(utc=utc(),**record));records.append(record)
                print(json.dumps({k:record[k] for k in ('tag','status','distinct_texts','elapsed_seconds')}),flush=True)
            if active:time.sleep(1)
    finally:
        for p,cfg,fd,beg,op,ip in active:
            if p.poll() is None:p.kill()
            p.wait();fd.close();event('CHILDREN',event='reap',tag=cfg['tag'],pid=p.pid,returncode=p.returncode,exception=True)
    return records
def setup():
    clock('stage0_start');freeze=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json');pins=[]
    # Check only source/table commitments; no frozen portfolio cases are opened.
    for rec in [freeze['accept_rule_source'],*freeze['pins']]:
        if rec['path'].startswith('scripts/'):
            assert pin(ROOT/rec['path'])==rec;pins.append(rec)
    for lang in ('en','fi'):
        for ext in ('bin','npz'):
            src=ROOT/f'generated/b2_1358/lm_{lang}.{ext}'
            expected=next(p for p in freeze['pins'] if p['path']==f'generated/pf1360/lm_{lang}.{ext}')
            got=pin(src);assert got['sha256']==expected['sha256'] and got['bytes']==expected['bytes']
            shutil.copyfile(src,G/f'lm_{lang}.{ext}');pins.append(got)
    # Preserve read-only inputs/banks/pools and all compact BANK2 receipts.
    files=[]
    for base in (ROOT/'generated/b2_1358',ROOT/'generated/b25_1363'):
        for tag in ('EN_a','FI_a','EN1','FI0','null'):
            for sub,suffix in (('inputs','.json'),('inputs','.in'),('inputs','.pool'),('banks','_d2_deg.bank')):
                path=base/sub/(tag+suffix)
                if path.exists():files.append(path)
    files+=sorted((ROOT/'results/bank2_1358_20261117').glob('*.json'))
    files+=sorted((ROOT/'results/bank2_1358_20261117').glob('*.jsonl'))
    checkpoint('PINS',status='PASS',read_only=[pin(p) for p in files],dependencies=pins,source=pin(ROOT/'scripts/bf1369_refill.cpp'),original_source=pin(ROOT/'scripts/fb1367_refill.cpp'),binary=pin(G/'refill'),write_scope=['scripts/bf1369_refill.cpp','generated/bf1369','results/bankfill_1369_20261117','notes/BANKFILL_20261117.md','notes/pending/step1369_IDEAS_ROWS.md'])
def checks():
    clock('stage0_checks');n,a=7,3;rs=readers(n,a);rows=[]
    for x in (1,2):rows.append([list(p) for p in itertools.permutations(range(n)) if defect(p) in (0,2) and all((p[r]+1)%n!=rs[x] for r in rs)])
    rng=random.Random(135000);key=dict(q=list(range(n)),T=[list(range(n)),rng.choice(rows[0]),rng.choice(rows[1])]);rng.shuffle(key['q'])
    text=[[1,2,1,0,2,1],[2,1,0,1,2,0]];p=dict(n=n,a=a,readers=rs,language='en',crib=[r[:3]+[None]*3 for r in text],ciphertext=encrypt(text,key,n,a))
    packet=G/'inputs/toy.json';write(packet,p);bank=G/'banks/toy_full.bank';banks=[[list(range(n))],*rows];bankwrite(bank,banks,n)
    dropped=G/'banks/toy_drop.bank';bankwrite(dropped,[banks[0],[r for r in rows[0] if r!=key['T'][1]],rows[1]],n)
    cfg=dict(packet=packet,cap=120,key=key,blank_rows=[1,2],blank_names=[0,1,2],keepall=True)
    wave([dict(cfg,tag='TOY_NONE'),dict(cfg,tag='TOY_FULL',bank=bank)])
    wave([dict(cfg,tag='TOY_DROP',bank=dropped)])
    def texts(tag):
        f=G/'outputs'/(tag+'.json.texts.jsonl')
        return {tuple(tuple(r) for r in json.loads(s)['witness']['plaintext']) for s in f.read_text().splitlines()} if f.exists() else set()
    sets=[texts(t) for t in ('TOY_NONE','TOY_FULL','TOY_DROP')]
    assert all(read(G/'outputs'/(t+'.json'))['status'] in ('ALL','UNSAT') for t in ('TOY_NONE','TOY_FULL','TOY_DROP'))
    assert sets[0]==sets[1] and sets[2]<sets[0],list(map(len,sets))
    checkpoint('TOY',status='PASS',distinct_texts_none_full_drop=list(map(len,sets)),full_set_equal=True,drop_strict_subset=True,regeneration_seed=135000)
    rounds=[]
    for tag in ('EN_a','FI_a','EN1','FI0'):
        packet=ROOT/f'generated/b2_1358/inputs/{tag}.json';p=read(packet);ans=read(answer_path(tag));k=ans['key'];text=ans['plaintext']
        assert legal(k,29,27) and encrypt(text,k,29)==p['ciphertext'] and physical(text,k,29)==p['ciphertext'] and decrypt(p['ciphertext'],k,29)==text and certificate(p,k,text)
        wave([dict(tag='ROUND_'+tag,packet=packet,cap=30,key=k)])
        out=read(G/'outputs'/('ROUND_'+tag+'.json'));assert out['certified_best']['plaintext']==text
        rounds.append(dict(tag=tag,messages=9,characters=1027,input=pin(packet),answer=pin(answer_path(tag)),certificate=True))
    checkpoint('ROUNDTRIPS',status='PASS',rows=rounds)
    replay()
def replay():
    # Reproduce a saved suffix score with the unchanged1360 function and tables.
    # Historical ignored data may exist only in lane1; read it there, never write.
    rows=list(csv.DictReader((ROOT/'results/portfolio_1360_20261117/DEV_STATES.tsv').open(),delimiter='\t'))
    base=ROOT
    candidates=[x for x in rows if x['state'].startswith('generated/rg1346/') and (base/x['state']).exists()]
    if not candidates:
        base=ROOT.parent/'NoitaEyePuzzle'
        candidates=[x for x in rows if x['state'].startswith('generated/rg1346/') and (base/x['state']).exists()]
    saved=candidates[0]
    path=base/saved['state'];tag=path.stem.rsplit('_s',1)[0];packet=base/f'generated/rg1346/inputs/{tag}.json'
    result=assess(read(packet),read(path),-2.46)
    assert abs(result['suffix_mean']-float(saved['suffix_mean']))<1e-10 and result['accepted']==(saved['accepted']=='True')
    def external_pin(p):
        raw=p.read_bytes();return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    checkpoint('ACCEPT_REPLAY',status='PASS',saved=saved,actual=result,input=external_pin(packet),output=external_pin(path),read_only_other_clone=base!=ROOT)
def oracles():
    clock('stage0_oracles');tag='EN1';packet=ROOT/f'generated/b2_1358/inputs/{tag}.json';p=read(packet);ans=read(answer_path(tag));true=ans['key'];n=p['n'];a=p['a'];rs=p['readers']
    banks=[[row] for row in true['T']];one=G/'banks/oracle_true.bank';bankwrite(one,banks,n)
    rng=random.Random(136900050);wide=[]
    for x,row in enumerate(true['T']):
        values={tuple(row)}
        while x and len(values)<51:
            r=list(range(n))
            for _ in range(2):u,v=rng.sample(range(n),2);r[u],r[v]=r[v],r[u]
            if all((r[z]+1)%n!=rs[x] for z in rs):values.add(tuple(r))
        wide.append(sorted(values))
    many=G/'banks/oracle_plus50.bank';bankwrite(many,wide,n)
    wave([dict(tag='ORACLE_TRUE',plant=tag,packet=packet,bank=one,cap=120),dict(tag='ORACLE_PLUS50',plant=tag,packet=packet,bank=many,cap=300)])
    summaries=[]
    for label in ('ORACLE_TRUE','ORACLE_PLUS50'):
        rec=verify(label,packet,answer_path(tag));summaries.append(rec)
    passed=all(r['true_key_reached'] for r in summaries)
    checkpoint('ORACLES',status='PASS' if passed else 'FAIL',rows=summaries)
    assert passed,'ORACLE_TRUE_KEY_NOT_REACHED'
    assert clock('stage0_end')<=1800,'STAGE0_30_MINUTE_LIMIT'
    checkpoint('STAGE0',status='PASS',checks=['TOY','ROUNDTRIPS','ACCEPT_REPLAY','ORACLES'])
def verify(tag,packet,answer=None):
    """Input-only selection is sealed before opening the development answer.
    Every certified text gets physical replay, frozen score and post-seal98% grade.
    """
    clock('verify_'+tag);seal=read(R/('SEAL_'+tag+'.json'));op=ROOT/seal['output']['path'];assert pin(op)==seal['output']
    stream=Path(str(op)+'.texts.jsonl');assert (pin(stream) if stream.exists() else None)==seal['stream']
    p=read(packet);n=p['n'];a=p['a'];unknown=sum(x is None for row in p['crib'] for x in row);tables=tables_for(p['language']);count=0;accepted=[];best=None;seen=set();lo=None;hi=None
    bankline=Path(ROOT/seal['input']['path']).read_text().splitlines()[-1]
    allowed=[set(v) for v in bankread(bankline)] if bankline.endswith('.bank') else None
    scored=G/'outputs'/(tag+'_SCORED.jsonl')
    with scored.open('w') as out:
        def process(batch):
            nonlocal count,best,lo,hi
            B=len(batch);idx=np.arange(B);keys=[r['witness'] for r in batch];T=np.array([k['T'] for k in keys]);q=np.array([k['q'] for k in keys]);identity=np.arange(n)
            assert np.all(np.sort(T,axis=2)==identity) and np.all(np.sort(q,axis=1)==identity) and np.all(T[:,0,:]==identity)
            support=np.count_nonzero(T!=identity,axis=2);assert np.all(np.isin(support,[0,3,4]))
            assert np.all((support!=4)|np.all(np.take_along_axis(T,T,axis=2)==identity,axis=2))
            rs=np.array(p['readers']);assert np.all((T[:,:,rs]+1)%n!=rs[None,:,None])
            if allowed is not None:
                assert all(tuple(k['T'][x]) in allowed[x] for k in keys for x in range(a))
            suffix=np.zeros(B);lm=np.zeros(B)
            for b,ct in enumerate(p['ciphertext']):
                text=np.array([k['plaintext'][b] for k in keys]);assert text.shape==(B,len(ct)) and np.all((text>=0)&(text<a));deck=q.copy()
                for t,y in enumerate(ct):
                    x=text[:,t];assert np.all(deck[idx,rs[x]]==y)
                    forced=p['crib'][b][t]
                    if forced is not None:assert np.all(x==forced)
                    values=tables[f'lp{min(t+1,4)}'][tuple(text[:,j] for j in range(max(0,t-3),t+1))];lm+=values
                    if forced is None:suffix+=values
                    deck=np.take_along_axis(deck,(T[idx,x,:]+1)%n,axis=1)
            assert np.max(np.abs(lm-np.array([k['lm'] for k in keys])))<1e-7
            if batch and count==0:
                ref=assess(p,asout(keys[0]),-2.46);assert ref['certified'] and abs(ref['suffix_lm']-suffix[0])<1e-7
            for j,r in enumerate(batch):
                h=hashlib.sha256(json.dumps(keys[j]['plaintext'],separators=(',',':')).encode()).hexdigest();assert h not in seen;seen.add(h)
                mean=float(suffix[j])/unknown;row=dict(rank=r['rank'],seconds=r['seconds'],text_sha256=h,suffix_mean=mean,accepted=bool(mean>=-2.46),certified=True,exact_all_nine_reencrypt=True)
                if row['accepted']:accepted.append(row)
                if best is None or mean>best['suffix_mean']:best=row
                lo=mean if lo is None else min(lo,mean);hi=mean if hi is None else max(hi,mean)
                out.write(json.dumps(row)+'\n');count+=1
        batch=[]
        if stream.exists():
            with stream.open() as f:
                for line in f:
                    batch.append(json.loads(line))
                    if len(batch)==128:process(batch);batch=[]
            if batch:process(batch)
    assert count==seal['distinct_texts']
    selected=accepted[0] if len(accepted)==1 else None
    selection=dict(utc=utc(),count=count,accepted_texts=len(accepted),selected=selected,abstained=selected is None,best_suffix=best,suffix_mean_min=lo,suffix_mean_max=hi,scored=pin(scored))
    write(R/('SELECTION_'+tag+'.json'),selection)
    # All output and input-only decisions are now sealed. Accuracy never feeds search.
    ans=read(answer) if answer else None;hist=collections.Counter();key_reached=False;text_reached=False;best_correct=None;accepted_wrong=0;selected_correct=None;best_suffix_correct=None
    grades=G/'outputs'/(tag+'_GRADES.jsonl')
    with grades.open('w') as out:
        if stream.exists():
            with stream.open() as f,scored.open() as sf:
                for line,score in zip(f,sf):
                    r=json.loads(line);row=json.loads(score);w=r['witness']
                    if ans:
                        c=sum(x==y for rr,ss in zip(w['plaintext'],ans['plaintext']) for x,y in zip(rr,ss));hist[c]+=1
                        key_reached |= dict(q=w['q'],T=w['T'])==ans['key'];text_reached |= c==1027
                        best_correct=c if best_correct is None else max(best_correct,c)
                        if selected and r['rank']==selected['rank']:selected_correct=c
                        if best and r['rank']==best['rank']:best_suffix_correct=c
                        if row['accepted'] and c<1007:accepted_wrong+=1
                        row.update(correct=c,total=1027,at_least_98_percent=c>=1007,equivalence_certified=True)
                    out.write(json.dumps(row)+'\n')
    if ans:assert legal(ans['key'],n,a) and physical(ans['plaintext'],ans['key'],n)==p['ciphertext']
    result=dict(tag=tag,plant=seal['plant'],arm=seal['arm'],status=seal['status'],cap=seal['cap'],seconds=seal['elapsed_seconds'],nodes=seal['nodes'],root_seconds=seal['root_seconds'],root_consistent=seal['root_consistent'],distinct_certified_texts=count,accepted_texts=len(accepted),accepted_wrong_texts=accepted_wrong,abstained=selected is None,true_key_reached=key_reached,true_text_reached=text_reached,best_correct=best_correct,selected_correct=selected_correct,best_suffix_correct=best_suffix_correct,correct_histogram=dict(hist),suffix_mean_min=lo,suffix_mean_max=hi,grades=pin(grades),selection=pin(R/('SELECTION_'+tag+'.json')),all_texts_certified=True,all_outputs_sealed_before_grading=True)
    write(R/('GRADE_'+tag+'.json'),result);print(json.dumps(result),flush=True);return result
def pilot():
    assert read(R/'STAGE0.json')['status']=='PASS';beg=clock('stage1_start')
    configs=[]
    for plant in ('EN1','FI_a'):
        for arm in ('restricted','unrestricted'):
            configs.append(dict(tag=plant+'_'+arm,plant=plant,arm=arm,packet=ROOT/f'generated/b2_1358/inputs/{plant}.json',cap=900,bank=ROOT/f'generated/b2_1358/banks/{plant}_d2_deg.bank' if arm=='restricted' else None))
    checkpoint('STAGE1_FREEZE',status='FROZEN',calls=[{k:str(v) if isinstance(v,Path) else v for k,v in c.items()} for c in configs],source=pin(ROOT/'scripts/bf1369_refill.cpp'),binary=pin(G/'refill'),driver=pin(Path(__file__)),threshold=-2.46,selection='one distinct accepted physical text; zero or two+ abstain',go='At least one restricted unique accepted >=1007/1027 while its unrestricted control does not. Any accepted wrong text is a STOP.')
    # Pair each restricted arm with its own control; all four sealed before grade.
    wave(configs[:2]);checkpoint('STAGE1_WAVE1',status='SEALED')
    wave(configs[2:]);checkpoint('STAGE1_WAVE2',status='SEALED')
    rows=[verify(c['tag'],c['packet'],answer_path(c['plant'])) for c in configs]
    def good(r):return r['selected_correct'] is not None and r['selected_correct']>=1007
    go=any(good(rows[i]) and not good(rows[i+1]) for i in (0,2)) and not any(r['accepted_wrong_texts'] for r in rows)
    assert clock('stage1_end')-beg<=3600,'STAGE1_60_MINUTE_LIMIT'
    checkpoint('STAGE1',status='GO' if go else 'STOP',rows=rows)
def diagnose():
    """Post-seal diagnosis only; never changes or repeats a solver call."""
    assert read(R/'ORACLES.json')['status']=='FAIL'
    ans=read(answer_path('EN1'));p=read(ROOT/'generated/b2_1358/inputs/EN1.json');key=ans['key'];banks=bankread(G/'banks/oracle_plus50.bank');d=read(G/'outputs/ORACLE_PLUS50.json')
    assert all(tuple(row) in banks[x] for x,row in enumerate(key['T']))
    flat=[(v+1)%29 for row in key['T'] for v in row]+key['q']
    assert len(flat)==len(d['root_domains']) and all(mask&(1<<v) for mask,v in zip(d['root_domains'],flat))
    assert certificate(p,key,ans['plaintext'])
    accepted=[]
    for line in (G/'outputs/ORACLE_PLUS50_GRADES.jsonl').open():
        row=json.loads(line)
        if row['accepted']:accepted.append(row)
    used={x for row in ans['plaintext'] for x in row}
    checkpoint('DIAGNOSIS',status='PASS',all_true_rows_in_bank=True,true_key_in_all_root_domains=True,planted_key_admitted_and_reencrypts=True,rows_per_letter=list(map(len,banks)),absent_plaintext_letters=[x for x in range(27) if x not in used],accepted_below_98=accepted,diagnosis='Filter admits planted key. Unchanged text-first DFS caps among alternatives; no true key/text emitted. Search-order/cap failure, not bank omission or adapter defect.',repair_scope='No filter-only implementation defect found. Changing DFS, cap, bank or frozen cutoff would exceed add-only scope. No tuning or repeat oracle.')
    checkpoint('STAGE0',status='STOP',checks=dict(toy='PASS',roundtrips='PASS 36messages4108characters',accept_replay='PASS',singleton_oracle='PASS',plus50_oracle='FAIL cap300s'),blocker='Required Stage0(c) plus50 oracle failed; explicit task STOP rule forbids subsequent stages.',research_stopped=True)
    for stage in ('STAGE1','STAGE2','STAGE3'):checkpoint(stage,status='NOT_RUN',solver_seconds=0,reason='RequiredStage0(c) oracle failed; explicit STOP rule',fresh_handoff=False)
def manifest():
    pins=read(R/'PINS.json');changed=[p['path'] for p in pins['read_only'] if pin(ROOT/p['path'])!=p];assert not changed
    files=[p for p in sorted(G.rglob('*')) if p.is_file()]
    commands=[f'{PY} -B results/bankfill_1369_20261117/run.py init','TMPDIR="$PWD/generated/bf1369/tmp" CLANG_MODULE_CACHE_PATH="$PWD/generated/bf1369/cache/clang" clang++ -O3 -std=c++17 scripts/bf1369_refill.cpp -o generated/bf1369/refill']
    commands += [f'{PY} -B results/bankfill_1369_20261117/run.py '+s for s in ('setup','checks','oracles','diagnose','manifest')]
    checkpoint('BULK_MANIFEST',status='PASS',files=[pin(p) for p in files],regenerate=commands,regeneration_note='Use an isolated checkout with historical allowlisted inputs and empty task output storage. oracles exits nonzero at its expected FAIL; then run diagnose and manifest. Native time-cap counts vary; seeds and output grading rules are fixed. Never overwrite the preserved original run.',seeds=dict(toy=135000,oracle_random_legal_rows=136900050,refill=1350),read_only_pins_preserved=True)
if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as exc:
        event('ERRORS',stage=sys.argv[1],type=type(exc).__name__,message=str(exc));raise
