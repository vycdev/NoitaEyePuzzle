"""Independent saved-output census; does not invoke any search."""
from fnc972_common import *
def classify():
 menus=read(G/'MENU.json')['alphabets'];rows=[]
 for rule in RULES:
  for A in [27,30]:
   p=R/f'PILOT_{rule}_A{A}.json'
   if not p.exists():continue
   data=read(p);plants=data['plants'];complete=len(plants)==2
   if not complete:continue
   runggrades={}
   for name in ['1x','2x','4x','0.5x']:
    rs=[next(z for z in plant['rungs']if z['rung']==name)for plant in plants]
    recovered=sum(bool(z['grade']['correct'])and z['grade']['selected_correct']>=1007 for z in rs)
    exact=sum(bool(z['grade']['correct'])and z['grade']['selected_correct']==1027 for z in rs)
    loose=any(z['grade']['correct']and min(z['grade']['correct'])<1007 for z in rs)
    truth_tight=all(z['exhaustive']and z['grade']['correct']and min(z['grade']['correct'])>=1007 for z in rs)
    runggrades[name]=dict(recovered=recovered,exact=exact,exhaustive_exact=sum(z['exhaustive']and z['grade']['selected_correct']==1027 for z in rs),capped_exact=sum(not z['exhaustive']and z['grade']['selected_correct']==1027 for z in rs),exhaustive=sum(z['exhaustive']for z in rs),witnessed_far_alternative=loose,truth_tight=truth_tight,seconds=[z['seconds']for z in rs],statuses=[z['status']for z in rs],correct=[z['grade']['correct']for z in rs])
   wrong=[z for plant in plants for z in plant['wrong']];nulls=[z for plant in plants for z in plant['nulls']]
   controls_empty=all(z['status']=='EMPTY'and z['exhaustive']for z in wrong+nulls)
   # The declared null controls use1x. They certify1x only; longer-rung truth
   # recovery is reported without claiming the longer controls were executed.
   tight=controls_empty and runggrades['1x']['truth_tight']
   companion=read(R/'LADDER_CONTROLS.json')['rows']if(R/'LADDER_CONTROLS.json').exists()else[]
   longer=next((x['rung']for x in companion if x['rule']==rule and x['A']==A and x['certified']),None)
   truth_L=next((n for n in ['0.5x','1x','2x','4x']if runggrades[n]['truth_tight']),None)
   forecast=len(menus[str(A)])*sum(z['seconds']for z in wrong)/len(wrong)+2*sum(runggrades['1x']['seconds'])
   loose=any(v['witnessed_far_alternative']for v in runggrades.values())or any(z['grade']['witnesses']for z in wrong+nulls)
   label='CRIB_TIGHT'if tight else'CRIB_TOO_SHORT'if longer else'CRIB_LOOSE'if loose else'SEARCH_TOO_SLOW'if 5*forecast>1500 else'CRIB_LOOSE'
   row=dict(rule=rule,A=A,label=label,rungs=runggrades,wrong_count=len(wrong),wrong_empty=sum(z['status']=='EMPTY'for z in wrong),wrong_keys=sum(z['grade']['witnesses']for z in wrong),wrong_caps=sum(not z['exhaustive']for z in wrong),structural_count=len(nulls),structural_empty=sum(z['status']=='EMPTY'for z in nulls),structural_keys=sum(z['grade']['witnesses']for z in nulls),structural_caps=sum(not z['exhaustive']for z in nulls),forecast_menu_seconds=forecast,forecast_parent_plus4_nulls_seconds=5*forecast,forecast_method='Per-parent:944 entry count times mean20-decoy call time, plus twice summed1x truth cost; censored observed planning estimate, not completion bound',L_star='1x'if tight else longer,truth_only_L=truth_L,gate='ELIGIBLE'if tight else'DEFERRED',eye='DEFERRED')
   rows.append(row)
 write(R/'CELL_TABLE.json',dict(rows=rows,counts=dict(collections.Counter(z['label']for z in rows)),gates_eligible=sum(z['label']=='CRIB_TIGHT'for z in rows),notes='L_star is the first measured null-certified rung, not a continuous minimum. CRIB_LOOSE with capped truths means operational failure of tightness, not a proved large plaintext class. truth_only_L is the first exhaustive98% truth rung; caps give no recovery or exclusion credit. No longer-rung null certificate is inferred from1x caps.'))
 return rows
if __name__=='__main__':
 rows=classify();print(canon([dict(rule=r['rule'],A=r['A'],label=r['label'],L_star=r['L_star'],truth_L=r['truth_only_L'],wrong_empty=r['wrong_empty'],null_empty=r['structural_empty'],forecast_minutes=r['forecast_menu_seconds']/60)for r in rows]))
