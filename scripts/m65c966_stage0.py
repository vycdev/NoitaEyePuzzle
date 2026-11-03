"""Exact allowlisted frozen-source and packet checks; no array inspection."""
from m65c966_common import *

def main():
 clock('stage0_before')
 old=ROOT/'results/marathon65_20261103'
 docs=['PINS.json','PILOT_FREEZE.json','GATE_FREEZE.json','SUPPLEMENT_PROPOSALS.json','EYE_FREEZE.json']
 rows=[]
 for n in docs:
  doc=read(old/n)
  for p,h in doc['files'].items():
   actual=sha(ROOT/p);rows.append(dict(freeze=n,path=p,expected=h,actual=actual,ok=h==actual))
 pins=read(old/'PINS.json');packet=ROOT/pins['packet_path'];actual=sha(packet)
 subprocess.run(['git','fetch','origin','main'],check=True)
 raw=subprocess.check_output(['git','show','origin/main:results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json'])
 framing=json.loads(raw)
 ok=all(r['ok']for r in rows)and actual==pins['packet_sha256']and framing['label']=='FRAMING_SOUND'
 write(R/'STAGE0.json',dict(label='CONTROLS_PASS'if ok else'FAILED_CONTROL',start_utc=START.isoformat(),rows=rows,packet_path=pins['packet_path'],packet_sha256=actual,expected_packet_sha256=pins['packet_sha256'],packet_arrays_not_inspected=True,framing_label=framing['label'],framing_sha256=hashlib.sha256(raw).hexdigest(),origin_commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),one_worker=True,slot_status=subprocess.check_output([str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True).strip()))
 assert ok,'FAILED_CONTROL: immutable source, packet or framing failure'
 clock('stage0_checkpoint',pins=len(rows),label='CONTROLS_PASS')

if __name__=='__main__':
 t=time.monotonic()
 try:main()
 finally:charge('stage0',time.monotonic()-t)
