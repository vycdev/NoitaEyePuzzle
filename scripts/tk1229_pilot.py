"""Prospectively frozen fresh TC repeated-passage sensitivity pilot."""
from tk1229_closure import *
def freeze():
    pushed('RESERVATIONS1229');pushed('SOURCE_POOL1229');clock('stage1_freeze',True)
    dump('PILOT_FREEZE1229',dict(utc=utc(),code=[pin(ROOT/p) for p in ['scripts/tk1229_common.py','scripts/tk1229_model.py','scripts/tk1229_closure.py','scripts/tk1229_pilot.py']],source=pin(R/'SOURCES1229.json'),source_qualification=read(R/'RESERVATIONS1229.json')['qualified_FI'],seeds=read(R/'RESERVATIONS1229.json')['seeds'],pilot=dict(languages=['EN','FI'],per_language_per_count=10,counts=[0,1],pools=['P_S3','P_ALL'],case_cap_seconds=8),continuation_rule='All zero-variant minima exactly zero and at least8/10 per language AND pool have their one planted cell in an optimal release set. If not, stop Stage1 as UNPOWERED and proceed to Stage3. No Eye/parent byte before pushed actual freeze.',definition='Release an actual target cell once across all overlaps. Drop its incoming plaintext equalities, retain all outgoing equalities. Rebuild maximal retained equal-word runs, extract a fresh partial glyph map for each, and lift it to all before/after state charts in that run. Full bijective chart assignments certify closure upper bounds. Exact interval-supported contradiction cuts give lower bounds. This tests the TC/K0 right-action equality law, not complete legal-action feasibility.',m='Right-action law is independent of finite deck size m. The observed83 glyphs require at least83 chart labels; the closure computation uses83. Historical finite-action parameter m does not enter these necessary equations.',warning='Keeping a whole-window map after a plaintext release is unsound for general TC: a changed letter can alter the suffix transport. Run splitting is required. Static common public-chart families in1227 are a different hypothesis.',full_if_pilot_passes=dict(per_language=100,counts=[0,1,2,4],each_count=25,localization_rule='at least18 of first20 at counts1,2; allzero k=0, upper<=count everywhere',clause_nulls=200,realizable_nulls=100,small_bruteforce_cases=30),labels=dict(FIT_FEW='POWERED and Eye k<=6 strictly below empirical1% of both null types',FIT_MANY='POWERED and Eye k>6 below both5%',NULLLIKE='POWERED and otherwise',UNRESOLVED='certified bounds straddle threshold at cap'),owner_gate='No decoder gate or Eye R call from a structural pilot alone.',count_cap=1,count_scope='One representative only; zero optimum has exactly one set. No uniqueness from a cap of1.'))
    checkpoint('stage1 TC run-splitting law and power pilot freeze')
def run():
    pushed('PILOT_FREEZE1229');clock('stage1_pilot',True);rows=[]
    for pool in ['P_S3','P_ALL']:
        for lang in ['EN','FI']:
            for count in [0,1]:
                for i in range(10):
                    seed=4122900000+(['P_S3','P_ALL'].index(pool)*1000)+(['EN','FI'].index(lang)*100)+count*20+i
                    clock('pilot:'+str(seed))
                    ct,a,states=plant(lang,seed,count,pool)
                    obs=observations(ct);assert replay_physical(obs,a['V'],states)
                    tag=f'pilot_{pool}_{lang}_{count}_{i}';ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json'
                    write(ip,dict(ciphertext=ct,obs=obs));write(ap,a)
                    rr=solve(obs,POOLS[pool],8,known=a['V']);assert rr['upper']<=count
                    row=dict(pool=pool,language=lang,count=count,i=i,seed=seed,planted_V=a['V'],localized=rr['status']=='OPTIMAL' and rr['k_min']==count,minimum=rr['k_min'],status=rr['status'],lower=rr['lower'],upper=rr['upper'],seconds=rr['seconds'],input=pin(ip),answer=pin(ap),physical_witness=True)
                    write(G/f'outputs/{tag}.json',rr);rows.append(row)
                print(pool,lang,count,'minima',[r['minimum'] for r in rows[-10:]],'localized',sum(r['localized'] for r in rows[-10:]),flush=True)
                dump('PILOT_PROGRESS1229',dict(utc=utc(),rows=rows))
    powers=[]
    for pool in ['P_S3','P_ALL']:
        for lang in ['EN','FI']:
            z=[r for r in rows if r['pool']==pool and r['language']==lang and r['count']==0]
            o=[r for r in rows if r['pool']==pool and r['language']==lang and r['count']==1]
            powers.append(dict(pool=pool,language=lang,zero_exact=sum(r['minimum']==0 for r in z),one_localized=sum(r['localized'] for r in o),POWERED=all(r['minimum']==0 for r in z) and sum(r['localized'] for r in o)>=8))
    result=dict(utc=utc(),rows=rows,powers=powers,POWERED=all(x['POWERED'] for x in powers),plant_packets=len(rows),full_controls_run=False,Eye_parent_calls=0,source_qualified=True,scope='A missed planted change is loss of localization power of the closure law, not failed legal TC encryption. All known planted release sets independently replay physical state charts.')
    dump('PILOT1229',result);print('POWERED',result['POWERED'],powers,flush=True)
    checkpoint('stage1 fresh TC pilot result '+('POWERED' if result['POWERED'] else 'UNPOWERED'))
if __name__=='__main__':globals()[sys.argv[1]]()
