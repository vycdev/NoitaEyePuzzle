"""Hash only this task's ignored generated artifacts after all workers finish."""
from kt1000_common import *

def main():
    clock('closeout_inventory_before')
    inventory=G/'GENERATED_INVENTORY1000.json';rows=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file()or p==inventory or any(k in p.relative_to(G).parts for k in ['tmp','cache']):continue
        rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    write(inventory,rows)
    write(R/'GENERATED_MANIFEST1000.json',dict(path=str(inventory.relative_to(ROOT)),sha256=sha(inventory),bytes=inventory.stat().st_size,files=len(rows),total_bytes=sum(r['bytes']for r in rows),excluded='Task-local tmp/cache only; no files outside this task generated directory searched.',source='REPRODUCE1000.md; scripts/kt1000_*.py; original pinned991/993consumer sources',seeds='Power1000100100/1000100101; namingseed+10000; census/canonicalorder deterministic',eye_data_in_inventory=False))
    row=clock('closeout_checkpoint',files=len(rows),bulk_bytes=sum(r['bytes']for r in rows),own_workers_running=0)
    write(R/'ACCOUNT1000.json',dict(start_utc=START.isoformat(),checkpoint_utc=row['utc'],awake_seconds=row['awake_seconds'],awake_cap_seconds=14400,conservative_machine_seconds=row['conservative_machine_seconds'],machine_cap_seconds=12000,workers=1,accounting='All elapsedUTC charged as machine time, including planning and idle time; no overlapping numerical workers. Mac never sleeps.',own_helpers_remaining=0,stages3and4='Not run because mandatorymatchedsourcecontrol pool is empty; not a time limit.'))
if __name__=='__main__':main()
