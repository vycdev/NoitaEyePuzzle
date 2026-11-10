"""Prospective same-plant k ladder and conditional cohort, sealed before grading."""
from sc1255_model import *
import sc1255_baseline as baseline
import sc1255_run as cegar


def specification():
    cases=[dict(tag='ladder_EN',language='EN',seed=1255001000000),dict(tag='ladder_FI',language='FI',seed=1255001000001)]
    cohort=[dict(tag=f'cohort_{i}',language=lang,seed=1255002000000+[0,1,3,4][i]) for i,lang in enumerate(['EN','FI','EN','FI'])]
    return dict(utc=utc(),cases=cases,cohort=cohort,model='83 cards/A27; U_a=B[T_a]; residual support<=2; exact2 plants; no-double off; emit before update; nine reset bodies/1027 characters',
                known='Whole plaintext, names q, B, and all swaps outside the unknown set. B supplied gives more than the family allows.',
                letter_order=list(range(26)),letter_order_text='a through z, in numeric order; space residual supplied throughout the ladder',
                k_ladder=[4,8,16,26],budget=300,cohort_budget=600,workers=1,
                solver='python-sat Glucose4, sequential atmost2 plus no-singleton clauses, default negative phases; all mismatches per round; whole-hit support compressed to both true cells by cardinality; no optional strengthening',
                baseline='Byte-identical 1253 engine and function-identical wrapper, with task-local paths; whole supplied rows for letters outside the same unknown set',
                stop='Stop after k4 unless SWAPCEGAR certifies2/2. Otherwise finish k8/16/26 comparisons; cohort only if k26 certifies2/2. s4 then unknownB pilots only if cohort>=3/4 and0/2 legal nulls; require prospective extension freeze and exhaustive checks if reached.',
                rule='Independent inherited legality/physical/decode/encode replay of all nine bodies; any equivalent legal key accepted. Whole supplied plaintext earns no recovery-gate credit.',
                null='Inherited matched24 within-body swaps outside protected opening/copy windows; body histograms and masks unchanged.',
                seal='All outputs in a k rung sealed before answer files opened. No post-answer tuning; procedural separation, no OS blinding claim.',
                novelty='NOVELTY1255: Instead of 1250 full residual CP-SAT or 1253 explicit first-hit tree branching, CDCL chooses support pairs and keeps an incremental learned clause database. Exact simulation supplies only clauses excluding the path decisions responsible for each mismatched emission. Repeated occurrences are simulated jointly; matching candidates receive the inherited physical certificate. Repository-relative novelty only.',
                code=[pin(p) for p in sorted((ROOT/'scripts').glob('sc1255_*'))],binary=pin(G/'baseline1253'))


def prepare():
    clock('stage2_generate_after_pushed_freeze');f=read(R/'FREEZE1255.json')
    commit=subprocess.check_output(['git','log','-1','--format=%H','--','results/swapcegar_1255_20261110/FREEZE1255.json'],text=True).strip()
    assert subprocess.check_output(['git','merge-base','--is-ancestor',commit,'origin/main'])==b''
    for pinrec in f['code']+[f['binary']]:assert pin(ROOT/pinrec['path'])==pinrec
    jobs=[]
    for c in f['cases']:
        p,a=plant(c['language'],c['seed'],2);ap=G/'answers'/(c['tag']+'.json');assert not ap.exists();write(ap,a)
        for k in f['k_ladder']:
            unknown=f['letter_order'][:k];fixed=[None if z in unknown else row for z,row in enumerate(a['key']['T'])]
            ip=G/'inputs'/(c['tag']+f'_k{k}.json');assert not ip.exists();write(ip,dict(packet=p,B=a['key']['B'],fixed=fixed))
            jobs.append(dict(c,k=k,input=pin(ip),answer=pin(ap),unknown=unknown))
    dump('INPUTS1255',dict(utc=utc(),freeze_commit=commit,jobs=jobs))


def run_rung(k):
    clock('stage2_k'+str(k));jobs=[j for j in read(R/'INPUTS1255.json')['jobs'] if j['k']==k];records=[]
    for j in jobs:
        d=read(ROOT/j['input']['path'])
        for name,mod in [('SWAPCEGAR',cegar),('SWAPFIND1253',baseline)]:
            tag=j['tag']+f'_k{k}_'+name;clock('before_'+tag)
            assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+1200<12600,'TIME_LIMIT: full call and closeout required'
            # Baseline uses -1 rows for unknown swaps; CEGAR uses None.
            fixed=d['fixed'] if name=='SWAPCEGAR' else [row if row is not None else [-1]*83 for row in d['fixed']]
            r=mod.solve(d['packet'],d['B'],300,tag,fixed=fixed);op=G/'outputs'/(tag+'.json');assert not op.exists();write(op,r)
            record=dict(tag=tag,solver=name,language=j['language'],k=k,output=pin(op),inclusive_seconds=r['seconds_inclusive']);records.append(record)
            dump('CALL_'+tag,dict(utc=utc(),**record));print(tag,r['status'],r['seconds_inclusive'],flush=True)
    dump('SEAL_k'+str(k),dict(utc=utc(),outputs=records,procedural_only=True))
    grades=[]
    for rec in records:
        j=next(j for j in jobs if j['language']==rec['language']);d=read(ROOT/j['input']['path']);r=read(ROOT/rec['output']['path'])
        a=read(ROOT/j['answer']['path']);assert verify(d['packet'],a['key']);valid=bool(r.get('key'))
        if valid:
            assert baseline.replay(d['packet'],r['key']);assert r['key']['B']==d['B']
            assert all(row is None or row==r['key']['T'][z] for z,row in enumerate(d['fixed']))
        grades.append(dict(**{z:v for z,v in rec.items() if z!='output'},status=r['status'],certified=valid,
                           anatomy={z:v for z,v in r.items() if z not in ('key','keys')}))
    passed=sum(g['certified'] for g in grades if g['solver']=='SWAPCEGAR')==2
    result=dict(utc=utc(),k=k,passed=passed,grades=grades);dump('GRADE_k'+str(k),result)
    clock('stage2_k'+str(k)+'_complete');checkpoint('k'+str(k)+' paired comparison sealed and certified');return result


def cohort():
    clock('stage3_cohort');f=read(R/'FREEZE1255.json');jobs=[]
    for i,c in enumerate(f['cohort']):
        p,a=plant(c['language'],c['seed'],2);fixed=[None]*26+[a['key']['T'][26]]
        ip=G/'inputs'/(c['tag']+'.json');ap=G/'answers'/(c['tag']+'.json');assert not ip.exists();write(ip,dict(packet=p,B=a['key']['B'],fixed=fixed));write(ap,a)
        jobs.append(dict(c,kind='plant',input=pin(ip),answer=pin(ap)))
        if i<2:
            bad,recipe=matched_null(p,c['seed']+900000);tag=c['tag']+'_null';nip=G/'inputs'/(tag+'.json');write(nip,dict(packet=bad,B=a['key']['B'],fixed=fixed))
            jobs.append(dict(c,tag=tag,kind='null',input=pin(nip),null_recipe=recipe))
    dump('COHORT_INPUTS1255',dict(utc=utc(),jobs=jobs));records=[]
    for j in jobs:
        clock('before_'+j['tag']);assert (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+1500<12600,'TIME_LIMIT: full cohort call and closeout required'
        d=read(ROOT/j['input']['path']);r=cegar.solve(d['packet'],d['B'],600,j['tag'],d['fixed']);op=G/'outputs'/(j['tag']+'.json');write(op,r)
        records.append(dict(tag=j['tag'],kind=j['kind'],output=pin(op)))
    dump('COHORT_SEAL1255',dict(utc=utc(),outputs=records,procedural_only=True));grades=[]
    for j,rec in zip(jobs,records):
        d=read(ROOT/j['input']['path']);r=read(ROOT/rec['output']['path']);valid=bool(r.get('key'))
        if valid:assert baseline.replay(d['packet'],r['key'])
        if j['kind']=='plant':assert verify(d['packet'],read(ROOT/j['answer']['path'])['key'])
        grades.append(dict(tag=j['tag'],kind=j['kind'],certified=valid,status=r['status'],anatomy={z:v for z,v in r.items() if z not in ('key','keys')}))
    successes=sum(g['certified'] for g in grades if g['kind']=='plant');nulls=sum(g['certified'] for g in grades if g['kind']=='null')
    result=dict(utc=utc(),plants=4,successes=successes,nulls=2,legal_nulls=nulls,passed=successes>=3 and nulls==0,grades=grades)
    dump('COHORT_GRADE1255',result);clock('stage3_complete');checkpoint('full cohort sealed and certified');return result


def main():
    if len(sys.argv)>1 and sys.argv[1]=='freeze':
        clock('freeze_before_ladder_plants');assert read(R/'EXHAUSTIVE1255.json')['all_pass'];dump('FREEZE1255',specification());checkpoint('freeze lazy-nogood solver and paired k ladder before plants');return
    if len(sys.argv)>1 and sys.argv[1]=='prepare':prepare();return
    last=None
    for k in read(R/'FREEZE1255.json')['k_ladder']:
        last=run_rung(k)
        if k==4 and not last['passed']:
            dump('LADDER1255',dict(utc=utc(),stop='SWAPCEGAR failed k4; anatomy recorded; no later rungs/cohort',tracked_known_letters=None));checkpoint('failed k4 stops ladder');return
    if last['passed']:
        result=cohort()
        if result['passed']:dump('STAGE4_ELIGIBLE1255',dict(utc=utc(),eligible=True,requires_prospective_extension=True))
    else:dump('LADDER1255',dict(utc=utc(),stop='k26 did not pass2/2; no cohort or Stage4',tracked_known_letters=None))
    checkpoint('conditional ladder complete')

if __name__=='__main__':main()
