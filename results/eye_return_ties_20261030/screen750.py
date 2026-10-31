from study750 import *
from geometry750 import DIALS

def selection(rows):
 out={}
 for m in MACHINES:
  choices=[]
  for w in DIALS:
   p=getplan(w)
   if p['status']!='FEASIBLE':continue
   v=[r['S2'] for r in rows if r['machine']==m and r['placement']=='SITES' and r['w']==w and not r['control']]
   choices.append(dict(w=w,median_S2=statistics.median(v)))
  eligible=[x for x in choices if x['median_S2']>=45];best=min(eligible,key=lambda x:(abs(x['median_S2']-66),x['w'])) if eligible else max(choices,key=lambda x:(x['median_S2'],-x['w']))
  out[m]=dict(w_star=best['w'] if eligible else None,run_w=best['w'],flag='STAR' if eligible else 'NO_STAR',median_S2=best['median_S2'],choices=choices)
 return dict(machines=out,construction_limited=all(out[m]['w_star'] is None for m in MAIN),rule='all required no star -> stop before pilot')

def main():
 clock('stage2_before');assert load(P/'CONTROL_CHECKLIST.json')['before_first_stage2'];assert load(P/'PRE_SCREEN_SEAL.json')
 jobs=[]
 for p in PLANS:
  if p['status']!='FEASIBLE' and p['placement']!='PERMUTED':continue
  ms=MACHINES if p['placement']=='SITES' else ['K0','R_6_3'];prefix=str(p['placement'])+'_w'+str(p['w'])+'__'
  jobs+=specs('screen',64,ms,p['w'],p['placement'],base=750100000,prefix=prefix)
 rows,meta=run('screen',jobs,2400);sel=selection(rows);save('SELECTION.json',sel)
 ledger=load(P/'CONTROL_LEDGER.json');ledger['construction_limited']=sel['construction_limited'];save('CONTROL_LEDGER.json',ledger);seal_state()
 save('table_ledger.json',load(P/'CONTROL_LEDGER.json'),G/'screen')
 z=write_tables(rows,'SCREEN_TABLES',ledger_path=G/'screen/table_ledger.json',expected=load(G/'screen/expected.json'));save('STAGE_STATUS.json',dict(stage0='COMPLETE',stage1='COMPLETE',stage2='COMPLETE',stage3='NOT_APPLICABLE' if sel['construction_limited'] else 'PENDING',stage4='NOT_APPLICABLE' if sel['construction_limited'] else 'PENDING'))
 print(json.dumps(sel));clock('stage2_checkpoint')
if __name__=='__main__':main()
