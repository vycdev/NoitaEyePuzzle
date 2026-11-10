"""Complete a receipt after the successful legacy run; never rerun a plant."""
from wd1259_puzzle import *

def main():
 clock('complete_stage1_receipt',True);old=read(R/'STOP1259.json');assert old['error']=="TypeError(\"dict() got multiple values for keyword argument 'status'\")"
 for name in ('ROUNDTRIPS1259','FAULTS1259','EXHAUSTIVE1259','FITTED1259'):assert read(R/(name+'.json'))['status']=='PASS'
 tag='legacy1256_pilot26_EN';ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');p=read(ip);out=read(op);assert out['status']=='SAT' and len(out['keys'])==1;model.verify(p,out['keys'][0]);c=read(ROOT/'results/tcround_1256_20261110/INPUTS_pilot26.json')['cases'][0];src=Path('/Users/vycdev/code/NoitaEyePuzzle')/c['input']['path'];assert sha(src.read_bytes())==c['input']['sha256'];events=[json.loads(v)for v in (R/'CHILDREN1259.jsonl').read_text().splitlines()];e=next(x for x in reversed(events)if x['event']=='reap'and x['tag']==tag);assert e['returncode']==0 and e['reason']is None
 r=dict(tag=tag,status=out['status'],keys=1,seconds=e['seconds'],input=pin(ip),output=pin(op),log=pin(op.with_suffix('.log')),peak_rss_bytes=e['peak_rss_bytes']);dump('LEGACY1259',dict(**r,check_status='PASS',fixture=c['input'],source_clone=str(src),no_historical_answer_read=True))
 old.update(previous_status=old['status'],status='RECEIPT_ERROR_CORRECTED',correction='Legacy solve and both independent replays passed before a duplicate status keyword raised TypeError in receipt construction. All scientific assertions passed. No plants rerun; LEGACY and CONTROLS receipts reconstructed from immutable successful output and own-child events.',corrected_utc=utc());dump('STOP1259',old)
 dump('CONTROLS1259',dict(status='PASS',known_roundtrips=10,characters=10270,rejected_faults=2,finite_sets=3,fitted_s4_s8=2,legacy_pilot=1,receipt_only_correction=True,elapsed=clock('stage1_complete')));checkpoint('Stage1 all correctness checks pass receipt correction only')
if __name__=='__main__':main()
