"""Summarize recorded guard samples; no cleanup or old-file content reads."""
from cs1213_common import *
def main():
 clock('disk_closeout');samples=[]
 for name in('DISK1213.jsonl','SUPERVISED_DISK1213.jsonl'):
  p=R/name
  if p.exists():
   for line in p.read_text().splitlines():
    x=json.loads(line)
    if'free_bytes'in x:samples.append(x['free_bytes'])
 for p in sorted((G/'logs').glob('*.disk_watch.jsonl')):
  for line in p.read_text().splitlines():
   x=json.loads(line)
   if'free_bytes'in x:samples.append(x['free_bytes'])
 current=shutil.disk_usage(ROOT).free;r=read(R/'DISK1213.json');r.update(first_observed_free_bytes=samples[0],reservation_checkpoint_free_bytes=r['initial_free_bytes'],final_free_bytes=current,observed_minimum_free_bytes=min(samples),observed_maximum_free_bytes=max(samples),sample_count=len(samples),freed_bytes=0,deletions=0);dump('DISK1213',r)
 dump('DISK1213_MANIFEST',dict(utc=utc(),deleted_files=[],deleted_bytes=0,reason='No observed12GiBcleanuptrigger. Stage0hadmorethan12GiB; laterobservedsamplesremainedabovethetrigger. Metadata-onlyauditidentifiedoldnp1174/pg1178outputsubtreesaspossiblecandidates, butnooldfilecontentswerehashed/deletedandnoinputsubtreewastouched.',observed_minimum_free_bytes=min(samples),current_free_bytes=current,threshold_bytes=12*1024**3,qualification='Observedminimumisonlyoverrecordedsamples; RESOURCE_QUALIFICATION1213disclosestheearlydirect-helpermonitoringgap.'))
if __name__=='__main__':main()
