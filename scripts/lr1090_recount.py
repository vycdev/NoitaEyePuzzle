"""Independent literal recount. Imports no production encoder, inverse or search.

Only public source-generator functions are loaded for deterministic seed replay.
No scientific search, Eye input, or protected namespace is opened here.
"""
import os,sys
sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/lr1090';R=ROOT/'results/langdeck_1090_20261106'
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import ast,collections,copy,ctypes,datetime as dt,hashlib,itertools,json,math,random,re,subprocess,time,unicodedata
import numpy as np
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
OLD=ROOT/'results/paritydeck_1086_20261105';OLDG=ROOT/'generated/pd1086'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def pin(p):
    p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    assert{n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def checkpoint(stage,**kw):
    now=dt.datetime.now(dt.timezone.utc);start=dt.datetime.fromisoformat('2026-11-05T23:39:59+00:00');elapsed=(now-start).total_seconds();assert elapsed<12600
    x=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,workers=1,threads=1,**kw)
    with(R/'CLOCK1090.jsonl').open('a')as f:f.write(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(x),flush=True)

def public_action(m,cl):
    # Independently rebuild tau followed by the left rotation, not E_t.
    n=m['n'];p=list(range(n))
    if cl==1:p[1],p[m['k']]=p[m['k']],p[1]
    elif cl==2:
        a,b=(7,10)if n==83 else(2,4);p[a],p[b]=p[b],p[a]
    return [p[(x+1)%n]for x in range(n)]
def validate_model(m):
    n=m['n'];assert len(set(m['bank']))==m['A']
    assert m['bank']==[(m['c']*a+m['b'])%n for a in range(m['A'])]
    assert m['actions']==[public_action(m,cl)for cl in range(len(m['actions']))]
def physical(m,text,naming,h):
    validate_model(m);n=m['n'];assert sorted(naming)==list(range(n))
    assert len(h)==m['A']and all(0<=v<len(m['actions'])for v in h)
    if m['rule']!='unknown':assert h==[a%len(m['actions'])for a in range(m['A'])]
    result=[]
    for row in text:
        deck=list(naming);out=[]
        for a in row:
            assert 0<=a<m['A'];out.append(deck[(m['c']*a+m['b'])%n]);old=list(deck)
            perm=public_action(m,h[a])
            for x in range(n):deck[x]=old[perm[x]]
        result.append(out)
    return result
def literal_decode(m,ct,naming,h):
    text=[];n=m['n']
    for row in ct:
        deck=list(naming);plain=[]
        for g in row:
            a=next((a for a in range(m['A'])if deck[(m['c']*a+m['b'])%n]==g),None)
            assert a is not None
            plain.append(a);old=list(deck);perm=public_action(m,h[a])
            for x in range(n):deck[x]=old[perm[x]]
        text.append(plain)
    return text

def independent_score(text,table):
    offsets={};offset=0
    for n in range(1,6):offsets[n]=offset;offset+=27**n
    total=0.
    for row in text:
        for t in range(len(row)):
            segment=row[max(0,t-4):t+1];index=0
            for a in segment:index=27*index+a
            total+=float(table[offsets[len(segment)]+index])
    return total

def independent_brute(m,ct,table):
    classes={};h=[a%len(m['actions'])for a in range(m['A'])]
    for naming in itertools.permutations(range(m['n'])):
        try:pt=literal_decode(m,ct,naming,h)
        except AssertionError:continue
        key=tuple(map(tuple,pt))
        if key not in classes:classes[key]=independent_score(pt,table)
    return sorted(classes,key=lambda key:(-classes[key],sum(map(list,key),[])))[:5]

def calls():
    q=read(R/'CONTROLS1090.json');rows=[r['call']for r in q['reduced']+q['full']]
    rows += [r['call']for r in read(R/'ENGINEERING_OUTPUT_SEAL1090.json')['rows']]
    return rows
def recount():
    checkpoint('stage5_literal_recount_before');meta=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')
    assert sha(ROOT/meta['table']['path'])==meta['table']['sha256'];table=np.memmap(ROOT/meta['table']['path'],mode='r',dtype='<f8')
    counts=collections.Counter();statuses=collections.Counter();summary=[]
    for c in calls():
        for key in ['input','output','trace']:
            p=c[key];assert sha(ROOT/p['path'])==p['sha256'],(c['label'],key)
        inp=read(ROOT/c['input']['path']);out=read(ROOT/c['output']['path']);m=inp['recipe'];ct=inp['ciphertext'];validate_model(m)
        assert c['status']==out['status'];assert out['cap_seconds']==inp['cap'];assert out['seconds']<=inp['cap']+3
        ws=out['witnesses'];assert len(ws)<=5
        scoreorder=[];keys=[]
        for w in ws:
            assert physical(m,w['text'],w['naming'],w['classmap'])==ct
            assert literal_decode(m,ct,w['naming'],w['classmap'])==w['text']
            score=independent_score(w['text'],table);assert score==w['score']
            scoreorder.append((-score,sum(w['text'],[])));keys.append(tuple(sum(w['text'],[])))
            counts['witnesses']+=1;counts['characters']+=sum(map(len,ct));counts['selector_scores']+=1
        assert scoreorder==sorted(scoreorder)and len(keys)==len(set(keys))
        if out['status']=='CERTIFIED_TOPK':
            assert not out['pending']
            assert not out['frontier']or len(ws)==5 and max(x['upper']for x in out['frontier'])<ws[-1]['score']
        if out['status']=='EMPTY':assert not ws and not out['frontier']and not out['pending']
        if 'top5'in c['label']:
            expected=independent_brute(m,ct,table)
            assert [tuple(map(tuple,w['text']))for w in ws]==expected
            counts['top5_permutation_oracles']+=1
        counts['active_calls']+=1;statuses[out['status']]+=1
        summary.append(dict(label=c['label'],status=out['status'],witnesses=len(ws),seconds=out['seconds']))
    # Recheck all constructive difference certificates literally.
    for arm in ['A','B']:
        for i in range(4):
            p=G/f'outputs/equivalence_{arm}_{i}.json'
            if not p.exists():continue
            e=read(p);inp=read(ROOT/e['ciphertext']['path']);m=inp['recipe'];ct=inp['ciphertext']
            pt=literal_decode(m,ct,**dict(naming=e['planted_key']['naming'],h=e['planted_key']['classmap']))
            st=literal_decode(m,ct,**dict(naming=e['selected_key']['naming'],h=e['selected_key']['classmap']))
            for key,text in [('planted_key',pt),('selected_key',st)]:assert physical(m,text,e[key]['naming'],e[key]['classmap'])==ct
            diff=[dict(body=b,offset=t,planted=a,selected=z)for b,(row,other)in enumerate(zip(pt,st))for t,(a,z)in enumerate(zip(row,other))if a!=z]
            assert diff==e['residuals'];counts['certified_residuals']+=len(diff);counts['equivalence_certificates']+=1
    freeze=read(R/'ARM_FREEZE1090.json')
    for name in ['source','circuit','selector','bound_pin','budget_pin','null_law']:
        p=freeze[name];assert sha(ROOT/p['path'])==p['sha256']
    original=read(R/'PINS1090.json')
    for p in original['at_commit545672a27']:assert sha(ROOT/p['path'])==p['sha256']
    # Current owner-rule file is preserved, with no AGENTS additions.
    owner=next(p for p in original['files']if p['path']=='AGENTS.md');assert sha(ROOT/'AGENTS.md')==owner['sha256']
    write(R/'RECOUNT1090.json',dict(status='PASS',counts=dict(counts),statuses=dict(statuses),calls=summary,independent='Literal public tau/rotation deck arrays, separately derived bank, inverse decoding, scalar ngram indices and every7!/8! naming. No production cipher/search imports or additional solver calls.',historical_and_frozen_pins_preserved=True))
    checkpoint('stage5_literal_recount_complete',**dict(counts))

def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8]and j in [4,6,7,8]else 5
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def pattern(x):
    d={};return[d.setdefault(v,len(d))for v in x]
def structural(ct):return dict(mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE))

def replay():
    checkpoint('stage5_seed_replay_before');dest=G/'rebuild';dest.mkdir(parents=True,exist_ok=True)
    # Source-only AST loading. Independent physical arrays supply encode().
    ns=dict(globals());ns['encode']=physical;defs(ROOT/'scripts/pd1086_source.py',{'base_source','source_join'},ns)
    props=read(OLD/'PROPOSALS1086.json');rr=next(z for z in props['rows']if z['recipe']=='BANK1');source=read(OLD/'development_SOURCE1086.json');books={b['book']:b for b in source['books']};rows=[]
    targets=[c['artifact']for c in rr['cases']]
    for c in read(R/'CONTROLS1090.json')['full']:
        if c['development']['path']not in {z['path']for z in targets}:targets.append(c['development'])
    for i,artifact in enumerate(targets):
        x=read(ROOT/artifact['path']);b=books[x['book']];rawp=ROOT/b['raw']['path'];assert sha(rawp)==b['raw']['sha256']
        raw=rawp.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
        body=unicodedata.normalize('NFKD',raw[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized']['sha256']
        m=x['recipe'];seed=x['seed'];h=[random.Random(seed+77+a).randrange(2)if m['rule']=='unknown'else a%2 for a in range(m['A'])];naming=list(range(83));random.Random(seed+3000).shuffle(naming)
        pt,prov,copies=ns['source_join'](m,seed,norm,h);ct=physical(m,pt,naming,h)
        checks=dict(plaintext=pt==x['plaintext'],provenance=json.dumps(prov,sort_keys=True)==json.dumps(x['provenance'],sort_keys=True),copies=copies==[tuple(v)for v in x['copies']],ciphertext=ct==x['ciphertext'],naming=naming==x['naming'],classmap=h==x['classmap'])
        assert all(checks.values()),(m['name'],seed,checks)
        packet=dest/(f'BANK1_exposed_plant{i}.json'if i<4 else f'qualification_{m["name"]}.json');write(packet,dict(recipe=m,ciphertext=ct))
        if i<4:
            expected=G/f'inputs/BANK1_exposed_plant{i}.json';assert sha(packet)==sha(expected)
        rows.append(dict(case=i,recipe=m['name'],role='power'if i<4 else'qualification',seed=seed,book=x['book'],source_raw=pin(rawp),normalized=b['normalized'],input=pin(packet),source_windows_replayed=True,key_replayed=True,exact=True))
    # Detector used only to independently rebuild strict null locks, never as a
    # plaintext-copy equation or a language-search constraint.
    subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
    defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
    nulls=[];inputs=read(R/'ENGINEERING_INPUT_SEAL1090.json')['rows']
    for r in [r for r in inputs if r['kind']=='null']:
        parent=read(ROOT/r['parent']['path'])['ciphertext'];child=read(ROOT/r['input']['path'])['ciphertext'];cert=read(ROOT/r['certificate']['path']);hits=independent_detect(parent)
        blocks=[{k:h[k]for k in ['i','j','s','t','u','v','n']}for h in hits];assert blocks==cert['detected_blocks']
        fixed=[set(range(max(fork(min(i,j),max(i,j))for j in range(9)if j!=i)+1))for i in range(9)]
        for i in [0,1]:fixed[i].update(range(49))
        for h in hits:
            for b,start in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,start-1),min(len(parent[b]),start+h['n']+1)))
        assert [sorted(v)for v in fixed]==cert['fixed_positions']
        runs=[]
        for b,row in enumerate(parent):
            t=0
            while t<len(row):
                if t in fixed[b]:t+=1;continue
                end=t+1
                while end<len(row)and end not in fixed[b]:end+=1
                if end-t>=5:runs.append((b,t,end))
                t=end
        assert [list(v)for v in runs]==cert['runs'];rng=random.Random(cert['seed'])
        for attempt in range(cert['attempt']+1):
            out=copy.deepcopy(parent)
            for b,t,end in runs:
                pieces=[parent[b][s:min(s+4,end)]for s in range(t,end,4)];rng.shuffle(pieces);out[b][t:end]=sum(pieces,[])
        assert out==child
        checks=dict(histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child)),forks=all(lcp(child[i],child[j])==k for i,j,k in TREE),mask=structural(child)['mask49'],no_doubles=not any(a==b for row in child for a,b in zip(row,row[1:])),locks=all(parent[b][t]==child[b][t]for b in range(9)for t in fixed[b]),not_common_rename=pattern(sum(parent,[]))!=pattern(sum(child,[])),at_least30changes=sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))>=30)
        assert all(checks.values())
        # Literal first-bijection conflict excludes the complete planted text
        # under every possible initial naming for this fixed public recipe.
        truth=read(ROOT/inputs[r['case']]['exposed_parent']['path'])['plaintext'];m=read(ROOT/r['input']['path'])['recipe'];canonical=physical(m,truth,list(range(83)),[a%2 for a in range(27)]);forward={};backward={};conflict=None
        for b,(row,other)in enumerate(zip(canonical,child)):
            for t,(a,z)in enumerate(zip(row,other)):
                if a in forward and forward[a]!=z or z in backward and backward[z]!=a:
                    conflict=dict(body=b,offset=t,site=a,glyph=z,function_conflict=forward.get(a),inverse_conflict=backward.get(z),all_namings_excluded=True);break
                forward[a]=z;backward[z]=a
            if conflict:break
        assert conflict==cert['parent_plaintext_exclusion']
        packet=dest/f'BANK1_strict_null{r["case"]}.json';write(packet,dict(recipe=m,ciphertext=child));assert sha(packet)==r['input']['sha256']
        nulls.append(dict(case=r['case'],seed=cert['seed'],attempt=cert['attempt'],checks=checks,parent_text_excluded=True,exact_input=pin(packet)))
    write(R/'SEED_REPLAY1090.json',dict(status='PASS',plants=rows,nulls=nulls,new_plants=0,scope='Every distinct full-size joined-prose power/qualification plant and the two strict nulls rebuilt exactly. No source freshness selection, search, or Eye access.'))
    checkpoint('stage5_seed_replay_complete',plants=len(rows),nulls=len(nulls))

if __name__=='__main__':
    if sys.argv[1]=='recount':recount()
    elif sys.argv[1]=='replay':replay()
    else:raise ValueError(sys.argv[1])
