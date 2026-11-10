"""Conditional fresh partial-text check; never ciphertext-only gate credit."""
from tq1283_common import *
from tq1283_run import launch_batch,grade
from tq1283_model import make
def plan():
    dump('KNOWN_FRESH_PLAN',dict(frozen_utc=utc(),condition='If no ciphertext-only p passes, but at least1/2 dev plants certifies at a supplied-prefix rung, run Stage3 at p29 with the lowest passing fraction among .5,.75. Otherwise SKIP by entry rule.',selection='At least1/2 complete legal >=98% dev plaintexts, all residuals re-encrypting exactly; choose .5 before .75. No algorithm or budget tuning.',settings='Original frozen decoder, alphabet, p29 law/readers, P/S3 sources and1200s inclusive cap. Known fraction supplied per message, floor(fraction*length).',cases='2EN,2FI plus EN shuffled and FI C0nd, original reserved fresh seed rule1283010000000+2900+i for i0,1,2,3,10,11; book i%2.',sealing='All six outputs sealed before any of their answers is graded.',credit='Partial-text fresh check only; no ciphertext-only, p83 or owner actual-input gate credit. FI v4 remains unavailable.'))
def run():
    clock('known_fresh_entry');rows=read(R/'SUMMARY.json')['rows'];passing=[]
    assert not any(r['success'] for r in rows if r['known_letters']==0 and not any(s in r['tag'] for s in ('shuffle','free'))),'CIPHERTEXT_ONLY_BRANCH_ALREADY_HANDLED'
    for pct in (50,75):
        group=[r for r in rows if r['tag'].endswith('_known'+str(pct))]
        if any(r['success'] for r in group):passing.append(pct)
    if not passing:
        dump('KNOWN_FRESH_DECISION',dict(status='NOT_ELIGIBLE',reason='Neither50% nor75% supplied-prefix dev rung has even1/2 complete legal successes.',plants_generated=0));return
    pct=min(passing);clock('stage3_known_before',fraction=pct/100)
    specs=[(f'knownfresh29_{i}','en' if i<2 else 'fi',i,'plant',i%2) for i in range(4)]
    specs+=[('knownfresh29_shuffle','en',10,'shuffled',0),('knownfresh29_free','fi',11,'free',1)]
    dump('KNOWN_FRESH_DECISION',dict(status='FROZEN_BEFORE_GENERATION',selected_percent=pct,seeds=[1283010000000+2900+i for _,_,i,_,_ in specs],plan=pin(R/'KNOWN_FRESH_PLAN.json')))
    for tag,lang,i,kind,book in specs:make(tag,29,lang,1283010000000+2900+i,kind,pct/100,book)
    tags=[s[0] for s in specs];seals=[]
    for i in range(0,6,2):seals.append(launch_batch(tags[i:i+2]))
    fresh=[]
    for i,seal in zip(range(0,6,2),seals):fresh+=grade(tags[i:i+2],seal)
    write(R/'SUMMARY.json',dict(rows=rows+fresh));stages=read(R/'STAGES.json');stages.update(stage3='COMPLETE; fresh partial-text check only, not ciphertext-only',known_prefix_percent=pct,fresh_known_k_of_4=sum(r['success'] for r in fresh[:4]));dump('STAGES',stages)
    clock('stage3_known_after');checkpoint('sealed fresh partial-text p29 check')
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='plan':plan()
    else:run()
