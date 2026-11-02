"""Stage1 matched-opening timing addendum, synthetic only, before gate plants."""
from short_rule_crib_common import *
def run():
 checkpoint('stage1_framed_forecast_before');f=filler();ref,_=marathon();native=Native();menu=read(G/'MENU.json');out={}
 for ri,rule in enumerate(RULES):
  if read(R/'BUILD.json')[rule]['build']!='PASS':continue
  t=time.monotonic();rows=[]
  for A in[27,30]:
   seed=923050000+10000*ri+A;bid=76 if A==27 else 36190;p=f.natural(A,bid,seed);k=sample(A,seed+1);c=encrypt(p['plaintext'],ref.expand(params(k,rule)));z=native.search(c,A,rule,p['plaintext'][0][:6]);assert not z['capped']and any(h['key']==k for h in z['hits']);tt=time.monotonic();survivors=0;words=0;zero=0
   for e in menu['alphabets'][str(A)]:
    ls,_,_=native.labels(c,A,rule,known(e['symbols']));survivors+=len(ls);words+=sum(routewords(A,int(r))for r,_,_ in ls);zero+=not len(ls)
   filter_s=time.monotonic()-tt;perword=(z['seconds']-z['label_seconds'])/max(1,z['tested_words']);forecast=2*(filter_s+words*perword)*1.25+20
   rows.append(dict(A=A,seed=seed,book=bid,true_OPEN6_seconds=z['seconds'],true_words=z['tested_words'],true_keys=z['count'],warmup_zero_entries=zero,label_survivors=survivors,menu_expected_words=words,filter_seconds=filter_s,eye_plus_four256_decoys_forecast_seconds=forecast,forecast_rule='2x full synthetic menu word cost +25% decoy fraction +20s; heuristic, caps unresolved'))
  out[rule]=rows;write(R/'FRAMED_FORECASTS.json',out);charge('stage1_'+rule+'_framed_forecast',time.monotonic()-t);checkpoint('stage1_'+rule+'_forecast_complete',forecast_seconds=sum(r['eye_plus_four256_decoys_forecast_seconds']for r in rows))
 checkpoint('stage1_framed_forecast_complete')
if __name__=='__main__':run()
