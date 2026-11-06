from pe1115_sources import *
from pe1115_controls import literal,literal_inverse
import pe1115_readability as cards

def seal():
 clock('stage2_seal_before');assert read(R/'CONTROLS1115.json')['status']=='PASS';assert read(R/'SCORERS1115.json')['status']=='PASS';members=read(R/'MEMBERS1115.json');cases=[]
 for i,book in enumerate([154,169,447,574]):
  seed=1115200000+i;m=random.Random(seed).choice(members);x=plant(m,seed,book);packet=x['ciphertext'];hits=independent_detect(packet);assert hits==frozen_detect(packet)
  p=G/f'inputs/plant{i}.json';a=G/f'answers/plant{i}.json';write(p,dict(ciphertext=packet));write(a,x)
  null,cert=strict_null(packet,1115250000+i);np=G/f'inputs/null{i}.json';cp=G/f'nullcert{i}.json';write(np,dict(ciphertext=null));write(cp,cert)
  selected=[m]+random.Random(1115210000+i).sample([mm for mm in members if mm['name']!=m['name']],20)
  cases.append(dict(case=i,book=book,seed=seed,input=pin(p),answer=pin(a),null=pin(np),null_seed=1115250000+i,null_certificate=pin(cp),members=[mm['name']for mm in selected],hidden_true_member=m['name'],detected_passages=len(hits),genuine_source_copies=x['detector_audit']['genuine_equal_source'],false_source_copy_indices=x['detector_audit']['false_equal_source_indices'],first49_mask_qualifies=x['source']['historical_mask49_matches'],source_forks=x['source']['exact_opening_forks'],null_changes=cert['changes']))
 freeze=dict(status='SEALED_BEFORE_SOLVER_CALLS',cases=cases,cap_seconds_per_call=20,class_cap=256,workers=1,library_threads=1,calls=168,member_count=341,solver='CP-SAT exact full-body equations; all detector spans imposed as conditional equal-source copies; integer offsets first; observed naming second; canonical unused completion; full inverse and exact reencryption at every witness',selection='SELECTOR1076 only on complete candidate unions, never on capped sets; A27v3 report only',qualification='Diagnostic natural continuous windows differ from the Eye opening tree/mask and may contain naturally quoted verse. No owner-gate credit. False detector/source-copy premises are not repaired or truth-filtered.',qualifying_framing=all(c['first49_mask_qualifies']and c['source_forks']==36 for c in cases),price_rule='5*341*(observed mean complete end-to-end call time)/2 plus one-time detector cost; capped calls make this only a frozen-cap floor, not a completion forecast. PRICED requires all calls complete, conservative max-call projection<=2400s, and qualifying framing.',power_rule='At least3of4 hidden true keys found AND selected>=98%, all residuals legally equivalent, whole packet reencryption, plus3of4 nulls exactEMPTYorallunreadable; qualifying framing. Incomplete union is never selected.',strict_null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),source_law=pin(ROOT/'scripts/pe1115_sources.py'),model=pin(ROOT/'scripts/pe1115_model.py'),soundness=pin(R/'SOUNDNESS1115.md'),controls=pin(R/'CONTROLS1115.json'),scorers=pin(R/'SCORERS1115.json'),Eye_reads=0)
 write(R/'PILOT_FREEZE1115.json',freeze);clock('stage2_sealed',calls=168);checkpoint('freeze diagnostic prose plants strict nulls and all168calls')

def run():
 clock('stage2_calls_before');pushed(R/'PILOT_FREEZE1115.json');fr=read(R/'PILOT_FREEZE1115.json');assert sha(ROOT/'scripts/pe1115_model.py')==fr['model']['sha256'];members={m['name']:m for m in read(R/'MEMBERS1115.json')};rows=[]
 for c in fr['cases']:
  for kind in ['plant','null']:
   packet=read(ROOT/c['input'if kind=='plant'else'null']['path'])['ciphertext'];t0=time.monotonic();hits=independent_detect(packet);assert hits==frozen_detect(packet);dtime=time.monotonic()-t0;hp=G/f'outputs/{kind}{c["case"]}_detected.json';write(hp,hits)
   for name in c['members']:
    clock('stage2_call_before',case=c['case'],kind=kind,member=name)
    out=solve(members[name],packet,hits,cap=fr['cap_seconds_per_call'],limit=fr['class_cap']);p=G/f'outputs/{kind}{c["case"]}_{name}.json';write(p,out)
    row=dict(case=c['case'],kind=kind,member=name,true_member=name==c['hidden_true_member'],**{k:v for k,v in out.items()if k!='witnesses'},output=pin(p),detector=pin(hp),detector_seconds=dtime,carry_constraint=list(range(len(hits))))
    rows.append(row);write(G/'pilot_progress.json',rows);print('CALL',c['case'],kind,name,out['status'],out['key_count'],round(out['seconds'],4),flush=True)
 clock('stage2_outputs_sealed_before_reveal',calls=len(rows));write(R/'PILOT_OUTPUT_SEAL1115.json',dict(status='SEALED_BEFORE_ANSWER_GRADING',rows=rows,Eye_reads=0));checkpoint('seal all pilot solver outputs before answer grading')
 evaluate(fr,rows)

def evaluate(fr,rows):
 pushed(R/'PILOT_OUTPUT_SEAL1115.json');cards.prepare();plants=[];nulls=[];assumptions=[]
 for c in fr['cases']:
  ans=read(ROOT/c['answer']['path']);m=ans['member'];packet=ans['ciphertext'];hits=independent_detect(packet);assert encode(m,ans['plaintext'],ans['naming'])==packet==literal(m,ans['plaintext'],ans['naming'])
  premise_errors=[]
  for j,h in enumerate(hits):
   a=ans['plaintext'][h['i']][h['s']:h['t']];b=ans['plaintext'][h['j']][h['u']:h['v']];diff=[k for k,(x,y)in enumerate(zip(a,b))if x!=y]
   # Longest contiguous truly copied subspan is reported only after sealing.
   best=0;cur=0
   for x,y in zip(a,b):cur=cur+1 if x==y else 0;best=max(best,cur)
   if diff:premise_errors.append(dict(passage=j,coordinates={k:h[k]for k in ['i','j','s','t','u','v','n']},different_source_positions=diff,longest_exact_copy_core=best,source_copy_premise=False))
  assert len(premise_errors)==len(c['false_source_copy_indices']);assumptions.append(dict(case=c['case'],detected=len(hits),genuine=len(hits)-len(premise_errors),errors=premise_errors,planted_key_satisfies_all_copies=not premise_errors))
  for kind in ['plant','null']:
   calls=[r for r in rows if r['case']==c['case']and r['kind']==kind];complete=all(r['count_exact']for r in calls);union=[];literal_checks=0
   for r in calls:
    out=read(ROOT/r['output']['path']);mm=next(m for m in read(R/'MEMBERS1115.json')if m['name']==r['member']);ct=read(ROOT/c['input'if kind=='plant'else'null']['path'])['ciphertext']
    for w in out['witnesses']:
     assert literal(mm,w['text'],w['naming'])==ct and literal_inverse(mm,ct,w['naming'])==w['text'];literal_checks+=sum(map(len,ct));union.append(dict(w,member=mm['name']))
   chosen=cards.select(union)if complete else None;best=chosen[1]if chosen else None;card=cards.features(best['text'])if best else None
   correct=sum(x==y for x,y in zip(sum(best['text'],[]),sum(ans['plaintext'],[])))if kind=='plant'and best else None
   if kind=='plant':
    true=next(r for r in calls if r['true_member']);truth_found=any(w['naming']==ans['naming']for w in read(ROOT/true['output']['path'])['witnesses'])
    plants.append(dict(case=c['case'],true_member_status=true['status'],true_member_keys=true['key_count'],true_member_count_exact=true['count_exact'],truth_key_found=truth_found,consistent_key_count=sum(r['key_count']for r in calls),count_exact=complete,selected=bool(best),correct=correct,fraction=correct/sum(L)if correct is not None else None,equivalent=bool(best),exact_reencryption=bool(best),readability=card,all_passage_premises_hold=not premise_errors,success=bool(truth_found and best and correct>=math.ceil(.98*sum(L))and not premise_errors),literal_checked_characters=literal_checks))
   else:
    allcards=[cards.features(w['text'])for w in union]if complete else [];nulls.append(dict(case=c['case'],consistent_key_count=sum(r['key_count']for r in calls),count_exact=complete,unresolved_calls=sum(not r['count_exact']for r in calls),all_enumerated_unreadable=complete and not any(q['accepted_v3']for q in allcards),readable_outputs=sum(q['accepted_v3']for q in allcards),literal_checked_characters=literal_checks))
 mean=sum(r['seconds']for r in rows)/len(rows);mx=max(r['seconds']for r in rows);capped=any(not r['count_exact']for r in rows);raw_power=sum(p['success']for p in plants)>=3 and sum(n['all_enumerated_unreadable']for n in nulls)>=3;forecast=5*341*mx/2;powered=raw_power and fr['qualifying_framing'];priced=not capped and forecast<=2400 and fr['qualifying_framing'];status='POWERED_AND_PRICED'if powered and priced else'POWERED_NOT_PRICED'if powered else'PASSEQ_WALL'
 write(R/'PREMISE_ANATOMY1115.json',dict(status='COPY_PREMISE_FALSE_ON_ALL_PLANTS'if all(a['errors']for a in assumptions)else'MIXED',cases=assumptions,qualification='Detector isomorphisms are not necessarily equal-source spans, even when real copied prose is present. All-passage EMPTY can only refute the stated source-copy extension; no unrestricted member death is licensed.'))
 write(R/'PILOT1115.json',dict(status=status,POWERED=powered,PRICED=priced,raw_power=raw_power,qualifying_framing=fr['qualifying_framing'],calls=len(rows),status_counts=dict(collections.Counter(r['status']for r in rows)),plants=plants,nulls=nulls,mean_seconds=mean,max_seconds=mx,forecast_mean_seconds_2workers_1705calls=5*341*mean/2,forecast_conservative_seconds_2workers_1705calls=forecast,forecast_is_completion_estimate=not capped,price_limit_seconds=2400,cap_seconds=fr['cap_seconds_per_call'],Eye_reads=0,Eye_census='NOT_RUN; Stage2didnotendPOWERED_AND_PRICED',owner_gate='NOT_RUN; no qualifying power or Eye-consistent subset',readable_solver_outputs=sum(n['readable_outputs']for n in nulls)+sum(bool(p['readability']and p['readability']['accepted_v3'])for p in plants),anatomy=pin(R/'PREMISE_ANATOMY1115.json')))
 clock('stage2_complete',status=status,mean_seconds=mean,forecast_seconds=forecast);checkpoint('stage2 '+status+' complete pilot power price and copy-premise anatomy')
if __name__=='__main__':seal()if sys.argv[-1]=='seal'else run()
