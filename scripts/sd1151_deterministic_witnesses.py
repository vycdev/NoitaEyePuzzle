"""Make final development existence witnesses exactly seed/node replayable."""
from sd1151_free import *
def main():
 clock('deterministic_witnesses_before');rows=[];src=read(R/'SOURCESAT1151.json')
 for name in ('F2','F3','F_WIDE','N_WORD','N_BIGRAM'):
  p=G/f'witnesses/replayable/{name}_G_FREE.json';r=free_local(name,seconds=15,seed=1151060000,node_cap=100000,outfile=p);print('REPLAYABLE',name,r['verdict'],r.get('nodes'),flush=True)
  if r['verdict']=='WITNESS':
   r['seed']=1151060000;r['temperature']='max(.5,8*(1-min(1,node/10000)))';rows.append(dict(id=name,**r))
   for row in src['rows']:
    if row['id']==name:
     r['earlier_witness']=row['G_FREE'];row['G_FREE']=dict(r)
 write(R/'SOURCE_REPLAYABLE_WITNESSES1151.json',dict(rows=rows,qualification='Final witness selection uses node-index cooling rather than elapsed-time cooling. The original exposed development artifacts stay at their original paths and are still physically checked; only final free-witness references are updated. No model, source grammar, count, verdict or recovery seed changes.'))
 write(R/'SOURCESAT1151.json',src);doc=read(R/'SOURCE_FINAL_PROTOCOL1151.json');doc['replayable_free_witnesses']=pin(R/'SOURCE_REPLAYABLE_WITNESSES1151.json');write(R/'SOURCE_FINAL_PROTOCOL1151.json',doc);clock('deterministic_witnesses_complete')
if __name__=='__main__':main()
