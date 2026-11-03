from m66_968_common import *
def main():
 clock('stage0_before')
 pins=read(ROOT/'results/marathon65_20261103/PINS.json');p=ROOT/pins['packet_path'];actual=sha(p)
 expected='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 fr=read(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json')
 paths=['scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/m65_nulls.py','scripts/m65_verify.py','scripts/m64_pin_basenull_kernel.cpp','scripts/m64_pin_basenull_detect.cpp','scripts/m65_source.py','scripts/a30_speed942_engine.cpp','scripts/a27_speed946_engine.cpp','results/depth_target_966_20261103/HISTORICAL_INVENTORY.json','results/depth_target_966_20261103/ANATOMY_CLASSES.json','results/depth_target_966_20261103/ANATOMY_RESULT.json','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json','AGENTS.md']
 files={s:sha(ROOT/s)for s in paths};old=pins['files']
 matches={s:files[s]==old[s]for s in ['scripts/m64_pin_basenull_kernel.cpp','scripts/m64_pin_basenull_detect.cpp']}
 status=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True).strip();tail=subprocess.check_output(['tail','-n','8',str(Path.home()/'eyeloop/longjob/job.log')],text=True)
 ok=actual==expected==pins['packet_sha256']and fr['label']=='FRAMING_SOUND'and all(fr['checks'].values())and all(matches.values())
 write(R/'PINS.json',dict(start_utc=START.isoformat(),label='CONTROLS_PASS'if ok else'FAILED_CONTROL',files=files,packet_path=pins['packet_path'],packet_sha256=actual,packet_hash_only_no_array_access=True,framing_label=fr['label'],frozen_null_kernel_matches=matches,slot=status,job_log_tail=tail,numerical_workers=1,inventory_count=len(read(ROOT/paths[9])['rows']),discovery_limit='Initial filename discovery included results filenames, broader than exact-path rule; no private/historical-answer content opened or hashed. Subsequent content access exact allowlisted only.'))
 assert ok,'FAILED_CONTROL packet or framing'
 clock('stage0_checkpoint',label='CONTROLS_PASS',slot=status)
if __name__=='__main__':stage('stage0',main)
