"""Post-pilot independent label, ratio and zero-run audit; no search calls."""
from mtn973_common import *
from mtn973_recount import OLD
def run():
 # Independently reconcile compact per-cell/rung decisions against saved calls.
 table=read(R/'CELL_TABLE.json');assert len(table['rows'])==12
 for row in table['rows']:
  rule=row['rule'];A=row['A'];d=read(R/f'PILOT_{rule}_A{A}.json');ps=d['plants'];certs={};loosish=False
  for rung in ['1x','0x','0.5x','2x']:
   ts=[next(z for z in p['truth']if z['rung']==rung)for p in ps];controls=[z for p in ps for z in p['wrong']+p['nulls']if z['rung']==rung]+[z for z in d.get('companions',[])if z['rung']==rung]
   tight=len(ts)==2 and all(z['exhaustive']and z['grade']['correct']and min(z['grade']['correct'])>=1007 for z in ts);needed=4 if rung=='0x'else 44;certs[rung]=tight and len(controls)==needed and all(z['status']=='EMPTY'and z['exhaustive']for z in controls)
   assert row['rungs'][rung]['certified']==certs[rung]and row['rungs'][rung]['truth_tight']==tight
   assert row['rungs'][rung]['nodes']==[z['stats']['nodes']for z in ts]
   assert row['rungs'][rung]['correct']==[z['grade']['correct']for z in ts]
   assert row['rungs'][rung]['control_count']==len(controls)
   loosish|=any(z['grade']['correct']and min(z['grade']['correct'])<1007 for z in ts)or any(z['grade']['witnesses']for z in controls)
  rejected=any(z['status']=='EMPTY'for p in ps for z in p['truth']if z['rung']=='1x');label='TIES_TIGHT_0X'if certs['0x']else'TIES_TIGHT_1X'if certs['1x']else'TIES_LOOSE'if loosish or rejected else'TIES_TOO_SHORT'if certs['2x']else'TIES_TOO_SLOW';assert row['label']==label
  old=read(OLD/f'PILOT_{rule}_A{A}.json');den=[next(z for z in p['rungs']if z['rung']=='1x')['stats']['nodes']for p in old['plants']];num=row['rungs']['1x']['nodes'];assert row['nodes_without']==den and row['node_ratios']==[a/b for a,b in zip(num,den)]and row['node_ratio_sum']==sum(num)/sum(den)
 assert dict(collections.Counter(r['label']for r in table['rows']))==table['counts']
 gates=read(R/'GATES.json');eyes=read(R/'EYE_RESULTS.json');assert gates['run']==0 and gates['passes']==0 and eyes['run']==0 and eyes['null_parent_calls']==0 and not eyes['access']and not eyes['hash_access'];assert not(R/'EYE_FREEZE973.json').exists()
 write(R/'DECISION_RECOUNT.json',dict(label='PASS',cells=12,gates=0,eye_runs=0,node_ratios_recounted=True,zero_access_recounted=True))
if __name__=='__main__':run()
