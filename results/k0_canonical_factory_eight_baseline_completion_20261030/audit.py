"""Step430 frozen two-stage NAT audit; historical access only after seals."""
import hashlib,json,time,sys
from pathlib import Path
import factory as F, measurement as M, pipeline as P, comparator as C, selector as T
D=Path(__file__).resolve().parent
G=D/'generated'
IDS=[398100000,398100006,398100007,398100001,398100008,398100002,398100015,398100003]
PHYS=['trial','pt','key','S']
COMP=['book','language','source_hash','base_source_hash','histograms','base_histograms','key_hash','gap','source_attempts','Q']
FILES=['factory.py','face_location.py','measurement.py','pipeline.py','comparator.py','selector.py','audit.py','shared_detector.cjs','detector_source.cjs','counters.py','graph.py','CONTRACT.json','development.py','supplement.py','instruments.py','rehearsal.py']
class Stop(Exception):pass
def cmp(a,b,layer,reps):
 rr=[]; err=C.compare(C.from_object(a),b,reps=rr)
 reps.extend([dict(layer=layer,path=x,a=y,b=z) for x,y,z in rr])
 if err:raise Stop(dict(layer=layer,path=err[0],reason=err[1],reconstructed=err[2],reference=err[3]))
def match(qs,ss,packet,score,ids):
 result=dict(status='MATCH',rows=[],physical_matched=0,full_matched=0,representation_differences=[],semantic_difference=None)
 try:
  if [q['trial'] for q in qs]!=ids or [s['trial'] for s in ss]!=ids:raise Stop(dict(layer='inventory',reason='ID/order'))
  for q,s,(raw,r),(sr,_) in zip(qs,ss,packet,score):
   for field in PHYS:
    if F.canonical(q[field])!=F.canonical(r[field]):raise Stop(dict(layer='physical '+field,reason='canonical bytes differ',trial=q['trial']))
    cmp(q[field],raw[field],'physical '+field,result['representation_differences'])
   result['physical_matched']+=1
   for field in COMP:cmp(q[field],raw[field],'companion '+field,result['representation_differences'])
   cmp(q['H'],raw['H'],'SHARED detector H',result['representation_differences'])
   cmp(s,sr,'SHARED score',result['representation_differences'])
   result['full_matched']+=1
   result['rows'].append(dict(trial=q['trial'],language=q['language'],E8=s['E8'],S2=s['S2'],joint=s['joint']))
 except (Stop,KeyError,ValueError) as e:
  result.update(status='DISCREPANCY',semantic_difference=e.args[0],stopped_trial=qs[len(result['rows'])]['trial'])
 return result
def refs(ids):
 pins={z['path']:z for z in json.loads((D/'CONTRACT.json').read_bytes())['historical_expected_inventory']}
 base=F.PRODUCER_ROOT/'results/k0_source_side_lateness_20261030/generated/pilot'
 return [T.select(base/n,ids,pins[str(base/n)]) for n in ('packets.jsonl','scores.jsonl')]
def freeze():
 P.clock('freeze after disjoint development')
 pins=[dict(path=n,**P.digest(D/n)) for n in FILES]
 contract=dict(status='FROZEN',utc=P.now().isoformat(),ids=IDS,pilot=IDS[:2],development=list(range(430000000,430000009)),physical=PHYS,companion=COMP,score='complete shared score projection',numeric='exact finite decimal rational tokens; boolean is distinct; no epsilon; duplicate keys and nonfinite rejected',representation='record token spelling separately; do not claim whole-record bytes',stop='first comparison mismatch or runtime failure; no repair or regrade',forecast='twice remaining work plus full independent eight regeneration/reconstruction plus 900 seconds',pins=pins)
 P.save(D/'FREEZE.json',contract)
def verify():
 z=json.loads((D/'FREEZE.json').read_bytes())
 for x in z['pins']:assert P.digest(D/x['path'])=={'bytes':x['bytes'],'sha256':x['sha256']}
def run():
 verify();books=F.Books(); P.clock('pilot generation before historical access'); t=time.monotonic()
 q,s,_=P.construct(G/'pilot',IDS[:2],books,'pilot'); P.verify_seal(G/'pilot'); elapsed=time.monotonic()-t
 P.clock('pilot sealed before historical carrier selection')
 pkt,sco=refs(IDS[:2]); result=match(q,s,pkt,sco,IDS[:2]);P.save(D/'PILOT_COMPARISON.json',result)
 P.finish_comparison(G/'pilot',q,s,result)
 if result['status']!='MATCH':P.clock('binding pilot comparison stop');return
 remaining=10800-(P.now()-P.START).total_seconds(); estimate=2*(3*elapsed+20)+4*elapsed+900
 P.save(D/'FORECAST.json',dict(pilot_seconds=elapsed,estimated_seconds=estimate,remaining_seconds=remaining,pass_forecast=estimate<remaining,formula='2*(3*pilot generation/validation seconds + 20s comparisons) + 4*pilot seconds for all-eight regeneration + 900s delivery'))
 if estimate>=remaining: P.clock('forecast incomplete');return
 P.clock('six remaining generation before historical selection');q2,s2,_=P.construct(G/'remaining',IDS[2:],books,'pilot');P.verify_seal(G/'remaining');P.clock('six remaining sealed')
 p2,t2=refs(IDS[2:]);r2=match(q2,s2,p2,t2,IDS[2:]);P.save(D/'REMAINING_COMPARISON.json',r2)
 if r2['status']!='MATCH':P.clock('binding remaining comparison stop');return
 P.clock('eight group summary and independent empty rebuild')
 allq=q+q2;alls=s+s2
 raw=C.parse((F.PRODUCER_ROOT/'results/k0_source_side_lateness_20261030/PILOT.json').read_bytes());reps=[]
 try:
  cmp(P.summary(alls),raw['cells']['NAT'],'NAT summary',reps)
  for l in ('en','fi'):cmp(P.summary([x for x in alls if x['language']==l]),raw['strata'][l]['NAT'],'NAT summary '+l,reps)
 except Stop as e:
  P.save(D/'SUMMARY_COMPARISON.json',dict(status='DISCREPANCY',trace=e.args[0],representation_differences=reps));P.clock('binding summary stop');return
 P.save(D/'SUMMARY_COMPARISON.json',dict(status='MATCH',summary=P.summary(alls),representation_differences=reps))
 rebuilt_q,rebuilt_s,_=P.construct(G/'rebuild',IDS,F.Books(),'pilot');P.verify_seal(G/'rebuild')
 pkt,sco=refs(IDS); P.stream(G/'rebuild/historical_selected_packets.jsonl',[x[1] for x in pkt]);P.stream(G/'rebuild/historical_selected_scores.jsonl',[x[1] for x in sco])
 rr=match(rebuilt_q,rebuilt_s,pkt,sco,IDS);P.save(D/'REBUILD_COMPARISON.json',rr)
 if rr['status']!='MATCH':P.clock('binding rebuild comparison stop');return
 assert F.canonical(rebuilt_q)==F.canonical(allq) and F.canonical(rebuilt_s)==F.canonical(alls)
 P.finish_comparison(G/'rebuild',rebuilt_q,rebuilt_s,rr);P.clock('eight group rebuild checkpoint')
if __name__=='__main__':
 if sys.argv[1:] == ['freeze']:freeze()
 elif sys.argv[1:]==['run']:run()
 else:raise SystemExit('freeze or run')
