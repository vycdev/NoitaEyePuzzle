"""FULLBLANK1367: single-thread synthetic practice-puzzle text enumeration.
Only open1365 development packets and their saved wrong-key witness are used.
Imports are AST-selected definitions, avoiding other tasks' storage side effects.
"""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/fb1367';R=ROOT/'results/fullblank_1367_20261117';OLD=ROOT/'generated/bm1365';PY='/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def event(name,**x):
    with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def pin(p):
    p=Path(p);raw=p.read_bytes();return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def clock(stage,launch=False):
    elapsed=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free
    event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
    assert elapsed<10800,'THREE_HOUR_CAP'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed

def timed(args,tag,cap):
    clock('before_'+tag,True);beg=awake();child=None;expired=False
    with (G/'tmp'/(tag+'.log')).open('w') as fd:
        try:
            child=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT)
            event('CHILDREN',event='launch',tag=tag,pid=child.pid,cap=cap,args=list(map(str,args)))
            try:child.wait(timeout=cap)
            except subprocess.TimeoutExpired:expired=True;child.kill()
        finally:
            if child is not None:
                if child.poll() is None:child.kill()
                child.wait();event('CHILDREN',event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=awake()-beg,timed_out=expired)
    assert child.returncode==0,(tag,(G/'tmp'/(tag+'.log')).read_text()[-4000:])
    clock('after_'+tag);return dict(seconds=awake()-beg,returncode=child.returncode)
def checkpoint(stage,**x):write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
def defs(path,names):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
def common():
    defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
    defs(ROOT/'scripts/tq1283_replay.py',{'physical'})
    defs(ROOT/'scripts/ln1350_run.py',{'prefix','decode','asout'})
    import numpy as np
    globals()['np']=np
    defs(ROOT/'scripts/pf1360_common.py',{'tables_for','assess'});globals()['_TABLES']={}
def serialize(packet,tag,cap,state=None,B=None,N=None,keepall=False):
    p=read(packet);n=p['n'];a=p['a'];states,edges,obs=prefix(p)
    k=read(state)['key'] if state else dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
    q=[-1 if N is not None and r in N else v for r,v in enumerate(k['q'])]
    T=[[-1]*n if B is not None and x in B else row for x,row in enumerate(k['T'])]
    lines=[' '.join(map(str,[n,a,4,cap,0,1350,0])),' '.join(map(str,q))]
    lines+=[' '.join(map(str,row)) for row in T]
    lines+=[f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,row)) for row in edges+obs]+['0',str(len(p['ciphertext']))]
    for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    lines+=[str(G/f'lm_{p["language"]}.bin'),str(int(keepall))]
    ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip

def verify(cfgpath):
    """Batch-exact equivalent of frozen assess; compare unchanged assess samples.
    Permutations + exact encryption imply exact inverse physical decoding.
    Every batch checks the complete legal L1249 rows and all nine messages.
    """
    common();cfg=read(cfgpath);p=read(cfg['packet']);ans=read(cfg['answer']) if cfg.get('answer') else None
    n=p['n'];a=p['a'];rs=np.array(p['readers']);idxn=np.arange(n);unknown=sum(x is None for row in p['crib'] for x in row)
    tables=tables_for(p['language']);accepted=[];accepted_count=0;wrong_accepted_count=0;first_wrong=None;true_rank=None;best_correct=None;count=0;score_min=None;score_max=None;samples=0
    stream=Path(cfg['output']+'.texts.jsonl');rows_path=Path(cfg['report']+'.rows.jsonl');seen=set()
    with rows_path.open('w') as rows_fd:
      def process(batch):
        nonlocal accepted_count,wrong_accepted_count,first_wrong,true_rank,best_correct,count,score_min,score_max,samples
        B=len(batch);bi=np.arange(B);keys=[r['witness'] for r in batch];T=np.asarray([k['T'] for k in keys],dtype=np.int32);q=np.asarray([k['q'] for k in keys],dtype=np.int32)
        assert T.shape==(B,a,n) and q.shape==(B,n)
        assert np.all(np.sort(T,axis=2)==idxn) and np.all(np.sort(q,axis=1)==idxn) and np.all(T[:,0,:]==idxn)
        support=np.count_nonzero(T!=idxn,axis=2);assert np.all(np.isin(support,[0,3,4]))
        squared=np.take_along_axis(T,T,axis=2);assert np.all((support!=4)|np.all(squared==idxn,axis=2))
        assert np.all(((T[:,:,rs]+1)%n)!=rs[None,:,None])
        suffix=np.zeros(B);full_lm=np.zeros(B);correct=np.zeros(B,dtype=np.int32)
        for b,ct in enumerate(p['ciphertext']):
            text=np.asarray([k['plaintext'][b] for k in keys],dtype=np.int32);assert text.shape==(B,len(ct)) and np.all((text>=0)&(text<a));deck=q.copy()
            if ans:correct+=np.count_nonzero(text==np.asarray(ans['plaintext'][b]),axis=1)
            for t,y in enumerate(ct):
                x=text[:,t];assert np.all(deck[bi,rs[x]]==y),'physical re-encryption mismatch'
                forced=p['crib'][b][t]
                if forced is not None:assert np.all(x==forced)
                order=min(t+1,4);v=tables[f'lp{order}'][tuple(text[:,j] for j in range(max(0,t-3),t+1))];full_lm+=v
                if forced is None:suffix+=v
                deck=np.take_along_axis(deck,(T[bi,x,:]+1)%n,axis=1)
        assert np.max(np.abs(full_lm-np.array([k['lm'] for k in keys])))<1e-7
        if samples<8 and a==27:
            j=0;ref=assess(p,asout(keys[j]),-2.46);assert ref['certified'] and ref['exact_reencrypt'] and abs(ref['suffix_lm']-suffix[j])<1e-7;samples+=1
        total=sum(map(len,p['ciphertext']))
        for j,r in enumerate(batch):
            text=keys[j]['plaintext'];finger=hashlib.sha256(json.dumps(text,separators=(',',':')).encode()).hexdigest();assert finger not in seen;seen.add(finger)
            mean=float(suffix[j])/max(1,unknown);verdict=bool(a==27 and mean>=-2.46)
            rule=dict(legal=True,certified=True,exact_reencrypt=True,unknown_characters=unknown,suffix_lm=float(suffix[j]),suffix_mean=mean,accepted=verdict,readable=verdict)
            row=dict(tag=cfg['tag'],plant=cfg['plant'],enumerator=cfg['enumerator'],rank=r['rank'],seconds=r['seconds'],key_visit=r['key_visit'],text_sha256=finger,accept_rule=rule,witness_offset=count)
            if ans:
                c=int(correct[j]);row.update(correct=c,total=total,accuracy=c/total,equivalence_two_legal_witnesses=True)
                best_correct=c if best_correct is None else max(best_correct,c)
                if c==total:true_rank=r['rank']
            if verdict:
                accepted_count+=1
                if len(accepted)<2:accepted.append(row)
                if ans and int(correct[j])/total<.98:
                    wrong_accepted_count+=1
                    if first_wrong is None:first_wrong=row
            rows_fd.write(json.dumps(row,separators=(',',':'))+'\n');count+=1
            score_min=mean if score_min is None else min(score_min,mean);score_max=mean if score_max is None else max(score_max,mean)
      batch=[]
      if stream.exists():
        with stream.open() as f:
          for line in f:
            batch.append(json.loads(line))
            if len(batch)==128:process(batch);batch=[]
      if batch:process(batch)
    if ans:assert legal(ans['key'],n,a) and physical(ans['plaintext'],ans['key'],n)==p['ciphertext']
    write(cfg['report'],dict(rows_path=str(rows_path),accepted_texts=accepted_count,accepted_wrong_texts=wrong_accepted_count,first_accepted_wrong=first_wrong,decoder_output=accepted[0] if accepted_count==1 else None,first_two_accepted=accepted,abstained=accepted_count!=1,true_text_rank=true_rank,distinct_texts=count,best_correct=best_correct,suffix_mean_min=score_min,suffix_mean_max=score_max,verification='Batch exact L1249 legality + all-nine physical encryption + cribs + frozen table suffix sum; permutation inverse proves decoding. Unchanged assess() sampled.',unchanged_assess_samples=samples))

def run(tag,plant,cap,mode='keys',packet=None,state=None,B=None,N=None,keepall=False,answer=True):
    common();packet=Path(packet) if packet else OLD/'inputs'/(plant+'.json');op=G/'outputs'/(tag+'.json')
    assert not op.exists();ip=serialize(packet,tag,cap,state,B,N,keepall)
    binary=G/('unchanged/refill' if mode=='original' else 'refill');args=[binary,ip,op,'keys' if mode=='original' else mode]
    child=timed(args,tag,cap+10);data=read(op);summary={k:v for k,v in data.items() if k not in ('solutions','root_domains','best','certified_best')}
    summary.update(tag=tag,plant=plant,mode=mode,cap=cap,child=child,input=pin(ip),output=pin(op))
    if mode!='original':
        vp=G/'inputs'/(tag+'_VERIFY.json');rp=G/'outputs'/(tag+'_VERIFIED.json')
        write(vp,dict(tag=tag,plant=plant,enumerator='unchanged_logged' if mode=='legacy' else 'distinct',packet=str(packet),answer=str(OLD/'answers'/(plant+'.json')) if answer else None,output=str(op),report=str(rp)))
        timed([PY,'-B',__file__,'verify',vp],tag+'_verify',180);verification=read(rp)
        rows_path=Path(verification['rows_path'])
        with rows_path.open() as src,(G/'RUNS.jsonl').open('a') as dst:
            shutil.copyfileobj(src,dst)
        event('RUNS',tag=tag,distinct_texts=verification['distinct_texts'],rows=pin(rows_path),meaning='One line per distinct certified text in pinned ignored bulk; physical proof and full frozen-rule verdict included.')
        summary.update(verification)
    summary.update(keys_per_second=data['prefix_completions']/data['elapsed_seconds'],texts_per_second=summary.get('distinct_texts',0)/data['elapsed_seconds'],exhausted=data['status'] in ('ALL','UNSAT'))
    event('CALLS',**summary);print(json.dumps({k:summary.get(k) for k in ('tag','status','prefix_completions','certified_completions','distinct_texts','partial_text_revisits','best_correct','accepted_texts','true_text_rank','exhausted')}),flush=True)
    return summary

def setup():
    clock('stage0_start');oldpins=read(ROOT/'results/blankmax_1365_20261117/PINS.json');pins=[]
    freeze=ROOT/'results/portfolio_1360_20261117/FREEZE.json';f=read(freeze)
    assert pin(freeze)['sha256']=='4f4cc24f9833e34b7b02fb7bf4e2b0a7630eba97527bc2c3a692922fba01da56';pins.append(pin(freeze))
    assert f['threshold']==-2.46
    for old in oldpins['pins']:
        if old.get('path','').startswith(str(ROOT/'scripts')):
            assert pin(old['path'])['sha256']==old['sha256'];pins.append(pin(old['path']))
    for lang in ('en','fi'):
        for ext in ('npz','bin'):
            src=OLD/f'lm_{lang}.{ext}';expected=next(x for x in f['pins'] if x['path']==f'generated/pf1360/lm_{lang}.{ext}')
            assert pin(src)['sha256']==expected['sha256'];shutil.copyfile(src,G/src.name);pins.append(pin(G/src.name))
    for tag in ('en0','fi0','en1','fi1'):
        for sub in ('inputs','answers'):
            src=OLD/sub/(tag+'.json');expected=next(x['local'] for x in oldpins['pins'] if x.get('local',{}).get('path')==str(src))
            assert pin(src)['sha256']==expected['sha256'];pins.append(pin(src))
    for source,dst in (('ln1350_refill.cpp','unchanged/refill'),('fb1367_refill.cpp','refill')):
        timed(['clang++','-O3','-std=c++17',ROOT/'scripts'/source,'-o',G/dst],'build_'+dst.replace('/','_'),120);pins.extend([pin(ROOT/'scripts'/source),pin(G/dst)])
    assert pin(G/'unchanged/refill')['sha256']==pin(OLD/'refill')['sha256']=='11babad34fa3b06a5c864fb68d69b97616badeb5a99be44a47f5cbd11bcb697a'
    for source in ('fb1367_run.py','tq1283_common.py','tq1283_replay.py','ln1350_run.py','pf1360_common.py'):pins.append(pin(ROOT/'scripts'/source))
    write(R/'PINS.json',dict(status='PASS',base_commit='a2b702ed6',threshold=-2.46,pins=pins,owned_paths=['generated/fb1367','results/fullblank_1367_20261117','scripts/fb1367_*','notes/FULLBLANK_20261117.md','notes/pending/step1367_IDEAS_ROWS.md'],input_allowlist=['generated/bm1365/inputs/{en0,fi0,en1,fi1,tiny,null_en0}.json','generated/bm1365/answers/{en0,fi0,en1,fi1}.json','generated/bm1365/states/tiny.json','generated/bm1365/outputs/TINY.json','results/blankmax_1365_20261117/fi0_k27_0_WRONG_KEY.json','results/portfolio_1360_20261117/FREEZE.json'],control='Original build byte-identical to1365. Equal-time control uses original DFS and leaf enumeration with observational distinct-certificate logging only; no text blocking. Logging overhead is charged.'))
    checkpoint('SETUP',status='PASS')

def toy_check():
    common();p=read(OLD/'inputs/tiny.json');original=read(G/'outputs/TOY_ORIGINAL.json');new=read(G/'outputs/TOY_NEW.json');logged=read(G/'outputs/TOY_LOGGED.json')
    def sets(data):
        keys={tuple(f) for f in data['solutions']};texts=set();invalid=0
        for f in keys:
            text=decrypt(p['ciphertext'],decode(list(f),p['n'],p['a']),p['n'],p['a'])
            if text is None:invalid+=1
            else:texts.add(tuple(map(tuple,text)))
        return keys,texts,invalid
    ok,ot,oi=sets(original);nk,nt,ni=sets(new);lk,lt,li=sets(logged)
    assert original['status']==new['status']==logged['status']=='ALL';assert ok==lk and ot==lt==nt and len(nk)<len(ok) and len(nk)==len(nt)
    # Independent unchanged1350 brute-force count, including all physical texts.
    key=read(OLD/'states/tiny.json')['key'];n=p['n'];a=p['a'];rs=p['readers'];wanted=set();trials=0
    rows=[[list(t) for t in itertools.permutations(range(n)) if defect(t) in (0,2) and all((t[r]+1)%n!=rs[x] for r in rs)] for x in (1,2)]
    for names in itertools.permutations(key['q'][:3]):
        q=key['q'][:];q[:3]=names
        for t1,t2 in itertools.product(*rows):
            trials+=1;k=dict(q=q,T=[list(range(n)),t1,t2])
            if all(encrypt([r[:3]],k,n,a)[0]==ct[:3] for r,ct in zip(p['crib'],p['ciphertext'])):wanted.add(tuple((v+1)%n for row in k['T'] for v in row)+tuple(q))
    assert wanted==ok and trials==102966
    write(R/'TOY_CHECK.json',dict(status='PASS',candidates=trials,original_prefix_keys=len(ok),new_keys=len(nk),original_distinct_valid_texts=len(ot),new_distinct_valid_texts=len(nt),original_invalid_suffix_keys=oi,exact_valid_text_sets_equal=True,original_and_logged_key_sets_equal=True,original_and_new_exhausted=True,scope='Physical decoded texts only; invalid hole trajectories have no decoded text.'))

def family_check():
    common();p=read(OLD/'inputs/fi0.json');k=read(ROOT/'results/blankmax_1365_20261117/fi0_k27_0_WRONG_KEY.json')['key'];text=decrypt(p['ciphertext'],k,29,27)
    assert text is not None and certificate(p,k,text);unused=sorted(set(range(27))-set(sum(text,[])));assert unused==[2,23,25]
    counts=[]
    for x in unused:
        # Independent full legal-row catalogue by the allowed endpoint cycle forms.
        candidates=[];ident=list(range(29))
        def add(t):
            if all((t[r]+1)%29!=p['readers'][x] for r in p['readers']):candidates.append(t)
        add(ident)
        for u,v,w in itertools.combinations(range(29),3):
            t=ident[:];t[u],t[v],t[w]=v,w,u;add(t);t=ident[:];t[u],t[v],t[w]=w,u,v;add(t)
        for u,v,w,z in itertools.combinations(range(29),4):
            for pairs in (((u,v),(w,z)),((u,w),(v,z)),((u,z),(v,w))):
                t=ident[:]
                for i,j in pairs:t[i],t[j]=t[j],t[i]
                add(t)
        counts.append(len(candidates))
        for t in (candidates[0],candidates[-1]):
            kk=json.loads(json.dumps(k));kk['T'][x]=t;assert certificate(p,kk,text) and physical(text,kk,29)==p['ciphertext']
    data=read(G/'outputs/FAMILY.json');assert data['status']=='ALL' and data['prefix_completions']==data['certified_completions']==data['distinct_texts']==1
    assert data['certified_best']['plaintext']==text
    rule=assess(p,asout(data['certified_best']),-2.46);assert not rule['accepted'] and abs(rule['suffix_mean']-(-2.730924))<.0000005
    matches=[]
    with (G/'outputs/FI0_CHECK.json.texts.jsonl').open() as f:
        for line in f:
            r=json.loads(line)
            if r['witness']['plaintext']==text:matches.append(r)
    assert len(matches)==1,'fullblank missed1365 wrong text'
    ans=read(OLD/'answers/fi0.json');correct=sum(x==y for rr,ss in zip(text,ans['plaintext']) for x,y in zip(rr,ss));assert correct==984
    write(R/'FAMILY_CHECK.json',dict(status='PASS',unused_rows=unused,legal_rows_per_unused_row=counts,cartesian_keys=math.prod(counts),new_representatives=1,all_nine_reencrypt=True,fullblank_reproduces_saved_wrong_text=True,fullblank_rank=matches[0]['rank'],correct=correct,accept_rule=rule))

def stage0():
    common();clock('stage0_correctness');toy=OLD/'inputs/tiny.json';state=OLD/'states/tiny.json'
    for mode,tag in (('original','TOY_ORIGINAL'),('keys','TOY_NEW'),('legacy','TOY_LOGGED')):run(tag,'tiny',120,mode,packet=toy,state=state,B=[1,2],N=[0,1,2],keepall=True,answer=False)
    timed([PY,'-B',__file__,'toy_check'],'toy_check',120)
    wrong=ROOT/'results/blankmax_1365_20261117/fi0_k27_0_WRONG_KEY.json'
    run('FAMILY','fi0',120,state=wrong,B=[2,23,25],N=[])
    run('FI0_CHECK','fi0',120)
    timed([PY,'-B',__file__,'family_check'],'family_check',120)
    checkpoint('STAGE0',status='PASS',toy=read(R/'TOY_CHECK.json'),family=read(R/'FAMILY_CHECK.json'))

def stage1():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_start');runs=[]
    write(R/'STAGE1_FREEZE.json',dict(utc=utc(),source=pin(Path(__file__)),enumerator=pin(G/'refill'),original=pin(G/'unchanged/refill'),accept_rule=pin(ROOT/'scripts/pf1360_common.py'),threshold=-2.46,cases=['EN0_NEW','FI0_NEW','EN0_CONTROL'],native_cap_seconds=1200,child_outer_cap_seconds=1210,known_characters=449,total_characters=1027,blank_rows=list(range(27)),blank_names=list(range(29)),readers='floor(29*x/27), supplied',decoder='At cap or exhaustion select the single distinct full physical text accepted by the unchanged1360rule; zero or >=2 accepted texts abstain.',go='Unique accepted>=98% EN0, or unique accepted>=98% FI0 with EN0 distinct texts greater than unchanged control; no accepted wrong text.',text_semantics='Full physical nine-message plaintext, no invalid projection. Each new complete key is constructed only after its text is found absent from exact seen_text set. Partial derivation revisits are counted separately.',control='Unchanged1350DFS and leaf construction; observational logging only. Toy key sets equal original byte-identical build. All logging overhead charged to control.'))
    for tag,plant,mode in (('EN0_NEW','en0','keys'),('FI0_NEW','fi0','keys'),('EN0_CONTROL','en0','legacy')):
        if clock('stage1_fit_'+tag)+1210+180+120>10800:break
        runs.append(run(tag,plant,1200,mode));checkpoint('PROGRESS_'+tag,status='DONE',run=runs[-1])
    assert len(runs)==3,'TIME_LIMIT_STAGE1_LAST_CALL_DROPPED'
    en,fi,control=runs
    def success(r):return bool(r.get('decoder_output') and r['decoder_output'].get('accuracy',0)>=.98)
    accepted_wrong=[dict(tag=r['tag'],count=r.get('accepted_wrong_texts',0),first=r.get('first_accepted_wrong')) for r in runs if r.get('accepted_wrong_texts',0)]
    go=not accepted_wrong and (success(en) or (success(fi) and en['distinct_texts']>control['distinct_texts']))
    checkpoint('STAGE1',status='GO' if go else 'STOP',runs=runs,accepted_wrong=accepted_wrong)

def stage2():
    assert read(R/'STAGE1.json')['status']=='GO';clock('stage2_start');runs=[]
    for tag,plant in (('EN1_NEW','en1'),('FI1_NEW','fi1'),('NULL_NEW','null_en0')):
        if clock('stage2_fit_'+tag)+1210+180+120>10800:break
        runs.append(run(tag,plant,1200,answer=plant!='null_en0'));checkpoint('PROGRESS_'+tag,status='DONE',run=runs[-1])
    old=read(R/'STAGE1.json')['runs'][:2];plants=old+runs[:2];good=sum(bool(r.get('decoder_output') and r['decoder_output'].get('accuracy',0)>=.98) for r in plants)
    wrong=[r['tag'] for r in plants if r.get('accepted_wrong_texts',0)]
    passed=len(runs)==3 and good>=3 and not wrong and runs[2]['accepted_texts']==0
    checkpoint('STAGE2',status='PASS' if passed else 'STOP',runs=runs,correct_plants=good,accepted_wrong=wrong,blocker=None if len(runs)==3 else 'Three-hour cap: trailing calls dropped in specified order')

def stage0_resume():
    """Collect the completed native replay after upgrading its batch verifier.
    No refill is repeated and no native cap is shortened.
    """
    clock('stage0_verifier_resume');tag='FI0_CHECK';op=G/'outputs'/(tag+'.json');data=read(op)
    assert data['elapsed_seconds']>=120 and data['status']=='CAPPED'
    cfg=G/'inputs'/(tag+'_VERIFY.json');timed([PY,'-B',__file__,'verify',cfg],tag+'_batch_verify',180)
    report=read(G/'outputs'/(tag+'_VERIFIED.json'));rows_path=Path(report['rows_path'])
    with rows_path.open() as src,(G/'RUNS.jsonl').open('a') as dst:shutil.copyfileobj(src,dst)
    event('RUNS',tag=tag,distinct_texts=report['distinct_texts'],rows=pin(rows_path),meaning='One line per distinct certified text in ignored bulk; complete frozen-rule verdict.')
    summary={k:v for k,v in data.items() if k not in ('solutions','root_domains','best','certified_best')}
    summary.update(tag=tag,plant='fi0',mode='keys',cap=120,output=pin(op),**report)
    event('CALLS',**summary)
    timed([PY,'-B',__file__,'family_check'],'family_check',120)
    pins=read(R/'PINS.json');pins['final_driver']=pin(Path(__file__));pins['batch_verifier']='All L1249 rows, all1027 physical emissions and suffix scores verified in single-thread batches. Eight unchanged assess() samples per large call.';write(R/'PINS.json',pins)
    checkpoint('STAGE0',status='PASS',toy=read(R/'TOY_CHECK.json'),family=read(R/'FAMILY_CHECK.json'),fullblank_replay=summary)

if __name__=='__main__':
    try:
        if sys.argv[1]=='verify':verify(sys.argv[2])
        else:globals()[sys.argv[1]]()
    except Exception as e:
        event('ERRORS',stage=sys.argv[1],error=repr(e));raise
