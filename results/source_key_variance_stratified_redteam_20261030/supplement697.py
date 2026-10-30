"""Additional legal-domain/history and serialized mutation controls before pilot."""
from base697 import *
import matrix697 as M
import consumer697 as C
from controls697 import plant,jsonl
import copy

def supplemental():
 clock('stage2_serialized_supplement_before');sources=load(MAIN/'sources.json');keys=load(MAIN/'keys.json');audits=[]
 for s in sources:
  z=s['source'];assert 1<=z['structural_attempts']<=100000 and z['structural_attempts']==1+sum(z['rejections'].values())
 for k in keys:
  l=k['q']['language'];A=len(ALPHABETS[l])
  for level in ['base','core']:
   z=k[level];assert len(z['read'])==len(z['actions'])==A and len(z['attempts'])==A
   assert all(1<=a<=10000 for a in z['attempts'])
   for p in [z['deck'],z['S'],*z['actions']]:permutation(p)
  assert len(k['core']['core_attempts'])==A and all(1<=a<=100000 for a in k['core']['core_attempts'])
  audits.append({'language':l,'column':k['q']['column'],'A':A,'base_attempts':k['base']['attempts'],'core_attempts':k['core']['core_attempts'],'complete_base_sha256':jsha(k['base']),'complete_core_sha256':jsha(k['core'])})
 fixture=plant('mixed');f=G/'serialized_faults';jsonl(f/'truth.jsonl',fixture);truth=M.summary(list(rows(f/'truth.jsonl')));faults=[]
 def catch(label,call):
  try:call()
  except (AssertionError,ValueError,TypeError,KeyError) as e:faults.append({'fault':label,'rejected':True,'reason':str(e)[:200]})
  else:raise AssertionError(label)
 for name,mutation in [('index_transpose',lambda r:r[2].update(row=1,column=0)),('duplicate',lambda r:r.append(copy.deepcopy(r[0]))),('missing_record',lambda r:r.pop()),('wrong_ratio',lambda r:r[1].update(E8_denominator=r[1]['E8_denominator']+1))]:
  r=copy.deepcopy(fixture);mutation(r);p=f/(name+'.jsonl');jsonl(p,r)
  catch(name,lambda p=p:compare(truth,M.summary(list(rows(p)))))
  catch(name+'_second',lambda p=p:compare(truth,C.reconstruct(list(rows(p)))))
 # A realistic natural row carries exact raw numerator/denominator identities.
 # The full parser must reject a changed E8 opportunity denominator from disk.
 rr=list(rows(MAIN/'rows.jsonl'));rr[0]['E8_denominator']+=1;jsonl(f/'natural_wrong_denominator.jsonl',rr)
 catch('natural_denominator_vs_raw_lags',lambda:M.parse(list(rows(f/'natural_wrong_denominator.jsonl'))))
 M.report(fixture,f/'truth_writer',boot=False);table=(f/'truth_writer/TABLES.md').read_text();line=table.splitlines(True);line[2],line[3]=line[3],line[2];(f/'wrong_order.md').write_text(''.join(line))
 catch('rendered_order_file',lambda:compare(C.render(C.reconstruct(list(rows(f/'truth.jsonl')))),(f/'wrong_order.md').read_text()))
 save(D/'SUPPLEMENT_CONTROLS.json',{'status':'PASS','base_core_legal_dimensions_and_attempts':audits,'source_attempts_total':sum(s['source']['structural_attempts'] for s in sources),'source_rejections_total':sum(sum(s['source']['rejections'].values()) for s in sources),'serialized_faults':faults,'identifiers_exact':True})
 clock('stage2_serialized_supplement_checkpoint')
if __name__=='__main__':supplemental()
