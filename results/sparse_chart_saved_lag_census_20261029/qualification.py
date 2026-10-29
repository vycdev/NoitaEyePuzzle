"""Post-seal supplemental checks and auditor-fixture controls."""
import json, collections
from fractions import Fraction
from pipeline import record,clean
from counters import summary,run_bits
from postseal_compare import compare_one,from_pairs
from workflow import O,G,sha,verify_freeze,write,stamp,original

def main():
 stamp('supplemental_qualification_start');verify_freeze();r=record({'stage':'fixture','trial':296000000,'arm':'TB3','language':'en'},[[0,1]+[2]*63+[3],[0,2]+[2]*63+[4]]+[[j]*66 for j in range(3,10)]);q=from_pairs(r['sufficient']['pairs']);d=summary(q)
 score={'S2':d['S2'],'E8':float(d['E8']) if d['E8'] is not None else None,'bins':d['bins'],'bin_opportunities':d['bin_opportunities'],'lag_counts':q['counts']};n,m,b=compare_one(score,q);assert not b and len(n)==5 and 'RF' in m
 score['S2']+=1;assert len(compare_one(score,q)[2])==1
 rows=[json.loads(x) for x in (G/'records.jsonl').read_text().splitlines()];sens=collections.defaultdict(lambda:{'n':0,'max_lags_1_63':0,'events13_lags_1_63':0,'max_lags_1_64':0,'events13_lags_1_64':0})
 for r in rows:
  stage=r['identity']['stage'];x=sens[stage];x['n']+=1;lengths=[b-a+1 for p in r['sufficient']['pairs'] for a,b in run_bits(p['bits'][:63])];m63=max(lengths,default=0);m64=r['derived']['Lmax'];x['max_lags_1_63']=max(x['max_lags_1_63'],m63);x['max_lags_1_64']=max(x['max_lags_1_64'],m64);x['events13_lags_1_63']+=m63>=13;x['events13_lags_1_64']+=m64>=13
 n=0
 for m,q in original():
  k=q['key'];R=set(k['read']);F=set(k['regionF']);N=set(k['regionN']);assert len(k['read'])==len(R)
  if 'chart_pairs' in k:
   assert len(k['chart_pairs'])==len(R)
   for ps in k['chart_pairs']:
    assert len(ps)==k['K']
    for a,b in ps:assert a!=b and (a in R or b in R) and ((a in F and b in F) or (a in N and b in N))
  n+=1
 assert n==336
 write(O/'SUPPLEMENTAL_QUALIFICATION.json',{'code_pin':sha(O/'qualification.py'),'postseal_comparator_fixtures':'pass full, absent and deliberately altered scalar','chart_pair_legality_checked_packets':n,'lag_window_sensitivity':dict(sens),'note':'Step 283 all-packet audit summary does not itself specify its window; scored 320 packet full run values match the lags1..64 census. Lags1..63 sensitivity is shown separately.'});stamp('supplemental_qualification_complete',packets=n)
if __name__=='__main__':main()
