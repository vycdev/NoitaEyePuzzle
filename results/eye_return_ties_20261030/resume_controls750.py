from study750 import *
clock('placement_final_recheck_before');(G/'placement_controls').rename(G/'interrupted_pre_tail_recheck');jobs=[]
for p in PLANS:jobs+=specs('placement_controls',2,MACHINES,p['w'],p['placement'],base=750002500,null_n=2,prefix=str(p['placement'])+'_'+str(p['w'])+'__')
rows,meta=run('placement_controls',jobs,700)
for q in stream(G/'placement_controls/sources.jsonl'):assert audit(q['source']['pt'],getplan(q['w'],q['placement']))
x=load(P/'CONTROLS.json');x['physical']=meta;x['placement_packets']=len(rows);x['permuted_tail_assembly_control_redraw']=True;save('CONTROLS.json',x)
x=load(P/'REPAIRS.json');x['preblock_no_value'].append(dict(reason='Initial tail-bin control recheck began before placement assembly completed; own child interrupted, partial packets excluded, all placement controls rerun at fresh750002500+ after final placement receipt. No screen/main values existed.'));save('REPAIRS.json',x)
clock('placement_final_recheck_checkpoint')
