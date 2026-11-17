"""The optional, precommitted en1/fi1 capacity check within BLANKMAX Stage1."""
import sys
sys.dont_write_bytecode=True
import collections,json,random,shutil,subprocess
import bm1365_run as b

def freeze():
    s=b.read(b.R/'STAGE1.json');remaining=10800-b.clock('optional_capacity_budget')
    k=max((r['k'] for r in s['rows'] if r.get('certified_completions',0)>0),default=0)
    required=8*(50 if k<=22 else 100)+6000+180+(1200 if k==27 else 0)
    if not k or s['full_blank_correct'] or remaining<required:
        b.checkpoint('EXTRA_STAGE1',status='NOT_RUN_BUDGET',remaining=remaining,required=required,full_blank_correct=s['full_blank_correct'],reason='Preserve the mandatory conditional6000s LNS/control allocation and180s closeout reserve. A possible full-blank extension also needs1200s Stage3. Source preparation uses any remaining time on GO.')
        return
    cases=[]
    for i,plant in enumerate(('en1','fi1')):
        p=b.read(b.G/'inputs'/(plant+'.json'));freq=collections.Counter(x for cr in p['crib'] for x in cr if x is not None)
        for j in range(4):
            seed=13658000+i*1000+k*10+j
            B=sorted(random.Random(seed).sample(range(27),k)) if j<3 else sorted(sorted(range(27),key=lambda x:(-freq[x],x))[:k])
            cases.append(dict(tag=f'{plant}_k{k}_{j}',plant=plant,k=k,kind='random' if j<3 else 'most_used_known',seed=seed,B=B,N=list(range(29)),cap=50 if k<=22 else 100,packet=str((b.G/'inputs'/(plant+'.json')).relative_to(b.ROOT)),state=str((b.G/'states'/(plant+'_true.json')).relative_to(b.ROOT)),answer=str((b.G/'answers'/(plant+'.json')).relative_to(b.ROOT))))
    b.write(b.R/'BASE_STAGE1.json',s)
    b.write(b.R/'EXTRA_FREEZE.json',dict(utc=b.utc(),k=k,cases=cases,source=b.pin(__file__),remaining_seconds=remaining,reserved_seconds=required,primary_stage1=b.pin(b.R/'BASE_STAGE1.json'),definition='Optional plants tested only at largest primary k with any certified completion. Same row pool,29 blank names,caps,classification and2/3 random-set k_max rule. Final eligibility uses task rule: k_max>=22 on some tested plant; preserve primary-only verdict separately.'))

def run():
    f=b.read(b.R/'EXTRA_FREEZE.json');assert b.pin(__file__)==f['source'];b.clock('optional_capacity_before');s=b.read(b.R/'BASE_STAGE1.json');extra=[]
    for cfg in f['cases']:extra.append(b.refill(cfg))
    for plant in ('en1','fi1'):
        rr=[r for r in extra if r['plant']==plant];correct=sum(r['kind']=='random' and r['outcome']=='CERTIFIED_CORRECT' for r in rr)
        s['plants'][plant]=dict(k_max=f['k'] if correct>=2 else None,tested_k=[f['k']],largest_any_certified=max([r['k'] for r in rr if r.get('certified_completions',0)>0],default=None),optional=True)
    s['rows'].extend(extra);s['primary_verdict']=s['status'];s['stage2_eligible']=any((p['k_max'] or 0)>=22 for p in s['plants'].values());s['full_blank_correct']=any(r['k']==27 and r['outcome']=='CERTIFIED_CORRECT' for r in s['rows']);s['stage3_eligible']=s['full_blank_correct'];s['status']='GO' if s['stage2_eligible'] else 'STOP';s['optional_completed']=True;s['awake_seconds']=b.clock('optional_capacity_after');b.write(b.R/'STAGE1.json',s)
    b.checkpoint('EXTRA_STAGE1',status='PASS',rows=extra,final_stage1_verdict=s['status'],k=f['k'])

if __name__=='__main__':globals()[sys.argv[1]]()
