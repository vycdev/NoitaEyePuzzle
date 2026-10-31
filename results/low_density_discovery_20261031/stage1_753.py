print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
from run753 import *
from consumers753 import *
def main():
 assert read('CONTROL_CHECKLIST.json')['status']=='DONE';start=clock('stage1_before');set_stage_deadline(2100);rows=[];audits=[]
 for ci,(N,A,m) in enumerate(CELLS):
  cell=f'N{N}A{A}';clock(cell+'_constructor_before')
  try:
   rs=generate(cell,N,A,m,1,4,753100000+ci*100)
   for r in rs:
    p=read(f'generated/solver/packet{r["tag"]}.input.json');pp=p['params'];ans=read(f'generated/evaluator/packet{r["tag"]}.answer.json')
    assert max(len(ch) for t,g,ch in pp['forks'])<=A;assert [t for t,g,ch in pp['forks']]==[1,2,3,4,5] and pp['block_length']==1
    assert min(pp['f'],N-pp['f'])>=2;assert all(pp['lengths'][b]-pp['motif_max']-off>=6 for b,off in zip([1,2],pp['motif_offsets']))
    assert legal_key(ans['key'],pp) and physical(ans['key'],ans['plaintext'])==p['ciphertext']
   audits.append(dict(cell=cell,status='BUILT',L=rs[0]['L'],lengths=rs[0]['lengths'],density=rs[0]['L']/N,rejections=[r['constructor'] for r in rs]))
  except (RuntimeError,AssertionError) as e:
   audits.append(dict(cell=cell,status='NOT_BUILT',reason=str(e)));rs=[dict(tag=753100000+ci*100+i,cell=cell,status='NOT_BUILT',first_class=None) for i in range(4)]
  save('CONSTRUCTOR_AUDIT.json',audits);save(cell+'_INPUT_SEAL.json',dict(rows=rs,checkpoint=clock(cell+'_inputs_sealed')))
  for r in rs:
   if r['status']=='NOT_BUILT':continue
   now=clock(cell+'_case_check');remaining=min(2100-(now['awake_seconds']-start['awake_seconds']),now['remaining_seconds']-1500)
   if remaining<123:r['blocker']=f'Stage1 time limit, remaining {remaining:.3f} < 123';continue
   r.update(run(r['tag'],f'stage1_{r["tag"]}',120));save('STAGE1_UNGRADED.json',rows+rs)
  if all(r['status']=='NOT_BUILT' for r in rs):save(cell+'_ROWS.json',rs)
  else:seal_grade(rs,cell)
  rows+=rs;save('STAGE1_ROWS.json',rows);clock(cell+'_checkpoint')
 save('STAGE1_TABLE.json',table(rows));save('UNICITY.json',dict(label=unicity(rows),scope='Anonymous synthetic toy, strong source law; no statement about the eyes'))
 save('STAGE1.json',dict(checkpoint=clock('stage1_checkpoint'),rows=len(rows)))
if __name__=='__main__':main()
