"""Known-key control for the corrected full-budget loop; not a recovery run."""
from ln1350_lns_v2 import *

def run_check():
    clock('v2_loop_check_before',True)
    cfg=dict(tag='V2_KNOWN_START',packet='generated/rg1346/inputs/en1_r716.json',state='generated/ln1350/inputs/witness_en1.json',seed=13509999,arm='lns',cap=8)
    cp=G/'inputs/V2_KNOWN_START_JOB.json';write(cp,cfg);p=read(ROOT/cfg['packet']);key=read(ROOT/cfg['state'])['key'];text=decrypt(p['ciphertext'],key,29);assert certificate(p,key,text);initial=lm_score(text,'en')
    full_child(str(cp));op=G/'outputs/V2_KNOWN_START_FINAL.json';out=read(op)
    assert 6.5<=out['seconds']<=8.25 and certificate(p,out['key'],out['plaintext'])
    assert out['lm']>=initial-1e-7 and physical(out['plaintext'],out['key'],29)==p['ciphertext']
    natives=list((G/'outputs').glob('V2_KNOWN_START_i*_anneal.native_output'));assert natives
    assert sum(parse(path)['native_seconds'] for path in natives)>1
    dump('V2_LOOP_CHECK',dict(status='PASS',provided_key=True,recovery_credit=False,cap_seconds=8,actual_seconds=out['seconds'],starts_certified=True,continued_after_certificate=True,unchanged_native_annealer_executed=True,best_certificate_retained=True,initial_LM=initial,selected_LM=out['lm'],output=pin(op),source=pin(Path(__file__)),awake_seconds=clock('v2_loop_check_after')))
    print('PASS: provided-key loop continues after certification and retains the best valid decode')

if __name__=='__main__':run_check()
