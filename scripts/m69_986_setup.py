from m69_986_common import *
def main():
 clock('stage0_before')
 paths=['scripts/alph969_common.py','scripts/alph969_source.py','scripts/alph969_gate_source.py','scripts/alph969_null_kernel.cpp','scripts/alph969_null_detect.cpp','scripts/alph971_nulls.py','scripts/alph971_null959.py','scripts/alph971_nullcheck.py','scripts/efrt959_frame.py','scripts/efrt959_nulls.py','scripts/m67_974_geometry_check.py','scripts/m67_974_models.py','scripts/c1k1_eye_common933.py','scripts/c1k1_eye_frame933.py','results/leading_free_naming_981_20261103/ENGINE_SPEC981.md','scripts/lfn981_model.py','scripts/a27_speed946_reference.py','scripts/a27_speed946_engine.cpp','results/engine_redteam_20261102/SPEC.md','scripts/engrt949_model.py','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json']
 expected=read(ROOT/'results/alphabet2_969_20261103/GATE_FREEZE_T1_A26.json')['files'];e981=read(ROOT/'results/leading_free_naming_981_20261103/PINS.json')['files'];rows=[]
 for p in paths:
  h=sha(ROOT/p);committed=hashlib.sha256(subprocess.check_output(['git','show','HEAD:'+p])).hexdigest();assert h==committed,('PIN_MISMATCH',p)
  e=expected.get(p,e981.get(p,{}).get('sha256',h));assert e==h,('PIN_MISMATCH',p)
  rows.append(dict(path=p,sha256=h,committed_sha256=committed,prior_freeze_sha256=e))
 fr=read(ROOT/paths[-1]);assert fr['label']=='FRAMING_SOUND'and all(fr['checks'].values());assert fr['packet_sha256']=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 write(R/'PINS.json',dict(label='PASS',rows=rows,packet_sha256=fr['packet_sha256'],packet_read_or_hashed=False,slot='joint_long_964_20261103 running; read-only status, no job paths opened',workers=1,discovery='A filename-only discovery accidentally included the results root. No content outside exact task-related files was read; subsequent discovery is git-index metadata or named directories only.',owned=['scripts/m69_986_*','results/marathon69_986_20261103/','notes/MARATHON69_20261103.md','notes/pending/step986_IDEAS_ROWS.md']))
 write(R/'START.json',dict(start_utc=START.isoformat(),awake_limit_seconds=14400,machine_limit_seconds=12000,new_eye_cutoff_seconds=12000,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),stalls=[]))
 clock('stage0_checkpoint',pins=len(rows),packet_access=False)
if __name__=='__main__':stage('stage0',main)
