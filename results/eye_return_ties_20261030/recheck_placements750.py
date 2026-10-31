from study750 import *
clock('permuted_tail_recheck_before');old=G/'placement_controls';old.rename(G/'pre_tail_control_assembly');jobs=[]
for p in PLANS:jobs+=specs('placement_controls',2,MACHINES,p['w'],p['placement'],base=750002000,null_n=2,prefix=str(p['placement'])+'_'+str(p['w'])+'__')
rows,meta=run('placement_controls',jobs,700)
for q in stream(G/'placement_controls/sources.jsonl'):assert audit(q['source']['pt'],getplan(q['w'],q['placement']))
x=load(P/'CONTROLS.json');x['physical']=meta;x['placement_packets']=len(rows);x['permuted_tail_assembly_control_redraw']=True;save('CONTROLS.json',x)
clock('permuted_tail_recheck_checkpoint')
