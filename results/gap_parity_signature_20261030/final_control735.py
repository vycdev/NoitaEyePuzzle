"""Apply the already recorded first-match ordering failure after numerical validation."""
from common735 import *

def run():
 assert load(P/'VALIDATION.json')['status']=='PASS' and load(P/'REBUILD.json')['status']=='PASS'
 audit=load(P/'FINAL_CONTROL_AUDIT.json');assert audit['status']=='FAILED_CONTROL';old=load(P/'STAGE4.json')
 save('stage4_before_final_ordering_audit.json',old,G);(G/'stage4_before_final_ordering_audit.md').write_text((P/'STAGE4.md').read_text())
 flags=old['state'].copy();flags['controls_pass']=False;rows=list(stream(G/'main/rows.jsonl'));new=write_final(rows,flags)
 assert new['groups']==old['groups'] and new['paired']==old['paired'] and new['verdict']=='FAILED_CONTROL' and new['weights']=={}
 save('MECHANISM_CONTRAST.json',{'overall_verdict':new['verdict'],'descriptive_branch_without_ordering_failure':old['verdict'],'weights_awarded':{},'reference_changed':False,'note':'This is the unchanged numerical contrast, not a credited verdict. FINAL_CONTROL_AUDIT takes first-match precedence.'})
 base=G/'final_control_empty_rebuild';base.mkdir(exist_ok=False);write_final(list(stream(G/'main/rows.jsonl')),flags,base=base);assert load(base/'STAGE4.json')==new and (base/'STAGE4.md').read_bytes()==(P/'STAGE4.md').read_bytes()
 receipt=load(P/'REBUILD.json');receipt['final_control_status_rebuild']={'verdict':'FAILED_CONTROL','groups_and_paired_numbers_unchanged':True,'canonical_json_and_byte_Markdown':True};save('REBUILD.json',receipt);clock('final_control_status_checkpoint')
if __name__=='__main__':run()
