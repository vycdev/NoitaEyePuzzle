"""Publish compact receipts for large task-owned certificate tables."""
from alph967_common import *
def main():
 for n in ['MISMATCH_NULL_CERTIFICATES.json','MISMATCH_FRESH_NULL_CERTIFICATES.json']:
  p=R/n;x=read(p)
  if 'rows'not in x:continue
  bulk=G/n;bulk.write_bytes(p.read_bytes());write(p,dict(bulk_path=str(bulk.relative_to(ROOT)),sha256=sha(bulk),bytes=bulk.stat().st_size,count=len(x['rows']),rows=[dict(label=r['label'],index=r['index'],seed=r['certificate']['seed'],null_sha256=r['certificate']['null_sha256'],parent_sha256=r['certificate']['parent_sha256'],certificate_sha256=digest(r['certificate']),changed=sum(q['changed']for q in r['certificate']['rows']))for r in x['rows']]))
 sc=read(R/'SHORT_COST.json')
 for r in sc['rows']:
  p=R/f'REQUEST_DRAFT_{r["rule"]}_{r["alphabet"]}.json'
  if not p.exists():write(p,dict(job_id=f'alphabet967_{r["rule"]}_{r["alphabet"]}',status='DRAFT_ONLY_NOT_SUBMITTED',alphabet=ALPH[r['alphabet']],rule=r['rule'],forecast_seconds=r['forecast_seconds'],reason='Cost/catalogue eligible, but MISMATCH_TOLERANT allows only four cheapest cells per alphabet; those four small-key places are already filled. No short-rule gate launched.',wait_for='After joint_long_964_20261103; requires a separate fresh full-frame pilot/gate direction.',cost_only_source_scope='Natural concatenated plaintext windows and exact opening forks; detector-only nulls; unconditioned delayed3 copied starts earn no18-copy gate credit.'))
 write(R/'SHORT_ADMISSION.json',dict(selected=[],requests=18,reason='Cost pilots only. Four cheapest small-key cells per alphabet consume the mismatch-limited admission; no fifth cell is admitted.',cost_eligible=sum(r['label']=='COST_ELIGIBLE'for r in sc['rows']),forecast_scope='Timing conditional on these public source/root/naming draws, not a worst-case whole-family bound.'))
if __name__=='__main__':main()
