"""BLANKBEST1374: one-worker synthetic full-blank best-first puzzle experiment.

Commands: init, stage0, stage1, stage2, finish. No fresh or Eye inputs are used.
Historical packet files are transformed without changing their observations.
"""
import os, sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
             'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast, collections, datetime as dt, hashlib, json, math, shutil, struct
import subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/bfb1374'
R = ROOT / 'results/blankbest_1374_20261117'
OLD = ROOT / 'generated/bs1368'
FROZEN = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/lb1370')
INPUTS = dict(en0='lm_en0', en1='S2_en1', fi0='lm_fi0', fi1='S2_fi1',
              null_en0='S2_null_en0', toy='TOY_DEFAULT')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
if sys.platform == 'darwin':
    import ctypes
    ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09, 0)

def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def awake(): return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p): return json.loads(Path(p).read_text())
def write(p, x): Path(p).write_text(json.dumps(x, indent=2, sort_keys=True, allow_nan=False)+'\n')
def pin(p):
    p = Path(p); h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
                bytes=p.stat().st_size, sha256=h.hexdigest())
def event(name, **x):
    with (R/(name+'.jsonl')).open('a') as f:
        f.write(json.dumps(dict(utc=utc(), **x), allow_nan=False)+'\n')
def clock(stage, launch=False):
    elapsed = awake()-read(R/'START.json')['start_awake']
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', stage=stage, awake_seconds=elapsed, free_bytes=free)
    assert elapsed < 10800, 'THREE_HOUR_CAP'
    if launch: assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage, **x):
    write(R/(stage+'.json'), dict(utc=utc(), awake_seconds=clock(stage), **x))
def timed(args, tag, cap):
    elapsed = clock('before_'+tag, True)
    assert elapsed+cap < 10800, 'CHILD_WOULD_EXCEED_AWAKE_CAP'
    start = awake(); expired = False; child = None
    with (G/'tmp'/(tag+'.log')).open('w') as log:
        try:
            child = subprocess.Popen(list(map(str, args)), cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            event('CHILDREN', event='launch', tag=tag, pid=child.pid, cap=cap, args=list(map(str,args)))
            while child.poll() is None:
                remaining = cap-(awake()-start)
                if remaining <= 0:
                    expired = True; child.kill(); break
                try: child.wait(timeout=min(30, remaining))
                except subprocess.TimeoutExpired:
                    print(json.dumps(dict(progress=tag, seconds=round(awake()-start, 1))), flush=True)
        finally:
            if child is not None:
                if child.poll() is None: child.kill()
                child.wait()
                event('CHILDREN', event='reap', tag=tag, pid=child.pid,
                      returncode=child.returncode, seconds=awake()-start, timed_out=expired)
    clock('after_'+tag)
    if child.returncode and not expired:
        raise RuntimeError((tag, (G/'tmp'/(tag+'.log')).read_text()[-4000:]))
    return dict(seconds=awake()-start, returncode=child.returncode,
                status='CAPPED' if expired else 'REAPED', watchdog_timeout=expired)

def packet(plant):
    """Parse only the allowlisted 1368 serialized input; no answer directory."""
    tokens = (OLD/'inputs'/(INPUTS[plant]+'.txt')).read_text().split()
    it = iter(tokens)
    def ints(k): return [int(next(it)) for _ in range(k)]
    n,a,support,cap,limit,seed,restarts = ints(7)
    q=ints(n); T=[ints(n) for _ in range(a)]
    states,edges,obs=ints(3); links=[ints(3) for _ in range(edges)]; observes=[ints(3) for _ in range(obs)]
    blocked=ints(int(next(it))); m=int(next(it)); ct=[]; cr=[]
    for _ in range(m):
        size=int(next(it)); ct.append(ints(size)); cr.append(ints(size))
    lm=next(it); keep=int(next(it)); assert next(it, None) is None
    return dict(n=n,a=a,support=support,seed=seed,restarts=restarts,q=q,T=T,
                states=states,links=links,observes=observes,blocked=blocked,
                ciphertext=ct,crib=cr,language='fi' if plant.startswith('fi') else 'en')

def serialize(plant, tag, cap, width=20000, key=None):
    p=packet(plant); n=p['n']; a=p['a']; k=key or p
    lines=[' '.join(map(str,[n,a,p['support'],cap,0,p['seed'],0])), ' '.join(map(str,k['q']))]
    lines += [' '.join(map(str,row)) for row in k['T']]
    lines += [f"{p['states']} {len(p['links'])} {len(p['observes'])}"]
    lines += [' '.join(map(str,row)) for row in p['links']+p['observes']]
    lines += [str(len(p['blocked'])), ' '.join(map(str,p['blocked'])), str(len(p['ciphertext']))]
    for ct, cr in zip(p['ciphertext'],p['crib']): lines.append(' '.join(map(str,[len(ct),*ct,*cr])))
    lines += [str(ROOT/f"generated/fb1367/lm_{p['language']}.bin"), '0', '-',
              str(FROZEN/f"S_{p['language']}.bin"), str(width)]
    path=G/'inputs'/(tag+'.txt'); path.write_text('\n'.join(lines)+'\n'); return path

def known(plant):
    raw=(OLD/'outputs'/(plant+'_KNOWN.bin')).read_bytes(); p=packet(plant); n=p['n']; a=p['a']
    size=n*(a+1)+sum(map(len,p['ciphertext'])); assert len(raw)==16+size*4
    v=list(struct.unpack('<'+'i'*size,raw[16:])); off=n*(a+1); text=[]
    for row in p['ciphertext']: text.append(v[off:off+len(row)]); off+=len(row)
    return dict(q=v[:n],T=[v[n+i*n:n+(i+1)*n] for i in range(a)],plaintext=text)

def defs(path, names):
    nodes=[n for n in ast.parse(Path(path).read_text()).body
           if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==names
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py', {'readers','inverse','defect','legal','encrypt','decrypt'})

def physical(text, k, n, a):
    rs=readers(n,a); pushes=[inverse([(v+1)%n for v in row]) for row in k['T']]; out=[]
    for row in text:
        loc=inverse(k['q']); body=[]
        for x in row:
            body.append(loc.index(rs[x])); loc=[pushes[x][v] for v in loc]
        out.append(body)
    return out

def verify(p, w):
    k=dict(q=w['q'],T=w['T']); text=w['plaintext']; n=p['n']; a=p['a']
    assert legal(k,n,a) and encrypt(text,k,n,a)==p['ciphertext']
    assert physical(text,k,n,a)==p['ciphertext'] and decrypt(p['ciphertext'],k,n,a)==text
    assert all(c<0 or c==x for cr,row in zip(p['crib'],text) for c,x in zip(cr,row))
    return True

def score(text, p, order):
    import numpy as np
    source=FROZEN/f"S_{p['language']}.bin" if order==5 else ROOT/f"generated/fb1367/lm_{p['language']}.bin"
    table=np.memmap(source,dtype='<f8',mode='r'); total=0.; count=0
    for row,cr in zip(text,p['crib']):
        for t,x in enumerate(row):
            if cr[t]>=0: continue
            k=min(order,t+1); index=0
            for y in row[t-k+1:t+1]: index=index*27+y
            total+=float(table[sum(27**j for j in range(1,k))+index]); count+=1
    return total/max(1,count)

def init():
    for folder in ('tmp','cache','inputs','outputs'): (G/folder).mkdir(parents=True,exist_ok=True)
    R.mkdir(parents=True,exist_ok=True); (G/'.gitignore').write_text('*\n')
    assert not (R/'START.json').exists()
    elapsed=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat('2026-11-17T14:20:06+00:00')).total_seconds()
    write(R/'START.json',dict(start_utc='2026-11-17T14:20:06+00:00',start_awake=awake()-elapsed,
                            recorded_utc=utc(),cap_seconds=10800,workers=1,synthetic_only=True))
    clock('start',True)
    freeze=read(ROOT/'results/lmbest_1370_20261117/PILOT_FREEZE.json')
    toy=read(ROOT/'results/lmbest_1370_20261117/TOY.json')
    assert pin(ROOT/'scripts/lb1370_refill.cpp')['sha256']==toy['source']['sha256']==freeze['source']['sha256']
    assert pin(FROZEN/'refill')['sha256']==freeze['binary']['sha256']
    tables=[]
    for row in read(ROOT/'results/lmbest_1370_20261117/S_FREEZE.json')['tables']:
        actual=pin(FROZEN/Path(row['path']).name); assert actual['sha256']==row['sha256']; tables.append(actual)
    pins=[pin(ROOT/'scripts/lb1370_refill.cpp'),pin(FROZEN/'refill'),
          pin(ROOT/'scripts/tt1298_search.cpp'),pin(ROOT/'scripts/tq1283_common.py'),
          pin(ROOT/'results/lmbest_1370_20261117/PILOT_FREEZE.json')]
    pins += [pin(OLD/'inputs'/(tag+'.txt')) for tag in INPUTS.values()]
    pins += [pin(ROOT/f'generated/fb1367/lm_{lang}.{ext}') for lang in ('en','fi') for ext in ('bin','npz')]
    for plant in INPUTS:
        p=packet(plant)
        if plant!='toy':
            assert p['n']==29 and p['a']==27 and all(x<0 for x in p['q']+sum(p['T'],[]))
            assert sum(x>=0 for row in p['crib'] for x in row)==449
    checkpoint('PINS',status='PASS',pins=pins,S_tables=tables,margin=freeze['margin'],
               all_rows_interface='Existing bank token - skips allowlist; no row-domain change required',
               source_tables_rebuilt=False,read_only_inputs=list(INPUTS.values()))
    make_source()
    timed(['clang++','-O3','-std=c++17','-Wno-deprecated-declarations','-I',ROOT/'scripts',
           ROOT/'scripts/bfb1374_refill.cpp','-o',G/'refill'],'build',120)
    checkpoint('FREEZE',status='FROZEN',source=pin(ROOT/'scripts/bfb1374_refill.cpp'),binary=pin(G/'refill'),
               driver=pin(__file__),margin=freeze['margin'],frontier_states=20000,frontier_bytes=256<<20,
               large_frontier_states=100000,large_frontier_bytes=1<<30,
               pilot=['en0','fi1'],cap_seconds=900,stage0_fi0_seconds=60,
               output='top1000 by S plus SHA256/scalar metadata for every distinct certificate',
               selection='top S certified text; abstain if top-two gap <= frozen1370 margin; singleton returns',
               max_main_worker_seconds=6300,stage0_fail='STOP on toy/roundtrip or fi0 exact-text failure',
               stages='Pilot: GO iff any certificate; otherwise one large en0 and stop. Main: en1,fi0,null; large retry English capped without certificate. Fresh handoff iff4/4+clean null.')

def make_source():
    source=(ROOT/'scripts/lb1370_refill.cpp').read_text()
    source=source.replace('// LMBEST1370:', '// BLANKBEST1374 observational copy of LMBEST1370:',1)
    source=source.replace('#include <tuple>', '#include <tuple>\n#include <sstream>\n#include <CommonCrypto/CommonDigest.h>')
    begin=source.index('    ofstream log(out+".texts.jsonl",ios::app);')
    end=source.index('   }\n   if(!havecert',begin)
    source=source[:begin]+'    logcertificate(k,e);\n'+source[end:]
    point=source.index(' void keyjson(')
    logging=r'''
 struct Saved{double S;uint64_t rank;string record;};
 vector<Saved> saved;
 string texthash(const vector<vector<int>>& text){
  string z=packed(text);unsigned char h[CC_SHA256_DIGEST_LENGTH];
  CC_SHA256(z.data(),CC_LONG(z.size()),h);static const char* hex="0123456789abcdef";string s;
  for(unsigned char b:h){s+=hex[b>>4];s+=hex[b&15];}return s;
 }
 double old_unknown(const vector<vector<int>>& text){
  double sum=0;int count=0;
  for(size_t b=0;b<text.size();++b){vector<int> body;
   for(size_t t=0;t<text[b].size();++t){int x=text[b][t];if(knowntext[b][t]<0){sum+=letterlp(body,x);++count;}body.push_back(x);}}
  return sum/max(1,count);
 }
 void logcertificate(const Key& k,const Eval& e){
  double S=fullS(e.text),old=old_unknown(e.text),when=elapsed();uint64_t rank=seen_text.size();
  ofstream meta(out+".certificates.jsonl",ios::app);meta.precision(17);
  meta<<"{\"rank\":"<<rank<<",\"seconds\":"<<when<<",\"S\":"<<S<<",\"old4\":"<<old<<",\"text_sha256\":\""<<texthash(e.text)<<"\"}\n";
  if(saved.size()<1000||S>saved.back().S){
   ostringstream log;log.precision(17);log<<"{\"rank\":"<<rank<<",\"seconds\":"<<when<<",\"key_visit\":"<<survivors<<",\"witness\":";
   keyjson(log,k,e);log<<"}";saved.push_back({S,rank,log.str()});
   stable_sort(saved.begin(),saved.end(),[](const Saved&x,const Saved&y){return x.S>y.S;});if(saved.size()>1000)saved.pop_back();
  }
 }
 void savecertificates(){
  ofstream f(out+".texts.jsonl.tmp");for(const auto& x:saved)f<<x.record<<'\n';f.close();
  rename((out+".texts.jsonl.tmp").c_str(),(out+".texts.jsonl").c_str());
 }
'''
    source=source[:point]+logging+source[point:]
    # Native historical best fields select by old LM; selection here uses only
    # retained top-S witnesses. Suppress those duplicate, possibly non-top texts.
    source=source.replace('if(havebest)keyjson(o,bestkey,besteval);else o<<"null";', 'o<<"null";')
    source=source.replace('if(havecert)keyjson(o,certkey,certeval);else o<<"null";', 'o<<"null";')
    source=source.replace(' void output(){', ' void output(){\n  savecertificates();')
    source=source.replace('size_t beam_width=20000,frontier_cap=0,frontier_peak=0;',
        'size_t beam_width=20000,frontier_cap=0,frontier_peak=0;\n int first_prune_depth=-1,first_discarded_depth=-1;double first_prune_seconds=-1;')
    source=source.replace('size_t(256ull<<20)/estimated_state_bytes',
                          'size_t(beam_width>20000?(1ull<<30):(256ull<<20))/estimated_state_bytes')
    source=source.replace('frontier.erase(frontier.begin());++beam_pruned;',
        'if(!beam_pruned){first_prune_depth=depth;first_discarded_depth=(*frontier.begin())->depth;first_prune_seconds=elapsed();}frontier.erase(frontier.begin());++beam_pruned;')
    source=source.replace('o<<"{\\"frontier_cap\\":"',
        'o<<"{\\"first_prune_depth\\":"<<first_prune_depth<<",\\"first_discarded_depth\\":"<<first_discarded_depth<<",\\"first_prune_seconds\\":"<<first_prune_seconds<<",\\"frontier_cap\\":"')
    (ROOT/'scripts/bfb1374_refill.cpp').write_text(source)

def run(plant, tag, cap, width=20000, key=None, original=False):
    assert pin(G/'refill')==read(R/'FREEZE.json')['binary']
    ip=serialize(plant,tag,cap,width,key); op=G/'outputs'/(tag+'.json')
    child=timed([FROZEN/'refill' if original else G/'refill',ip,op],tag,cap+10)
    d=read(op)
    if child['watchdog_timeout']: d['status']='CAPPED'
    files=[pin(ip),pin(op)]
    for suffix in ('.texts.jsonl','.certificates.jsonl'):
        p=Path(str(op)+suffix)
        if p.exists(): files.append(pin(p))
    summary={k:v for k,v in d.items() if k not in ('solutions','root_domains','best','certified_best')}
    checkpoint('SEAL_'+tag,plant=plant,tag=tag,cap=cap,width=width,child=child,files=files,**summary)
    print(json.dumps(dict(sealed=tag,certificates=d['distinct_texts'],status=d['status'],
                          first=d['first_certificate_seconds'],pruned=d['beam_pruned'])),flush=True)
    return d

def records(tag):
    path=G/'outputs'/(tag+'.json.texts.jsonl')
    return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

def stage0():
    clock('stage0_before'); rows=[]
    for tag,original in [('TOY_ORIGINAL1370',True),('TOY',False)]:
        d=run('toy',tag,120,0,original=original); assert d['status']=='ALL' and d['distinct_texts']==1
        rows.append(records(tag)[0]['witness']['plaintext'])
    expected=read(OLD/'outputs/TOY_LM.json')['certified_best']['plaintext']
    assert rows[0]==rows[1]==expected
    ref=read(ROOT/'generated/fb1367/outputs/TOY_NEW.json')
    p=packet('toy'); texts=set()
    for v in ref['solutions']:
        n=p['n']; a=p['a']; k=dict(q=v[a*n:],T=[[(z+n-1)%n for z in v[x*n:(x+1)*n]] for x in range(a)])
        text=decrypt(p['ciphertext'],k,n,a)
        if text is not None: texts.add(tuple(map(tuple,text)))
    assert texts=={tuple(map(tuple,expected))}
    checks=[]
    for plant in ('en0','en1','fi0','fi1'):
        w=known(plant); p=packet(plant); verify(p,w)
        d=run(plant,'ROUND_'+plant,15,key=w); got=records('ROUND_'+plant)
        assert d['distinct_texts']==1 and got[0]['witness']['plaintext']==w['plaintext']
        verify(p,got[0]['witness']); checks.append(dict(plant=plant,messages=9,characters=1027))
    checkpoint('CORRECTNESS',status='PASS',toy_set_equal_1367_1368_1370=True,toy_texts=1,roundtrips=checks)
    run('fi0','REPLAY_fi0',60)
    # Development correctness replay is sealed before answer comparison.
    row=grade('fi0','REPLAY_fi0')
    passed=row['true_text_seen']
    checkpoint('STAGE0',status='PASS' if passed else 'STOP',reason='fi0 exact text certified' if passed else 'fi0 exact text not certified within frozen60s',result=row)

def commit_seals(stage):
    paths=['scripts/bfb1374_run.py','scripts/bfb1374_refill.cpp','results/blankbest_1374_20261117']
    timed(['git','add','--',*paths],stage+'_add',30)
    timed([PY,'scripts/check_artifact_budget.py'],stage+'_budget',30)
    timed(['git','diff','--cached','--check'],stage+'_diff',30)
    timed(['git','-c','pack.threads=1','commit','-m','BLANKBEST1374: seal '+stage+' outputs before grading'],stage+'_commit',60)

def grade(plant,tag):
    seal=read(R/('SEAL_'+tag+'.json'))
    for f in seal['files']: assert pin(ROOT/f['path'])==f
    p=packet(plant); out=records(tag); tops=[]
    for r in out:
        w=r['witness']; verify(p,w); S=score(w['plaintext'],p,5); old=score(w['plaintext'],p,4)
        assert abs(S-w['S_unknown_mean'])<1e-10
        tops.append(dict(S=S,old4=old,record=r))
    assert all(x['S']>=y['S'] for x,y in zip(tops,tops[1:]))
    gap=tops[0]['S']-tops[1]['S'] if len(tops)>1 else None
    returned=bool(tops) and (len(tops)==1 or gap>read(R/'FREEZE.json')['margin'])
    null=plant.startswith('null'); truth=None if null else known(plant)['plaintext']
    truthhash=hashlib.sha256(bytes(sum(truth,[]))).hexdigest() if truth else None
    hist=collections.Counter(); true_meta=None; oldaccept=0; oldfalse=0; count=0
    meta=G/'outputs'/(tag+'.json.certificates.jsonl')
    if meta.exists():
        for line in meta.open():
            row=json.loads(line); count+=1; oldaccept+=row['old4']>=-2.46
            if row['text_sha256']==truthhash: true_meta=row
    assert count==seal['distinct_texts']
    correct=lambda t:sum(x==y for a,b in zip(t,truth) for x,y in zip(a,b)) if truth else None
    for t in tops:
        c=correct(t['record']['witness']['plaintext']); hist[str(c)]+=1
        oldfalse+=t['old4']>=-2.46 and c is not None and c<1007
    topcorrect=correct(tops[0]['record']['witness']['plaintext']) if tops else None
    rank=None
    if true_meta:
        rank=1+sum(json.loads(line)['S']>true_meta['S']+1e-10 for line in meta.open())
    # The historical1360 selection is unique accepted text across the full run.
    oldverdict='accept' if oldaccept==1 else 'abstain' if oldaccept>1 else 'none'
    row=dict(plant=plant,tag=tag,certified_texts=count,retained_texts=len(tops),
             first_certificate_seconds=seal['first_certificate_seconds'],status=seal['status'],
             native_seconds=seal['elapsed_seconds'],frontier_cap=seal['frontier_cap'],
             frontier_hit=seal['beam_pruned']>0,beam_pruned=seal['beam_pruned'],
             first_prune_depth=seal['first_prune_depth'],first_prune_seconds=seal['first_prune_seconds'],
             first_discarded_depth=seal['first_discarded_depth'],frontier_peak=seal['frontier_peak'],
             top_S_correct=topcorrect,returned=returned,returned_correct=topcorrect if returned else None,
             outcome='returned' if returned else 'abstain' if tops else 'none',gap=gap,
             true_text_seen=true_meta is not None,true_S_rank=rank,
             true_discovery_rank=true_meta['rank'] if true_meta else None,
             true_discovery_seconds=true_meta['seconds'] if true_meta else None,
             pass_98_equivalent=bool(returned and not null and topcorrect>=1007),
             residuals_ciphertext_equivalent=bool(returned and not null),
             all_retained_keys_independently_reencrypt=True,
             rule1360_verdict=oldverdict,rule1360_accepted_texts=oldaccept,
             rule1360_top_S_accept=bool(tops and tops[0]['old4']>=-2.46),
             rule1360_false_accepts_retained=oldfalse,
             S_false_accept=bool(returned and not null and topcorrect<1007),
             null_clean=(not returned or tops[0]['old4'] < -2.46) if null else None,
             null_A27v3_returned_readable=bool(null and returned and tops[0]['old4'] >= -2.46),
             retained_correct_histogram=dict(hist),selection_sealed_before_grading=True)
    checkpoint('GRADE_'+tag,**row); print(json.dumps(row),flush=True); return row

def stage1():
    assert read(R/'STAGE0.json')['status']=='PASS'; clock('stage1_before')
    for plant in ('en0','fi1'): run(plant,'PILOT_'+plant,900)
    commit_seals('pilot')
    rows=[grade(p,'PILOT_'+p) for p in ('en0','fi1')]
    go=any(r['certified_texts'] for r in rows)
    checkpoint('STAGE1',status='GO' if go else 'STOP',rows=rows)
    if not go:
        run('en0','LARGE_en0',900,100000); commit_seals('large_pilot')
        row=grade('en0','LARGE_en0'); checkpoint('LARGE_PILOT',status='STOP',result=row)

def stage2():
    assert read(R/'STAGE1.json')['status']=='GO'; clock('stage2_before')
    # Count all correctness calls too, then reserve both possible English
    # retries and the null. The owner's first drop is the repeated fi0 call.
    charged=sum(read(p)['elapsed_seconds'] for p in R.glob('SEAL_*.json'))
    pilot=read(R/'STAGE1.json')['rows']
    retry_en0=any(r['plant']=='en0' and r['status']=='CAPPED' and not r['certified_texts'] for r in pilot)
    reserve=900*(2+1+int(retry_en0))  # en1, null, possible en1 retry, en0 retry
    include_fi0=charged+reserve+900 <= 6300
    checkpoint('MAIN_BUDGET',charged_native_seconds=charged,reserved_seconds=reserve,
               include_fi0=include_fi0,first_drop='fi0',never_drop='null_en0',max_native_seconds=6300)
    plants=['en1']+(['fi0'] if include_fi0 else [])+['null_en0']
    for plant in plants: run(plant,'MAIN_'+plant,900)
    commit_seals('main')
    rows=[grade(p,'MAIN_'+p) for p in plants]
    prior=read(R/'STAGE1.json')['rows']
    for row in prior+rows:
        if row['plant'].startswith('en') and row['status']=='CAPPED' and not row['certified_texts']:
            charged=sum(read(p)['elapsed_seconds'] for p in R.glob('SEAL_*.json'))
            assert charged+900<=6300, 'SOLVER_BUDGET_REQUIRES_STOP'
            run(row['plant'],'LARGE_'+row['plant'],900,100000)
            commit_seals('large_'+row['plant']); rows.append(grade(row['plant'],'LARGE_'+row['plant']))
    byplant={r['plant']:r for r in prior+rows}
    if not include_fi0:
        byplant['fi0']=read(R/'GRADE_REPLAY_fi0.json')
    passed=all(byplant.get(p,{}).get('pass_98_equivalent',False) for p in ('en0','en1','fi0','fi1')) and byplant['null_en0']['null_clean']
    checkpoint('STAGE2',status='DEV_PASS' if passed else 'DEV_FAIL',rows=rows,selected=byplant)
    if passed:
        checkpoint('FRESH_HANDOFF',status='FROZEN_NOT_RUN_NO_JOB_REQUESTED',pipeline=read(R/'FREEZE.json'),
                   source='2 EN +2 FI unused alias-checked whole works; exclude1360/1362 fresh cases and all1370 training works',
                   setting='L1249 p29 A27 unknown names supplied readers449/1027 known full blank',
                   keys='fresh random legal keys; freeze source aliases, seed commitments and null before generation',
                   matched_null='one shuffled unknown-suffix control with prefixes intact',
                   cost_per_case_worker_seconds=900,max_workers=1,
                   success='>=1007/1027 correct and legal all-nine re-encryption certifying every residual; clean null',
                   sealing='seal all five complete selected outputs and commit before opening answers')

if __name__=='__main__':
    command=sys.argv[1]
    {'init':init,'stage0':stage0,'stage1':stage1,'stage2':stage2}[command]()
