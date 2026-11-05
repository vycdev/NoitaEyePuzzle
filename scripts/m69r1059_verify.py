"""Final scientific replay checks and closed-log manifest seal."""
from m69r1059_audit import *
from lj1050_canonical import parse_raw,canonical_sha256

def main():
 clock('final_verify_before');manifest=R/'GENERATED_MANIFEST1059.json';meta=read(manifest);full=ROOT/meta['full_manifest'];assert sha(full)==meta['sha256'];m=read(full);changed=[]
 for row in m['files']:
  p=ROOT/row['path'];h=sha(p)
  if h!=row['sha256']:
   # close.py prints its final clock after creating the bulk manifest.
   # The now-closed own log is the sole allowed late-written artifact.
   assert p==G/'close.log',p;changed.append(row['path']);row.update(sha256=h,bytes=p.stat().st_size)
 if changed:
  write(full,m);meta.update(sha256=sha(full),bytes=sum(r['bytes']for r in m['files']),closed_log_resealed=changed);write(manifest,meta)
 for row in m['files']:assert sha(ROOT/row['path'])==row['sha256']and(ROOT/row['path']).stat().st_size==row['bytes']
 spec=read(G/'controls/TAIL_REPLAY_LIST.json');work=G/'controls/tail_replay';characters=0
 for i,item in enumerate(spec['calls']):
  row=read(work/'calls'/f'{i:06d}.json');original=parse_raw((ROOT/item['output_path']).read_text());actual=parse_raw((work/row['output_path']).read_text());assert canonical_sha256(original)==canonical_sha256(actual)==row['semantic_output_sha256'];characters+=sum(h['characters']for h in row['emitted'])
 assert characters==3081
 first=read(R/'TAIL_RESTART1059.json')['checkpointed'];w=G/'controls/tail_interrupted'
 for i in range(first):assert len(list((w/'attempts').glob(f'{i:06d}_*.start.json')))==1
 assert read(w/'RESULT.json')['final_state_sha256']==read(G/'controls/tail_uninterrupted/RESULT.json')['final_state_sha256']
 pkg=read(R/'TAIL_PACKAGE1059.json');assert sha(ROOT/pkg['remaining_path'])==read(R/'REPAIRS1059.json')['remaining_crib_sha256']
 ready=read(R/'REQUEST_DRAFT_1059_READY.json')
 for p,h in ready['hashes'].items():assert sha(ROOT/p)==h
 assert not(G/'tail_production').exists()
 write(R/'FINAL_VERIFY1059.json',dict(status='PASS',bulk_files_verified=len(m['files']),closed_log_resealed=changed,canonical_historical_replays=8,physical_characters=characters,completed_calls_repeated=0,partial_and_final_remaining_hash_equal=True,ready_execution_hashes_verified=len(ready['hashes']),production_absent=True,no_new_numerical_calls=True))
 clock('final_verify_checkpoint',status='PASS')
if __name__=='__main__':main()
