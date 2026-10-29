from common import *
from stage0 import authenticated

clock('Stage0a before opening sealed references')
seal=obj(OUT/'FRESH_SEAL.json')
for row in seal['files'].values():
    assert hashlib.sha256(read(row['path'])).hexdigest()==row['sha256']
fresh=[json.loads(x) for x in read(GEN/'fresh_profiles.jsonl').splitlines()]
old,auth=authenticated(ROOT/'results/shifted_returns_20261029','saved_profiles.jsonl')
assert old is not None
old={(r['id'],r['trial']):r['profile'] for r in old}
e=obj(OUT/'EYE_ONSET.json')['profile'];ep=obj(ROOT/'results/shifted_returns_20261029/EYE_PROFILE.json')['profile']
saved=obj(OUT/'SAVED_ONSET.json')['cohorts'];sp=obj(ROOT/'results/shifted_returns_20261029/SAVED_REFERENCE.json')['cells']
diff=[];checks=0
def compare(a,b,where):
    global checks
    checks+=1
    if a!=b:diff.append(dict(where=where,fresh=a,reference=b))
def profile(p,q,name):
    compare(p['lag_counts'],[r[6] for r in q['R']],name+' lag1..64')
    compare(p['opportunities'],[r[6] for r in q['comparisons']],name+' opportunities')
    compare(p['bins'],[r[6] for r in q['bin_returns']],name+' bins')
    compare(p['S2'],q['S2'],name+' S2')
    compare(p['E8'],q['early_share'],name+' E8')
profile(e,ep,'Eye')
for r in fresh:profile(r['profile'],old[(r['cohort'],r['trial'])],str((r['cohort'],r['trial'])))
for name,z in saved.items():
    q=sp[name]['early_share'];p=z['E8']
    for k,kold in [('median','median'),('central95','central95')]:compare(p[k],q[kold],name+' '+k)
    for k,kold in [('le','le'),('ge','ge'),('two_sided','rank'),('inside','inside')]:compare(p['Eye'][k],q[kold],name+' rank '+k)
rob=obj(OUT/'ROBUSTNESS.json')
replicated=sum(z['E8']['Eye']['below_2p5'] for k,z in saved.items() if '_A_m' in k)>=3
cutpasses=[]
for i in range(4):
    cutpasses.append(all(any(rob['cohorts'][name][i][s]['Eye']['below_2p5'] for s in ['E8','P8']) for name in ['92_A_m8','92_A_m16']))
reading='NOT REPLICATED' if diff or not replicated else 'ROBUST' if sum(cutpasses)>=3 else 'FRAGILE'
save('REDTEAM.json',dict(exact_match=not diff,reading=reading,checks=checks,packets=len(fresh),required_cohorts={n:sum(r['cohort']==n for r in fresh) for n in ['92_A_m8','98_A_m16','96_A0']},diff=diff,authenticated_reference=auth,all_armA_below_2p5=sum(z['E8']['Eye']['below_2p5'] for k,z in saved.items() if '_A_m' in k),robust_cut_passes=cutpasses,cluster_pass_count=sum(cutpasses),reference_opened_after_fresh_seal=seal['utc']))
clock('Stage0 red-team checkpoint')
print(json.dumps(dict(reading=reading,differences=len(diff),checks=checks,robust_cut_passes=cutpasses)))
for name,z in saved.items():print(name,'E8rank',z['E8']['Eye']['lower_add_one'],'P8rank',z['P8']['Eye']['lower_add_one'],'S2matched',z['S2_matched_E8'])
assert not diff,'STOP: independent count mismatch; no new plants authorized'
