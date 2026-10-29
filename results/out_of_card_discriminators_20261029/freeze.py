"""Reference-only freeze and complete synthetic finalizer rehearsal."""
from study import *
from counters import NAMES
from evaluate import finalize_file,compare
import bisect

def make_tables(data,which):
 cuts={};arms={a:{} for a in ARMS}
 for s in which:
  pooled=sorted(q['values'][s] for q in data);cuts[s]=[pooled[math.ceil(k*len(pooled)/8)-1] for k in range(1,8)]
  for a in ARMS:
   xs=sorted(q['values'][s] for q in data if q['id']==a);n=len(xs);bins=[0]*8
   for x in xs:bins[bisect.bisect_right(cuts[s],x)]+=1
   arms[a][s]=dict(values=xs,n=n,median=statistics.median(xs),central95=[xs[math.ceil(.025*n)-1],xs[math.ceil(.975*n)-1]],central99=[xs[math.ceil(.005*n)-1],xs[math.ceil(.995*n)-1]],bin_counts=bins)
 return dict(statistics=which,cuts=cuts,arms=arms)

def main():
 clock('Stage4 before reference preparation');verify_inputs();which=load('PILOT.json')['qualifying'];data=load('REFERENCE_SCORES.json')
 tables=make_tables(data,which);save('REFERENCE_TABLES.json',tables)
 # Full holdout AUC table is descriptive, with no selection change.
 aucs={s:{a+' / '+b:auc([q['values'][s] for q in data if q['id']==a],[q['values'][s] for q in data if q['id']==b]) for a,b in combinations(ARMS,2)} for s in which}
 save('REFERENCE_AUC.json',aucs)
 dest=G/'lomo_counters.jsonl';e=os.environ.copy();e['UV_THREADPOOL_SIZE']='1'
 with (G/'lomo_audit.log').open('x') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'audit_lomo.cjs'),str(G/'reference_packets.jsonl'),str(dest),json.dumps(which)],env=e,stdout=log,stderr=log,check=True)
 ldata={i:[] for i in range(9)};checks=0
 for q,z in zip(rows(G/'reference_packets.jsonl'),rows(dest),strict=True):
  assert q['id']==z['id'] and q['trial']==z['trial']
  for i in range(9):
   independent=measure(q['S'],which,drop=i);assert independent['counts']==z['drops'][i]['counts'];assert all(abs(independent['values'][s]-z['drops'][i]['values'][s])<=1e-14 for s in which)
   ldata[i].append(dict(id=q['id'],trial=q['trial'],values=independent['values']));checks+=1
 lomo={str(i):make_tables(ldata[i],which) for i in range(9)};save('LOMO_REFERENCE_TABLES.json',lomo)
 save('LOMO_VALIDATION.json',dict(dropped_packets=checks,statistic_count=len(which),independent_count_disagreements=0,same_omission_reference_per_message=True))
 protocol=dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),statistics=which,unit='whole nine-message packet, matched source/key group',reference='64 packets per arm, EN32/FI32, equal mixture, no score filtering',percentile='100*(less+.5*equal+.5)/(n+1); all ties receive midrank',central95='nearest-rank ceil(.025n),ceil(.975n): order2,63 for n64, inclusive',central99='nearest-rank ceil(.005n),ceil(.995n): min,max for n64, inclusive; nominal empirical interval only, not a guaranteed99% predictive interval',likelihood='For each statistic, pooled384 reference values define seven nearest-rank octile cuts. bin=bisect_right(cuts,value). Each arm bin mass=(count+1)/(64+8). Arm score is geometric mean of five masses. Pairwise ratios are ratios of these scores. Descriptive rank composite likelihood; not a joint sampling likelihood, posterior, calibrated evidence ratio or independent-statistic product.',verdict='For each arm a, form witnesses on any qualifying statistic s for which Eye lies inside a empirical central95 and outside another arm b empirical central99 on the SAME statistic. If any arm has witnesses, FAVOURS lists every such arm in frozen order. Else if LF4 outside empirical99 on any statistic, DISFAVOURS LF4. Else NOT DISCRIMINATING. Incompatibility on other statistics is separately reported, including arms inside95 on every statistic. No tie-breaking by composite likelihood.',multiplicity='Exploratory menu selected on a separate pilot. No family-wise calibrated Eye p-value. Same-statistic witnesses are marginal and may conflict; FAVOURS is conditional descriptive support, not overall model adequacy.',lomo='Omit each original message in turn, retaining E/W identities and opening masks, and compare to reference packets omitting that same message. Descriptive: nine highly dependent sensitivity evaluations, no selection/regrading.',read_once='One raw messages.json open after final seal and exclusive access lock. Full packet and nine frozen omitted-message analyses performed once; report only reloads EYE_RESULT. No model/source/key fitting.',prior_information='All-nine opening tree and lengths, card summaries and published run results exposed before theory; held-out statistics, not held-out ciphertext',finite_resolution='At n64, smoothed marginal percentiles range .769..99.231%; outside min/max has conformal two-sided resolution2/65=3.08%, not1%. Nominal99 witness can therefore overstate extremeness; no .01 claim.',recovery='Ciphertext-only descriptive screen; no recovered plaintext or recovery-gate credit')
 save('FINAL_PROTOCOL.json',protocol)
 stand=next(rows(G/'pilot_packets.jsonl'));raw={'messages':{n:{'values':[0]+s} for n,s in zip(NAMES,stand['S'])}}
 with (G/'synthetic_standin.json').open('x') as f:json.dump(raw,f)
 result=finalize_file(G/'synthetic_standin.json',O/'REFERENCE_TABLES.json',O/'LOMO_REFERENCE_TABLES.json')
 with (G/'synthetic_standin_result.json').open('x') as f:json.dump(result,f,allow_nan=False)
 reloaded=json.loads((G/'synthetic_standin_result.json').read_text());assert reloaded==result
 assert set(result['full']['per_arm'])==set(ARMS) and len(result['leave_one_message_out'])==9 and len(result['full']['pairwise_rank_composite_likelihood_ratios'])==15
 # Exercise every verdict branch independently of observations.
 a='K0';s=which[0];fixture={name:{'values':[.5]*64,'central95':[0.,1.],'central99':[0.,1.],'bin_counts':[8]*8} for name in which}
 fake=dict(statistics=which,cuts={name:[.125*k for k in range(1,8)] for name in which},arms={arm:json.loads(json.dumps(fixture)) for arm in ARMS})
 testvalues={name:.5 for name in which};branches=[]
 assert compare(testvalues,fake)['verdict']=='NOT DISCRIMINATING';branches.append('NOT DISCRIMINATING')
 for arm in ARMS:fake['arms'][arm][s]['central95']=[.6,.8]
 fake['arms']['LF4'][s]['central99']=[.6,.8]
 assert compare(testvalues,fake)['verdict']=='DISFAVOURS LF4';branches.append('DISFAVOURS LF4')
 fake['arms']['K0'][s]['central95']=[0.,1.]
 assert compare(testvalues,fake)['verdict']=='FAVOURS K0';branches.append('FAVOURS')
 save('REHEARSAL.json',dict(pass_=True,**{'pass':True},same_finalizer_used=True,standin_input=pin(G/'synthetic_standin.json'),standin_output=pin(G/'synthetic_standin_result.json'),JSON_reload_equal=True,body_count=9,characters=1027,omissions=9,pairwise_ratios=15,verdict_branches=branches,standin_verdict=result['full']['verdict']))
 frozen=['START.json','CANDIDATES.json','theory.md','THEORY_SEAL.json','INPUTS.json','PILOT_CODE_SEAL.json','EFFECTIVE_PILOT_CODE_SEAL.json','REPORTING_CORRECTION.json','PILOT.json','PILOT_CLOSED.json','PILOT_VALIDATION.json','REFERENCE_CLOSED.json','REFERENCE_VALIDATION.json','REFERENCE_SCORES.json','REFERENCE_AUC.json','REFERENCE_TABLES.json','LOMO_REFERENCE_TABLES.json','LOMO_VALIDATION.json','FINAL_PROTOCOL.json','REHEARSAL.json','worker.cjs','counters.cjs','counters.py','physical.py','study.py','evaluate.py','audit_lomo.cjs','freeze.py']
 save('FINAL_SEAL.json',dict(sealed_utc=dt.datetime.now(dt.timezone.utc).isoformat(),Eye_reads_before_seal=0,files=[pin(O/f) for f in frozen]))
 clock('Stage4 reference and finalizer sealed checkpoint');print(json.dumps(dict(statistics=which,reference_roundtrips=384,lomo_dual_checks=checks,standin_verdict=result['full']['verdict'],seal=pin(O/'FINAL_SEAL.json'))),flush=True)
if __name__=='__main__':main()
