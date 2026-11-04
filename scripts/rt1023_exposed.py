from rt1023_common import *
from rt1023_run import *
checkpoint('stage2_exposed_start')
assert read(OUT/'CONTROLS1023.json')['status']=='PASS'
freeze={'method':'independent LDS only; numeric A4 keyword order; order5 local forced-continuation ordering; exact increasing discrepancy bands; first complete witness','cap_seconds':300,'shape':[24,24,24,5,9,5,20,20,20],'selection':'first complete physical witness','scope':'exposed audit, no freshness credit','engine':pin(GEN/'engine'),'model_assets':[pin(LMROOT/f'generated/models/A{a}_order5.bin') for a in [27,30]],'rule':'>=98% plus both legal physical keys exactly reencrypt; caps UNRESOLVED, never refutations','user_stage_agrees':'at least7 exposed truth recoveries, at least3 fresh truth recoveries, zero negative key'}
write(OUT/'SEARCH_FREEZE1023.json',freeze)
records=[]
for a in [27,30]:
    for i in range(4):
        checkpoint('before_exposed_call',A=a,plant=i)
        d=read(HIST/f'generated/inputs/gate_A{a}_p{i}_plant.json')
        rows,rec=run(f'exposed_A{a}_{i}',d)
        records.append({'A':a,'plant':i,'call':rec,'witness':next((r for r in rows if r['type']=='witness'),None)})
        write(GEN/'exposed_progress.json',records)
write(OUT/'EXPOSED_OUTPUT_SEAL1023.json',{'outputs':[r['call']['output'] for r in records]})
for r in records:
    a,i=r['A'],r['plant'];d=read(HIST/f'generated/inputs/gate_A{a}_p{i}_plant.json');ans=read(HIST/f'generated/answers/gate_A{a}_p{i}.json')
    old=next(z for z in read(HIST/f'GATE_A{a}.json')['records'] if z['plant']==i and z['kind']=='plant')
    r['original_pass']=old['pass_owner'];r['original_status']=old['status']
    if r['witness']:
        w=r['witness'];r['grade']=grade(83,a,d['ct'],w['keyword'],w['q'],ans)
        r['same_key_as_planted']=w['keyword']==ans['w'] and w['q']==ans['q']
    else:r['grade']={'owner_pass':False,'correct':0,'total':1027,'unresolved':r['call']['status']=='UNRESOLVED'}
    r['complete_false_refutation']=r['call']['status']=='COMPLETE' and not r['call']['keys']
    r['grade_agreement']=r['original_pass']==r['grade']['owner_pass']
    del r['witness']
write(OUT/'EXPOSED1023.json',{'records':records,'recoveries':sum(r['grade']['owner_pass'] for r in records),'grade_agreements':sum(r['grade_agreement'] for r in records),'caps':sum(r['call']['status']=='UNRESOLVED' for r in records),'complete_false_refutations':sum(r['complete_false_refutation'] for r in records)})
checkpoint('stage2_exposed_complete',recoveries=sum(r['grade']['owner_pass'] for r in records))
