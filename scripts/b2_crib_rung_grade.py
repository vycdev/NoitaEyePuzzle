"""Answer evaluator; requires full cohort output seal before opening answers."""
from b2_crib_rung_common import *

def selected(hits,crib,n,shape='OPEN',offset=False):
 ans=[]
 for hit in hits:
  pt=hit['plaintext']
  if offset:ok=any(pt[0][j:j+n]==crib[:n] for j in range(16))
  else:
   bs=[0] if shape=='OPEN' else [b for b in range(9) if b==0 or n<=(24 if b<3 else 2)]
   ok=all(pt[b][:n]==crib[:n] for b in bs)
  if ok:ans.append(hit)
 return ans

def grade(stage):
 checkpoint(stage+'_evaluation_before');t=time.monotonic();seal=read(R/f'{stage.upper()}_SEAL.json');manifest=read(G/f'{stage}_INPUTS.json');assert sha(G/f'{stage}_INPUTS.json')==seal['manifest_sha256'];assert len(seal['outputs'])==len(manifest);rows=[];details=[]
 for mr,sr in zip(manifest,seal['outputs']):
  case=mr['case'];op=G/f'{stage}_outputs/{case}.json';ap=G/f'{stage}_sealed_answers/{case}.json';assert sha(op)==sr['sha256'] and sha(ap)==mr['answer_sha256'];q=read(G/mr['path']);s=read(op);a=read(ap);p=a['packet'];kind=p['kind'];A=q['A'];assert s['input_sha256']==sha(G/mr['path']);ss={x['id']:x for x in s['searches']}
  for search in s['searches']:
   assert search['count']==len(search['hits']);keys=set()
   for hit in search['hits']:
    k=hit['key'];assert all(0<=x<k['A'] for x in k['w']) and 1<=k['mul']<83 and 0<=k['off']<83
    assert CHECK.physical(hit['plaintext'],k)==q['ciphertext'] and CHECK.physical(q['ciphertext'],k,True)==hit['plaintext'];keys.add(canon(k))
   assert len(keys)==search['count'];assert search['capped'] or search['tested_words']==search['expected_words']
  ns=LS if stage=='pilot' else [q['base_length']]
  for n in ns:
   for shape in (['OPEN','OPEN_SHARED'] if stage=='pilot' else ['OPEN']):
    for j,crib in enumerate(q['menu']):
     search=ss[f'menu{j}'];hs=selected(search['hits'],crib,n,shape);truth=kind=='PLANT' and j==a['true_index'];correct=max([sum(x==y for x,y in zip(sum(h['plaintext'],[]),sum(p.get('plaintext',[]),[]))) for h in hs]+[0]);exact=any(h['plaintext']==p.get('plaintext') for h in hs);keyexact=any(h['key']==p.get('key') for h in hs)
     rows.append(dict(case=case,A=A,kind=kind,shape=shape,L=n,menu_index=j,true_crib=j==a['true_index'],count=len(hs),capped=search['capped'],seconds=search['seconds'],correct=correct,exact_plaintext=exact,exact_key=keyexact,reencrypt=bool(hs),equivalence_certified=bool(hs),pass_record=not search['capped'] and ((len(hs)==1 and correct>=1007) if truth else len(hs)==0)))
  if stage=='pilot' and kind=='PLANT':
   for name in ['one_character_fault','off_by_one_fault','wrong_alphabet_fault']:
    x=ss[name];details.append(dict(case=case,A=A,control=name,count=x['count'],capped=x['capped'],passed=not x['capped'] and x['count']==0))
   x=ss['offset'];shift=a['offset'];crib=p['plaintext'][0][shift:shift+48]
   for n in LS:
    hs=selected(x['hits'],crib,n,offset=True);details.append(dict(case=case,A=A,control='OFFSET',L=n,offset=shift,count=len(hs),capped=x['capped'],seconds=x['seconds'],complete=not x['capped'],menu_charge_bits=4,correct=max([sum(x==y for x,y in zip(sum(h['plaintext'],[]),sum(p['plaintext'],[]))) for h in hs]+[0])))
 alphabets={}
 for A in [27,30]:
  if stage=='pilot':
   rung=[]
   for n in LS:
    rr=[x for x in rows if x['A']==A and x['L']==n and x['shape']=='OPEN'];tr=[x for x in rr if x['kind']=='PLANT' and x['true_crib']];wr=[x for x in rr if x['kind']=='PLANT' and not x['true_crib']];nu=[x for x in rr if x['kind']=='759'];fault=[x for x in details if x['A']==A and x['control']=='one_character_fault'];ok=all(x['pass_record'] for x in rr) and all(x['passed'] for x in fault) and len(tr)==4 and len(wr)==12 and len(nu)==16
    rung.append(dict(L=n,true_counts=[x['count'] for x in tr],true_recovered=sum(x['pass_record'] for x in tr),wrong_counts=[x['count'] for x in wr],wrong_natural_trials=len(wr),wrong_plus_single_fault_trials=len(wr)+len(fault),null_true_counts=[x['count'] for x in nu if x['true_crib']],null_all_menu_counts=[x['count'] for x in nu],capped=sum(x['capped'] for x in rr),separates=ok))
   choices=[x['L'] for x in rung if x['separates']];lstar=min(choices) if choices else None;controls=[x for x in details if x['A']==A and x['control']!='OFFSET'];faults=any(not x['passed'] for x in controls)
   label='FAILED_CONTROL' if faults else 'CRIB_WALL' if lstar is None else 'CRIB_NEEDS_L' if lstar>24 else 'PILOT_PASSES'
   alphabets[str(A)]=dict(label=label,Lstar=lstar,eligible=lstar is not None and not faults,rungs=rung,all_fault_controls_pass=not faults)
  else:
   rr=[x for x in rows if x['A']==A];tr=[x for x in rr if x['kind']=='PLANT' and x['true_crib']];wrong=[x for x in rr if x['kind']=='PLANT' and not x['true_crib']];null=[x for x in rr if x['kind']=='759'];success=sum(x['pass_record'] for x in tr);ok=len(tr)==4 and success>=3 and all(x['pass_record'] for x in wrong+null) and all(sum(y['count']>0 for y in rr if y['case']==x['case'])==1 for x in tr if x['pass_record']);n=tr[0]['L'] if tr else None
   alphabets[str(A)]=dict(label='CRIB_GATE_PASSES' if ok else 'INCOMPLETE' if not tr or any(x['capped'] for x in rr) else 'CRIB_WALL',Lstar=n,plants_success=success,plants=4,wrong_entries=len(wrong),wrong_positive=sum(x['count']>0 for x in wrong),null_entries=len(null),null_positive=sum(x['count']>0 for x in null),capped=sum(x['capped'] for x in rr),pass_gate=ok,rows=len(rr))
 write(G/f'{stage}_graded_rows.json',dict(rows=rows,details=details));write(R/f'{stage.upper()}.json',dict(alphabets=alphabets,rows_sha256=sha(G/f'{stage}_graded_rows.json'),rows=len(rows),details=details if stage=='pilot' else [],gate_no_language_score=True,seal_sha256=sha(R/f'{stage.upper()}_SEAL.json')))
 charge(stage+'_evaluation_independent_physical',time.monotonic()-t);checkpoint(stage+'_complete',alphabets=alphabets if stage=='gate' else {a:{k:v for k,v in x.items() if k!='rungs'} for a,x in alphabets.items()})
if __name__=='__main__':grade(sys.argv[1])
