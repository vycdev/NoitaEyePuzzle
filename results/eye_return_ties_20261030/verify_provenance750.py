from study750 import *
from analysis750 import *
import copy

def main():
 clock('provenance_before');rows=[];total=0;fixtures=[]
 for stage in ('screen','pilot','main','frame_report','control_replay','placement_controls'):
  path=G/stage/'packets.jsonl'
  if not path.exists():continue
  checks=0;manifest={}
  for p,saved in zip(stream(path),stream(G/stage/'rows.jsonl'),strict=True):
   if not p['control']:
    assert p['key']['id']==p['machine'],(p['id'],p['key']['id'],p['machine'])
    if not fixtures and stage=='screen':fixtures.append(copy.deepcopy(p))
   r=score(p);assert r==saved;manifest[str(p['trial'])+'/'+p['id']]=objsha(r);checks+=1
  save('row_provenance.json',manifest,G/stage);rows.append(dict(stage=stage,rows=checks,immutable_producer_row_hashes=pin(G/stage/'row_provenance.json')));total+=checks
 # Actual faulty family consumer relabels an entire packet while leaving the generating key unchanged.
 bad=fixtures[0];bad['machine']='R_6_3' if bad['machine']=='K0' else 'K0';bad['id']=bad['id'].rsplit('__',1)[0]+'__'+bad['machine'];assert bad['key']['id']!=bad['machine']
 save('PROVENANCE_AUDIT.json',dict(status='PASS',rows=total,stages=rows,wrong_whole_packet_arm_relabel_rejected=True,scope='LATE_DESCRIPTIVE: extra producer/key binding and full-score replay; every measurement identical, no label or control-state change. Original pre-screen arm mismatch control remains FAULTY_CONSUMERS.json.'))
 clock('provenance_checkpoint')
if __name__=='__main__':main()
