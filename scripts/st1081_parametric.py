"""Arm P: eight fixed floor gear tables, solved by exact1079 embeddings."""
from st1081_unknown_campaign import *
WIDTHS=list(range(5,13))
def ptable(k,n=83,A=27):return [[(s+(a+1)*pow(1+(s//k)%A,-1,n))%n for a in range(A)]for s in range(n)]
def psolve(ct,label,cap=120,limit=4096):
 clock('P_before_call',label=label,cap=cap);start=time.monotonic();allw={};calls=[];status='COMPLETE'
 for k in WIDTHS:
  remaining=cap-(time.monotonic()-start)
  if remaining<=.01:status='UNRESOLVED_TIME';break
  obj,call=solve('P',ct,f'{label}_k{k}',cap=remaining,limit=limit,T=ptable(k));calls.append(call)
  for w in obj['witnesses']:
   key=tuple(map(tuple,w['text']))
   if key not in allw:
    w['parameter_k']=k;w['c']=[pow(1+(s//k)%27,-1,83)for s in range(83)];allw[key]=w
  if obj['status']!='COMPLETE':status=obj['status'];break
  if len(allw)>limit:status='UNRESOLVED_STORAGE';break
 obj=dict(status=status,witnesses=list(allw.values()),component_calls=calls,enumeration='Complete union of plaintext classes over8tables, all83resets, allfree83glyph namings; unused completions quotiented.');ip=G/'inputs'/f'{label}.json';op=G/'outputs'/f'{label}.json';write(ip,dict(ciphertext=ct));write(op,obj);call=dict(arm='P',label=label,cap=cap,seconds=time.monotonic()-start,status=status,classes=len(allw)if status=='COMPLETE'else None,saved_classes=len(allw),input=pin(ip),output=pin(op),component_calls=calls)
 with(G/'P_CALLS1081.jsonl').open('a')as f:f.write(json.dumps(call,sort_keys=True)+'\n')
 return obj,call

def freeze():
 clock('P_before_freeze');prev=[read(R/f'{a}_pilot_GRADE1081.json')for a in ['H27','C82']];assert all(v['verdict']in ['NULL_LOOSE','UNRESOLVED']for v in prev)
 write(R/'P_FREEZE1081.json',dict(before_any_P_plant=True,trigger=[dict(arm=v['arm'],verdict=v['verdict'])for v in prev],tables='h_k(s)=1+(floor(s/k) mod27), k=5..12inclusive',table_count=8,paid_keys=8*83,free_naming='All83!namings, unobserved completions quotiented',gauge='No affine gauge assumed for fixed floor coordinate tables; deduplicate exact full plaintext classes across all paid keys.',forecast='This family includes the priorCYL7(k=7), so that component earns no new independent coverage. Eight nearby low-description tables preserve the strong coordinate rigidity of CYL7. Expect complete finite class sets and potential owner-gate success, with rare first-letter reset ambiguity certified by re-encryption. This finite8table subset does not settle H27/C82.',solver='Run unchanged1079graph search through explicit-table adapter for each of8tables, union and deduplicate full plaintexts; no language pruning.',selector='Unchanged A27v3 fourgram maximum, then q/naming/text.',source='Frozen1079joined prose source with single uniformk5..12andq, arbitrary naming; untouchedPsource pool.',seeds={'pilot':1081400000,'gate':1081410000,'price':1081003000,'eye_null':1081490000},caps=dict(seconds=120,classes=4096),rules='4sealedpilotplants+8blocknulls, >=3/4ownerpassesandallsilent then4freshgateplants+4nulls. Passedgateauthorizes4Eye-parentnulls andonefrozenEyeunioncensus ifpricedcomplete<1800s. Allnullparentplaintexts have whole-family directededge conflict certificates.',files=[pin(ROOT/'scripts/st1081_parametric.py')],source_join=pin(ROOT/'results/marathon85_1079_20261105/SOURCE_JOIN_FREEZE1079.json')));checkpoint('freeze bounded eight-table P fallback before plants')
 rng=random.Random(1081003000);k=rng.choice(WIDTHS);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27)for _ in range(n)]for n in L];ct=encode(ptable(k),q,pt,sig);obj,call=psolve(ct,'P_price');write(R/'P_PRICE1081.json',dict(call=call,before_power_plants=True));write(G/'outputs/P_price_truth.json',dict(witness=dict(key=q,naming=sig,c=[pow(1+(s//k)%27,-1,83)for s in range(83)]),plaintext=pt,ciphertext=ct));checkpoint('price frozen P family before fresh pilot')

def prepareP(co):
 books=sources('P','free',co);cases=[]
 for i,b in enumerate(books):
  ss=(1081400000 if co=='pilot' else 1081410000)+i;rng=random.Random(ss);k=rng.choice(WIDTHS);q=rng.randrange(83);T=ptable(k);pt,prov=source_join(T,q,ss,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(ss+3000).shuffle(sig);w=dict(key=q,naming=sig,c=[pow(1+(s//k)%27,-1,83)for s in range(83)],parameter_k=k);ct=forward(w,pt);base=G/'P'/co;ip=base/f'plant{i}.json';ap=base/f'answer{i}.json';write(ip,dict(ciphertext=ct));write(ap,dict(witness=w,plaintext=pt,book=b['book'],source_provenance=prov));ns=[]
  for j in range(2 if co=='pilot' else 1):
   child,cert=make_null(T,ct,ss+1000*(j+1),truth=pt);strong=edge_conflict(pt,child);assert strong;verify(pt,child,strong);cert['whole_unknown_family_exclusion']=strong;np=base/f'null{i}_{j}.json';cp=R/f'P_{co}_NULLCERT{i}_{j}_1081.json';write(np,dict(ciphertext=child));write(cp,cert);ns.append(dict(input=pin(np),certificate=pin(cp)))
  cases.append(dict(i=i,seed=ss,book=b['book'],plant=pin(ip),answer=pin(ap),nulls=ns))
 return cases

def pcohort(co):
 # Reuse the exact owner grading routine with P's frozen generator and solver.
 import st1081_unknown_campaign as campaign
 original_prepare,original_run=campaign.prepare,campaign.run
 campaign.prepare=lambda arm,cohort:prepareP(cohort)
 campaign.run=lambda ct,arm,label,cap=120,limit=4096:psolve(ct,label,120,4096)
 try:return campaign.cohort('P',co)
 finally:campaign.prepare, campaign.run=original_prepare,original_run

def peye():
 from st1081_eye import load_eye
 clock('P_eye_before');gp=R/'P_gate_GRADE1081.json';pushed(gp);assert read(gp)['passed'];assert not(R/'P_EYE_ACCESS1081.json').exists();price=read(R/'P_PRICE1081.json')['call']
 if price['status']!='COMPLETE'or price['seconds']>=1800:
  result=dict(verdict='REQUEST_DRAFT_1081_READY',submitted=False,price=price);write(R/'REQUEST_DRAFT_1081_READY_P.json',result);checkpoint('P unsubmitted request draft');return
 write(R/'P_EYE_FREEZE1081.json',dict(before_packet_access=True,gate=pin(gp),price=price,cap_seconds=120,storage_cap=4096,table_widths=WIDTHS,runs=1,packet_sha256=PACKET_SHA));checkpoint('freeze one authorized P union Eye census');ct,ap=load_eye();write(R/'P_EYE_ACCESS1081.json',dict(status='STARTED',runs=0,**ap));ns=[]
 for i in range(4):
  child,cert=make_null('CYL7',ct,1081490000+i);obj,call=psolve(child,f'P_eye_null{i}');cp=R/f'P_EYE_NULLCERT{i}_1081.json';cert['whole_family_empty_exhaustion']=call if obj['status']=='COMPLETE'and not obj['witnesses']else None;write(cp,cert);ns.append(dict(call=call,certificate=pin(cp)))
 write(R/'P_EYE_NULL_SEAL1081.json',dict(nulls=ns,before_parent=True));checkpoint('seal four P Eye-parent nulls')
 if any(v['call']['status']!='COMPLETE'or v['call']['saved_classes']for v in ns):
  write(R/'P_EYE1081.json',dict(verdict='PARENT_BLOCKED_BY_NULLS',eye_keys=None,eye_seconds=None));return
 obj,call=psolve(ct,'P_eye_parent');seal=R/'P_EYE_KEY_SEAL1081.json';write(seal,dict(call=call,sealed_before_text_review=True));checkpoint('seal sole P Eye class set');pushed(seal)
 from st1081_readability import features,model
 review=[]
 for w in obj['witnesses']:
  assert forward(w,w['text'])==ct;rs=[''.join(ALPH[a]for a in r)for r in w['text']];card=features(w['text']);words=' '.join(rs).split();review.append(dict(witness=w,text=rs,card=card,word_review=dict(words=len(words),known_training_words=sum(z in model()['counts']for z in words))));print('P LEGAL EYE CLASS\n'+'\n'.join(rs),flush=True)
 rp=G/'outputs/P_eye_review.json';write(rp,dict(classes=review));result=dict(verdict='UNRESOLVED_EYE'if obj['status']!='COMPLETE'else'EYE_EMPTY'if not review else'LEGAL_TEXT',eye_keys=len(review)if obj['status']=='COMPLETE'else None,eye_seconds=call['seconds'],call=call,review=pin(rp),readable_v3=sum(v['card']['accepted_v3']for v in review));write(R/'P_EYE1081.json',result);write(R/'P_EYE_ACCESS1081.json',dict(status='COMPLETE',runs=1,**ap));checkpoint(f'P Eye result {result["verdict"]}')

def main():
 freeze();p=pcohort('pilot')
 if p['passed']:
  g=pcohort('gate')
  if g['passed']:peye()
 clock('stage2_P_complete');checkpoint('P fallback complete')
if __name__=='__main__':main()
