"""Full-schedule replay of the two exposed true-key fixed-point controls."""
from em1170_pipeline import *
def main():
 clock('full40_controls_before');rows=[]
 for rung in ('K','R'):
  truth=read(G/f'answers/control_{rung}.json');assert set(sum(truth['plaintext'],[]))==set(range(27)) and set(sum(truth['ciphertext'],[]))==set(range(83));sp=dict(ciphertext=truth['ciphertext'],model='M1',iterations=40,restarts=1,true_start=True,diagnostic_truth=truth)
  if rung=='K':sp['supplied_naming']=truth['key']['reset']
  tag='full40_true_start_'+rung;out,se=run(sp,120,tag)
  if out['result']['status']=='CAPPED':tag+='_rerun';out,se=run(sp,600,tag)
  if out['result']['status']=='CAPPED':rows.append(dict(rung=rung,status='CAPPED',seal=se));continue
  p=read(ROOT/out['proposal']['path']);assert out['result']['status']=='SAT' and correct(out,truth)==1027;assert len(p['trace'])==40 and all(x['correct']==1027 and x['r_correct']==27 and x['naming_correct']==83 for x in p['trace']);verify(out['result']['key'],out['result']['plaintext'],truth['ciphertext']);rows.append(dict(rung=rung,status='PASS',iterations=40,correct=1027,r_correct=27,naming_correct=83,seconds=out['seconds'],seal=se))
 write(R/'CONTROLS_FULL40_1170.json',dict(status='PASS' if all(x['status']=='PASS' for x in rows) else 'CAPPED',rows=rows,scope='Closeout replay of the same exposed controls; no change to solver, restart selection, caps or fresh outcomes. Initial preplant controls used3passes. All40passes are checked here.',fixed_point_reason='With exact zeros preserved, q support remains a single positive entry per letter and E support a single entry per row/column. Each normalization divides the sole positive entry by itself; sharpening preserves this support. All27letters and83glyphs are used in these controls.'))
 clock('full40_controls_complete')
if __name__=='__main__':main()
