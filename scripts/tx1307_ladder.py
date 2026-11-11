"""Conditional controls and descent; no fresh cohort is generated in1307."""
from tx1307_run import *

def run_tags(tags,cap):
    complete=[]
    for i in range(0,len(tags),2):
        pair=tags[i:i+2]
        if LIMIT-clock('stage2_budget_before',solver=True)<cap+220:
            dump('TIME_LIMIT',dict(utc=utc(),unrun=tags[i:],cap=cap,
                external_blocker='Original12600-second measured-awake cap leaves insufficient time for this complete call and closeout.'))
            break
        batch(pair,cap); complete+=pair
    return grade(complete) if complete else []

def stage2():
    s=read(R/'STAGE1.json'); lifted=[lang for lang in ('fi','en')if s['lift'][lang]]
    if not lifted:
        dump('STAGE2',dict(status='NOT_RUN_NO_PILOT_LIFT',rows=[],structural={}));return
    clock('stage2_before'); rows=[]
    tags=[f'{lang}_25_SHUFFLED_{seed}'for lang in lifted for seed in (1307001,1307002)]
    rr=run_tags(tags,900);rows+=rr
    structural={lang:lift(s['rows']+rows,lang,'SHUFFLED')for lang in lifted
        if sum(r['language']==lang and r['arm']=='SHUFFLED'for r in rows)==2}
    dump('STAGE2_SHUFFLED',dict(rows=rows,structural=structural));clock('stage2_shuffled_checkpoint')
    if (R/'TIME_LIMIT.json').exists():
        dump('STAGE2',dict(status='TIME_LIMIT',rows=rows,structural=structural));return
    lowest={lang:.25 for lang in lifted if any(r['language']==lang and r['arm']=='TRUE'and r['success']for r in s['rows'])}
    alive=lifted[:]
    for frac,cap in ((.1,900),(0,1500)):
        if not alive:break
        tags=[f'{lang}_{int(frac*100)}_{arm}_{seed}'for lang in alive
            for arm,seeds in [('TRUE',(1307001,1307002)),('NONE',(1307001,))]for seed in seeds]
        rr=run_tags(tags,cap);rows+=rr
        next_alive=[]
        for lang in alive:
            true=[r for r in rr if r['language']==lang and r['arm']=='TRUE']
            if len(true)==2 and any(r['success']for r in true):lowest[lang]=frac;next_alive.append(lang)
        alive=next_alive
        dump('STAGE2_DESCENT_'+str(int(frac*100)),dict(rows=rr,lowest_TRUE=lowest));clock('stage2_descent_checkpoint',fraction=frac)
        if (R/'TIME_LIMIT.json').exists():break
    if not (R/'TIME_LIMIT.json').exists():
        tags=[]
        for lang,frac in lowest.items():
            tags += [f'{lang}_{int(frac*100)}_DETECTED_{seed}'for seed in (1307001,1307002)]
            tag=f'null_{lang}_{int(frac*100)}'
            p=make(tag,29,lang,1307020000+(lang=='fi'),kind='shuffled',fraction=frac)
            p.update(ties=read(G/'ties'/'TRUE.json')['groups'],arm='TRUE_NULL',fraction=frac,seed=1307001)
            write(G/'inputs'/(tag+'.json'),p);tags.append(tag)
        dump('STAGE2_FINAL_FREEZE',dict(utc=utc(),inputs=[pin(G/'inputs'/(t+'.json'))for t in tags]))
        # Different lowest fractions can have different prescribed caps.
        for cap in (900,1500):
            group=[t for t in tags if (1500 if read(G/'inputs'/(t+'.json'))['fraction']==0 else 900)==cap]
            if group:rows+=run_tags(group,cap)
            if (R/'TIME_LIMIT.json').exists():break
    dump('STAGE2',dict(status='TIME_LIMIT'if(R/'TIME_LIMIT.json').exists()else'COMPLETE',rows=rows,
        structural=structural,lowest_TRUE=lowest,lowest_DETECTED={lang:lowest[lang]for lang in lowest
            if any(r['language']==lang and r['arm']=='DETECTED'and r['success']for r in rows)},
        null_legal=sum(r['certificate']for r in rows if r['arm']=='TRUE_NULL')))
    clock('stage2_checkpoint');print(json.dumps(read(R/'STAGE2.json')),flush=True)
if __name__=='__main__':stage2()
