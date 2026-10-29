"""The unchanged step270 pre-scoring controls, using the v2 key sampler."""
import copy,json
from common import ROOT,save,clock,history,digest
from solver289 import search,legal,physical

def main():
    clock('stage2_controls_before');oracle=history();rows=[]
    for i,tag in enumerate(range(197450000,197450008)):
        p,ct,answer=oracle.make_case(7,4,tag)
        packet=dict(tag=tag,params=p,ciphertext=ct)
        save(f'generated/solver/dev{tag}.input.json',packet)
        save(f'generated/evaluator/dev{tag}.answer.json',answer)
        key=answer['key'];pt=answer['plaintext']
        assert legal(key) and oracle.old.decode(key,ct)==pt and physical(key,pt)==ct
        bad=copy.deepcopy(key);bad['actions'][0][0]=(bad['actions'][0][0]+1)%7
        corruption=not legal(bad) and physical(bad,pt) is None;assert corruption
        stats,keys=search(packet,f'movement{tag}',2,289010000+i,True)
        assert len(keys)>=2 and keys[0]!=keys[1] and all(legal(k) for k in keys)
        changed=any(physical(k,pt)!=ct for k in keys);assert changed
        rows.append(dict(tag=tag,supplied_key_accuracy=1.,supplied_reencryption=True,one_symbol_corruption_detected=corruption,valid_wrong_key_mismatch_detected=changed,yield_pilot=stats,distinct_legal_keys=2))
    save('CONTROLS.json',dict(status='PASS',rows=rows,definition='Identical270 controls: movement means distinct model-legal keys; full ciphertext consistency is measured separately.',checkpoint=clock('stage2_controls_checkpoint')))
    print(json.dumps(dict(status='PASS',cases=len(rows))),flush=True)
if __name__=='__main__':main()
