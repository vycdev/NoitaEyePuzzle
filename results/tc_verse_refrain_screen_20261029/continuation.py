"""Post-seal completion on saved pilot; no new draws or changes to the frozen rule."""
import controller as c, json, math, random, subprocess, os, time
from scipy.stats import beta
from collections import Counter
c.clock('continuation before independent pilot audit')
q=c.rows(c.G/'pilot_packets.jsonl');s=c.rows(c.G/'pilot_scores.jsonl');assert len(q)==len(s)==64
# Independent scatter and recount on every pilot packet, and no unverified key/trace fields.
for packet,score in zip(q,s):
 assert c.validate(packet,score)
 assert packet['roundtrip_characters']==1027 and all(x['guards']==0 for x in packet['trace'])
 for action in packet['key']['actions']:
  assert sorted(action)==list(range(83))
  assert all(action[r]!=packet['key']['read'][packet['key']['actions'].index(action)] for r in packet['key']['read'])
c.clock('continuation all 64 independent pilot audits complete')
# Four already observed seeds, full packet replay, and output comparison are deterministic.
jobs=c.rows(c.G/'pilot_packets.jsonl')[::2][:4]
jobs=[{k:x[k] for k in ('id','trial','m','level','c','stage')} for x in jobs]
replayed=c.run('pair',jobs,'continuation_replay')
assert replayed==q[:8]
c.clock('continuation four complete paired seed replays pass')
# Each fixed fixture compares independently scattered physical histories and explicit source edits.
# Both the changed and restored source have their own physical encryption and independent scatter decode.
fixtures=[]
for base,alt in zip(replayed[::2],replayed[1::2]):
 plain0,h0=c.V.decode(base,True);plain1,h1=c.V.decode(alt,True);assert plain0==base['pt'] and plain1==alt['pt']
 changed=[(i,t) for i in range(9) for t in range(len(plain0[i])) if plain0[i][t]!=plain1[i][t]]
 assert changed and all(any(e['body']==i and e['at']<=t<e['at']+8 for e in alt['refrain']['spans']) for i,t in changed)
 for i,t in changed:assert h0[i][t]==h1[i][t] if not any(j==i and u<t for j,u in changed) else True
 fixtures.append({'trial':base['trial'],'changed_positions_detected':len(changed),'source_inserted_and_removed':True,'both_physical_scatter_decodes':True})
c.clock('continuation independent physical insertion removal fixtures pass')
def exact(k,n):
 return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def flags(x):
 corner=x['b']>=110.904 and x['S2']<=66;triple=corner and x['C6']>=32.5091324
 return {'corner':int(corner),'triple':int(triple),'onset_rounded':int(triple and x['E8'] is not None and x['E8']<=.227),'onset_exact_15_66':int(triple and x['E8'] is not None and x['E8']<=15/66)}
def runs(x):
 out=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=x['S'][i],x['S'][j];d=c.V.lcp(a,b);n=min(len(a),len(b));run=best=0
   for t in range(d+1,n):
    run=run+1 if a[t]==b[t] else 0;best=max(best,run)
   out.append(best)
 return max(out)
a,b=s[::2],s[1::2];bins=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def describe(v,packets):
 counts={k:sum(flags(x)[k] for x in v) for k in flags(v[0])};out={k:{'count':z,'n':32,'exact95':exact(z,32)} for k,z in counts.items()}
 out['pooled_lag_rates']=[{'lags':[lo,hi],'hits':sum(sum(x['lag_counts'][lo-1:hi]) for x in v),'opportunities':sum(sum(x['opportunities'][lo-1:hi]) for x in v)} for lo,hi in bins]
 for x in out['pooled_lag_rates']:x['rate']=x['hits']/x['opportunities'] if x['opportunities'] else None
 out['longest_equal_return_runs']=Counter(map(runs,packets));out['books']=dict(Counter(str(x['book']['id']) for x in v));return out
base=describe(a,q[::2]);alt=describe(b,q[1::2]);r=random.Random(186290001);groups=[[i for i,x in enumerate(a) if x['language']==l] for l in ['en','fi']];samples={k:[] for k in ['corner','triple','onset_rounded','onset_exact_15_66']};samples.update({f'lag_{lo}_{hi}':[] for lo,hi in bins})
for _ in range(9999):
 ids=[r.choice(g) for g in groups for _ in g]
 for k in ['corner','triple','onset_rounded','onset_exact_15_66']:samples[k].append(sum(flags(b[i])[k]-flags(a[i])[k] for i in ids)/32)
 for lo,hi in bins:
  rates=[]
  for v in [a,b]:
   numerator=sum(sum(v[i]['lag_counts'][lo-1:hi]) for i in ids);denom=sum(sum(v[i]['opportunities'][lo-1:hi]) for i in ids);rates.append(numerator/denom if denom else 0)
  samples[f'lag_{lo}_{hi}'].append(rates[1]-rates[0])
interval={k:[sorted(v)[249],sorted(v)[9749]] for k,v in samples.items()}
# Literal position-level overlap with existing motif plans and BE3 transcripts.
coverage={'motif_positions':0,'motif_positions_changed':0,'BE_positions':0,'BE_positions_changed':0}
for x,y in zip(q[::2],q[1::2]):
 for e in y['refrain']['spans']:
  i=e['body']
  for t in range(e['at'],e['at']+8):
   motif=any(z['body']==i and z['at']<=t<z['at']+len(z['tokens']) for z in x['baseline_events']);be=any(i in z['members'] and z['at']<=t<z['at']+z['L'] for z in x['edits']);chg=x['pt'][i][t]!=y['pt'][i][t]
   coverage['motif_positions']+=motif;coverage['motif_positions_changed']+=motif and chg;coverage['BE_positions']+=be;coverage['BE_positions_changed']+=be and chg
c.save('CONTINUATION.json',{'scope':'saved pilot and deterministic replays; no fresh cohort','all_64_independent_scatter_recounts':True,'four_complete_paired_replays':True,'insertion_removal_fixtures':fixtures,'baseline':base,'refrain':alt,'position_overlap':coverage,'post_seal_bootstrap_9999_stratified_mean_rate_difference_95':interval,'preseal_rehearsal_cannot_be_retroactively_completed':True,'main':'NOT_RUN pilot failed frozen gate'})
c.clock('continuation pilot intervals uncertainty and source accounting checkpoint')
