import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import importlib.util
import subprocess
import sys
from common import *
from onset import recount
from scipy import stats

sys.dont_write_bytecode=True
cardpath=LANE2/'scripts/marathon8b_card_20261029.py'
card=type(sys)('step106_readonly_cardv2');card.__file__=str(cardpath)
exec(compile(read(cardpath),str(cardpath),'exec'),card.__dict__)
# The card module's sole top-level research read is this already-pinned card.
pin(LANE2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')
EYES=dict(card.SCALARS,C6=32.5091324,S2=66,drop_E1W1=48,E8=15/66,P8=9/29)

def balanced(base,n):
    en=[];fi=[]
    while len(en)<n//2 or len(fi)<n//2:
        target=en if base%9<3 else fi
        if len(target)<n//2:target.append(base)
        base+=1
    return [x for pair in zip(en,fi) for x in pair]

def rows(path):return [json.loads(x) for x in read(path).splitlines()]

def generate(name,m,L,n,base):
    remaining=10800-clock(name+' before generation')-600
    assert remaining>0
    jobs=[dict(stage=name,m=m,L=L,trial=t,index=i) for i,t in enumerate(balanced(base,n))]
    src=GEN/(name+'_jobs.json');src.write_text(json.dumps(jobs))
    dst=GEN/(name+'_packets.jsonl')
    env=dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
    with (GEN/'logs'/(name+'.log')).open('w') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),'batch',str(src),str(dst),str(time.time()+remaining)],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=remaining)
    z=rows(dst)
    for q in z:
        p=recount(q['S']);q['onset']=p
        q['values'].update(card.scalars(q['S'],q['H'])[0])
        q['values'].update({k:p[k] for k in ['E8','P8','S2','median_onset']})
        q['values']['drop_E1W1']=sum(sum(k<=32 for k in t['hits']) for t in p['pairs'] if (t['i'],t['j'])!=(0,1))
    (GEN/(name+'_scores.jsonl')).write_text(''.join(json.dumps(dict(trial=q['trial'],values=q['values'],onset=q['onset']))+'\n' for q in z))
    clock(name+' generation/scoring checkpoint')
    return z

def summarize(q):
    result=dict(n=len(q),scalars={k:dist([r['values'][k] for r in q],eye) for k,eye in EYES.items()},
      corner=sum(r['values']['b']>=110.904 and r['values']['S2']<=66 for r in q),
      triple=sum(r['values']['b']>=110.904 and r['values']['S2']<=66 and r['values']['C6']>=32.509 for r in q),
      doubles=sum(r['doubles'] for r in q),languages={v:sum(r['language']==v for r in q) for v in ['en','fi']},books=sorted(set(r['book']['id'] for r in q)),
      structural_attempts=sum(r['structural_attempts'] for r in q),rejections={k:sum(r['rejections'][k] for r in q) for k in ['opening_tree','doubles']},max_attempts=max(r['structural_attempts'] for r in q))
    result['rejection_fraction']=1-len(q)/result['structural_attempts']
    assert result['doubles']==0 and len(result['books'])==9
    return result

def pilot():
    assert obj(OUT/'REDTEAM.json')['exact_match']
    clock('Stage1 before binding pilot')
    # Pin implementation and all loaded transitive code/books before any new plant.
    pre=obj(GEN/'preflight.json.IO.json');protocol=obj(OUT/'PROTOCOL.json')
    inherited={str((ROOT/x['path']).resolve()) if not Path(x['path']).is_absolute() else x['path']:x for x in protocol['inherited_pins']}
    for x in pre['files']:
        if x['path'] in inherited:
            old=inherited[x['path']];assert x['sha256']==old['sha256'] and x['bytes']==old['bytes'],x['path']
    # The referenced cardv2 is authoritative: structure uses >=10% hits, not
    # an interval containment rule. This interpretation is sealed pre-plants.
    save('IMPLEMENTATION_COMMITMENT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),pins=pre['files']+[pin(OUT/x) for x in ['worker.cjs','run.py']]+[pin(cardpath),pin(LANE2/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json')],cardv2_joint='Unchanged card.summarize: all six scalar intervals contain published Eye, zero doubles, each structure item >=10% threshold hits; S2 interval separately required. Protocol confirm prose means full card-v2 pass plus S2 containment. No structure interval substitution.',forks=obj(GEN/'preflight.json')['forks']))
    q=generate('pilot',8,4,64,106000000)
    baseline=[r['profile']['E8'] for r in rows(GEN/'fresh_profiles.jsonl') if r['cohort']=='96_A0']
    assert len(baseline)==192
    test=stats.mannwhitneyu([r['values']['E8'] for r in q],baseline,alternative='less',method='asymptotic',use_continuity=True)
    passed=float(test.pvalue)<.01
    save('PILOT.json',dict(status='PASS' if passed else 'too weak',m=8,L=4,baseline='96_A0 n192',U=float(test.statistic),p=float(test.pvalue),summary=summarize(q),baseline_E8=dist(baseline,EYES['E8'])))
    clock('Stage1 pilot checkpoint')
    print(json.dumps(dict(pilot_p=float(test.pvalue),passed=passed,summary=summarize(q))))

def screen():
    clock('Stage2 before screen')
    if obj(OUT/'PILOT.json')['status']!='PASS':
        save('SCREEN.json',dict(status='NOT_RUN',reason='pilot too weak'));return
    cells={}
    for i,(m,L) in enumerate((m,L) for m in [8,12,16] for L in [3,6]):
        name=f'screen_m{m}_L{L}';q=generate(name,m,L,128,106100000+i*10000)
        cells[name]=dict(m=m,L=L,**summarize(q))
        save('SCREEN.json',dict(status='IN_PROGRESS',cells=cells))
        print(name,json.dumps({k:cells[name][k] for k in ['corner','triple','rejection_fraction']}),flush=True)
    chosen=min(cells,key=lambda k:(-cells[k]['triple'],-cells[k]['corner'],cells[k]['m'],cells[k]['L']))
    promoted=chosen if cells[chosen]['triple']>=4 or cells[chosen]['corner']>=6 else None
    baseline=obj(OUT/'SAVED_ONSET.json')['cohorts']
    for name,z in cells.items():
        z['S2_baseline_comparisons']={k:dict(saved_median=v['S2']['median'],BE_median=z['scalars']['S2']['median'],BE_minus_saved=z['scalars']['S2']['median']-v['S2']['median']) for k,v in baseline.items() if k.endswith('_m'+str(z['m']))}
    e8_s2=any(z['scalars']['E8']['Eye']['inside'] and z['scalars']['S2']['Eye']['inside'] for z in cells.values())
    e8=any(z['scalars']['E8']['Eye']['inside'] for z in cells.values())
    save('SCREEN.json',dict(status='COMPLETE',cells=cells,promoted=promoted,provisional_reading='ONSET ONLY' if e8_s2 else 'NO ONSET' if not e8 else 'NONE OF FROZEN READINGS'))
    clock('Stage2 screen checkpoint')

def confirm():
    s=obj(OUT/'SCREEN.json');clock('Stage2 before confirmation decision')
    if not s.get('promoted'):
        save('CONFIRM.json',dict(status='NOT_RUN',reason='No screen cell meets the frozen promotion threshold',reading=s.get('provisional_reading','too weak')));return
    z=s['cells'][s['promoted']];q=generate('confirm',z['m'],z['L'],256,106200000)
    full=[]
    for r in q:full.append(card.score(r)[0])
    card_summary=card.summarize(full);summary=summarize(q)
    joint=card_summary['pass'] and summary['scalars']['S2']['Eye']['inside']
    lead=summary['triple']>=5 and summary['corner']>=13 and joint and summary['scalars']['E8']['Eye']['inside']
    lobo={str(book):dict(n=sum(r['book']['id']!=book for r in q),b_upper_addone=(1+sum(r['book']['id']!=book and r['values']['b']>=EYES['b'] for r in q))/(1+sum(r['book']['id']!=book for r in q))) for book in summary['books']}
    save('CONFIRM.json',dict(status='COMPLETE',cell=s['promoted'],summary=summary,full_card_v2=card_summary,JOINT=joint,LOBO_b=lobo,reading='ONSET LEAD' if lead else s['provisional_reading']))
    (GEN/'confirm_full_card.json').write_text(json.dumps(full))
    clock('Stage2 confirmation checkpoint')

if __name__=='__main__':globals()[sys.argv[1]]()
