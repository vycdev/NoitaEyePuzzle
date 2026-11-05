from bf1080_solver import *
from bf1080_nulls import make_null
def spec(profile):
 a=30 if profile=='FI_ROTATE7'else 27;m=profile.split('_',1)[1]if profile!='ORDER_WEAVE3'else'WEAVE3';return m,a
def builder(model,key,book,seed,a=27,source_order=None):
 abc=ABC if a==27 else'abcdefghijklmnopqrstuvwxyzäöå ';so=source_order or list(range(a));inv=[so.index(i)for i in range(a)]
 def enc(m,k,text,check_inverse=False,**kw):return encode(m,k,[[inv[x]for x in row]for row in text],check_inverse,a=a,**kw)
 def phys(m,k,text,**kw):return physical(m,k,[[inv[x]for x in row]for row in text],**kw)
 ns=dict(globals(),ALPH=abc,ABC=abc,COPIES=[],encode=enc,physical=phys,target_lcp=fork)
 node=next(n for n in ast.parse((ROOT/'scripts/m81_1054_model.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='plant');src=ast.unparse(node).replace('books/A27_',f'books/A{a}_');exec(compile(src,'frozen1076_prose_builder1080','exec'),ns)
 defs(ROOT/'scripts/fs1076_sources.py',{'makeplant'},ns)
 return ns['makeplant'](model,key,book,seed)
def freeze():
 clock('stage2_freeze_before');assert read(R/'SAVED_CONTROLS1080.json')['status']in ['PASS','BESTFIRST_WEAK'];assert read(R/'HISTORICAL_REPLAY1080.json')['status']=='PASS';assert read(R/'REDUCED_ORACLES1080.json')['status']=='PASS'
 assert read(R/'PARENT_CONTAINMENT_CONTROLS1080.json')['status']=='PASS'
 assert read(R/'SOURCE_AUDIT1080.json')['status']=='PASS'
 assert read(R/'SOURCE_AUDIT1080.json')['allocation']==read(R/'SOURCES1080.json')['allocation']
 write(R/'MODEL1080.json',dict(status='FROZEN_BEFORE_PLANTS',models=MODELS[:3],source_allocation=read(R/'SOURCES1080.json')['allocation'],source_law='Unchanged1076verbatim normalized natural prose windows; artificial fork joins, two model-conditioned4character windows, deliberately noncopied34character passage. No language generation or score tuning. All draws retained.',sources=pin(R/'SOURCES1080.json'),model1074=pin(ROOT/'results/free_naming_1074_20261105/MODEL1074.json'),search=pin(R/'IMPLEMENTATION1080.json'),selector=pin(OLD/'SELECTOR1076.json'),null_builder=pin(ROOT/'scripts/bf1080_nulls.py'),campaign=pin(Path(__file__)),budget=pin(R/'SEARCH_BUDGET1080.json'),pilot_seed=1080200000,gate_seed=1080300000,key_offset=100000,naming_offset=200000,null_offset=300000,eye_null_seed=1080400000,owner_rule='>=1007/1027; each residual certified by two lawful full9body reencryptions; unique plaintext exact. >=3/4pilot then >=3/4freshgate; every null must be proven EMPTY (conservative silent-null requirement). UNRESOLVED is failure, never emptiness or exclusion.',sealing='Push input seals before solving; push selected certified outputs before separate grading process opens answers. Same-executor procedural separation, no OS or human independence claim.',null_parent='Exactly fix all parent plaintext characters and exhaust all legal clocks/names/q; null admitted only if EMPTY. No null redrawing. This is a synthetic construction/certification call, not an unknown-key recovery call.',eye='One new free-naming parent run per independently gated chart. Four fresh sealed Eye-parent nulls first; >1emitting=>NULL_LOOSE/report-only.120s frozen cap under30minute ceiling. Seal/push output before any text readout.',A27v3='Report only; never selector, legality or gate threshold.',framing=dict(lengths=L,forks=TREE,mask=MASK)))
 clock('stage2_model_frozen');checkpoint('freeze fresh English pilot and gate after control agreement')
def generate(phase,profile):
 clock('generate_before',phase=phase,profile=profile);pushed(R/'MODEL1080.json');m,a=spec(profile);f=read(R/'MODEL1080.json');mi=MODELS.index(m);entries=[]
 if phase=='gate':assert read(R/f'PILOT1080_{profile}.json')['summary']['passed']
 if profile=='ORDER_WEAVE3':pushed(R/'SOURCE_ORDERS1080.json')
 if profile=='FI_ROTATE7':pushed(R/'FINNISH_SOURCES1080.json')
 if profile.startswith('EN_'):books=f['source_allocation'][phase][m]
 elif profile=='ORDER_WEAVE3':books=f['source_allocation'][phase]['WEAVE3']
 else:books=read(R/'FINNISH_SOURCES1080.json')['gate_ids']
 orders=read(R/'SOURCE_ORDERS1080.json')['orders']if profile=='ORDER_WEAVE3'else[dict(index=0,letters=list(range(a)))]
 for i,b in enumerate(books):
  seed=(1080200000 if phase=='pilot'else 1080300000)+1000*mi+i+(10000 if a==30 else 20000 if profile=='ORDER_WEAVE3'else 0);rng=random.Random(seed+100000);k=sizes(m)[0];key=[rng.randrange(k),rng.randrange(k),rng.randrange(83)];naming=list(range(83));random.Random(seed+200000).shuffle(naming);oi=random.Random(seed+400000).randrange(len(orders));so=orders[oi]['letters']
  pt,rank,source,facts=builder(m,key,b,seed,a,so);ct=[[naming[x]for x in row]for row in rank];name=f'{phase}_{profile}_{i}';ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json';np_=G/f'inputs/{name}_null.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=key,naming=naming,plaintext=pt,source=source,source_order=so,order_index=oi));child,cert=make_null(ct,seed+300000);write(np_,dict(ciphertext=child))
  if profile=='ORDER_WEAVE3':out,call=family_solve(child,name+'_parent_absence',given=pt)
  else:out,call=solve(m,child,name+'_parent_absence',a=a,given=pt)
  cert.update(parent_plaintext_absent=out['status']=='EMPTY',parent_containment_call=call,parent_plaintext_sha256=digest(pt));cp=R/f'{phase.upper()}_NULLCERT1080_{profile}_{i}.json';write(cp,cert)
  entries.append(dict(model=m,profile=profile,a=a,case=i,book=b,seed=seed,input=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=facts,parent_plaintext_absent=cert['parent_plaintext_absent']))
 path=R/f'{phase.upper()}_INPUT1080_{profile}.json';write(path,dict(entries=entries,model=pin(R/'MODEL1080.json'),answers_read_for_grading=False));res=read(R/'RESERVATIONS1080.json');res['used_ids']=sorted(set(res['used_ids'])|set(books));res['plant_count']=res.get('plant_count',0)+4;write(R/'RESERVATIONS1080.json',res)
 clock('inputs_sealed',phase=phase,profile=profile);checkpoint(f'{phase} {profile} four fresh inputs and parent-excluding null seals')
def run(phase,profile):
 clock('cohort_solve_before',phase=phase,profile=profile);ip=R/f'{phase.upper()}_INPUT1080_{profile}.json';pushed(ip);entries=read(ip)['entries'];outputs=[];m,a=spec(profile)
 for kind in ['null','input']:
  for e in entries:
   ct=read(ROOT/e[kind]['path'])['ciphertext'];label=f'{phase}_{profile}_{e["case"]}_{kind}'
   out,call=family_solve(ct,label)if profile=='ORDER_WEAVE3'else solve(m,ct,label,a=a)
   verify(m,ct,out,a,source_order=out.get('source_order'))if profile!='ORDER_WEAVE3'else family_verify(ct,out)
   outputs.append(dict(profile=profile,case=e['case'],kind=kind,call=call));write(R/f'{phase.upper()}_OUTPUT1080_{profile}.json',dict(outputs=outputs,complete_cohort=False,answers_read_for_grading=False));print('COHORT',phase,profile,e['case'],kind,out['status'],flush=True)
 write(R/f'{phase.upper()}_OUTPUT1080_{profile}.json',dict(outputs=outputs,complete_cohort=True,answers_read_for_grading=False));clock('outputs_sealed',phase=phase,profile=profile);checkpoint(f'{phase} {profile} certified selections and null outputs before grades')
def grade(phase,profile):
 clock('grade_before',phase=phase,profile=profile);p=R/f'{phase.upper()}_OUTPUT1080_{profile}.json';pushed(p);outputs=read(p);assert outputs['complete_cohort'];entries=read(R/f'{phase.upper()}_INPUT1080_{profile}.json')['entries'];m,a=spec(profile);grades=[]
 for e in entries:
  answer=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];so=answer.get('source_order',list(range(a)));inv=[so.index(i)for i in range(a)];raw=[[inv[x]for x in row]for row in answer['plaintext']];assert [[answer['naming'][x]for x in row]for row in physical(m,answer['key'],raw)]==ct
  own=next(z['call']for z in outputs['outputs']if(z['case'],z['kind'])==(e['case'],'input'));neg=next(z['call']for z in outputs['outputs']if(z['case'],z['kind'])==(e['case'],'null'));o=read(ROOT/own['output']['path']);certified=o['status']=='CERTIFIED_TOPK';c=o['classes'][0]if certified else None;pt=decode(m,ct,c['solution'],a,source_order=c.get('source_order'))if c else None
  correct=sum(x==y for row,truth in zip(pt,answer['plaintext'])for x,y in zip(row,truth))if pt else 0;residuals=[dict(body=b,offset=t,planted=x,selected=y)for b,(r,s)in enumerate(zip(answer['plaintext'],pt or[[]for _ in L]))for t,(x,y)in enumerate(zip(r,s))if x!=y]
  null_empty=neg['status']=='EMPTY';parent_absent=bool(e.get('parent_plaintext_absent')or null_empty);order_exact=bool(c and c.get('source_order',list(range(a)))==so);passed=certified and correct>=1007 and e['facts']['pass']and parent_absent and null_empty and(profile!='ORDER_WEAVE3'or order_exact)
  selected_pin=None
  if pt:
   selected_pin=G/f'outputs/{phase}_{profile}_{e["case"]}.equivalence.json';write(selected_pin,dict(selected_key=c['solution'],selected_order=c.get('source_order',list(range(a))),planted_key=answer['key'],planted_naming=answer['naming'],planted_order=so,selected_plaintext=pt,planted_plaintext=answer['plaintext'],residuals=residuals,all_nine_reencrypted=True,ciphertext_sha256=digest(ct)))
  grades.append(dict(profile=profile,case=e['case'],book=e['book'],status=own['status'],correct=correct,total=1027,exact=correct==1027,source_order_exact=order_exact,owner_pass=passed,facts_pass=e['facts']['pass'],null_status=neg['status'],null_empty=null_empty,parent_plaintext_absent=parent_absent,parent_absence_full_null_empty_certificate=null_empty,equivalence=pin(selected_pin)if selected_pin else None,residual_count=len(residuals),selected_log_likelihood=c['log_likelihood']if c else None,plant_in_top5=any(z['core']==coreof(answer['plaintext'])for z in o['classes'])if certified else None))
 passed=sum(g['owner_pass']for g in grades)>=3 and all(g['null_empty']and g['parent_plaintext_absent']for g in grades);summary=dict(profile=profile,model=m,a=a,phase=phase,passes=sum(g['owner_pass']for g in grades),passed=passed,correct=[g['correct']for g in grades],exact=sum(g['exact']for g in grades),source_order_exact=sum(g['source_order_exact']for g in grades),null_empty=sum(g['null_empty']for g in grades),null_emitting=sum(g['null_status']=='CERTIFIED_TOPK'for g in grades),unresolved=sum(g['status']=='UNRESOLVED'for g in grades));write(R/f'{phase.upper()}1080_{profile}.json',dict(summary=summary,grades=grades,outputs_pushed_before_answers=True));clock('cohort_graded',**summary);checkpoint(f'{phase} {profile} owner-rule and physical-equivalence grades')
def family_solve(ct,label,given=None):
 orders=read(R/'SOURCE_ORDERS1080.json')['orders'];start=time.monotonic();subcalls=[];best={};complete=True;empty=False
 for order in orders:
  remaining=CAP-(time.monotonic()-start)
  if remaining<=.02:complete=False;break
  o,c=solve('WEAVE3',ct,label+f'_order{order["index"]}',source_order=order['letters'],given=given,cap=remaining);subcalls.append(c)
  if o['status']=='EMPTY'and given is None:empty=True;break
  if o['status']=='UNRESOLVED':complete=False;break
  for z in o['classes']:
   z['source_order']=order['letters'];z['order_index']=order['index'];old=best.get(z['core']);key=lambda v:(-v['log_likelihood'],v['text'],v['order_index'],v['traversal_trace'])
   if old is None or key(z)<key(old):best[z['core']]=z
 classes=sorted(best.values(),key=lambda z:(-z['log_likelihood'],z['text'],z['order_index'],z['traversal_trace']))[:TOP];status='UNRESOLVED'if not complete else'EMPTY'if empty or not classes else'CERTIFIED_TOPK';out=dict(status=status,K=TOP,classes=classes,order_family_complete=complete,orders_tested=len(subcalls),family_size=len(orders),same_legality_all_orders=True,empty_order_proves_all=empty,seconds=time.monotonic()-start,subcalls=subcalls)
 op=G/f'outputs/call_{label}.family.json';write(op,out);ip=G/f'inputs/{label}.family.json';write(ip,dict(ciphertext=ct,given_plaintext=given));call=dict(label=label,model='WEAVE3',profile='ORDER_WEAVE3',n=83,a=27,cap_seconds=CAP,K=TOP,status=status,classes=len(classes),input=pin(ip),output=pin(op),seconds=time.monotonic()-start,subcalls=subcalls,kind='family')
 with(G/'family_calls.jsonl').open('a')as f:f.write(canon(call)+'\n')
 return out,call
def family_verify(ct,out):
 for c in out['classes']:assert decode('WEAVE3',ct,c['solution'],source_order=c['source_order'])==plaintext(c)
 return len(out['classes'])
if __name__=='__main__':
 action=sys.argv[1]
 if action=='freeze':freeze()
 else:globals()[action](sys.argv[2],sys.argv[3])
