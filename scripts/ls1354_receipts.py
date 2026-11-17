"""Receipt-only descriptive text/key comparisons; no puzzle search calls."""
from ls1354_common import *
import itertools

NAMES=['distinct_letters','letters_le5','letters_le10','absent_from_prefix','true_LM_cost_per_letter','identity_rows','three_cycle_rows','two_swap_rows']
USED=[]
def load(path):
    path=Path(path);v=read(path);USED.append(pin(path));return v
def jsonlines(path):
    path=Path(path);USED.append(pin(path));return [json.loads(s) for s in path.read_text().splitlines()]
def checked(receipt,path=None):
    path=Path(path or receipt['path'])
    if not path.is_absolute():path=ROOT/path
    raw=path.read_bytes();assert len(raw)==receipt['bytes'] and hashlib.sha256(raw).hexdigest()==receipt['sha256'],str(path)
    USED.append(pin(path));return json.loads(raw)
def features(p,a):
    assert legal(a['key'],p['n']) and encrypt(a['plaintext'],a['key'],p['n'])==p['ciphertext']
    c=collections.Counter(x for row in a['plaintext'] for x in row)
    pre={x for row in p['crib'] for x in row if x is not None}
    rowtypes=collections.Counter()
    for t in a['key']['T']:
        support=sum(x!=y for x,y in enumerate(t))
        typ={0:'identity_rows',3:'three_cycle_rows',4:'two_swap_rows'}[support]
        rowtypes[typ]+=1
    return dict(distinct_letters=len(c),letters_le5=sum(c[x]<=5 for x in range(27)),letters_le10=sum(c[x]<=10 for x in range(27)),absent_from_prefix=27-len(pre),true_LM_cost_per_letter=-lm_score(a['plaintext'],p['language'])/1027,**{n:rowtypes[n] for n in NAMES[-3:]})
def row(step,tag,cert,p,a,details=None):
    return dict(step=step,tag=tag,certified=bool(cert),language=p['language'],cards=p['n'],known=sum(x is not None for r in p['crib'] for x in r),book=a.get('book'),**features(p,a),**(details or {}))
def permutation(rows,seed):
    X=np.asarray([[r[n] for n in NAMES] for r in rows],dtype=float)
    y=np.asarray([r['certified'] for r in rows],dtype=int)
    groups=[[i for i,r in enumerate(rows) if r['step']==step] for step in sorted({r['step'] for r in rows})]
    for ids in groups:X[ids]-=X[ids].mean(axis=0)
    observed=y@X
    counts=[math.comb(len(ids),int(y[ids].sum())) for ids in groups];total=math.prod(counts)
    exceed=np.zeros(len(NAMES),dtype=np.int64);rng=np.random.default_rng(seed)
    if total<=200000:
        choices=[list(itertools.combinations(ids,int(y[ids].sum()))) for ids in groups]
        for choice in itertools.product(*choices):
            idx=list(itertools.chain.from_iterable(choice));stat=X[idx].sum(axis=0)
            exceed+=np.abs(stat)>=np.abs(observed)-1e-10
        pvalues=exceed/total;method='exact';draws=total
    else:
        draws=99999
        for start in range(0,draws,1000):
            size=min(1000,draws-start);stats=np.zeros((size,len(NAMES)))
            for ids in groups:
                k=int(y[ids].sum())
                if not k:continue
                picks=np.argsort(rng.random((size,len(ids))),axis=1)[:,:k]
                stats+=X[np.asarray(ids)[picks]].sum(axis=1)
            exceed+=(np.abs(stats)>=np.abs(observed)-1e-10).sum(axis=0)
        pvalues=(exceed+1)/(draws+1);method='Monte Carlo plus-one'
    return dict(method=method,draws=draws,joint_assignments=total,seed=seed,features={n:dict(statistic=float(observed[j]),p_two_sided=float(pvalues[j]),bonferroni8=min(1.,float(pvalues[j])*8)) for j,n in enumerate(NAMES)})

def analyse():
    clock('stage1_table_before')
    # Require a committed prediction file before any data table construction.
    subprocess.run(['git','ls-files','--error-unmatch',str((R/'PREDICTIONS.json').relative_to(ROOT))],check=True,stdout=subprocess.DEVNULL)
    assert subprocess.run(['git','diff','HEAD','--',str((R/'PREDICTIONS.json').relative_to(ROOT))],capture_output=True).stdout==b''
    rows=[];scope=[]
    base=ROOT/'results/tctime_1298_20261111'
    inp={r['tag']:r for r in load(base/'PILOT_INPUTS.json')['rows']}
    for r in load(base/'VERDICT.json')['runs']:
        pins=inp[r['tag']];p=checked(pins['input']);a=checked(pins['answer'])
        rows.append(row(1298,r['tag'],r['legal'],p,a,dict(budget_seconds=2400,solver='unchanged restart schedule endpoint')))
    scope.append(dict(step=1298,included='Six main 2400s pilot endpoints; exclude shuffle, supplied-key/replay/positive controls and intermediate snapshots'))
    base=ROOT/'results/beampolish_1324_20261116'
    pins={Path(r['path']).name+'_'+Path(r['path']).parent.name:r for r in load(base/'STAGE0.json')['pins'] if Path(r['path']).parent.name in ('inputs','answers')}
    for r in load(base/'SUMMARY.json')['rows']:
        lang=r['language'];p=checked(pins[f'p43_{lang}_75.json_inputs']);a=checked(pins[f'p43_{lang}_75.json_answers'])
        rows.append(row(1324,r['tag']+'_matched',r['control']['certificate'],p,a,dict(budget_seconds=r['control_native_budget_seconds'],solver='unchanged1283 saved-key matched annealing control')))
    scope.append(dict(step=1324,included='Three matched unchanged native solver controls on saved keys; no modified polish or supplied-key calls; these are continuations, not fresh restarts'))
    base=ROOT/'results/tccollect_1326_20261116'
    inp={r['tag']:r for r in load(ROOT/'results/tctime_1298_20261111/LONGJOB_INPUTS.json')['rows']}
    for r in load(base/'GRADES.json')['rows']:
        spec=inp[r['tag']];p=checked(spec['input'])
        ap=ROOT/'generated/tt1298/long_answers'/(r['tag']+'.json')
        a=checked(dict(bytes=spec['answer_bytes'],sha256=spec['answer_sha256']),ap)
        rows.append(row(1326,r['tag'],r['certificate'],p,a,dict(budget_seconds=r['charged_worker_seconds'],solver='terminal completed restart-schedule case')))
    scope.append(dict(step=1326,included='Three already-graded terminal cases from GRADES and original1298 packet/answer hashes; no protected tc1326 generated files, resume state, unfinished case or nulls'))
    mr=load(ROOT/'results/midrung_1338_20261116/PILOT_INPUTS.json')['rows']
    orig={Path(r['input']['path']).stem:r for r in mr}
    for step,folder in [(1338,'midrung_1338_20261116'),(1346,'rung716_1346_20261117')]:
        for r in jsonlines(ROOT/f'results/{folder}/RUNS.jsonl'):
            if r['kind']!='development':continue
            stem=r['input'][:3]+'_r38';pins=orig[stem];p=checked(pins['input']);a=checked(pins['answer'])
            if step==1346:p['crib']=crib(a['plaintext'],7,16)
            rows.append(row(step,r['tag'],r['certified'],p,a,dict(budget_seconds=1200,solver='unchanged1298 restart')))
        scope.append(dict(step=step,included='All twelve main development restarts; exclude positive controls'))
    for r in jsonlines(ROOT/'results/rowpool_1348_20261117/RUNS.jsonl'):
        if r['plant']=='null':continue
        pins=orig[r['plant']];p=checked(pins['input']);a=checked(pins['answer'])
        rows.append(row(1348,r['tag'],r['certified'],p,a,dict(budget_seconds=600,solver='unchanged1298 extra restart')))
    scope.append(dict(step=1348,included='Twelve newly executed main restarts only; exclude two nulls, reused1338 starts and later row/name recombination'))
    pooled=permutation(rows,1354001)
    bystep={str(s):permutation([r for r in rows if r['step']==s],1354000+s) for s in sorted({r['step'] for r in rows})}
    best=min(NAMES,key=lambda n:pooled['features'][n]['p_two_sided'])
    dump('FEATURES',dict(rows=rows,scope=scope,feature_count=8,pvalue_count=56,pooled=pooled,within_step=bystep,strongest=best,limit='Descriptive only. Steps differ in known letters, budgets and start states; repeated seeds/texts are not independent source draws. Label-permutation p-values do not establish causes or a population effect. LM scales differ by language.',used_files=list({p['path']:p for p in USED}.values()),awake_seconds=clock('stage1_table_after')))
    print(json.dumps(dict(rows=len(rows),strongest=best,result=pooled['features'][best])),flush=True)
    checkpoint('Stage 1 historical receipt features and within-step permutations')

if __name__=='__main__':analyse()
