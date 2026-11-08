"""Continue remaining authorized stages in the foreground; no detached work."""
from pm1196_harness import *
def main():
 from pm1196_stage3 import main as stage3
 from pm1196_stage4 import main as stage4
 from pm1196_stage5 import main as stage5
 write(R/'RUN_STATE1196.json',dict(stage='Stage3',utc=dt.datetime.now(dt.timezone.utc).isoformat(),Eye_bytes_read=False));stage3()
 write(R/'RUN_STATE1196.json',dict(stage='Stage4',utc=dt.datetime.now(dt.timezone.utc).isoformat(),Eye_bytes_read=False));stage4()
 write(R/'RUN_STATE1196.json',dict(stage='Stage5',utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_pushed=True));stage5()
 clock('final_audit_before');m=child(['scripts/pm1196_audit.py'],min(600,max(30,(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()-120)),'final_audit');assert m['reason']=='EXIT'
 from pm1196_finish import main as finish
 finish()
if __name__=='__main__':main()
