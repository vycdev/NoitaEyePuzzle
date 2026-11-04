"""One CL211 frozen menu run after new-family power and permitted984 gate reuse."""
from m74g_1014_common import *
from m74g_1014_forms import FAMILIES
from m74g_1014_eye import sweep
from m74g_1014_cl_search import call

def main():
 clock('stage3_cl_eye_before');power=read(R/'CL_POWER1014.json');eligible={f['family']for f in power['families']if f['passed']}
 if not eligible:
  write(R/'CL_DISPOSITION1014.json',dict(status='NO_FAMILY_PASSES_POWER',eye_calls=0,null_calls=0,reason='All truth/wrong/decoy statuses and exact-key physical witnesses retained; caps are solver UNKNOWN, not family exclusions.'));return
 assert read(R/'CL_GATE_REUSE_AUDIT1014.json')['passed'];assert read(R/'CL_FREEZE_PUSHED1014.json')['pushed_before_plants']
 es=[]
 for f in FAMILIES:
  if f['id']not in eligible:continue
  m=read(G/f'CL_menu_{f["id"]}_A27.json')
  for k in ['real','D1','D2']:es+=m[k]
 write(R/'CL_ADMISSION1014.json',dict(eligible=sorted(eligible),gate_reused=984,menu_entries=len(es),menu_digest=digest(es),cap_seconds=60,second_rung=False,owner_gate_fresh_attempts=0))
 sweep('CL_EYE_A27',27,es,call,'60',1014900000)
 clock('stage3_complete')
if __name__=='__main__':main()
