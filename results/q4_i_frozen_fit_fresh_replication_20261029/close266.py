import json,hashlib,random,sys,datetime
from fractions import Fraction as F
from pathlib import Path
import final266 as Z
O=Path(__file__).resolve().parent;G=O/'generated'
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def digest(p):
 b=p.read_bytes();return {'path':str(p.relative_to(O)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def freeze():
 names=['PROTOCOL.json','INPUTS.json','ACCESS.json','SELECTION.json','TOPOLOGY.json','START.json','preflight.py','selection266.py','provider241.cjs','detector241.cjs','worker266.cjs','common241.py','validate241.py','gate266.py','final266.py','close266.py','INSTRUMENT_AUDIT.json','REHEARSAL.json','SELECTION_AUDIT.json']
 save('FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[digest(O/n) for n in names], 'before_pilot':True,'old_curve_input_authorized':True,'reused_library_and_skeletons':True,'reused_source_and_key_primitives':True,'draw_rejection':'none','pilot_gate':'positive mean rank response at c=.4 versus c=0 and conservative main+validation forecast with 20 minute delivery reserve; no prediction-accuracy selection','replay_groups':[8,9,10,11,36,37,38,39]})
 (O/'FREEZE.json.sha256').write_text(digest(O/'FREEZE.json')['sha256']+'\n')
def verify():
 assert digest(O/'FREEZE.json')['sha256']==(O/'FREEZE.json.sha256').read_text().strip()
 for x in json.loads((O/'FREEZE.json').read_text())['files']:assert digest(O/x['path'])==x,x['path']
def audit():
 verify();packets=[json.loads(x) for x in (G/'main_packets.jsonl').open()];replay=[json.loads(x) for x in (G/'replay_packets.jsonl').open()];a={q['uid']:q for q in packets if q['group'] in [8,9,10,11,36,37,38,39]};assert len(a)==len(replay)==48
 for q in replay:assert a.pop(q['uid'])==q
 assert not a
 doc=json.loads((O/'EXPORT.json').read_text());result=json.loads((O/'RESULTS.json').read_text());rows=doc['rows'];lookup={(q['group'],q['c']):q for q in packets}; assert len(lookup)==len(rows)==192
 # Independently recompute predictions with endpoints and full summary, using weights for group bootstrap.
 K=Z.K;rr=random.Random(266000000);weights=[]
 for _ in range(2000):
  w=[0]*32
  for _ in range(32):w[rr.randrange(32)]+=1
  weights.append(w)
 def ci(v):
  arr=sorted(sum(w[i]*v[i] for i in range(32))/32 for w in weights);return [arr[49],arr[1949]]
 for c in range(6):
  es=[];conf=[0]*6;rank=[]
  for g in range(8,40):
   q=lookup[g,c];r=q['score']['rank'];lo=[(x,F(y)) for x,y in K if x<=r];hi=[(x,F(y)) for x,y in K if x>=r]
   if not lo:p=F(K[0][1])
   elif not hi:p=F(K[-1][1])
   else:
    x,a=lo[-1];y,b=hi[0];p=a if x==y else ((y-r)*a+(r-x)*b)/(y-x)
   row=next(x for x in rows if x['group']==g and x['c']==c);assert F(row['pred'])==p and row['rank']==r and row['packet_sha']==Z.sha(Z.canonical(q));e=p-F(c,10);es.append(e);rank.append(r);conf[sum(p>F(2*j+1,20) for j in range(5))]+=1
  cell=result['cells'][c];success=[int(-F(7,100)<=x<=F(7,100)) for x in es];assert cell['within_07']==sum(success) and cell['EN']==sum(success[::2]) and cell['FI']==sum(success[1::2]);assert F(cell['MAE_exact'])==sum(map(abs,es))/32 and F(cell['bias_exact'])==sum(es)/32 and cell['confusion']==conf and cell['rank_range']==[min(rank),max(rank)]
  for name,v in [('success_fraction',success),('MAE',[float(abs(x)) for x in es]),('bias',list(map(float,es)))]:assert all(abs(a-b)<1e-12 for a,b in zip(ci(v),cell['conditional_group_bootstrap95'][name]))
 assert result['status']==('PASS' if all(result['cells'][c]['within_07']>=26 for c in (2,3,4)) else 'MISS')
 save('INDEPENDENT_AGGREGATE_AUDIT.json',{'status':'PASS','predictions':192,'cells':6,'replay_groups':8,'replay_packets':48,'independent_bootstrap_intervals':18,'independent_clean_destination':'generated/independent_aggregate.json'})
 (G/'independent_aggregate.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
def make_report(result,pilot,validation,comparison):
 out=['# Q4 independent-suffix frozen-fit fresh replication — October 29, 2026','',f"Result: **{result['status']}**. Frozen Q4 curve reconstructed exactly from 192 step 241 condition-I training rows: 133 knots. Primary counts at .2/.3/.4: "+'/'.join(str(result['cells'][i]['within_07']) for i in (2,3,4))+' of 32; each requires at least 26.','', 'This is informed prospective replication: the old aggregate outcomes were known in advance. The original 121 plan library, mandatory opening/fork skeletons and nine public books were reused; fresh namespace 266000000 selected 20 plans per language without replacement, with four pilot and 16 main groups per language. Keys, independent suffix windows and copy topology use new tagged streams. No Eye inputs were read or fitted.','', 'The estimand is the added-copy destination quota, not total semantic repetition. The unchanged 24/32/40 packing law protects opening/fork characters and copies from earlier bodies; labels are requested tenths over 1,027 positions. The old curve is fixed, with exact rational interpolation, endpoint clamps, inclusive 0.07 errors and downward nearest-label ties.','',f"Pilot: {pilot['packets']} packets, all independently decoded, re-encrypted, reconstructed, graph-checked and exhaustively detected. Mean ranks c=0 and c=.4: {pilot['rank_mean_0']:.3f} and {pilot['rank_mean_4']:.3f}; response {pilot['response']:.3f}. Conservative remaining forecast {pilot['forecast_seconds']:.1f} seconds, including 20 minutes delivery reserve. The gate used response and runtime, not prediction accuracy.",'',f"Main: {validation['packets']} packets, each independently decoded/re-encrypted, source/topology reconstructed, Q4 actions and BFS checked; {validation['full_brute_detector']} packets independently enumerated. Eight predetermined groups (48 packets) were regenerated exactly. A separate aggregate path reproduced all 192 predictions, six cells and 18 group-bootstrap intervals.",'','| Requested c | Within 0.07 /32 | EN /16 | FI /16 | MAE | Signed error | Rank range | Nearest-label confusion (0,.1,.2,.3,.4,.5) |','|---:|---:|---:|---:|---:|---:|---|---|']
 for z in result['cells']:out.append(f"| {z['c']:.1f} | {z['within_07']} | {z['EN']} | {z['FI']} | {float(F(z['MAE_exact'])):.5f} | {float(F(z['bias_exact'])):+.5f} | {z['rank_range'][0]}–{z['rank_range'][1]} | {', '.join(map(str,z['confusion']))} |")
 out+=['','Pointwise 95% descriptive bootstrap intervals resample the 32 groups (2,000 draws); the trained curve is fixed. Exact summaries and intervals are in RESULTS.json. These are conditional on the reused library and source law.','',f"Historical heldout comparison after closure: {comparison}",'','The 32 positive and 32 no-added-copy fixtures, ideal heldout instrument and detector edge cases certify instrumentation only; they do not establish natural-source power. This result gives no Eye estimate, source-law exclusion, family weight, bits-saved claim or recovery-gate credit. No readable Eye text appeared.','', 'Receipts, code, input pins and regeneration instructions are in results/q4_i_frozen_fit_fresh_replication_20261029/.']
 return '\n'.join(out)+'\n'
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='verify':verify()
 elif sys.argv[1]=='audit':audit()
