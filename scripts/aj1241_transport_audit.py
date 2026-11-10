"""Read-only collection audit within the explicitly authorized finished-job results tree."""
from aj1241_common import *

def main():
 clock('transport_audit_start')
 allowed=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-transport_recap_job_1235/results')
 folder=allowed/'transport_recap_job_1235/generated';cp=folder/'CHECKPOINT.json';rp=folder/'RESULT.json';c=read(cp);r=read(rp);rows=[]
 for j in range(4):
  name=f'Eye_SWAP_REGISTER83__V_FREE_TRANSPORT1_contrast{j}';v=c['rows'][name];rel=Path(v['output']['path']);target=allowed.parent/rel
  assert v['status']=='SAT'and v['characters']==1027 and not v['A27_v3']['accepted_v3']
  permitted=target.is_relative_to(allowed)
  # Do not stat/open/hash a path outside the user-specified results allowlist.
  rows.append(dict(id=name,reported_status=v['status'],reported_output=v['output'],reported_replay=v['independent_physical_reencryption'],reported_readable=v['A27_v3']['accepted_v3'],raw_path_within_allowlist=permitted,raw_opened=False,independent_returned_output_replay=False))
 dump('TRANSPORT_AUDIT1241',dict(utc=utc(),allowed_root=str(allowed),checkpoint_sha256=hashlib.sha256(cp.read_bytes()).hexdigest(),result_sha256=hashlib.sha256(rp.read_bytes()).hexdigest(),rows=rows,status='METADATA_AUDITED_RAW_REPLAY_BLOCKED',blocker='All four returned packets are referenced under generated/cr1235/transport_jobrun/outputs, outside the explicit long-job results/ read allowlist. The allowed tree contains only CHECKPOINT,PROGRESS,RESULT; it contains no recovered key/plaintext packet. No raw file was opened or hashed.',seconds=clock('transport_audit_complete')))
if __name__=='__main__':main()
