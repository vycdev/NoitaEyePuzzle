"""Complete source freshness for read-only neighboring-lane descriptors."""
from ws1093_stage0 import *
def main():
 clock('stage0_freshness_supplement_before')
 # These namespaces are write-prohibited, not read-prohibited. Audit metadata only.
 globals()['DENY']=[v for v in DENY if v not in ['cd1089','bf1092','jp1088']]
 globals()['STEPS']={1088,1089,1092}
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066_supplement1093','exec'),globals());extra=globals()['audit']('1093_supplement');initial=read(G/'freshness_1093_inventory.json');supp=read(G/'freshness_1093_supplement_inventory.json')
 ids=sorted(set(initial['ids'])|set(supp['ids']));hashes=sorted(set(initial['hashes'])|set(supp['hashes']));res=read(R/'RESERVATIONS1093.json');assert not res['used_ids'],'Supplement must precede all new plants'
 collisions=sorted(set(res['reserved_ids'])&set(ids));chosen=[i for i in range(60000,77000) if i not in set(ids)|set(res['selector_training_ids'])][:160];assert len(chosen)==160
 res['reserved_ids']=chosen;res['books']=[dict(book=v,slot=i//80,candidate=i%80) for i,v in enumerate(chosen)];res['supplement']={k:v for k,v in extra.items() if k not in ['ids','hashes']};res['initial_reservation_collisions_removed_before_plants']=collisions
 write(G/'freshness_1093_inventory.json',dict(files=initial['files']+supp['files'],ids=ids,hashes=hashes));write(R/'RESERVATIONS1093.json',res)
 write(R/'FRESHNESS_SUPPLEMENT1093.json',dict(before_any_new_plant=True,reason='Initial1091-derived namespace denylist unnecessarily omitted read-only1088/1089/1092descriptors. Remove only these write-prohibited namespace tokens; all long-job/privacy filters remain.',audit=res['supplement'],collisions_removed=collisions,final_inventory=pin(G/'freshness_1093_inventory.json'),reserved=chosen,used_ids=[],books=res['books']))
 clock('stage0_freshness_supplement_complete',observations=extra['observations'],missing=extra['missing_steps'],collisions_removed=collisions);checkpoint('complete neighboring-lane source freshness before fresh plants')
if __name__=='__main__':main()
