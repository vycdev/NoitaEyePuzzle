"""Frozen synthetic inputs, two-child dispatcher, seals and separate grading."""
from cr1242_io import *
for _k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[_k]='1'
from cr1242_stage0 import dump
from cr1242_model import packet,encrypt,decrypt,inverse_encrypt,legal,products
from cr1242_ties import DSU
import collections, math, random, re, subprocess, itertools, concurrent.futures

GEN=ROOT/'generated/cr1242';ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZ '
ENV={**os.environ,**{k:str(GEN/'tmp') for k in ['TMPDIR','TEMP','TMP']},'PYTHONPYCACHEPREFIX':str(GEN/'cache')}
BIN=GEN/'search'

def load(path,purpose='own frozen input'):
    return json.loads(read(path,purpose))

def spec():
    return load(GEN/'spec.json')

def language(lang):
    return load(GEN/f'lm_{lang}.json')

def prepare():
    checkpoint('stage3_prepare_inputs')
    p=packet(0)
    # Keep fixed law0 mechanical tables and the378tie contract plus anchor.
    s={k:p[k] for k in ['lengths','classes','sites','actions','windows']}
    (GEN/'spec.json').write_text(json.dumps(s))
    source=load(OUT/'SOURCES1242.json')['sources']
    for lang in ['EN','FI']:
        ps=[]
        for r in source:
            if r['language']==lang and r['role']=='development':ps+=load(r['path'],'reserved development prose only')['paragraphs']
        un=collections.Counter();bi=collections.Counter();tri=collections.Counter()
        for p in ps:
            vals=[ABC.index(c) for c in p]
            for t,z in enumerate(vals):
                a=vals[t-2] if t>=2 else 27;b=vals[t-1] if t else 27
                un[z]+=1;bi[b,z]+=1;tri[a,b,z]+=1
        table=[]
        for a in range(28):
            for b in range(28):
                bt=sum(bi[b,z] for z in range(27));tt=sum(tri[a,b,z] for z in range(27))
                for z in range(27):
                    pu=(un[z]+.1)/(sum(un.values())+2.7)
                    pb=(bi[b,z]+10*pu)/(bt+10)
                    pt=(tri[a,b,z]+10*pb)/(tt+10)
                    table.append(math.log(.7*pt+.2*pb+.1*pu))
        (GEN/f'lm_{lang}.json').write_text(json.dumps(table))
    # Preserve normalized paragraph provenance for the two neutral prefixes.
    d=DSU(s['lengths']);first={}
    for b,row in enumerate(s['classes']):
        for t,k in enumerate(row):
            if k in first:d.add((b,t),first[k])
            else:first[k]=(b,t)
    for b,end in [(5,51),(7,55)]:
        for t in range(5,end):d.add((b,t),(b,5+end-1-t))
    d.add((5,54),(7,58))
    prior=d.groups()
    (GEN/'plant_prior.json').write_text(json.dumps(prior))
    dump('SEARCH_PROTOCOL1242.json',dict(utc=utc(),kind='Lossless chronological constraint DFS with iterative discrepancy limits, not a beam. Every legal letter branch retained; truncated search is UNKNOWN.',
         constraints='Shared class values, one all-different83glyph naming, exact chronological products, incremental whole-window permutation relations, complete83component54/58bridge, independent leaf replay.',
         propagation='Singleton elimination; identical-domain Hall sets; exact bipartite matching every8branch levels and complete leaves; arc consistency on active copied-word transports; all9frontiers share class letter domains.',
         ordering='Minimum frontier letter-domain cardinality, most-repeated source class, body index; conditional development trigram score then alphabet index. Iterative sum-of-branch-ranks limits0..26*nclasses. No beam truncation, heuristic UNSAT or hash-only nogood.',
         selection='Maximum summed interpolated development conditional trigram score among full legal leaves seen by cap; lexical tie goes to first visited.',
         cap_seconds=600,workers=2,known_prefixes=dict(pilot49='49inner letters per body',L20='20inner letters per body',OT12='12inner letters in every body, all opening branches',R='none'),
         ladder='Four fresh development plants and two fresh legal iid source-matched nulls PER rung; distinct cohorts. Seal all18outputs before any ladder answer read. Pilot is separate and sealed/graded first.',
         plant_source='Untouched normalized paragraph-interior base windows with one-character margins. Then explicit S3class projection, shared openings/mask, two reversible palindrome neutral prefixes and XYZ/YXZ at51..53and55..57. These are edited synthetic source laws, not unedited natural messages. Decoder is not supplied the palindrome prior.',
         neutral_prefixes='First5common letters; body5positions5..50palindrome and body7positions5..54palindrome, thenXYZorYXZidentity triples; entry54/58tied. All27actions are involutions in law0.',
         success_owner='At least3of4 at>=98% surface characters, legal recovered key and full source contract, every residual certified by exact full re-encryption to identical ciphertext; nulls no readable output.',
         success_strict='Owner rule plus one global permutation of innerX/Y/Zonly, matching1238strict comparison. Exact text separately.',
         actual_condition='No fitted Eye access before powered R or OT12 and a new held-back4+4gate passes; no L20actual route.',
         pilot_rule='One fresh49plant must return a full legal>=98%recovery, else stop the primary ladder; further separately frozen synthetic development rounds may use Stage5.',
         objective_training='Only2development works per language; report-only authenticatedA27v3does not rank search.',
         rendering='ENDING1: aftercell49shift last alphabetic letter of each inner word by body index modulo26; keep spaces. Cipher consumes inner letters. Owner grades rendered surface and checks inverted/inner physical witness.',
         sources_independent_streams=True,root_discovery_skeleton='Not used. Main route uses the exactly replayed S3contract.'))
    print('Prepared fixed law0, language tables and600class canonical plant prior')

def surface(plain):
    out=[b.copy() for b in plain]
    for b,row in enumerate(plain):
        for t,z in enumerate(row):
            if t>=49 and z<26 and (t+1==len(row) or row[t+1]==26):out[b][t]=(z+b)%26
    return out

def plant(seed,lang,role='development',null=False):
    s=spec();source=load(OUT/'SOURCES1242.json')['sources']
    rs=[r for r in source if r['language']==lang and r['role']==role]
    rng=random.Random(seed);sr=random.Random(seed+1000000);kr=random.Random(seed+2000000)
    r=rs[sr.randrange(len(rs))];book=load(r['path'],'fresh planted prose source '+role)
    base=[];provenance=[]
    for n in s['lengths']:
        eligible=[(i,p) for i,p in enumerate(book['paragraphs']) if len(p)>=n+2]
        i,p=eligible[sr.randrange(len(eligible))];start=sr.randrange(1,len(p)-n)
        base.append([ABC.index(c) for c in p[start:start+n]])
        provenance.append(dict(paragraph=i,start=start,length=n,paragraph_length=len(p),strict_interior=True))
    groups=load(GEN/'plant_prior.json');plain=[b.copy() for b in base]
    fixed={}
    neutral=[23,24,25] if rng.randrange(2)==0 else [24,23,25]
    where={tuple(x):i for i,row in enumerate(groups) for x in row}
    for b,start in [(5,51),(7,55)]:
        for off,z in enumerate(neutral):
            k=where[b,start+off]
            if k in fixed:assert fixed[k]==z
            fixed[k]=z
    for i,row in enumerate(groups):
        b,t=row[0];z=fixed.get(i,rng.randrange(27) if null else base[b][t])
        for b,t in row:plain[b][t]=z
    assert legal(plain,s['classes'],s['actions'])
    key=list(range(83));kr.shuffle(key)
    ct=encrypt(plain,key,s['sites'],s['actions'])
    assert inverse_encrypt(plain,key,s['sites'],s['actions'])==ct
    return dict(seed=seed,language=lang,role=role,null=null,source=r['id'],source_sha256=r['sha256'],paragraph_windows=provenance,base_characters_edited=sum(x!=y for a,b in zip(base,plain) for x,y in zip(a,b)),plain=plain,surface=surface(plain),key=key,ct=ct)

def serialize(dest,ct,s,givens,cap=600,key=None,firstsat=False,mode=0):
    nc=1+max(v for row in s['classes'] for v in row)
    values=[-1]*nc
    for (b,t),z in givens.items():
        k=s['classes'][b][t]
        if values[k]>=0 and values[k]!=z:raise ValueError('inconsistent supplied opening')
        values[k]=z
    a=[1242,nc,cap,len(s['windows']),int(key is not None),mode,int(firstsat)]+s['lengths']
    for z in range(27):a.append(s['sites'][z]);a+=s['actions'][z]
    a+=values
    a += [v for row in s['classes'] for v in row]
    a += [v for row in ct for v in row]
    for w in s['windows']:a+=w
    if key is not None:a+=key
    table=language('EN' if mode==0 else 'FI')
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(' '.join(map(str,a))+'\n'+' '.join(format(v,'.17g') for v in table)+'\n')
    return sum(v>=0 for v in values)

def runone(row):
    label=row['label'];cap=row.get('cap',600)
    checkpoint('search_launch',label=label,cap_seconds=cap)
    out=GEN/'outputs'/f'{label}.json';err=GEN/'outputs'/f'{label}.stderr';out.parent.mkdir(exist_ok=True)
    if out.exists():raise RuntimeError('refuse to overwrite a sealed or prior output '+label)
    begin=utc();start=time.monotonic();child=None
    try:
        with err.open('w') as ef:
            child=subprocess.Popen([str(BIN),str(ROOT/row['input']),str(out)],cwd=ROOT,env=ENV,stdout=ef,stderr=ef)
            try:code=child.wait(timeout=cap+5)
            except subprocess.TimeoutExpired:
                child.terminate()
                try:child.wait(timeout=2)
                except subprocess.TimeoutExpired:child.kill();child.wait()
                raise RuntimeError('owned child exceeded external cap')
        if code:raise RuntimeError('native exit '+str(code)+' '+err.read_text()[:500])
        data=load(out,'solver output sealing, no evaluator answer access')
        seal=dict(label=label,begin=begin,end=utc(),wall_seconds=time.monotonic()-start,child_pid=child.pid,child_reaped=True,
                  output=str(out.relative_to(ROOT)),sha256=hashlib.sha256(out.read_bytes()).hexdigest(),bytes=out.stat().st_size,
                  status=data['status'],native_seconds=data['seconds'],nodes=data['nodes'],leaves=data['leaves'],max_cells=data['max_cells'])
        print(json.dumps(seal),flush=True)
        return seal
    finally:
        if child is not None and child.poll() is None:child.terminate();child.wait()

def runbatch(name,rows):
    # The main thread waits; at most two single-thread numerical children.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
        seals=list(ex.map(runone,rows))
    dump('SEAL_'+name+'1242.json',dict(utc=utc(),all_outputs_sealed_before_grading=True,rows=seals))
    checkpoint('batch_sealed',batch=name,count=len(seals))
    return seals

def controls():
    checkpoint('stage3_engineering_controls')
    rows=[];expected={}
    for i in range(28):
        p=packet(i);label=f'control_{i}';dest=GEN/'inputs'/f'{label}.txt'
        serialize(dest,p['ct'],p,{},cap=20,key=p['key'],firstsat=True)
        rows.append(dict(label=label,input=str(dest.relative_to(ROOT)),cap=20));expected[label]=p
    for i in range(4):
        p=packet(i);ct=[b.copy() for b in p['ct']];bank={p['key'][z] for z in p['sites']};ct[0][0]=next(c for c in range(83) if c not in bank)
        label=f'fault_{i}';dest=GEN/'inputs'/f'{label}.txt';serialize(dest,ct,p,{},cap=20,key=p['key'],firstsat=True)
        rows.append(dict(label=label,input=str(dest.relative_to(ROOT)),cap=20))
    runbatch('CONTROLS',rows);checked=[]
    for row in rows:
        out=load(GEN/'outputs'/f"{row['label']}.json",'known-key engineering grading')
        if row['label'].startswith('fault'):assert out['status']=='UNSAT'
        else:
            p=expected[row['label']];assert out['status']=='SAT'
            plain=[[out['class_values'][k] for k in b] for b in p['classes']]
            assert plain==p['plain'] and out['key']==p['key']
        checked.append(dict(label=row['label'],status=out['status'],exact=True))
    dump('SEARCH_CONTROLS1242.json',dict(utc=utc(),known28=28,fault4=4,rows=checked))

def makecohort(name,rung,seed,role='development',cap=600,count=None):
    s=spec();rows=[]
    for i in range(count if count is not None else (6 if role=='development' else 8)):
        lang='EN' if i%2==0 else 'FI';null=i>=4
        truth=plant(seed+1000*i,lang,role,null)
        label=name+f'_{i}';inp=GEN/'inputs'/f'{label}.txt';ans=GEN/'evaluator'/f'{label}.json';ans.parent.mkdir(exist_ok=True)
        ans.write_text(json.dumps(truth));givens={(b,t):z for b,row in enumerate(truth['plain']) for t,z in enumerate(row[:rung])}
        ng=serialize(inp,truth['ct'],s,givens,cap,mode=int(lang=='FI'))
        rows.append(dict(label=label,input=str(inp.relative_to(ROOT)),answer=str(ans.relative_to(ROOT)),language=lang,null=null,rung=rung,supplied_classes=ng,cap=cap,
                         input_sha256=hashlib.sha256(inp.read_bytes()).hexdigest(),answer_sha256=hashlib.sha256(ans.read_bytes()).hexdigest()))
    (GEN/f'cohort_{name}.json').write_text(json.dumps(rows))
    dump('INPUTS_'+name+'1242.json',dict(utc=utc(),rows=[{k:v for k,v in r.items() if k!='answer'} for r in rows],answers='separate evaluator directory, never read by native decoder; serialization separation, no OS-isolation claim'))
    return rows

def grade(name):
    seals=load(OUT/f'SEAL_{name}1242.json','completed batch seal required before answer reveal')
    s=spec();rows=load(GEN/f'cohort_{name}.json');results=[]
    for r in rows:
        o=load(GEN/'outputs'/f"{r['label']}.json",'sealed output grading');truth=load(r['answer'],'EVALUATOR REVEAL after all batch outputs sealed')
        recordrow=dict(label=r['label'],language=r['language'],null=r['null'],status=o['status'],seconds=o['seconds'],nodes=o['nodes'],leaves=o['leaves'],max_cells=o['max_cells'],owner=False,strict=False,exact=False,correct=0,inner_correct=0,reencrypt=False)
        if o['status']=='SAT':
            plain=[[o['class_values'][k] for k in row] for row in s['classes']];surf=surface(plain)
            assert sorted(o['key'])==list(range(83)) and legal(plain,s['classes'],s['actions'])
            assert encrypt(plain,o['key'],s['sites'],s['actions'])==truth['ct']
            assert inverse_encrypt(plain,o['key'],s['sites'],s['actions'])==truth['ct']
            assert decrypt(truth['ct'],o['key'],s['sites'],s['actions'])==plain
            diffs=[dict(body=b,cell=t,planted=x,recovered=y) for b,(a,c) in enumerate(zip(truth['surface'],surf)) for t,(x,y) in enumerate(zip(a,c)) if x!=y]
            innercorrect=sum(x==y for a,c in zip(truth['plain'],plain) for x,y in zip(a,c));n=sum(map(len,plain));correct=n-len(diffs)
            strict=any(all(q[x]==y for a,c in zip(truth['plain'],plain) for x,y in zip(a,c)) for q in [[*range(23),*pm,26] for pm in itertools.permutations([23,24,25])])
            recordrow.update(correct=correct,inner_correct=innercorrect,owner=correct/n>=.98,strict=correct/n>=.98 and strict,exact=correct==n,reencrypt=True,differences=diffs,
                             preview=[''.join(ABC[z] for z in b[:90]) for b in surf],recovered_key_sha256=hashlib.sha256(bytes(o['key'])).hexdigest())
            recordrow['readability']=a27(surf)
            recordrow['readable_null']=bool(r['null'] and recordrow['readability']['accepted_v3'])
        else:recordrow['readable_null']=False
        results.append(recordrow)
    plants=[r for r in results if not r['null']];nulls=[r for r in results if r['null']]
    result=dict(utc=utc(),batch=name,rows=results,owner=sum(r['owner'] for r in plants),strict=sum(r['strict'] for r in plants),exact=sum(r['exact'] for r in plants),plants=len(plants),nulls=len(nulls),readable_nulls=sum(r['readable_null'] for r in nulls),
                powered=sum(r['owner'] for r in plants)>=3 and not any(r['readable_null'] for r in nulls),equivalence='Each returned leaf independently decoded and re-encrypted under a legal full83permutation, all648classes and83componentbridge checked. Residual diffs listed; both texts produce exactly the same full ciphertext.',gate_credit='Development only; a separate4+4held-back gate remains mandatory.')
    dump('GRADE_'+name+'1242.json',result)
    print(name,'owner',result['owner'],'strict',result['strict'],'exact',result['exact'],'correct',[r['correct'] for r in plants],'null readable',result['readable_nulls'])
    return result

_A27=None
def a27(plain):
    global _A27
    if _A27 is None:
        import numpy as np
        texts=[]
        for bid in [11,84]:
            p=GEN/f'TRAIN{bid}.txt'
            if not p.exists():p.write_bytes(read(Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/m111_1233/books')/f'TRAIN{bid}.txt','authenticated public A27training only'))
            texts.append(read(p,'A27report-only training').decode())
        p=GEN/'a27.npy'
        if not p.exists():p.write_bytes(read('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/m111_1233/lm27.npy','authenticated frozen A27table'))
        assert hashlib.sha256(p.read_bytes()).hexdigest()=='80e170ca40f8420c3098cf767158461e2ac0fc6bc856ca96decd92b19a95f1db'
        counts=collections.Counter(w for t in texts for w in t.split());pairs=collections.Counter((u,v) for t in texts for u,v in zip(t.split(),t.split()[1:]));lp=np.load(p)
        _A27=counts,pairs,lp,sum(counts.values()),len(counts)
    counts,pairs,lp,total,V=_A27;score=cost=llr=0.;unknown=pc=ascending=trigrams=repeat=0
    for body in plain:
        for i in range(len(body)-3):
            ix=0
            for z in body[i:i+4]:ix=27*ix+z
            score+=float(lp[ix])
        words=[w for w in ''.join(ABC[v].lower() for v in body).split(' ')[1:-1] if w]
        ts=list(zip(words,words[1:],words[2:]));trigrams+=len(ts);repeat+=len(ts)-len(set(ts))
        for w in words:
            c=counts[w];cost+=math.log((total+.1*(V+1))/(c+.1));unknown+=len(w) if not c else 0
        for u,v in zip(words,words[1:]):
            pc+=1;ascending+=u<=v;pv=(counts[v]+.1)/(total+.1*(V+1));llr+=math.log((pairs[u,v]+pv)/(counts[u]+1)/pv)
    f=dict(score=score,unigram_cost=cost,oov_chars=unknown,pair_count=pc,llr=llr/max(1,pc),repeat_trigram_fraction=repeat/max(1,trigrams),ascending_pair_fraction=ascending/max(1,pc))
    f['accepted_v3']=score>=-2007.5453470565105 and cost+2*unknown<=2076.646370214399 and f['llr']>=-2.5039815487179156 and f['repeat_trigram_fraction']<=.07380952380952381 and f['ascending_pair_fraction']<=.6561797752808989
    return f

if __name__=='__main__':
    command=sys.argv[1]
    if command=='prepare':prepare()
    elif command=='controls':controls()
    elif command=='pilot_make':
        makecohort('pilot49',49,1242000001000,count=1)
    elif command=='pilot_run':runbatch('pilot49',load(GEN/'cohort_pilot49.json'))
    elif command=='pilot_grade':grade('pilot49')
    elif command=='ladder_make':
        for j,(name,rung) in enumerate([('L20',20),('OT12',12),('R',0)]):makecohort(name,rung,1242000100000+j*100000)
    elif command=='batch_run':runbatch(sys.argv[2],load(GEN/f'cohort_{sys.argv[2]}.json'))
    elif command=='grade':grade(sys.argv[2])
