"""Frozen TCPARTIAL pilot, gated ladder and fresh cohort; seal before grade."""
from pt1270_puzzle import *
import numpy as np

def freeze():
    clock('stage1_freeze')
    assert read(R/'STAGE0.json')['status']==read(R/'REGRESSION.json')['result']['status']==read(R/'STAGE1_CHECKS.json')['status']=='PASS'
    code=[pin(p) for p in sorted((ROOT/'scripts').glob('pt1270_*.py'))]
    f=dict(utc=utc(),before_stage2_plants=True,law='1249 TC/K0 emit, cyclic advance, identity/3-cycle/two swaps; T0 identity; reader no-double legality',names='supplied random q',unknown_moves=26,alphabet='A27, NFKD ASCII, a-z plus space',geometry=L,branch=[[6,70],[7,83]],background_pairs=126,copy_pairs=360,independent_copy_equalities=250,cap_seconds=600,soft_seconds=120,soft=dict(seed=1270,max_iterations=240,restarts=3,table_damping=.55,letter_damping=.5,temperature='max(.7,1.35-.65*iteration/35)',letter_prior='uniform over27 unless clamped, no language model',letter_evidence='card emission times backward marginal plus expected transition compatibility; product across tied positions'),rounding=dict(top_per_letter=8,beam=64,source='pinned1256'),exact=dict(source='pinned1245',moved_row_assumptions=128,core_release=True,known_prefix_folding=True,unknown_letters='free categorical variables, ties hard'),conditions=dict(true='selected branch background+copy ties',none='no asserted letter ties',wrong='same18 body-pair/window-length relations relocated to random non-copy windows; same fixed background, selected puncture offsets retained and original edit cells excluded; known conflicts reject exactly'),known_counts={str(x):[math.floor(x*n) for n in L] for x in (.75,.5,.25)},pilot=dict(plants=2,languages=['EN','FI'],conditions=['true','none','wrong'],gate='True ties lift unknown-position top1 by at least5 percentage points in EACH language, OR true certifies where none fails; zero wrong-tie certificates',denominator='all positions whose original supplied crib is unknown, including tie-propagated knowns'),ladder=dict(fractions=[.75,.5,.25],each='fresh EN/FI true+none, one shuffled ciphertext with ties',pass_rule='both tied plants have independently replayed legal key and >=98% plaintext accuracy, and no shuffle certificate',stop='first rung with zero tied certificates; a legal shuffle certificate invalidates the ladder'),cohort=dict(plants=4,languages=['EN','EN','FI','FI'],nulls=['shuffle','wrong'],pass_rule='report n/4 with >=98% and proven same-ciphertext equivalence; zero null keys'),certificate='legal narrow-law key plus complete text, all crib/ties respected and all9 messages re-encrypt exactly under physical and pull encoders and decode; text residuals listed',sealing='All output artifacts in stage hash sealed before loading evaluator answers; procedural separation',seeds=dict(pilot=[1270000001000,1270000001001],ladder_base=1270000002000,cohort_base=1270000003000),code=code,pins=pin(R/'PINS.json'),sources=pin(R/'SOURCES.json'),max_numeric_workers=2,no_eye_run=True)
    dump('FREEZE',f);checkpoint('STAGE1',dict(status='PASS',freeze=pin(R/'FREEZE.json')))

def verify_freeze():
    f=read(R/'FREEZE.json')
    for x in f['code']:
        assert pin(ROOT/x['path'])==x,('FROZEN_CODE_CHANGED',x['path'])
    for x in read(R/'PINS.json')['pins']:
        assert pin(ROOT/x['path'])==x
    assert pin(R/'SOURCES.json')==f['sources']
    return f

def prepare_plant(tag,lang,seed,fraction):
    p,a=plant(lang,seed,fraction);write(G/'answers'/(tag+'.json'),a)
    return p

def seal(stage,calls):
    files=[]
    for row in calls:
        tag=row['tag'];op=G/'outputs'/(tag+'.json')
        files.extend(pin(p) for p in sorted(op.parent.glob(tag+'.*')) if p.is_file())
    dump('SEAL_'+stage,dict(utc=utc(),before_answer_grading=True,calls=calls,files=files))

def grade(tag,answer_tag,is_null=False):
    out=read(G/'outputs'/(tag+'.json'));p=read(G/'inputs'/(tag+'.json'))
    # Evaluator truth is opened only after the complete stage seal is written.
    a=read(G/'answers'/(answer_tag+'.json'));unknown=[(b,t) for b,row in enumerate(p['crib']) for t,v in enumerate(row) if v is None]
    r=dict(tag=tag,status=out['status'],legal_certificates=0,graded_certificates=0,null=is_null,unknown_positions=len(unknown))
    lp=G/'outputs'/(tag+'.json.letters.npz')
    if lp.exists():
        Q=np.load(lp);pred=[np.argmax(Q[str(b)],axis=1).tolist() for b in range(len(L))]
        right=sum(pred[b][t]==a['plaintext'][b][t] for b,t in unknown)
        r.update(unknown_top1_correct=right,unknown_top1_accuracy=right/len(unknown),soft=read(G/'outputs'/(tag+'.json.soft.json')))
    else:r.update(unknown_top1_correct=None,unknown_top1_accuracy=None)
    for k in out.get('keys',[]):
        model.verify(p,k);r['legal_certificates']+=1
        residuals=[dict(cell=[b,t],expected=a['plaintext'][b][t],recovered=v) for b,row in enumerate(k['plaintext']) for t,v in enumerate(row) if v!=a['plaintext'][b][t]]
        accuracy=1-len(residuals)/sum(L)
        r.update(character_accuracy=accuracy,correct_characters=sum(L)-len(residuals),residuals=residuals,equivalence_certified='Both planted and recovered legal key/text pairs independently re-encrypt the identical full ciphertext' if not is_null else None)
        if accuracy>=.98:r['graded_certificates']+=1
    return r

def pilot():
    verify_freeze();clock('stage2_start');jobs=[]
    for i,lang in enumerate(('EN','FI')):
        base='pilot_'+lang;p=prepare_plant(base,lang,1270000001000+i,.75)
        for kind in ('true','none','wrong'):jobs.append((base+'_'+kind,condition(p,kind,1270000001500+i)))
    dump('PILOT_INPUTS',dict(utc=utc(),inputs=[dict(tag=t,sha256=sha(json.dumps(p,sort_keys=True).encode())) for t,p in jobs]))
    calls=batch(jobs);seal('PILOT',calls);grades=[];comparisons=[]
    for lang in ('EN','FI'):
        gg={kind:grade('pilot_'+lang+'_'+kind,'pilot_'+lang,is_null=kind=='wrong') for kind in ('true','none','wrong')};grades+=list(gg.values())
        lift=gg['true']['unknown_top1_accuracy']-gg['none']['unknown_top1_accuracy']
        advantage=lift>=.05 or (gg['true']['graded_certificates']>0 and gg['none']['graded_certificates']==0)
        comparisons.append(dict(language=lang,lift=lift,lift_percentage_points=100*lift,advantage=advantage,wrong_certificates=gg['wrong']['legal_certificates']))
    passed=all(r['advantage'] and r['wrong_certificates']==0 for r in comparisons)
    out=dict(utc=utc(),status='PASS' if passed else 'STOP_POWER_CHECK',comparisons=comparisons,grades=grades,calls=calls)
    dump('PILOT',out);checkpoint('STAGE2',dict(status=out['status'],comparisons=comparisons));return passed

def shuffle(p,seed):
    z=json.loads(json.dumps(p));rng=random.Random(seed)
    for row in z['ciphertext']:rng.shuffle(row)
    return z

def ladder():
    verify_freeze();lowest=None;rows=[]
    for ri,fraction in enumerate((.75,.5,.25)):
        clock('stage3_rung_'+str(fraction));jobs=[];prefix='ladder_'+str(int(fraction*100))
        for i,lang in enumerate(('EN','FI')):
            base=prefix+'_'+lang;p=prepare_plant(base,lang,1270000002000+ri*10+i,fraction)
            for kind in ('true','none'):jobs.append((base+'_'+kind,condition(p,kind,1270)))
            if i==0:jobs.append((prefix+'_shuffle',shuffle(p,1270000002900+ri)))
        calls=batch(jobs);seal(prefix,calls);grades=[]
        for lang in ('EN','FI'):
            for kind in ('true','none'):grades.append(grade(prefix+'_'+lang+'_'+kind,prefix+'_'+lang))
        grades.append(grade(prefix+'_shuffle',prefix+'_EN',True))
        tied=sum(r['graded_certificates']>0 for r in grades if r['tag'].endswith('_true'))
        untied=sum(r['graded_certificates']>0 for r in grades if r['tag'].endswith('_none'))
        nulls=sum(r['legal_certificates'] for r in grades if r['null'])
        passed=tied==2 and nulls==0
        row=dict(fraction=fraction,known_counts=[math.floor(fraction*n) for n in L],tied=tied,untied=untied,null_legal=nulls,passed=passed,grades=grades,calls=calls);rows.append(row)
        dump('LADDER',dict(utc=utc(),rows=rows,lowest_passing=fraction if passed else lowest))
        checkpoint('STAGE3_'+str(int(fraction*100)),dict(tied=tied,untied=untied,null_legal=nulls,passed=passed))
        if passed:lowest=fraction
        if tied==0 or nulls:break
    return lowest

def cohort(fraction):
    verify_freeze();clock('stage4_start');jobs=[]
    for i,lang in enumerate(('EN','EN','FI','FI')):
        base='cohort_'+str(i)+'_'+lang;p=prepare_plant(base,lang,1270000003000+i,fraction)
        jobs.append((base,condition(p,'true',1270)))
        if i==0:jobs.append(('cohort_shuffle',shuffle(p,1270000003900)))
        if i==2:jobs.append(('cohort_wrong',condition(p,'wrong',1270000003901)))
    calls=batch(jobs);seal('COHORT',calls)
    grades=[grade('cohort_'+str(i)+'_'+lang,'cohort_'+str(i)+'_'+lang) for i,lang in enumerate(('EN','EN','FI','FI'))]
    grades += [grade('cohort_shuffle','cohort_0_EN',True),grade('cohort_wrong','cohort_2_FI',True)]
    n=sum(r['graded_certificates']>0 for r in grades if not r['null']);nulls=sum(r['legal_certificates'] for r in grades if r['null'])
    dump('COHORT',dict(utc=utc(),fraction=fraction,certified=n,plants=4,null_legal=nulls,grades=grades,calls=calls))
    checkpoint('STAGE4',dict(certified=n,plants=4,null_legal=nulls))

if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    else:
        if pilot():
            lowest=ladder()
            if lowest is not None:cohort(lowest)
        else:print('STOP: pilot power check failed; ladder and cohort gated off.',flush=True)
