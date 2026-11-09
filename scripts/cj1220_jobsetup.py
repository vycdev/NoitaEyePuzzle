"""Measured sizing, synthetic-only rehearsal and pushed job freeze."""
from cj1220_common import *
from cj1220_job import atomic

def draft():
 guard('stage2_before_build')
 power=read(R/'PILOT1220.json');assert power['status']=='POWERED'
 cap=power['powered_cap'];rung=power['rungs'][-1]
 native=[x for x in rung['rows']if x.get('resource')]
 maxover=max(x['wall_seconds']-x['seconds']for x in native)
 charge=cap+max(5,math.ceil(maxover)+2)
 real=read(ROOT/'generated/m104_1193/ranked_real.json');decoy=read(ROOT/'generated/m104_1193/ranked_decoy.json')
 assert len(real)==len(decoy)
 # Admit every call at a full capped cost; the measured plant/decoy mix is
 # not presumed to represent Eye or parent-null survivors.
 setup_reserve=600
 size=max(n for n in range(len(real)+1)if (2*n+8*min(64,n))*charge+setup_reserve<=40*3600)
 f=dict(status='DRAFT_TEST_FIRST',menu_size=size,cap_seconds=cap,workers=1,target_hours=40,max_hours=44,call_charge_seconds=charge,setup_reserve_seconds=setup_reserve,total_calls=2*size+8*min(64,size),charged_seconds=(2*size+8*min(64,size))*charge+setup_reserve,measured_max_native_overhead=maxover,measured_true_seconds=[x['seconds']for x in rung['true']],measured_decoy_seconds=[x['seconds']for x in rung['decoys']],prefilter_total_seconds=read(R/'PILOT_INPUT_SEAL1220.json')['prefilter_seconds'],sizing='Longest entire ranked BANK1193 prefix whose real+paireddecoy and8parents on firstmin(64,N) entries fit40hours at POWERED cap plus observed overhead (at least5s guard), plus600s setup. No unverified Eye/null prefilter speedup is assumed.',ranked_real=pin(ROOT/'generated/m104_1193/ranked_real.json'),ranked_decoy=pin(ROOT/'generated/m104_1193/ranked_decoy.json'),parent_seeds=list(range(1220300000,1220300008)),parent_law='Exact FREEZE1193/efrt959 generate, same kernel/detector/certificate, fresh seeds; masks derived from the actual parent only in the frozen job.',packet_path='generated/fg1179/inputs/eye_once.json',packet_sha256=SHA,readability_rule_sha256=RULE,success_rule='A real SAT is a candidate only after independent physical exact9body reencryption, legal key and unchangedA27v3 acceptance. MENU_EXCESS=realSAT>=decoySAT+4 on complete equal-count prefixes, no CAPPED/UNRUN in that prefix. Null/decoy SAT also reencrypt and get sameA27v3. Caps UNKNOWN, never rejection. Finite menu excess is not a cipher-family exclusion.',work_order='Ranked1193 i=0..N-1: real_i immediately followed by paireddecoy_i, then8parent_i calls for i<64; one native worker. Durable completed calls, including CAPPED, are never repeated on restart.',checkpoint='Atomic per-call CHECKPOINT; PROGRESS every60seconds and every completion; RESULT at finish; pause below5GiB; no network or Git in worker.',Eye_executor_access=False)
 write(R/'JOB_DRAFT1220.json',f)
 # Reuse the existing source-pinned1193native null library without altering
 # any old artifact. It is frozen with a digest along with the source pair.
 shutil.copyfile(ROOT/'generated/m104_1193/null_938_943.dylib',G/'null_938_943.dylib')
 from cj1220_nulls import parents,synthetic_parent
 guard('stage2_before_synthetic_null_test')
 ct=synthetic_parent(1220100000);ps=parents(ct,f['parent_seeds'])
 write(G/'inputs/synthetic_structural_parent.json',ct);write(G/'inputs/synthetic_structural_nulls.json',ps)
 assert all(p['certificate']['label']=='NULL_CERTIFIED'for p in ps)
 write(R/'NULL_TEST1220.json',dict(status='PASS',synthetic_only=True,parents=len(ps),certificates=[p['certificate']for p in ps],fixture=pin(G/'inputs/synthetic_structural_parent.json'),packets=pin(G/'inputs/synthetic_structural_nulls.json'),null_library=pin(G/'null_938_943.dylib')))
 clock('stage2_draft_built',menu_size=size,cap=cap)
 checkpoint('stage2 measured job draft and synthetic structural null test')

def freeze():
 guard('stage2_before_job_freeze')
 test=read(R/'RESUME_TEST1220.json');assert test['status']=='PASS'
 f=read(R/'JOB_DRAFT1220.json');f['status']='FREEZE_JOB1220';f['before_Eye_bytes']=True;f['utc']=dt.datetime.now(dt.timezone.utc).isoformat()
 paths=[p for p in (ROOT/'scripts').glob('cj1220_*.py')if p.name not in('cj1220_close.py','cj1220_jobsetup.py','cj1220_submit.py','cj1220_rehearsal.py','cj1220_disk.py')]
 paths += [ROOT/'generated/cd1186/cd1186_solver',G/'null_938_943.dylib',ROOT/f['ranked_real']['path'],ROOT/f['ranked_decoy']['path'],ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl',ROOT/'results/marathon104_1193_20261108/DECOYS1193.jsonl',ROOT/'results/marathon104_1193_20261108/FREEZE1193.json',ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md',R/'PILOT1220.json',R/'PILOT_FREEZE1220.json',R/'RESUME_TEST1220.json']
 paths += [ROOT/'scripts'/s for s in ('efrt959_nulls.py','m62_null_kernel.cpp','m62_null_detect.cpp','fs1076_readability.py','m74g_1014_v3.py','sd1151_common.py','m101_1175_models.py','m97_1149_models.py','m101_1175_decoder.py')]
 paths += [ROOT/'results/letterphase_1180_20261107/DECODER_FREEZE1180.json',ROOT/'results/free_select_1076_20261105/SCORER1076.json',ROOT/'results/marathon84_1073_20261105/SCORER1073.json']
 paths += [G/f'books/TRAIN{b}.txt'for b in (11,84)]
 f['pins']=[pin(p)for p in paths]
 write(R/'FREEZE_JOB1220.json',f);checkpoint('stage2 FREEZE_JOB1220 pushed before any Eye byte')
 commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
 proof=dict(commit=commit,freeze=pin(R/'FREEZE_JOB1220.json'),pushed_before_Eye_bytes=True,origin_main=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),utc=dt.datetime.now(dt.timezone.utc).isoformat())
 assert proof['origin_main']==commit
 write(R/'FREEZE_PUSH1220.json',proof);checkpoint('stage2 offline pushed-freeze receipt for network-free worker')

if __name__=='__main__':freeze()if'--freeze'in sys.argv else draft()
