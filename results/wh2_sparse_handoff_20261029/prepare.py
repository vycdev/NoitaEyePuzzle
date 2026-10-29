from common import *
import physical,stats,onset,shape,numeric,recount

def authenticate():
 clock('Stage1 before provenance audit',True);j=json.loads((OLD/'protocol.json').read_text());assert pin(OLD/'protocol.json')['sha256']==(OLD/'protocol.sha256').read_text().strip();checks=[]
 for x in json.loads((OLD/'MODULE_PINS.json').read_text())['pins']:assert pin(x['path'])==x;checks.append(x)
 auth=[]
 for n in ['pilot_packets.jsonl','pilot_scores.jsonl']:
  x=pin(OLD/'generated'/n);assert x==next(z for z in json.loads((OLD/'GENERATED_MANIFEST.json').read_text())['files'] if Path(z['path']).name==n);auth.append(x)
 receipt=dict(status='PASS',producer_protocol=pin(OLD/'protocol.json'),producer_specified={n:pin(OLD/n) for n in ['protocol.sha256','encoders.cjs','CATALOG.json','PRECHECK.json','HAND_CHECKS.json','PILOT.json','VALIDATION.json','MODULE_PINS.json','GENERATED_MANIFEST.json','REPRODUCE.md']},dependency_pins=checks,saved_packets_and_scores=auth,counter155=pin('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/lag_shape_redteam_20261029/counter.py'),run_definition_note=pin(ROOT/'notes/RETURN_RUN_DISCRIMINATOR_20261029.md'))
 save('INPUT_AUTHENTICATION.json',receipt)
 # Exact ledger/map text only. No pending other lanes/output173-177 is examined.
 overlap=[]
 for name in ['notes/IDEAS.md','data/research-map.json']:
  p=ROOT/name;text=p.read_text();terms=['WH2','WH8','sparse handoff','word-summary','eight-site','partial restoration','SW4'];hits=[dict(line=i,text=s[:1600]) for i,s in enumerate(text.splitlines(),1) if any(t.lower() in s.lower() for t in terms)];overlap.append(dict(pin=pin(p),hits=hits))
 save('OVERLAP.json',dict(status='reviewed',scope='WH8 is a WH2 partial-restoration extension; word timer, sparse repair and eight-site motifs have precedents; no new cipher-family claim',files=overlap));clock('Stage1 provenance and overlap checkpoint')

def mechanics():
 clock('Stage1 before mechanical hand fixtures',True);qs=node('hand',[{}],'hand');checks=[]
 for q in qs:
  if 'key' not in q:
   deck=q['before'][:];reference=q['reference'];sw=[]
   for p in q['sites']:
    at=deck.index(reference[p])
    if at!=p:deck[p],deck[at]=deck[at],deck[p];sw.append([p,at])
   assert sw==q['swaps'] and deck==q['deck'];assert all(deck[p]==reference[p] for p in q['sites']);assert len(sw)>1 and any(b not in q['sites'] for a,b in sw)
   checks.append(dict(name=q['name'],updated_inverse_exact=True,swaps=sw,unselected_site_displaced=True,permutation=sorted(deck)==list(range(83))));continue
  p=physical.physical(q['key'],q['out'],trace=True);assert p['out']==q['input'];forward=physical.physical(q['key'],q['input'],decode=False);assert forward['out']==q['out'];assert p['guards']==q['guards'] and p['handoffs']==q['resets'] and p['restoration_swaps']==q['restorationSwaps']
  for a,b in zip(q['states'],p['states']):assert all(a[k]==v for k,v in b.items()),q['name']
  for a,b in zip(q['after'],p['after']):assert all(a[k]==v for k,v in b.items() if k!='swaps');assert sorted(a['deck'])==list(range(83))
  at=[a['t']+1 for i,a in enumerate(q['after']) if a['resets']>(q['after'][i-1]['resets'] if i else 0)]
  if q['name']=='consecutive_space_dwell':assert at==[2,10,18],at
  checks.append(dict(name=q['name'],ticks=len(q['input']),handoff_ticks=at,guards=q['guards'],restoration_swaps=p['restoration_swaps'],every_pre_and_post_state_exact=True))
 assert sum(q.get('guards',0) for q in qs)>0
 save('HAND_CHECKS.json',dict(status='PASS',checks=checks,guarded_emission=True,consecutive_space=True,dwell_acceptance_at_exact8_ticks=True,no_finite_time_healing_claim=True));clock('Stage1 mechanical fixtures checkpoint')

def score_all(qs,tag):
 C=card();ss=[];roundtrips=0
 for q in qs:
  for body,plain,tr in zip(q['S'],q['pt'],q['trace']):
   z=physical.physical(q['key'],body);assert z['out']==plain;assert {k:z[k] for k in ['guards','handoffs','restoration_swaps']}==tr;roundtrips+=len(body)
  ss.append(stats.score(q,C))
 with (GEN/(tag+'_scores.jsonl')).open('x') as f:
  for s in ss:f.write(json.dumps(clean(s),allow_nan=False)+'\n')
 return ss,roundtrips

def independent(q,s,detect=True):
 assert [physical.physical(q['key'],x)['out'] for x in q['S']]==q['pt'];v=numeric.measure(q,OPEN);errors=[]
 for k,x in v.items():
  if x is None:assert s[k] is None
  else:errors.append(abs(x-s[k]));assert abs(x-s[k])<=1e-9,(k,x,s[k])
 lag,opp=numeric.independent_lags(q['S']);assert lag==s['lag_counts'] and opp==s['opportunities'];assert recount.runs(q['S'])==s['runs164'];assert abs(numeric.expected_deviance(s['bins'],s['bin_opportunities'])-s['D66'])<1e-9
 # Rebuild windows from ciphertext, without producer detector imports.
 h=recount.detect(q['S']) if detect else q['H'];assert h==q['H'],('independent detector',q['id'],q['trial']);z=recount.structure(q['S'],h)
 for k,v in z.items():assert v==s[k],('structure',k,v,s[k],q['id'],q['trial'])
 
 # Recompute all four155 marginals with a direct weighted regression identity.
 c=s['bins'];o=s['bin_opportunities'];total=sum(c[:4]);answer=[None]*4
 if total and all(o[:4]):
  x=[2.5,6.5,12.5,24.5];y=[math.log((v+.5)/w) for v,w in zip(c[:4],o[:4])];W=sum(o[:4]);sx=sum(a*b for a,b in zip(x,o));sy=sum(a*b for a,b in zip(y,o));sxy=sum(a*b*w for a,b,w in zip(x,y,o));sxx=sum(a*a*w for a,w in zip(x,o));sl=(sxy-sx*sy/W)/(sxx-sx*sx/W);early=(c[0]/o[0])/(sum(c[1:4])/sum(o[1:4])) if sum(c[1:4]) else None;flat=(c[3]/o[3])/(sum(c[1:3])/sum(o[1:3])) if sum(c[1:3]) else None;ratio=early/flat if early is not None and flat else math.inf if early and flat==0 else None;answer=[c[0]/total,c[3]/total,sl,ratio]
 for x,y in zip(answer,s['marginals155'].values()):
  if x is None or not finite(x):assert x==y
  else:assert abs(x-y)<1e-9
 return dict(id=q['id'],trial=q['trial'],language=q['language'],independent155_marginals=True,physical_decode=True,all64lags=True,independent_detector=detect,independent_structure=True,independent_scalars=True,runs64_and_whole_overlap=True,max_numeric_error=max(errors))

def replay_and_rehearse():
 clock('Stage1 before saved producer adapters',True);qs=rows(OLD/'generated/pilot_packets.jsonl');ss=rows(OLD/'generated/pilot_scores.jsonl');selected=[q for a in ['WH2','TB3'] for q in [x for x in qs if x['id']==a and not x['control']][:8]];assert len(selected)==16
 jobs=[{k:q[k] for k in ['id','trial','control','stage']} for q in selected];replayed=node('saved',jobs,'saved_replay');C=card();checks=[]
 for q,z in zip(selected,replayed):
  assert q==z,('whole saved packet',q['id'],q['trial']);s=next(x for x in ss if x['id']==q['id'] and x['trial']==q['trial'] and not x['control']);ca=C.score(z)[0]
  for k,v in ca.items():assert v==s[k],('saved score',k,v,s[k])
  o=onset.recount(q['S']);assert all(o[k]==s[k] for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']);sh=shape.from_lags(o['lag_counts'],o['opportunities']);assert sh['shape']==s['shape'];assert q['values']['C6']==s['C6']
  assert [physical.physical(q['key'],a)['out'] for a in q['S']]==q['pt'];checks.append(dict(id=q['id'],trial=q['trial'],source_key_ciphertext_scalar_status_lag_exact=True,all_saved_card_fields_exact=True,physical_decode=True))
 save('SAVED_REPLAY.json',dict(status='PASS',WH2=8,TB3=8,actual_producer_adapters=True,checks=checks))
 clock('Stage1 saved adapters checkpoint')
 # Entire same pipeline as fresh stages, restricted to the eight saved WH2
 # sources and keys. No fresh source/key draw. Paired mechanism proof witness.
 selected=[q for q in selected if q['id']=='WH2'];jobs=[dict(trial=q['trial'],stage='rehearsal',control=False) for q in selected];before=time.monotonic();packets=node('rehearse',jobs,'rehearsal');scores,chars=score_all(packets,'rehearsal');summary=stats.summary(scores);ind=[]
 for q,s in zip(packets,scores):ind.append(independent(q,s))
 again=node('rehearse',jobs,'rehearsal_replay');assert again==packets
 gain=summary['paired_triangle']['gain'];save('REHEARSAL.json',clean(dict(status='PASS',source_key_draws=0,saved_trial_groups=8,packets=24,roundtrip_characters=chars,paired_pipeline=summary,independent_checks=ind,complete_trial_groups_replayed=8,exact_replay=True,elapsed_seconds=time.monotonic()-before,physical_triangle_gain_witnesses=gain,planning_qualification='These are saved-source development fixtures, not fresh power or pilot credit; positive discordances establish physical attainability, not a 30% population frequency.')))
 save('PLANNING.json',stats.planning());clock('Stage1 full pipeline rehearsal checkpoint')
if __name__=='__main__':
 authenticate();mechanics();replay_and_rehearse()
