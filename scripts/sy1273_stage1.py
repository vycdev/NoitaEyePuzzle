"""Frozen-input exact consensus fits, seals, then diagnostic answer comparison."""
from sy1273_common import *

def prepare():
    clock('stage1_prepare',True);cases=[]
    catalog=read(ROOT/'results/tchorizon_1266_20261110/INPUTS_pilot26.json')['cases']
    m=rules()
    for c in catalog:
        src=ROOT/c['input']['path'];assert pin(src)==c['input'];p=read(src)
        tag=c['tag'];dest=G/'inputs'/(tag+'.json');write(dest,p)
        cases.append(dict(tag=tag,type=c['type'],language=c['language'],input=pin(dest),
                          reference=c['input'],answer=c['answer']))
        if c['type']=='plant':
            rng=random.Random(1273000200+(0 if c['language']=='EN' else 1));rs=m.banks(83,27)
            q=list(range(83));rng.shuffle(q);T=[list(range(83))]
            for a in range(1,27):
                while True:
                    row=list(range(83));rng.shuffle(row)
                    if m.defect(row)%2==0 and all((row[r]+1)%83!=rs[a] for r in rs):break
                T.append(row)
            pp=dict(p,ciphertext=m.physical(p['crib'],T,q),fixed_actions={'0':list(range(83))})
            ft='free_'+c['language'];ip=G/'inputs'/(ft+'.json');write(ip,pp)
            ap=G/'answers'/(ft+'.json');write(ap,dict(T=T,q=q,plaintext=p['crib']))
            cases.append(dict(tag=ft,type='free',language=c['language'],input=pin(ip),answer=pin(ap),seed=1273000200+(0 if c['language']=='EN' else 1)))
    dump('INPUTS1273',dict(utc=utc(),cases=cases))
    return cases

def grade(cases):
    seal=read(R/'SEAL1273.json');assert len(seal['rows'])==len(cases)
    rows=[];m=rules();n=83;rs=m.banks(n,27)
    for c in cases:
        p=read(ROOT/c['input']['path']);out=read(G/'outputs'/(c['tag']+'.json'))
        ans=read(ROOT/c['answer']['path']);true=ans['q'];pi=out['pi'];offsets=out['offsets']
        # Max accuracy over a single common rotation; no independent relabeling.
        shifts=collections.Counter((u-v)%n for u,v in zip(pi,true));j,count=max(shifts.items(),key=lambda z:(z[1],-z[0]))
        truth_gauge=[(v-true[0])%n for v in true];true_offsets=[(r-true[0])%n for r in rs]
        bands={str(lo)+'-'+str(hi):dict(observations=0,untouched=0,planted_agrees=0,
               fitted_agrees=0,fitted_untouched=0,fitted_disturbed=0,correct_emitted_names=0)
               for lo,hi in [(0,9),(10,29),(30,59),(60,99),(100,999)]}
        for text,ct in zip(p['crib'],p['ciphertext']):
            deck=list(range(n));touched=set()
            for d,(a,y) in enumerate(zip(text,ct)):
                k=next(k for k in bands if int(k.split('-')[0])<=d<=int(k.split('-')[1]));b=bands[k]
                untouched=deck[rs[a]] not in touched
                planted=(truth_gauge[y]-true_offsets[a]-d)%n==0
                fitted=(pi[y]-offsets[a]-d)%n==0
                b['observations']+=1;b['untouched']+=untouched;b['planted_agrees']+=planted
                b['fitted_agrees']+=fitted;b['fitted_untouched']+=fitted and untouched
                b['fitted_disturbed']+=fitted and not untouched
                b['correct_emitted_names']+=(pi[y]-true[y])%n==j
                rot=deck[1:]+deck[:1]
                touched.update(rot[v] for u,v in enumerate(ans['T'][a]) if u!=v)
                deck=[rot[v] for v in ans['T'][a]]
        # For a shuffled supplied text, physical touch marks are only a paired
        # reference diagnostic, not the actual path that generated ciphertext.
        for b in bands.values():b['agreement_purity']=b['fitted_untouched']/max(1,b['fitted_agrees'])
        rr=dict(tag=c['tag'],type=c['type'],language=c['language'],names_correct_up_to_rotation=count,
                alignment=j,score=out['score'],upper_bound=out['upper_bound'],status=out['status'],
                optimum_proved=out['optimum_proved'],bootstrap=out['bootstrap'],seconds=out['seconds'],
                planted_score=sum(b['planted_agrees'] for b in bands.values()),bands=bands,
                offset_accuracy_up_to_same_rotation=sum((u-v)%n==j for u,v in zip(offsets,rs)),
                shuffled_touch_reference_only=c['type']=='shuffle',chance_fixed_assignment=sum(map(len,p['crib']))/83)
        rows.append(rr)
    plants=[r for r in rows if r['type']=='plant'];passed=len(plants)==2 and all(r['names_correct_up_to_rotation']>=62 for r in plants)
    dump('GRADE1273',dict(utc=utc(),rows=rows,gate_62_of_83_both=passed,
        control_warning='1027/83 is a fixed independent assignment expectation, not an optimized-consensus null threshold; copied prefixes and fitted parameters inflate maximized controls.',
        next_stage='ELIGIBLE' if passed else 'NOT_ELIGIBLE_STAGE1_NAME_GATE_FAILED'))
    print(json.dumps(dict(gate=passed,rows=[{k:r[k] for k in ('tag','names_correct_up_to_rotation','score','planted_score','status')} for r in rows])),flush=True)

def main():
    clock('stage1_start',True)
    assert read(R/'CLEAN1273.json')['status']=='PASS' and read(R/'TINY1273.json')['status']=='PASS'
    cases=prepare();code=[pin(ROOT/('scripts/'+s)) for s in ('sy1273_common.py','sy1273_consensus.py','sy1273_stage1.py')]
    dump('FREEZE1273',dict(utc=utc(),code=code,before_fresh_pilots=True,fit_seconds=118,inclusive_seconds=120,
        initialization='8s deterministic bank-seeded/random-restart alternating exact assignments',
        objective='All full-text equations, unweighted; pi bijective, offsets distinct, pi[0]=0; maximize exact satisfied multiplicities',
        stage1_gate='At least62/83 names correct up to rotation on each of two graded1266k26plants',
        fresh_stop='First0/2; k26=2/2 permits cohort4+2;3/4 cohort permits W5two',synthetic_only=True))
    receipts=[]
    for c in cases:
        clock('batch_'+c['tag'],True)
        for z in code:assert pin(ROOT/z['path'])==z
        out=G/'outputs'/(c['tag']+'.json')
        row=child(c['tag'],'scripts/sy1273_consensus.py',[ROOT/c['input']['path'],out,118],120)
        assert row['returncode']==0 and not row['reason'],row
        row['output']=pin(out);receipts.append(row)
        dump('CALLS1273',dict(rows=receipts))
    dump('SEAL1273',dict(utc=utc(),rows=receipts,before_answer_grading=True,development_inputs_already_graded=True))
    grade(cases);clock('stage1_complete')
if __name__=='__main__':main()
