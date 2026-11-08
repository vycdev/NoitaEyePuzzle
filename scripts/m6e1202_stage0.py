"""Pin inherited puzzle files and reserve public prose before synthetic plants."""
from m6e1202_harness import *
def main():
 clock('stage0_start');worker_allowance('stage0')
 # These final book IDs were verified against catalogue and raw headers.
 # RESERVATIONS1202 commits their1180-1201 disjointness before any plants.
 reservation=read(R/'RESERVATIONS1202.json')
 assert not {x['book']for x in reservation['books']}&set(reservation['excluded_books'])
 assert [x['book']for x in reservation['books']]==[16,45,514,52021,53272,58087]
 inherited=ROOT/'results/rgate_1199_20261108';pm=ROOT/'results/phasem1_1196_20261108'
 f=read(inherited/'FREEZE1199.json')
 sources=['scripts/pm1196_baseline.cpp','scripts/pm1196_solver.cpp','scripts/pm1196_afhost.cpp','scripts/rg1199_selector.py','scripts/rg1199_null.py','scripts/pm1196_null.py','scripts/rg1199_nullnative.cpp','scripts/rg1199_limit.py']
 write(R/'PINS1202.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),packet_sha256=SHA,packet_order=NAMES,packet_lengths=L,Eye_bytes_read=False,freezes=[pin(inherited/n)for n in('DECODER_FREEZE1199.json','GATE_FREEZE1199.json','FREEZE1199.json')],OLD_binary=pin(ROOT/'generated/rg1199/rg1199_old'),PM_binary=pin(ROOT/'generated/pm1196/pm1196_solver'),sources=[pin(p)for p in sources],S1199=pin(inherited/'SELECTOR1199.json'),selector_tables=[pin(G/f'selector_{lang}.npy')for lang in('EN','FI')],A27v3_rule_sha256=RULE,Eye_parent_builder=pin(ROOT/'scripts/pm1196_null.py'),max_workers=2,library_threads=1,memory_cap_bytes=6*1024**3,packet_source_metadata=f['Eye_route']['packet_source']))
 rows=[]
 for mode,cap,memory,expected in[('exit',3,6*1024**3,'EXIT'),('early',3,6*1024**3,'EXIT'),('memory',3,32*1024**2,'MEMORY'),('time',.5,6*1024**3,'TIME')]:
  m=child(['scripts/m6e1202_supertest.py',mode],cap,'supervisor_'+mode,memory=memory);assert m['reason']==expected and m['reaped'];rows.append(m)
 rp=G/'logs/esrch_race.monitor.json'
 q=subprocess.run([PY,'scripts/m6e1202_limit.py','--mode','libproc','--race-esrch','--cap','3','--memory',str(6*1024**3),'--receipt',str(rp),'--','scripts/m6e1202_supertest.py','early'],stdout=subprocess.PIPE,text=True)
 m=read(rp);assert q.returncode==0 and m['reason']=='EXIT'and m['reaped']and m['max_consecutive_faults']==0;rows.append(m)
 write(R/'SUPERVISOR1202.json',dict(status='PASS',rows=rows,ESRCH_wait4_sole_reaper=True))
 m=child(['scripts/m6e1202_sources.py'],180,'fetch_sources');assert m['reason']=='EXIT'
 clock('stage0_complete');checkpoint('stage0 inherited pins source reservations own-child ESRCH checks')
if __name__=='__main__':main()
