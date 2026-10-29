"""Post-pilot audit of saved packets; bootstrap was specified before draws, implementation was not."""
import controller as c, json, random, hashlib
from pathlib import Path
q=c.rows(c.G/'pilot_packets.jsonl');s=c.rows(c.G/'pilot_scores.jsonl');a,b=s[::2],s[1::2]
assert len(q)==64 and all(c.validate(x,y) for x,y in zip(q[:16],s[:16]))
checks=[];changed=0;matches=0;motif=0;be=0
for base,alt in zip(q[::2],q[1::2]):
 assert base['key']==alt['key'] and base['edits']==alt['edits'] and base['baseline_events']==alt['baseline_events']
 spans=alt['refrain']['spans'];expected={(i,t) for i,x in enumerate(base['pt']) for t in [32,64,96] if t+8<=len(x)};assert {(x['body'],x['at']) for x in spans}==expected
 mask={(e['body'],t) for e in spans for t in range(e['at'],e['at']+8)}
 for i,pt in enumerate(base['pt']):
  for t,x in enumerate(pt):
   if (i,t) not in mask:assert alt['pt'][i][t]==x
 for e in spans:
  i,t=e['body'],e['at'];assert e['old']==base['pt'][i][t:t+8] and alt['pt'][i][t:t+8]==alt['refrain']['tokens'];n=sum(x!=y for x,y in zip(e['old'],alt['refrain']['tokens']));assert n==e['changed'];changed+=n;matches+=8-n;motif+=bool(e['motif_overlap']);be+=bool(e['be_overlap'])
 checks.append({'trial':base['trial'],'spans':len(spans),'changed':sum(e['changed'] for e in spans)})
r=random.Random(186290001);draws={k:[] for k in ['S2','E8']};groups=[[i for i,x in enumerate(a) if x['language']==l] for l in ['en','fi']]
for _ in range(9999):
 ix=[r.choice(g) for g in groups for j in g]
 for k in draws:
  dif=[b[i][k]-a[i][k] for i in ix if a[i][k] is not None and b[i][k] is not None];draws[k].append(sum(dif)/len(dif) if dif else None)
interval={k:[sorted(v)[249],sorted(v)[9749]] for k,v in draws.items()}
protocol=json.loads((c.R/'results/tc_late_onset_20261029/protocol.json').read_text());pins=[]
for p in protocol['pins']:
 actual=c.digest(p['path']);assert actual['sha256']==p['sha256'] and actual['bytes']==p['bytes'];pins.append(p['path'])
c.save('AUDIT.json',{'source_spans':len(q[1]['refrain']['spans'])*32,'overwritten_characters':changed+matches,'changed_characters':changed,'already_equal_characters':matches,'motif_overlap_spans':motif,'BE_overlap_spans':be,'all_spans_audited':True,'first_eight_pairs_independent':True,'unchanged_outside_spans':True,'pins_pass':len(pins),'bootstrap_9999_stratified_pair_mean_difference_percentile95':interval,'bootstrap_implementation_before_seal':False,'checks':checks})
c.clock('post-pilot source, bootstrap, and pin audit complete')
