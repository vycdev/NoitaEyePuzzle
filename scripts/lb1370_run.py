"""LMBEST1370: score selection and global beam refill on synthetic puzzles.
Regenerate: /Users/vycdev/eyeloop/venv/bin/python -B scripts/lb1370_run.py MODE
Writes only the paths authorized for step1370. Historical code is AST-extracted
without import side effects. No Eye data or fresh plants are opened.
"""
import os,sys
sys.dont_write_bytecode=True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[v]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time,unicodedata,urllib.request
from pathlib import Path
if sys.platform=='darwin':
    import ctypes
    ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
import numpy as np
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/lb1370';R=ROOT/'results/lmbest_1370_20261117'
ABC='abcdefghijklmnopqrstuvwxyz ';PY='/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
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
    assert elapsed<12600,'HARD_3_5_HOUR_CAP'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**x):write(R/(stage+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+stage),**x))
def defs(path,names):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','legal','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/ln1350_run.py',{'prefix'})
def physical(text,key,n):
    rs=readers(n,len(key['T']));pushes=[inverse([(v+1)%n for v in row]) for row in key['T']];out=[]
    for row in text:
        pos=inverse(key['q']);body=[]
        for x in row:body.append(pos.index(rs[x]));pos=[pushes[x][v] for v in pos]
        out.append(body)
    return out

def truth(tag):
    # Previously supplied-key controls are allowed dev witnesses, never fresh data.
    w=read(ROOT/f'generated/bf1369/outputs/ROUND_{tag}.json')['certified_best']
    return dict(key=dict(q=w['q'],T=w['T']),plaintext=w['plaintext'])
def packet(tag,quarter=False):return ROOT/f'generated/{"b25_1363" if quarter else "b2_1358"}/inputs/{tag}.json'
def bankread(path):
    it=iter(map(int,Path(path).read_text().split()));n=next(it);a=next(it);out=[]
    for x in range(a):out.append([tuple(next(it) for _ in range(n)) for j in range(next(it))])
    assert next(it,None) is None
    return out

def bankwrite(path,banks,n):
    with Path(path).open('w') as f:
        f.write(f'{n} {len(banks)}\n')
        for rows in banks:
            f.write(str(len(rows))+'\n')
            for row in rows:f.write(' '.join(map(str,row))+'\n')

def init():
    for sub in ('tmp','cache','inputs','outputs','banks','books'):(G/sub).mkdir(parents=True,exist_ok=True)
    R.mkdir(parents=True,exist_ok=True);(G/'.gitignore').write_text('*\n')
    assert not (R/'START.json').exists()
    start=dt.datetime.fromisoformat('2026-11-17T12:12:12+00:00');elapsed=(dt.datetime.now(dt.timezone.utc)-start).total_seconds()
    write(R/'START.json',dict(start_utc=start.isoformat(),recorded_utc=utc(),start_awake=awake()-elapsed,hard_cap_seconds=12600,workers=2,threads_per_worker=1))
    paths=['scripts/bf1369_refill.cpp','scripts/fb1367_refill.cpp','scripts/tt1298_search.cpp','generated/bf1369/refill','generated/bf1369/banks/oracle_plus50.bank','generated/bf1369/inputs/ORACLE_PLUS50.txt','generated/bf1369/outputs/ORACLE_PLUS50.json','generated/bf1369/outputs/ORACLE_PLUS50.json.texts.jsonl','results/portfolio_1360_20261117/FREEZE.json']
    for tag in ('EN1','FI_a','EN_a','FI0'):
        paths += [f'generated/bf1369/inputs/ROUND_{tag}.txt',f'generated/bf1369/outputs/ROUND_{tag}.json',str(packet(tag).relative_to(ROOT)),f'generated/b2_1358/banks/{tag}_d2_deg.bank']
    paths += ['generated/b25_1363/inputs/EN_a.json','generated/b25_1363/banks/EN_a_d2_deg.bank']
    paths += [f'generated/b2_1358/lm_{la}.{ext}' for la in ('en','fi') for ext in ('bin','npz')]
    checkpoint('PINS',status='PASS',read_only=[pin(ROOT/p) for p in paths],allowed_training_registry='results/tcladder_1283_20261110/SOURCES.json',write_scope=['scripts/lb1370_*','generated/lb1370','results/lmbest_1370_20261117','notes/LMBEST_20261117.md','notes/pending/step1370_IDEAS_ROWS.md'])

def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzleResearch/1370 (public corpus download)'})
    with urllib.request.urlopen(req,timeout=60) as f:return f.read()

def train():
    clock('stage0b_before');registry=read(ROOT/'results/tcladder_1283_20261110/SOURCES.json');books=[b for b in registry['books'] if b['language']=='en' and b['role'] in ('train','heldout')]
    for bid,title,src in [(11940,'Seitsemän veljestä','results/near_class_replication_20261025/generated/sources/pg11940.txt'),(36190,'Välskärin kertomuksia 1','results/near_class_recovery_gate_20261025/generated/sources/pg36190.txt')]:
        books.append(dict(id=f'PG:{bid}',title=title,language='fi',index=bid,role='reserved1370',url=f'https://www.gutenberg.org/ebooks/{bid}',local=src,PG_aliases=[bid]))
    extra=read(ROOT/'results/rowgate_1351_20261117/SOURCES.json')
    excluded=[b for b in extra['exclusions']['books'] if b.get('role') not in ('train','heldout','validation')]+extra['books']
    excluded+=read(ROOT/'results/bank2_1358_20261117/FRESH_SOURCE_SELECTION.json')['books']
    # These exact whole works were reserved apart from plant works in1283.
    alias=lambda s:''.join(c for c in normalize(s) if c.isalpha())
    forbidden={alias(t) for b in excluded for t in b.get('title_aliases',[b['title']])}
    assert not {b['id'] for b in books}&{b['id'] for b in excluded}
    assert not {j for b in books for j in b.get('PG_aliases',[])}&{j for b in excluded for j in b.get('PG_aliases',[])}
    assert not forbidden&{alias(b['title']) for b in books}
    training=[];texts={la:[] for la in ('en','fi')}
    for b in books:
        dest=G/'books'/(b['language']+str(b['index'])+'.txt');raw=G/'books'/(dest.stem+'.raw')
        if not raw.exists():
            if b.get('local'):shutil.copyfile(ROOT/b['local'],raw)
            else:
                bid=b['PG_aliases'][0];url='https://gutenberg.pglaf.org/'+'/'.join(str(bid)[:-1])+'/'+str(bid)+'/'+str(bid)+'-0.txt'
                raw.write_bytes(fetch(url))
        value=raw.read_text(errors='replace')
        if b['id'].startswith('WS:'):
            from bs4 import BeautifulSoup
            soup=BeautifulSoup(value,'html.parser');body=soup.select_one('.mw-parser-output');assert body is not None
            for t in body.select('script,style,.mw-editsection,.ws-noexport,.noprint'):t.decompose()
            value=body.get_text(' ',strip=True)
        else:
            value=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',value,maxsplit=1,flags=re.I)[-1]
            value=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',value,maxsplit=1,flags=re.I)[0]
        value=normalize(value);assert len(value)>10000;dest.write_text(value+'\n');texts[b['language']].append(value)
        training.append(dict(id=b['id'],title=b['title'],language=b['language'],url=b['url'],previous_role=b['role'],raw=pin(raw),normalized=pin(dest)))
    outputs=[]
    for la,works in texts.items():
        previous=None
        for order in range(1,6):
            counts=np.zeros(27**order,dtype=np.int32)
            for text in works:
                seq=np.fromiter((ABC.index(c) for c in text),np.int64);ix=np.zeros(len(seq)-order+1,np.int64)
                for j in range(order):ix=ix*27+seq[j:j+len(ix)]
                counts+=np.bincount(ix,minlength=len(counts)).astype(np.int32)
            arr=counts.reshape((-1,27))
            if order==1:prob=(counts.astype(float)+.1)/(counts.sum()+2.7)
            else:
                back=np.tile(previous,27).reshape((-1,27))
                prob=((arr+10*back)/(arr.sum(axis=1,keepdims=True)+10)).ravel()
            previous=prob
            file=G/f'S_{la}_{order}.npy';np.save(file,np.log(prob));outputs.append(pin(file))
        with (G/f'S_{la}.bin').open('wb') as f:
            for order in range(1,6):np.load(G/f'S_{la}_{order}.npy').astype(np.float64).tofile(f)
        outputs.append(pin(G/f'S_{la}.bin'))
    checkpoint('S_FREEZE',status='FROZEN_BEFORE_ANY_GRADING',order=5,alphabet=ABC,smoothing='recursive interpolation concentration10; unigram alpha0.1; separate works do not cross',scoring='mean conditional log probability over every unknown character, history uses all preceding up to4 characters within its message',alias_scope='Exact provider IDs, numeric aliases and normalized whole-title aliases excluded against1351 source lineage and1358 public source selections; original1283 train/heldout and two Finnish novels reserved1370. No fresh packets or answers opened. Future handoff must exclude these works.',training=training,excluded_source_rows=len(excluded),alias_registry_pins=[pin(ROOT/'results/rowgate_1351_20261117/SOURCES.json'),pin(ROOT/'results/bank2_1358_20261117/FRESH_SOURCE_SELECTION.json')],tables=outputs,original_score=dict(order=4,threshold=-2.46,untouched=True,tables=[pin(ROOT/f'generated/b2_1358/lm_{la}.npz') for la in ('en','fi')]),driver=pin(Path(__file__)))

def serialize(p,tag,cap,bank=None,key=None,bestfirst=False,beam_width=20000):
    n=p['n'];a=p['a'];states,edges,obs=prefix(p);k=key or dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
    lines=[' '.join(map(str,[n,a,4,cap,0,1350,0])),' '.join(map(str,k['q']))]+[' '.join(map(str,row)) for row in k['T']]
    lines += [f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,row)) for row in edges+obs]+['0',str(len(p['ciphertext']))]
    for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    lines += [str(ROOT/f'generated/b2_1358/lm_{p["language"]}.bin'),'0']
    lines += [str(bank) if bank else '-']
    if bestfirst:lines += [str(G/f'S_{p["language"]}.bin'),str(beam_width)]
    ip=G/'inputs'/(tag+'.txt');ip.write_text('\n'.join(lines)+'\n');return ip

def wave(configs):
    assert 1<=len(configs)<=2;active=[]
    try:
        for c in configs:
            tag=c['tag'];clock('launch_'+tag,True);p=c.get('p') or read(c['packet']);ip=serialize(p,tag,c['cap'],c.get('bank'),c.get('key'),c.get('bestfirst',False),c.get('beam_width',20000));op=G/'outputs'/(tag+'.json');assert not op.exists()
            binary=G/'refill' if c.get('bestfirst') else ROOT/'generated/bf1369/refill'
            argv=list(map(str,[binary,ip,op,'keys']));fd=(G/'tmp'/(tag+'.log')).open('w');beg=awake();child=subprocess.Popen(argv,cwd=ROOT,stdout=fd,stderr=subprocess.STDOUT)
            active.append((child,c,fd,beg,op,ip));event('CHILDREN',event='launch',tag=tag,pid=child.pid,cap=c['cap'],argv=argv)
        while active:
            for item in active[:]:
                child,c,fd,beg,op,ip=item
                if child.poll() is None and awake()-beg>c['cap']+20:child.kill()
                if child.poll() is None:continue
                child.wait();fd.close();active.remove(item);event('CHILDREN',event='reap',tag=c['tag'],pid=child.pid,returncode=child.returncode,seconds=awake()-beg)
                assert child.returncode==0,(c['tag'],(G/'tmp'/(c['tag']+'.log')).read_text()[-2000:])
                out=read(op);stream=Path(str(op)+'.texts.jsonl');summary={k:v for k,v in out.items() if k not in ('best','certified_best','root_domains','solutions')}
                checkpoint('SEAL_'+c['tag'],**summary,output=pin(op),stream=pin(stream) if stream.exists() else None,input=pin(ip),cap=c['cap'],plant=c.get('plant'),bestfirst=c.get('bestfirst',False),bank=pin(c['bank']) if c.get('bank') else None)
            if active:time.sleep(2)
    finally:
        for child,c,fd,beg,op,ip in active:
            if child.poll() is None:child.kill()
            child.wait();fd.close();event('CHILDREN',event='reap',tag=c['tag'],pid=child.pid,returncode=child.returncode,terminated=True)

def rounds():
    clock('stage0a_before');rows=[]
    for tag in ('EN1','FI_a','EN_a','FI0'):
        p=read(packet(tag));ans=truth(tag);k=ans['key'];text=ans['plaintext']
        assert legal(k,29,27) and encrypt(text,k,29)==p['ciphertext'] and physical(text,k,29)==p['ciphertext'] and decrypt(p['ciphertext'],k,29)==text and certificate(p,k,text)
        wave([dict(tag='ROUND_'+tag,packet=packet(tag),cap=30,key=k)])
        assert read(G/'outputs'/('ROUND_'+tag+'.json'))['certified_best']['plaintext']==text
        rows.append(dict(plant=tag,messages=9,characters=1027,roundtrip=True))
    checkpoint('ROUNDTRIPS',status='PASS',rows=rows)

def fi():
    clock('stage0d_before');p=read(packet('FI_a'));true=truth('FI_a')['key'];rng=random.Random(137000050);banks=[]
    for x,row in enumerate(true['T']):
        values={tuple(row)}
        while x and len(values)<51:
            r=list(range(p['n']))
            for _ in range(2):u,v=rng.sample(range(p['n']),2);r[u],r[v]=r[v],r[u]
            if all((r[z]+1)%p['n']!=p['readers'][x] for z in p['readers']):values.add(tuple(r))
        banks.append(sorted(values))
    path=G/'banks/FI_a_plus50.bank';bankwrite(path,banks,p['n'])
    checkpoint('FI_ORACLE',status='FROZEN',seed=137000050,construction='unchanged1369: true row plus50 distinct random legal two-transposition rows per nonzero letter, sorted; row0 identity',bank=pin(path),row_counts=list(map(len,banks)))
    wave([dict(tag='FI_STAGE0',plant='FI_a',packet=packet('FI_a'),cap=300,bank=path)])

_TABLES={}
def tables(language,order):
    k=(language,order)
    if k not in _TABLES:
        if order==4:
            with np.load(ROOT/f'generated/b2_1358/lm_{language}.npz') as d:_TABLES[k]=[d[f'lp{i}'].ravel() for i in range(1,5)]
        else:_TABLES[k]=[np.load(G/f'S_{language}_{i}.npy',mmap_mode='r') for i in range(1,6)]
    return _TABLES[k]
def batchscore(texts,p,order):
    tab=tables(p['language'],order);scores=np.zeros(len(texts));unknown=0
    for b,cr in enumerate(p['crib']):
        text=np.array([t[b] for t in texts]);ix=np.zeros(len(texts),np.int64)
        for t,forced in enumerate(cr):
            ix=(ix%(27**(order-1)))*27+text[:,t]
            if forced is None:scores+=tab[min(t+1,order)-1][ix];unknown+=1
    return scores/unknown

def auditbatch(batch,p,allowed=None):
    n=p['n'];a=p['a'];B=len(batch);idx=np.arange(B);T=np.array([k['T'] for k in batch]);q=np.array([k['q'] for k in batch]);identity=np.arange(n)
    assert np.all(np.sort(T,axis=2)==identity) and np.all(np.sort(q,axis=1)==identity) and np.all(T[:,0,:]==identity)
    support=np.count_nonzero(T!=identity,axis=2);assert np.all(np.isin(support,[0,3,4]))
    assert np.all((support!=4)|np.all(np.take_along_axis(T,T,axis=2)==identity,axis=2))
    rs=np.array(p['readers']);assert np.all((T[:,:,rs]+1)%n!=rs[None,:,None])
    if allowed is not None:assert all(tuple(k['T'][x]) in allowed[x] for k in batch for x in range(a))
    for b,ct in enumerate(p['ciphertext']):
        text=np.array([k['plaintext'][b] for k in batch]);assert text.shape==(B,len(ct)) and np.all((text>=0)&(text<a));deck=q.copy()
        for t,y in enumerate(ct):
            x=text[:,t];assert np.all(deck[idx,rs[x]]==y)
            if p['crib'][b][t] is not None:assert np.all(x==p['crib'][b][t])
            deck=np.take_along_axis(deck,(T[idx,x,:]+1)%n,axis=1)

def scorestream(tag,p,stream,bank=None):
    clock('score_'+tag);scored=G/'outputs'/(tag+'_scores.jsonl');tops={4:[],5:[]};cnt=0;oldaccepts=0
    allowed=[set(b) for b in bankread(bank)] if bank else None
    with scored.open('w') as out:
        def process(rows):
            nonlocal cnt,oldaccepts
            witnesses=[r['witness'] for r in rows];auditbatch(witnesses,p,allowed);texts=[w['plaintext'] for w in witnesses]
            scores={k:batchscore(texts,p,k) for k in (4,5)}
            for i,w in enumerate(witnesses):
                if 'S_unknown_mean' in w:assert abs(w['S_unknown_mean']-scores[5][i])<1e-9
            for i,r in enumerate(rows):
                h=hashlib.sha256(json.dumps(texts[i],separators=(',',':')).encode()).hexdigest()
                rec=dict(rank=r['rank'],text_sha256=h,score4=float(scores[4][i]),S=float(scores[5][i]),old_accept=bool(scores[4][i]>=-2.46))
                oldaccepts+=rec['old_accept'];out.write(json.dumps(rec)+'\n');cnt+=1
                for k,field in ((4,'score4'),(5,'S')):
                    val=dict(score=rec[field],rank=r['rank'],text_sha256=h,witness=witnesses[i]);tops[k].append(val);tops[k].sort(key=lambda v:(-v['score'],v['text_sha256']));tops[k]=tops[k][:2]
        batch=[]
        if Path(stream).exists():
            with Path(stream).open() as f:
                for line in f:
                    batch.append(json.loads(line))
                    if len(batch)==128:process(batch);batch=[]
            if batch:process(batch)
    selection=dict(count=cnt,old_accepts=oldaccepts,top4=tops[4],topS=tops[5],scored=pin(scored),all_texts_legally_reencrypt=True)
    write(G/'outputs'/(tag+'_selection.json'),selection)
    checkpoint('SCORE_'+tag,count=cnt,old_accepts=oldaccepts,top4=[{k:v for k,v in x.items() if k!='witness'} for x in tops[4]],topS=[{k:v for k,v in x.items() if k!='witness'} for x in tops[5]],scores=pin(scored),selection=pin(G/'outputs'/(tag+'_selection.json')),all_texts_legally_reencrypt=True)
    return selection

def selection():
    clock('stage0c_d_selection_before');rows=[];wrong_top_gaps=[]
    for plant,tag,stream,bank in [('EN1','EN_STAGE0',ROOT/'generated/bf1369/outputs/ORACLE_PLUS50.json.texts.jsonl',ROOT/'generated/bf1369/banks/oracle_plus50.bank'),('FI_a','FI_STAGE0',G/'outputs/FI_STAGE0.json.texts.jsonl',G/'banks/FI_a_plus50.bank')]:
        p=read(packet(plant));sel=read(G/'outputs'/(tag+'_selection.json')) if (R/('SCORE_'+tag+'.json')).exists() else scorestream(tag,p,stream,bank);ans=truth(plant);texts=[ans['plaintext']];true_scores={4:float(batchscore(texts,p,4)[0]),5:float(batchscore(texts,p,5)[0])};diag={}
        truehash=hashlib.sha256(json.dumps(ans['plaintext'],separators=(',',':')).encode()).hexdigest()
        true_in_stream=False
        accepted_ranks=set()
        for order,field in ((4,'score4'),(5,'S')):
            count=equal=0;best=None
            with (G/'outputs'/(tag+'_scores.jsonl')).open() as f:
                for line in f:
                    r=json.loads(line)
                    if order==4 and r['old_accept']:accepted_ranks.add(r['rank'])
                    if r['text_sha256']==truehash:true_in_stream=True;continue
                    count+=r[field]>true_scores[order]+1e-10;equal+=abs(r[field]-true_scores[order])<=1e-10
                    if best is None or r[field]>best:best=r[field]
            diag[str(order)]=dict(true_score=true_scores[order],rank=1+count,wrong_better=count,ties=equal,best_wrong_score=best,margin=None if best is None else true_scores[order]-best)
        accepted_correct=[]
        if accepted_ranks:
            with Path(stream).open() as f:
                for line in f:
                    rank=int(line.split(',',1)[0].split(':',1)[1])
                    if rank in accepted_ranks:
                        text=json.loads(line)['witness']['plaintext']
                        accepted_correct.append(sum(x==y for aa,bb in zip(text,ans['plaintext']) for x,y in zip(aa,bb)))
        top=sel['topS'][0] if sel['topS'] else None
        if len(sel['topS'])>1 and all(x['text_sha256']!=truehash for x in sel['topS']):
            wrong_top_gaps.append(sel['topS'][0]['score']-sel['topS'][1]['score'])
        rows.append(dict(plant=plant,certified_wrong_texts=sel['count']-int(true_in_stream),true_in_stream=true_in_stream,scores=diag,top_S_stream_correct=sum(x==y for aa,bb in zip(top['witness']['plaintext'],ans['plaintext']) for x,y in zip(aa,bb)) if top else None,old_accepts=sel['old_accepts'],old_false_accepts=sum(c<1007 for c in accepted_correct),old_accepted_correct_histogram=dict(collections.Counter(accepted_correct))))
    go=any(r['scores']['5']['rank']==1 and r['scores']['5']['ties']==0 for r in rows)
    # Calibrate using the wrong-only lists as negative selections: require a
    # larger top-two gap than either observed wrong-only winner. This remains
    # development calibration, without a general false-accept guarantee.
    gaps=[r['scores']['5']['margin'] for r in rows if r['scores']['5']['rank']==1 and r['scores']['5']['margin'] is not None and r['scores']['5']['margin']>0]
    margin=max(wrong_top_gaps,default=0)+1e-10 if go else None
    checkpoint('STAGE0',status='GO' if go else 'STOP',selection_gap=rows,margin=margin,margin_calibration='max observed top-two S gap on Stage0 wrong-only lists plus1e-10; no population false-accept claim',wrong_only_top_gaps=wrong_top_gaps,positive_selection_gaps=gaps,decoder='topS certified distinct text; abstain if runner-up gap <= calibrated margin; one certified text has infinite gap; no S absolute cutoff added',development_only=True)
    print(json.dumps(read(R/'STAGE0.json')),flush=True)

def en_score():
    scorestream('EN_STAGE0',read(packet('EN1')),ROOT/'generated/bf1369/outputs/ORACLE_PLUS50.json.texts.jsonl',ROOT/'generated/bf1369/banks/oracle_plus50.bank')

def oraclebank(plant):return ROOT/'generated/bf1369/banks/oracle_plus50.bank' if plant=='EN1' else G/'banks/FI_a_plus50.bank'

def toy():
    assert read(R/'STAGE0.json')['status']=='GO';clock('stage1_toy_before')
    n,a=7,3;rs=readers(n,a);banks=[[list(range(n))]]
    for x in (1,2):banks.append([list(p) for p in itertools.permutations(range(n)) if defect(p) in (0,2) and all((p[r]+1)%n!=rs[x] for r in rs)])
    rng=random.Random(135000);key=dict(q=list(range(n)),T=[list(range(n)),rng.choice(banks[1]),rng.choice(banks[2])]);rng.shuffle(key['q'])
    text=[[1,2,1,0,2,1],[2,1,0,1,2,0]];p=dict(n=n,a=a,readers=rs,language='en',crib=[r[:3]+[None]*3 for r in text],ciphertext=encrypt(text,key,n,a));write(G/'inputs/toy.json',p)
    bp=G/'banks/toy.bank';bankwrite(bp,banks,n)
    k=dict(q=[-1 if i<3 else v for i,v in enumerate(key['q'])],T=[list(range(n)),[-1]*n,[-1]*n])
    wave([dict(tag='TOY_DFS',p=p,cap=120,bank=bp,key=k),dict(tag='TOY_BEAM',p=p,cap=120,bank=bp,key=k,bestfirst=True,beam_width=0)])
    def textset(tag):
        sp=G/'outputs'/(tag+'.json.texts.jsonl')
        return {tuple(tuple(row) for row in json.loads(line)['witness']['plaintext']) for line in sp.read_text().splitlines()} if sp.exists() else set()
    dfs=textset('TOY_DFS');beam=textset('TOY_BEAM');brute=set();trials=0;valid=0
    for names in itertools.permutations(key['q'][:3]):
        q=list(names)+key['q'][3:]
        for r1,r2 in itertools.product(banks[1],banks[2]):
            trials+=1;kk=dict(q=q,T=[list(range(n)),r1,r2]);out=decrypt(p['ciphertext'],kk,n,a)
            if out is None:continue
            if not all(x is None or y==x for cr,row in zip(p['crib'],out) for x,y in zip(cr,row)):continue
            assert physical(out,kk,n)==p['ciphertext'];valid+=1;brute.add(tuple(tuple(row) for row in out))
    assert dfs==beam==brute and brute
    for tag in ('TOY_DFS','TOY_BEAM'):assert read(G/'outputs'/(tag+'.json'))['status']=='ALL'
    seq=list(brute);scores=batchscore(seq,p,5);best=seq[int(np.argmax(scores))]
    selected=scorestream('TOY_BEAM',p,G/'outputs/TOY_BEAM.json.texts.jsonl',bp)
    assert tuple(tuple(row) for row in selected['topS'][0]['witness']['plaintext'])==best
    # A less-anchored companion makes score ordering nontrivial while keeping
    # the same seven-card exhaustive candidate universe and public toy text.
    p['crib']=[row[:1]+[None]*5 for row in text]
    wave([dict(tag='TOY_MULTI_DFS',p=p,cap=120,bank=bp,key=k),dict(tag='TOY_MULTI_BEAM',p=p,cap=120,bank=bp,key=k,bestfirst=True,beam_width=0)])
    multi=set();multivalid=0
    for names in itertools.permutations(key['q'][:3]):
        q=list(names)+key['q'][3:]
        for r1,r2 in itertools.product(banks[1],banks[2]):
            kk=dict(q=q,T=[list(range(n)),r1,r2]);out=decrypt(p['ciphertext'],kk,n,a)
            if out is None or not all(x is None or y==x for cr,row in zip(p['crib'],out) for x,y in zip(cr,row)):continue
            assert physical(out,kk,n)==p['ciphertext'];multivalid+=1;multi.add(tuple(tuple(row) for row in out))
    assert multi==textset('TOY_MULTI_DFS')==textset('TOY_MULTI_BEAM')
    for tag in ('TOY_MULTI_DFS','TOY_MULTI_BEAM'):assert read(G/'outputs'/(tag+'.json'))['status']=='ALL'
    scored=scorestream('TOY_MULTI_BEAM',p,G/'outputs/TOY_MULTI_BEAM.json.texts.jsonl',bp)
    seq=list(multi);scores=batchscore(seq,p,5)
    assert abs(scored['topS'][0]['score']-float(max(scores)))<1e-10
    checkpoint('TOY',status='PASS',seed=135000,brute_candidates=trials,brute_valid_keys=valid,distinct_texts=len(brute),companion=dict(distinct_texts=len(multi),brute_valid_keys=multivalid),uncapped_set_equal=True,top_S_equals_brute=True,native_S_matches_independent_Python=True,binary=pin(G/'refill'),source=pin(ROOT/'scripts/lb1370_refill.cpp'))

def grade(tag,plant=None,quarter=False):
    p=read(packet(plant or 'EN1',quarter));op=G/'outputs'/(tag+'.json');seal=read(R/('SEAL_'+tag+'.json'));assert pin(op)==seal['output'];sp=Path(str(op)+'.texts.jsonl');assert (pin(sp) if sp.exists() else None)==seal['stream']
    sel=scorestream(tag,p,sp,ROOT/seal['bank']['path'] if seal['bank'] else None);top=sel['topS'];margin=read(R/'STAGE0.json')['margin']
    gap=top[0]['score']-top[1]['score'] if len(top)>1 else None
    returned=bool(top) and (len(top)==1 or gap>margin)
    checkpoint('DECISION_'+tag,rule='topS certified text; top-two margin',returned=returned,margin=margin,observed_gap=gap,top_score=top[0]['score'] if top else None,top_text_sha256=top[0]['text_sha256'] if top else None)
    ans=truth(plant) if plant else None;hist=collections.Counter();best_correct=None;top_correct=None;oldfalse=0;exact=False
    if ans and sp.exists():
        if quarter:assert encrypt(ans['plaintext'],ans['key'],p['n'])==p['ciphertext']
        with sp.open() as f,(G/'outputs'/(tag+'_scores.jsonl')).open() as sf:
            for line,sl in zip(f,sf):
                r=json.loads(line);sc=json.loads(sl);w=r['witness'];c=sum(x==y for aa,bb in zip(w['plaintext'],ans['plaintext']) for x,y in zip(aa,bb));hist[c]+=1;best_correct=max(c,best_correct or 0);oldfalse+=sc['old_accept'] and c<1007;exact|=c==1027
                if top and sc['text_sha256']==top[0]['text_sha256']:top_correct=c
    row=dict(tag=tag,plant=plant,distinct_texts=sel['count'],native_seconds=seal['elapsed_seconds'],nodes=seal['nodes'],best_correct=best_correct,top_S_correct=top_correct,returned=returned,returned_correct=top_correct if returned else None,top_S=top[0]['score'] if top else None,runner_up_gap=gap,required_margin=margin,old_accepts=sel['old_accepts'],old_false_accepts=oldfalse,S_false_accept=bool(returned and ans and top_correct<1007),true_text_reached=exact,correct_histogram=dict(hist),all_outputs_sealed_before_grading=True,all_texts_exactly_reencrypt=True,beam_pruned=seal.get('beam_pruned'),frontier_peak=seal.get('frontier_peak'),peak_rss_bytes=seal.get('peak_rss_bytes'))
    checkpoint('GRADE_'+tag,**row);print(json.dumps(row),flush=True);return row

def pilot():
    assert read(R/'STAGE0.json')['status']=='GO' and read(R/'TOY.json')['status']=='PASS';clock('stage1_pilot_before')
    configs=[]
    for plant in ('EN1','FI_a'):
        for arm in ('BEAM','DFS'):configs.append(dict(tag=plant+'_'+arm,plant=plant,packet=packet(plant),cap=900,bank=oraclebank(plant),bestfirst=arm=='BEAM'))
    checkpoint('PILOT_FREEZE',status='FROZEN_BEFORE_GRADING',binary=pin(G/'refill'),source=pin(ROOT/'scripts/lb1370_refill.cpp'),driver=pin(Path(__file__)),S=pin(R/'S_FREEZE.json'),beam_width=20000,frontier_memory_bytes=256<<20,priority='mean S over decided unknown characters +0.35*(decided unknown/total unknown); no-decided mean -3.5. Tie: more decided, greater depth, earlier serial.',branching='same prefix MRV then first needed inverse action cell; both value/complement arms exact',collapse='exact packed complete-text set; same semantics as1369',caps_seconds=900,calls=[dict(plant=c['plant'],arm=c['tag'].rsplit('_',1)[1],bank=pin(c['bank'])) for c in configs],decoder=read(R/'STAGE0.json')['decoder'],margin=read(R/'STAGE0.json')['margin'],go='A returned >=1007/1027 from BEAM on at least one oracle, with paired DFS not returning>=1007; every returned key certifies.')
    wave(configs[:2]);checkpoint('PILOT_WAVE1',status='SEALED')
    wave(configs[2:]);checkpoint('PILOT_WAVE2',status='SEALED')
    rows=[grade(c['tag'],c['plant']) for c in configs]
    good=lambda r:r['returned_correct'] is not None and r['returned_correct']>=1007
    go=any(good(rows[i]) and not good(rows[i+1]) for i in (0,2))
    checkpoint('STAGE1',status='GO' if go else 'STOP',rows=rows)

def realbanks():
    assert read(R/'STAGE1.json')['status']=='GO';clock('stage2_before')
    # The null uses this task's new input-only suffix shuffle and the EN1 bank.
    p=read(packet('EN1'));rng=random.Random(137000901);null=json.loads(json.dumps(p))
    for ct,cr in zip(null['ciphertext'],null['crib']):
        idx=[i for i,x in enumerate(cr) if x is None];vals=[ct[i] for i in idx];rng.shuffle(vals)
        for i,v in zip(idx,vals):ct[i]=v
    npth=G/'inputs/null.json';write(npth,null)
    configs=[dict(tag='REAL_EN1',plant='EN1',packet=packet('EN1'),cap=1200,bank=ROOT/'generated/b2_1358/banks/EN1_d2_deg.bank',bestfirst=True)]
    remaining=12600-clock('stage2_schedule')
    if remaining>=3000:configs.append(dict(tag='REAL_FI_a',plant='FI_a',packet=packet('FI_a'),cap=1200,bank=ROOT/'generated/b2_1358/banks/FI_a_d2_deg.bank',bestfirst=True))
    configs.append(dict(tag='REAL_NULL',plant=None,packet=npth,cap=1200,bank=ROOT/'generated/b2_1358/banks/EN1_d2_deg.bank',bestfirst=True))
    checkpoint('STAGE2_FREEZE',status='FROZEN',calls=[dict(tag=c['tag'],plant=c['plant'],input=pin(c['packet']),bank=pin(c['bank']),cap=1200) for c in configs],null_seed=137000901,null_rule='shuffle ciphertext unknown suffix separately within each message, preserve supplied prefixes and lengths; EN1 bank')
    wave(configs[:2]);checkpoint('REAL_WAVE1',status='SEALED')
    if len(configs)>2:wave(configs[2:])
    quarter=(12600-clock('stage2_EN_a_time_check'))>=2400
    if quarter:
        c=dict(tag='REAL_EN_a25',plant='EN_a',packet=packet('EN_a',True),cap=1200,bank=ROOT/'generated/b25_1363/banks/EN_a_d2_deg.bank',bestfirst=True)
        configs.append(c);wave([c])
    rows=[]
    for c in configs:
        if c['plant'] is None:
            rows.append(grade_null(c['tag'],npth))
        else:rows.append(grade(c['tag'],c['plant'],c['tag']=='REAL_EN_a25'))
    by={r['tag']:r for r in rows};go=all(by.get(t,{}).get('returned_correct',0) is not None and by.get(t,{}).get('returned_correct',0)>=1007 for t in ('REAL_EN1','REAL_FI_a')) and not by['REAL_NULL']['returned']
    checkpoint('STAGE2',status='SUCCESS' if go else 'FAIL',rows=rows,EN_a25_run=quarter)

def grade_null(tag,path):
    p=read(path);op=G/'outputs'/(tag+'.json');seal=read(R/('SEAL_'+tag+'.json'));assert pin(op)==seal['output'];sp=Path(str(op)+'.texts.jsonl');assert (pin(sp) if sp.exists() else None)==seal['stream']
    sel=scorestream(tag,p,sp,ROOT/seal['bank']['path']);top=sel['topS'];margin=read(R/'STAGE0.json')['margin'];gap=top[0]['score']-top[1]['score'] if len(top)>1 else None
    returned=bool(top) and (len(top)==1 or gap>margin)
    row=dict(tag=tag,plant=None,distinct_texts=sel['count'],returned=returned,returned_correct=None,top_S=top[0]['score'] if top else None,runner_up_gap=gap,required_margin=margin,old_accepts=sel['old_accepts'],native_seconds=seal['elapsed_seconds'],all_outputs_sealed_before_grading=True,all_texts_exactly_reencrypt=True)
    checkpoint('GRADE_'+tag,**row);return row

def fi_score():
    scorestream('FI_STAGE0',read(packet('FI_a')),G/'outputs/FI_STAGE0.json.texts.jsonl',G/'banks/FI_a_plus50.bank')

if __name__=='__main__':globals()[sys.argv[1]]()
