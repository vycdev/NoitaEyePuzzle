"""One permitted narrative-format repair; scientific row bytes stay identical."""
def record(z,label):
 from base766 import D,G,read,save,sha,state,seal,clock
 import reduce766 as V
 before={stage:sha(G/stage/'rows.jsonl')for stage in['pilot','main']};old=read(D/'REPAIRS.json');new={**old,'events':list(old['events'])};new['formatting_repairs']+=1;assert new['formatting_repairs']<=3
 new['events'].append(dict(kind='formatting',number=new['formatting_repairs'],values_unchanged=True,description='Normalize blank lines between narrative Markdown comparison-table rows; all scientific serialized values, main table renderer, and clean label are unchanged.'))
 save('REPAIRS.json',new);s=state();s['formatting_repairs']=new['formatting_repairs'];seal(s);actual=V.finalizer(z['decision']);assert actual==label
 after={stage:sha(G/stage/'rows.jsonl')for stage in['pilot','main']};assert before==after
 save('FINAL_REPAIR_AUDIT.json',dict(actual_counts={k:new[k]for k in['logic_repairs','no_value_repairs','formatting_repairs']},label_before=label,label_after=actual,rows_sha256_before=before,rows_sha256_after=after,unchanged=True,sealed_ledger=s,clock=clock('delivery_narrative_format_repair',delivery=True)))
 return old,new
