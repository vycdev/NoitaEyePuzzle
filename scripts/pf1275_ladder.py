"""Gated fresh ladder/cohort; never starts unless development passes.

Public-source selection reuses the pinned metadata-only source auditor and
fetch adapter. All actual runtime writes use TCPREFIX-owned paths.
"""
from pf1275_campaign import *
import html,urllib.request,urllib.parse

def sources():
    assert read(R/'DEV.json')['gate_passes'],'DEVELOPMENT_GATE_CLOSED'
    clock('stage2_source_preflight')
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True,timeout=60)
    text=(ROOT/'scripts/cg1268_sources.py').read_text()
    # Inventory only committed public-source reservation metadata. Do not
    # inspect historical plaintext, scratch or private fixture files.
    text=text.replace("not p.startswith('results/tccore_1268_20261110/')and ","")
    tree=ast.parse(text);ns=dict(globals())
    exec(compile(ast.Module(body=[v for v in tree.body if isinstance(v,ast.FunctionDef) and v.name in ('norm','audit','fetch')],type_ignores=[]),'pinned_metadata_audit','exec'),ns)
    # Four new works: two in each language, with distinct windows and keys at
    # each rung. Names/whole titles/linked aliases are checked through current
    # origin, including1274when committed. No author-disjointness claim.
    main=next(v for v in tree.body if isinstance(v,ast.FunctionDef) and v.name=='main')
    body=ast.get_source_segment(text,main)
    body=body.replace("len(books)==4:break","len(books)==2:break",1)
    body=body.replace("len(books)==4,'NEED_FOUR_FI'","len(books)==2,'NEED_TWO_FI'")
    body=body.replace("len(books)==8:break","len(books)==4:break")
    body=body.replace("len(books)==8 and len({norm(b['title'])for b in books})==8","len(books)==4 and len({norm(b['title'])for b in books})==4")
    body=body.replace("'SOURCES1268'","'SOURCES'").replace("'RESERVATIONS1268'","'RESERVATIONS'").replace('through_step=1267','through_step=1274')
    body=body.replace("checkpoint('Reserve eight new public works before fresh plants')","checkpoint('SOURCES',status='RESERVED')")
    exec(compile(body,'owned_source_preflight','exec'),ns);ns['main']()
    # Exactly pin the actual source selector and all fitting code before any
    # fresh plant is generated. Development settings remain unchanged.
    dump('FRESH_FREEZE',dict(utc=utc(),before_fresh_plants=True,settings=pin(R/'FREEZE.json'),code=[pin(v) for v in sorted((ROOT/'scripts').glob('pf1275_*.py'))],sources=pin(R/'SOURCES.json'),reservations=pin(R/'RESERVATIONS.json'),seeds=dict(ladder=1275000002000,cohort=1275000003000),gate='2/2 plants >=98% and legal full replay; zero legal null; stop first0/2;10%onlyif25%passes',budget=900,no_actual_input_authorization=True))
    corpus.cache_clear()

def fresh_verify():
    verify_freeze();f=read(R/'FRESH_FREEZE.json')
    for x in f['code']:assert pin(ROOT/x['path'])==x
    for k in ('sources','reservations'):assert pin(ROOT/f[k]['path'])==f[k]
def prepare(tag,lang,seed,fraction):
    p,a=plant(lang,seed,fraction);p['cap']=900;write(G/'answers'/(tag+'.json'),a);return p
def seal(stage,calls):
    files=[]
    for c in calls:files.extend(pin(v) for v in sorted((G/'outputs').glob(c['tag']+'.*')) if v.is_file())
    dump('SEAL_'+stage,dict(utc=utc(),before_answer_grading=True,calls=calls,files=files))
def grade(tag,answer_tag,is_null=False):
    p=read(G/'inputs'/(tag+'.json'));o=read(G/'outputs'/(tag+'.json'));a=read(G/'answers'/(answer_tag+'.json'))
    r=dict(tag=tag,status=o['status'],null=is_null,legal=0,passes=False,full_correct=None,suffix_correct=None,prefix_status=o.get('prefix_status'),prefix_seconds=o.get('prefix_seconds'))
    for k in o.get('keys',[]):
        model.verify(p,k);r['legal']+=1
        if is_null:continue
        model.verify(p,a);diff=[[b,t,a['plaintext'][b][t],v] for b,row in enumerate(k['plaintext']) for t,v in enumerate(row) if v!=a['plaintext'][b][t]]
        unknown=[(b,t) for b,row in enumerate(p['crib']) for t,v in enumerate(row) if v is None]
        r.update(full_correct=1027-len(diff),suffix_correct=sum(k['plaintext'][b][t]==a['plaintext'][b][t] for b,t in unknown),suffix_total=len(unknown),passes=len(diff)<=20,residuals=diff,equivalence='Both legal key/text pairs physically re-encrypt every full message exactly.')
    return r
def shuffle(p,seed):
    z=json.loads(json.dumps(p));rng=random.Random(seed)
    for row in z['ciphertext']:rng.shuffle(row)
    return z
def calls(jobs):
    out=[]
    for tag,p in jobs:
        _,r=launch(tag,p);out.append(r);dump('CURRENT_CALLS',dict(utc=utc(),calls=out))
    return out
def ladder():
    fresh_verify();rows=[];lowest=None
    for ri,fraction in enumerate((.75,.5,.25,.10)):
        if fraction==.10 and lowest!=.25:break
        clock('stage2_rung_'+str(fraction));prefix='ladder_'+str(int(fraction*100));jobs=[]
        for i,lang in enumerate(('EN','FI')):
            tag=prefix+'_'+lang;p=prepare(tag,lang,1275000002000+ri*10+i,fraction);jobs.append((tag,p))
            if i==0:jobs.append((prefix+'_shuffle',shuffle(p,1275000002900+ri)))
        cc=calls(jobs);seal(prefix,cc);gg=[grade(prefix+'_'+lang,prefix+'_'+lang) for lang in ('EN','FI')]+[grade(prefix+'_shuffle',prefix+'_EN',True)]
        n=sum(v['passes'] for v in gg if not v['null']);nulls=sum(v['legal'] for v in gg if v['null']);passed=n==2 and not nulls
        row=dict(fraction=fraction,known_counts=[math.floor(fraction*n) for n in L],passes=n,plants=2,null_legal=nulls,passed=passed,grades=gg,calls=cc);rows.append(row)
        if passed:lowest=fraction
        dump('LADDER',dict(utc=utc(),rows=rows,lowest_passing=lowest));checkpoint(prefix,passes=n,null_legal=nulls)
        if n<1 or nulls:break
    if lowest is not None:
        prefix='ladder_'+str(int(lowest*100));jobs=[]
        for lang in ('EN','FI'):
            p=read(G/'inputs'/(prefix+'_'+lang+'.json'));p['copies']=[];jobs.append((prefix+'_'+lang+'_none',p))
        cc=calls(jobs);seal('ABLATION',cc);gg=[grade(prefix+'_'+lang+'_none',prefix+'_'+lang) for lang in ('EN','FI')]
        dump('ABLATION',dict(utc=utc(),fraction=lowest,grades=gg,calls=cc,descriptive=True));checkpoint('ABLATION',status='DONE')
    return lowest
def cohort(fraction):
    fresh_verify();clock('stage3_cohort');jobs=[]
    for i,lang in enumerate(('EN','EN','FI','FI')):
        tag='cohort_'+str(i)+'_'+lang;p=prepare(tag,lang,1275000003000+i,fraction);jobs.append((tag,p))
        if i==0:jobs.append(('cohort_shuffle',shuffle(p,1275000003900)))
        if i==2:jobs.append(('cohort_wrong',condition(p,'wrong',1275000003901)))
    cc=calls(jobs);seal('COHORT',cc)
    gg=[grade('cohort_'+str(i)+'_'+lang,'cohort_'+str(i)+'_'+lang) for i,lang in enumerate(('EN','EN','FI','FI'))]
    gg+=[grade('cohort_shuffle','cohort_0_EN',True),grade('cohort_wrong','cohort_2_FI',True)]
    n=sum(v['passes'] for v in gg if not v['null']);nulls=sum(v['legal'] for v in gg if v['null'])
    dump('COHORT',dict(utc=utc(),fraction=fraction,passes=n,plants=4,null_legal=nulls,grades=gg,calls=cc));checkpoint('COHORT',passes=n,plants=4,null_legal=nulls)
if __name__=='__main__':
    assert read(R/'DEV.json')['gate_passes'],'DEVELOPMENT_GATE_CLOSED'
    sources();lowest=ladder()
    if lowest is not None:cohort(lowest)
