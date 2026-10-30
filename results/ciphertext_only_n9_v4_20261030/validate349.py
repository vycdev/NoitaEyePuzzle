"""Required eight N7 class matches; close all outputs before oracle comparison."""
import json
from fractions import Fraction as Q
from common import ROOT,REPO,save,clock,canon,digest
from experiment349 import plant,run,seal
from solver270 import legal,physical

def main():
    clock('N7_validation_before')
    assert json.loads((ROOT/'CONTROLS.json').read_text())['status']=='PASS'
    assert json.loads((ROOT/'CONDITIONAL_ACTION_CHECK.json').read_text())['status']=='PASS'
    tags=list(range(197450000,197450008));seeds=list(range(349070000,349070008))
    save('VALIDATION_PROTOCOL.json',dict(tags=tags,other56='not accessed',seeds=seeds,native_seconds=60,whole_case_seconds=150,gate='8/8 returned classes equal270; exact coefficient posterior TV<1e-12; every returned key legal and independently re-encrypting',checkpoint=clock('N7_validation_fixed')))
    for tag in tags:plant(7,tag)
    seal('VALIDATION_INPUT_SEAL',[ROOT/f'generated/solver/packet{tag}.input.json' for tag in tags])
    for tag,seed in zip(tags,seeds):run(tag,f'val4{tag}',seed,60,'solver_single349.py',150)
    seal('VALIDATION_OUTPUT_SEAL',[ROOT/f'generated/solver/val4{tag}.output.json' for tag in tags])
    rows=[]
    for tag in tags:
        result=json.loads((ROOT/f'generated/solver/val4{tag}.output.json').read_text())
        original=json.loads((REPO/f'results/ciphertext_only_rung_n7_20261029/generated/solver/dev{tag}.output.json').read_text())
        oracle=json.loads((REPO/f'results/full_partition_scaling_20261029/generated/posterior/case{tag}.json').read_text())
        exact={tuple(x['plaintext']):Q(x['posterior']) for x in oracle['normalized_weights']}
        found={tuple(x['plaintext']):Q(x['weight']) for x in result['classes'] if Q(x['weight'])};z=sum(found.values());found={t:w/z for t,w in found.items()}
        tv=sum(abs(exact.get(t,Q(0))-found.get(t,Q(0))) for t in exact.keys()|found.keys())/2
        selected=canon(x for b in result['selected_text'] or [] for x in b);old=canon(x for b in original['selected_text'] or [] for x in b)
        packet=json.loads((ROOT/f'generated/solver/packet{tag}.input.json').read_text())
        reencryption=result['selected_key'] is not None and legal(result['selected_key']) and physical(result['selected_key'],result['selected_text'])==packet['ciphertext']
        rows.append(dict(tag=tag,class_match270=selected==old,exact_posterior_TV=str(tv),exact_reencryption=reencryption,seconds=result['seconds'],stats=result['stats']))
    good=all(r['class_match270'] and Q(r['exact_posterior_TV'])<Q(1,10**12) and r['exact_reencryption'] for r in rows)
    save('VALIDATION.json',dict(status='PASS' if good else 'FAIL',class_matches=sum(r['class_match270'] for r in rows),of=8,rows=rows,checkpoint=clock('N7_validation_checkpoint')))
    print(json.dumps(dict(status='PASS' if good else 'FAIL',class_matches=sum(r['class_match270'] for r in rows))),flush=True)
    assert good,'Binding N7 control failure; no fresh development gate'

if __name__=='__main__':main()
