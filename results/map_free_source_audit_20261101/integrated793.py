print('793_INTEGRATED_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from pilot793 import base,insert,chain,render,validate,decision

def validate_rendered(table,serialized):
 lines=table.splitlines();assert len(lines)==len(serialized)+2
 assert lines[0]=='|fixture|s|R|J|M|largest|forbidden|'
 for line,r in zip(lines[2:],serialized):
  fields=line.strip('|').split('|');assert len(fields)==7
  assert fields[0]==r['fixture']
  values=list(map(int,fields[1:]));assert values==[r[k] for k in ['s','R','J','M','largest','forbidden']]
  validate(r)
 return dict(effect_count=sum(r['effect'] for r in serialized),rows=len(serialized),control_pass=True)

def run():
 clock('late_integrated_before');assert read(D/'VALIDATION.json')['status']=='PASS'
 # Preserve the original complete numerical validation and initial finalizer
 # output. This rehearsal is explicitly late and never restores ordering credit.
 save('DECISION_BEFORE_LATE_REHEARSAL.json',read(D/'DECISION.json'))
 pt=base();plan=insert(pt,[0,1],[28,29],list(range(950000,950024)),0)
 insert(pt,range(2,8),[40+4*i for i in range(6)],list(range(960000,960028)),None)
 insert(pt,[0,1],[67,67],list(range(970000,970024)),None)
 null=[p[:] for p in pt]
 for i,a,b in [(i,40+4*(i-2)+14,L[i]-1) for i in range(2,8)]+[(0,79,96),(1,79,100)]:null[i][a],null[i][b]=null[i][b],null[i][a]
 for o in plan:assert pt[o['body']][o['start']:o['end']]==null[o['body']][o['start']:o['end']]
 assert opening(pt)==opening(null)==PREFIX
 # Full-size stream/table adapters, not a significance experiment. Every row
 # invokes source->ancestry->observer->JSON->renderer->table-parser->validator.
 cohorts={};dest=G/'late_integrated';assert not dest.exists();dest.mkdir()
 for name,source,effect in [('effect',pt,True),('matched_null',null,False)]:
  summary=[]
  with (dest/(name+'.jsonl')).open('w') as f:
   for ordinal in range(26624):
    r=chain(name,source,plan,3,dict(effect=effect));r['fixture']=name+'_'+str(ordinal)
    f.write(canon(r)+'\n');summary.append(r)
    if (ordinal+1)%8192==0:clock('late_integrated_progress',cohort=name,rows=ordinal+1)
  reread=list(rows(dest/(name+'.jsonl')));assert reread==summary
  table=render(reread);(dest/(name+'.md')).write_text(table)
  receipt=validate_rendered((dest/(name+'.md')).read_text(),reread)
  assert receipt['effect_count']==(26624 if effect else 0)
  cohorts[name]=receipt
 # Exercise the real rendered-table parser at each numerical column.
 small=list(rows(G/'pilot_chain.jsonl'));original=render(small);faults=0
 for column in range(1,7):
  lines=original.splitlines();values=lines[2].strip('|').split('|');values[column]=str(int(values[column])+1);lines[2]='|'+'|'.join(values)+'|'
  try:validate_rendered('\n'.join(lines)+'\n',small)
  except AssertionError:faults+=1
 assert faults==6
 flags=dict(failed=False,late=True,missing=False,incomplete=False,fault=False);label=decision(json.loads(canon(flags)));assert label=='CONTROL_ORDER_MISSED'
 result=dict(label=label,ancestry='COMPLETE',donor_bound_scope='DISJOINT_FORCED_COPY_GRAPH_ONLY',refrain_census='COMPLETE',source_counts='DESCRIPTIVE independently replicated',readable_recovered_text=False,historical_781_label='FAILED_CONTROL unchanged',family_credit=0,key_bit_credit=0,recovery_gate_credit=0,discovery_rest='through793 unchanged',flags=flags,reason='Initial pilot validated serialized rows but lacked parsing the rendered table back through the validator. The full renderer/parser/finalizer rehearsal is late.')
 save('LATE_INTEGRATED_REHEARSAL.json',dict(cohorts=cohorts,rendered_numeric_faults_rejected=faults,full_chain_pass=True,late=True,ordering_credit=False,clock=clock('late_integrated_after')))
 save('DECISION.json',result)
 repair=read(D/'REPAIRS.json');repair.update(late_control=True,numerical_value_changes=0,verdict_reporting_correction=1,verdict_reporting_reason=result['reason']);save('REPAIRS.json',repair)
 save('STAGE4_CONTROL_CHECKPOINT.json',dict(clock=clock('stage4_control_after'),label=label,counts_changed=False))
if __name__=='__main__':run()
