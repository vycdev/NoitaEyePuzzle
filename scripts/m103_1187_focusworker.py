"""Second allowed slot assists the same smallest-state exact engine."""
from m103_1187_models import *
def main():
 clock('A3_second_slot_focus_before');write(R/'A3_SECOND_SLOT1187.json',dict(design='SOW15',reason='Smallestpublicstateinventory;firstslotretainsallroundrobinattempts,new2000concentrationpolicyremainsreportedfromitslivesnapshot',claiming='Atomiccaseclaimavoidsduplicateinput/outputjobs',workers_total=2,boundary='Original4900sA3boundary, no60squerytruncated'))
 os.environ['M103_STAGE_BOUNDARY']=str((START+dt.timedelta(seconds=4900)).timestamp())
 for i in range(8):
  for c in (True,False):
   if i==0 and not c:continue
   if dt.datetime.now(dt.timezone.utc)>START+dt.timedelta(seconds=4750):return
   out=G/f'outputs/a3case_SOW15_{int(c)}_{i}.json';seed=1187640000+100*int(c)+i
   if out.exists():continue
   subprocess.run([PY,'scripts/m103_1187_flex.py','SOW15',str(seed),str(int(c)),str(out),'60'],check=True)
 clock('A3_second_slot_focus_complete')
if __name__=='__main__':main()
