"""Three required controls before any source/capability scoring."""
import copy,json,subprocess,time
from common import ROOT,save,clock,digest,history
from solver270 import search,legal,physical

def main():
    clock('stage2_controls_before');oracle=history();rows=[]
    for i,tag in enumerate(range(197450000,197450008)):
        packet=json.loads((ROOT/f'generated/solver/dev{tag}.input.json').read_text())
        answer=json.loads((ROOT/f'generated/evaluator/dev{tag}.answer.json').read_text())
        key=answer['key'];ct=packet['ciphertext'];pt=answer['plaintext']
        assert legal(key) and oracle.old.decode(key,ct)==pt and physical(key,pt)==ct
        bad=copy.deepcopy(key);bad['actions'][0][0]=(bad['actions'][0][0]+1)%7
        corruption_detected=not legal(bad) and physical(bad,pt) is None;assert corruption_detected
        stats,keys=search(packet,f'yield{tag}',2,270000000+i,True)
        assert len(keys)>=2 and keys[0]!=keys[1] and all(legal(k) for k in keys)
        # A valid alternate factor change is also detected if it changes outputs.
        changed=False
        for k in keys:
            if physical(k,pt)!=ct:changed=True;break
        assert changed
        rows.append(dict(tag=tag,supplied_key_accuracy=1.,supplied_reencryption=True,
            one_symbol_corruption_detected=corruption_detected,valid_wrong_key_mismatch_detected=changed,
            yield_pilot=stats,distinct_legal_key_hashes=[__import__('hashlib').sha256(json.dumps(k,sort_keys=True).encode()).hexdigest() for k in keys]))
    save('CONTROLS.json',dict(status='PASS',rows=rows,
        yield_definition='Independent draws leave the first legal key and reach a second distinct model-legal key. Full-ciphertext consistency is NOT required by this movement control; complete witnesses are counted separately in capability.',
        checkpoint=clock('stage2_controls_checkpoint')))
    print(json.dumps(dict(status='PASS',cases=len(rows),supplied_keys=8,corruptions_detected=8,yield_pilot=8)))
if __name__=='__main__':main()
