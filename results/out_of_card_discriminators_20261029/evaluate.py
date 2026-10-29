"""Frozen packet finalizer: ranks, marginal rank likelihoods, verdict, LOMO."""
import bisect,hashlib,json,math,sys
from pathlib import Path
sys.dont_write_bytecode=True
from counters import measure,NAMES
O=Path(__file__).resolve().parent
ARMS=['K0','LF4','TB3','FA16','SR12','TB3-S90']

def rank_result(x,ref,cuts):
 xs=ref['values'];n=len(xs);lo=bisect.bisect_left(xs,x);hi=bisect.bisect_right(xs,x)
 b=bisect.bisect_right(cuts,x)
 return dict(value=x,less=lo,equal=hi-lo,n=n,percentile=100*(lo+.5*(hi-lo)+.5)/(n+1),inside95=ref['central95'][0]<=x<=ref['central95'][1],inside99=ref['central99'][0]<=x<=ref['central99'][1],bin=b,rank_mass=(ref['bin_counts'][b]+1)/(n+8))

def compare(values,tables):
 which=tables['statistics'];out={a:{} for a in ARMS};likelihood={};witnesses={a:[] for a in ARMS}
 for a in ARMS:
  for s in which:out[a][s]=rank_result(values[s],tables['arms'][a][s],tables['cuts'][s])
  likelihood[a]=math.exp(sum(math.log(out[a][s]['rank_mass']) for s in which)/len(which))
 for a in ARMS:
  for b in ARMS:
   if b==a:continue
   for s in which:
    if out[a][s]['inside95'] and not out[b][s]['inside99']:witnesses[a].append(dict(statistic=s,against=b))
 favoured=[a for a in ARMS if witnesses[a]]
 lf4_outside=[s for s in which if not out['LF4'][s]['inside99']]
 verdict='FAVOURS '+', '.join(favoured) if favoured else 'DISFAVOURS LF4' if lf4_outside else 'NOT DISCRIMINATING'
 ratios={a+' / '+b:likelihood[a]/likelihood[b] for i,a in enumerate(ARMS) for b in ARMS[i+1:]}
 return dict(values=values,per_arm=out,rank_composite_likelihood=likelihood,pairwise_rank_composite_likelihood_ratios=ratios,favoured=favoured,favour_witnesses=witnesses,LF4_outside99=lf4_outside,all_statistics_inside95=[a for a in ARMS if all(out[a][s]['inside95'] for s in which)],verdict=verdict)

def evaluate_packet(S,tables,lomo):
 assert len(S)==9 and [len(s) for s in S]==[98,102,117,101,136,123,118,119,113]
 assert all(isinstance(x,int) and 0<=x<83 for s in S for x in s)
 which=tables['statistics'];z=measure(S,which)
 full=compare(z['values'],tables);full['sufficient_counts']=z['counts']
 dropped={}
 for i,n in enumerate(NAMES):
  r=measure(S,which,drop=i);dropped[n]=compare(r['values'],lomo[str(i)])
 return dict(full=full,leave_one_message_out=dropped,body_count=9,characters=sum(map(len,S)),statistics_evaluated=which,method='all counters frozen; each full or omitted-message packet evaluated once; fixed E/W identities and opening masks preserved')

def finalize_file(path,tables_path,lomo_path):
 # Identical file reader/finalizer for stand-in rehearsal and sole Eye evaluation.
 tables=json.loads(Path(tables_path).read_text());lomo=json.loads(Path(lomo_path).read_text())
 raw=Path(path).read_bytes();record=json.loads(raw);S=[record['messages'][n]['values'][1:] for n in NAMES]
 result=evaluate_packet(S,tables,lomo)
 result.update(input_reads=1,input_sha256=hashlib.sha256(raw).hexdigest(),c1_sha256=hashlib.sha256(json.dumps(S,separators=(',',':')).encode()).hexdigest(),framing='Drop c0 only; no other trimming')
 return result

def eye():
 from study import clock,load,pin,verify_inputs,save
 clock('Stage5 before sole Eye evaluation');verify_inputs()
 seal=load('FINAL_SEAL.json')
 for q in seal['files']:assert pin(q['path'])==q,q['path']
 assert load('REHEARSAL.json')['pass'] is True
 save('EYE_ACCESS_LOCK.json',dict(status='one input read reserved; no retry permitted',prediction='New return-timing and local-context statistics only; no fitted key, source or model',already_exposed='All-nine lengths/opening tree, fingerprint card v3/v5 and published run/structure summaries',raw_path='data/derived/messages.json',final_seal=pin(O/'FINAL_SEAL.json')))
 z=finalize_file(O.parents[1]/'data/derived/messages.json',O/'REFERENCE_TABLES.json',O/'LOMO_REFERENCE_TABLES.json')
 save('EYE_RESULT.json',z)
 # JSON reload checks the recorded final output; no target reread/recount.
 assert load('EYE_RESULT.json')==z
 clock('Stage5 sole Eye evaluation checkpoint')
 print(json.dumps(dict(verdict=z['full']['verdict'],percentiles={a:{s:v['percentile'] for s,v in d.items()} for a,d in z['full']['per_arm'].items()},all_statistics_inside95=z['full']['all_statistics_inside95'],LF4_outside99=z['full']['LF4_outside99'],ratios=z['full']['pairwise_rank_composite_likelihood_ratios'],lomo={k:v['verdict'] for k,v in z['leave_one_message_out'].items()})),flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
