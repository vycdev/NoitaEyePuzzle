"""Final main reduction, authenticated per-cell states and reviewable tables."""
from common781 import *
from reduce781 import tables
from adapter781 import row_guard,primitive
from decision781 import finalize,write_ledger,renderer as cell_renderer
from menu781 import ev
import copy,math
def final_rows():return [r for slot in range(2) for r in rows(G/'main'/f'part{slot}'/'rows.jsonl')]
def main_expected():
 allocation=read(D/'MAIN_ALLOCATION.json');expected={id:allocation['n'] for id in allocation['primary_cells']+allocation['baseline_cells']};expected.update({id+'_NULL':allocation['nulls'] for id in allocation['primary_cells']});loss=[];admitted=set();source=collections.Counter();attempts=0;drops=0
 for slot in range(2):
  p=read(D/f'MAIN_COUNTS_PART{slot}.json');assert p['accepted_trials']==allocation['n']//2;loss.extend(p['no_value']);source.update(p['source_failures_by_cell']);attempts+=p['source_attempts'];drops+=p['whole_trial_source_drops'];admitted.update(b['trial'] for b in rows(G/'main'/f'part{slot}'/'bundles.jsonl'))
 for e in loss:
  assert e['event']=='NO_VALUE';expected[e['id']]-=1;expected[e['id'][:-5]]-=1
 assert len(admitted)==allocation['n'];return expected,admitted,loss,source,attempts,drops
def correct_desc_ci(z):
 """Finite distribution-free95% median bounds need at least six observations."""
 changes=[]
 def walk(v,path=''):
  if isinstance(v,dict):
   if 'exact_median95' in v and 0<v.get('n',0)<6:
    old=v['exact_median95'];v['exact_median95']=[None,None];v['median95_status']='UNBOUNDED_SMALL_SAMPLE';changes.append(dict(path=path,old=old,new=[None,None],n=v['n']))
   for k,x in list(v.items()):walk(x,path+'/'+str(k))
  elif isinstance(v,list):
   for i,x in enumerate(v):walk(x,path+'/'+str(i))
 walk(z);return changes
def shape_primitive(z,rs,law,machine):return primitive(z,rs,law,machine)
def reduce_main():
 clock('stage6_reduce_before');rs=final_rows();expected,admitted,loss,source,attempts,drops=main_expected();row_guard(rs,'main',admitted,expected);z=tables(rs,'main');ci_changes=correct_desc_ci(z);save('MAIN_TABLES.json',z)
 # Every per-cell state derives from the actual sealed root ledger and measured
 # source/no-value counters. No fixture success default enters this path.
 root=state();root.update(complete=True,source_failure_rates={law:source[law]/attempts for law in read(D/'MAIN_ALLOCATION.json')['laws']},source_attempts=attempts,source_drops=drops,source_failures_by_cell=dict(source),no_value_rates={id:sum(e['id']==id+'_NULL' for e in loss)/read(D/'MAIN_ALLOCATION.json')['nulls'] for id in read(D/'MAIN_ALLOCATION.json')['primary_cells']})
 order=read(D/'CONTROL_ORDER_AUDIT.json');root['failed_control']=bool(order['late_verdict_control']);root['control_order_receipt']='CONTROL_ORDER_AUDIT.json';seal(root)
 pilotkills=read(D/'PILOT_KILLS.json')['cells'];results={}
 for law in read(D/'MAIN_ALLOCATION.json')['laws']:
  results[law]={}
  for machine in ['K0','R_6_3']:
   id=law+'__'+machine;v=shape_primitive(z,rs,law,machine);s=copy.deepcopy(root);s['source_failure_rates']={law:source[law]/attempts};s['no_value_rates']={id:root['no_value_rates'][id]};s['killed']=bool(pilotkills[id]['fires']);folder=G/'final_ledgers'/law/machine;write_ledger(folder,s);label=finalize(v,folder);counterfactual=dict(s,failed_control=False,controls_done=True);cf=folder/'numeric_only';write_ledger(cf,counterfactual);numeric_label=finalize(v,cf);(folder/'CELL.txt').write_text(cell_renderer(v,label));results[law][machine]=dict(verdict=label,without_late_control_order_failure=numeric_label,primitive=v,source_failure_rate=s['source_failure_rates'][law],no_value_rate=s['no_value_rates'][id],pilot_kills=pilotkills[id]['fires'],root_ledger_hash=sha(D/'CONTROL_LEDGER.json'),cell_ledger_hash=sha(folder/'CONTROL_LEDGER.json'),cell_report_hash=sha(folder/'CELL.txt'))
 save('FINAL_LABEL.json',dict(laws=results,strongest_law_verdict={law:'FAILED_CONTROL' for law in results},source_only_verdict='NO_TEXT',scoreboard_weights={},inference='Complete numerical census, qualified by late integrated row-adapter rehearsal. Source failures separately exceed2%. Neither gives a family update or Eye run.'))
 save('LATE_DESCRIPTIVE_CI.json',dict(role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',issue='The inherited clamped order-statistic display is not a95% distribution-free median interval when fewer than6 corners are observed.',fix='Display unbounded limits as null for n1..5; sample medians and empirical central95 ranges remain unchanged.',main_changed_fields=ci_changes,primary_gate_values_changed=False,reason='No verdict uses the median confidence limits; shape reads the separately pinned759 empirical central95 and point median E8. User rule assigns late DESCRIPTIVE tables no other cost.'))
 (D/'MAIN_TABLES.md').write_text(render(z,results));save('STAGE6_CHECKPOINT.json',dict(clock=clock('stage6_after'),rows=len(rs),expected=expected,source_attempts=attempts,source_drops=drops,no_value=loss,complete=True,formal_verdict='FAILED_CONTROL',independent_source_failure_verdict='NO_TEXT'));return z,results
def render(z,results):
 lines=['Formal verdict: FAILED_CONTROL (late integrated row-to-verdict rehearsal).','', 'Both source laws independently read NO_TEXT. Counts are descriptive; no family score or Eye-run authorization.','', '|Cell|n|S2 median[95%]|raw bins1–5 medians|E8 median[95%]|J median[95%]|M median[95%]|largest median[95%]|MF|CMm|CMm5|CM5F|LATE5|','|---|---:|---|---|---|---|---|---|---|---|---|---|---|']
 def sc(g,f):
  v=g['scalar'][f];return f"{v['median']} {v['exact_median95']}"
 def event(g,f):
  v=g['events'][f];return f"{v['k']} {v['exact95']}"
 for id in read(D/'MAIN_ALLOCATION.json')['primary_cells']+read(D/'MAIN_ALLOCATION.json')['baseline_cells']+[id+'_NULL' for id in read(D/'MAIN_ALLOCATION.json')['primary_cells']]:
  g=z['groups'][id+'/all'];lines.append('|'+ '|'.join([id,str(g['n']),sc(g,'S2'),','.join(str(q['median']) for q in g['raw_bins']),sc(g,'E8'),sc(g,'J'),sc(g,'M'),sc(g,'largest'),*[event(g,f) for f in ['MF','CMm','CMm5','CM5F','LATE5']]])+'|')
 lines+=['','Event brackets are exact95% binomial rate intervals; scalar brackets are exact order-statistic median intervals. Null bounds for n<6 mean no finite distribution-free95% interval. Zero events give an upper bound, never a zero population rate.','', '|Comparison|Event|paired n|first-only:second-only|p first above|p second above|','|---|---|---:|---|---:|---:|']
 for pair,events in z['comparisons'].items():
  for e,p in events.items():lines.append(f"|{pair}|{e}|{p['n']}|{p['wins']}:{p['losses']}|{p['p']:.9g}|{p['reverse_p']:.9g}|")
 lines+=['','Language strata, all scalar intervals, complete raw/event/rank bins, gaps, histogram distributions, floors, first failures, every CMm5 corner and common-S2-band2x2 are in MAIN_TABLES.json.','']
 return '\n'.join(lines)
if __name__=='__main__':reduce_main()
