"""Published H placement, called only after the main numerical seal exists."""
from study644 import *

def run(target):
    clock('stage4_before_published_placement')
    seal=load(D/'NUMERICAL_SEAL.json')
    for p in seal['files']:assert pin(ROOT/p['path'])==p
    rs=list(rows(G/'main/rows.jsonl'));status=load(D/'INSTRUMENT.json')['status'];inputs={}
    for lang in ('all','en','fi'):
        r=[x for x in rs if x['id']=='R_6_3' and x['group_corner'] and (lang=='all' or x['language']==lang)]
        k=[x for x in rs if x['id']=='K0' and x['group_corner'] and (lang=='all' or x['language']==lang)]
        inputs[lang]={'R':depth(target,r),'K':depth(target,k),'status':None if status=='PASS' else status}
    save('PLACEMENT_INPUTS.json',inputs)
    v=finalizer(inputs);save('VERDICT.json',v);(D/'VERDICT.md').write_text(final_markdown(v))
    save('PUBLISHED_PLACEMENT.json',{'target':target,'read_after_numeric_seal':True,'placement':v,'partly_corner_constrained':['E8','rise'],'weights':v['all']['weights'],'language_split':any(v[s]['verdict']!=v['all']['verdict'] for s in ('en','fi')),'readable_unknown_text':False,'recovery_gate_credit':0})
    clock('stage4_checkpoint')

if __name__=='__main__':
    # One initial read. Validation replays PLACEMENT_INPUTS, never this target file.
    run(load(D/'PUBLISHED_H_ONCE.json'))
