from census import *
from run249 import verify
from report249 import publish

def run():
 clock('final comparison and publication before');verify();v=read('VALIDATION249.json');assert v['status']=='PASS';publish()
 files=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',dict(files=files,scope='Step249 task-owned ignored bulk; sha256 and size, includes preserved pre-freeze development artifacts and all closed study outputs.'))
 save('DELIVERY249.json',dict(status='PASS',pilot_groups=8,main_groups=32,main_packets=192,validation_status=v['status'],independent_structure_packets=v['structure_packets'],source_replay_groups=v['replayed_groups'],protocol_verified=True,seal_verified=True,gate_credit=0,Eye_access=False))
 clock('final comparison and publication checkpoint')
if __name__=='__main__':run()
