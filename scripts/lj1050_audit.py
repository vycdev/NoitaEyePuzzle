"""Read-only duration summary and conservative local-work budget receipts."""
import sys
sys.dont_write_bytecode=True
import collections
import datetime
from lj1050_common import ROOT, OUT, START, read, sha, utc, write

def main():
    rows=read(OUT/'generated/REMOVED_TIMINGS1050.json')
    summary={}
    for phase in ('original','replay'):
        for field in ('seconds','joint_seconds'):
            values=[item['values'][field] for row in rows for item in row[phase]
                    if field in item['values']]
            summary[phase+':'+field]=dict(count=len(values),minimum=min(values),maximum=max(values))
    write(OUT/'REMOVED_TIMINGS_SUMMARY1050.json',dict(utc=utc(),fields=summary,
          source_path='results/longjob_refill_1050_20261105/generated/REMOVED_TIMINGS1050.json',
          source_sha256=sha(OUT/'generated/REMOVED_TIMINGS1050.json'),
          scope='All removed raw per-row measurements, retained by row and replay identity; ranges are durations, not summed CPU costs'))
    restart=read(OUT/'KILL_RESUME1050.json')
    controls=OUT/'generated/controls'
    replay=read(controls/'replays/RESULT.json')
    engine_total=wall_total=0
    for group in ('replays','interrupted','uninterrupted'):
        for p in (controls/group/'calls').glob('*.json'):
            r=read(p);wall_total+=r['wall_seconds'] or 0
            raw=[__import__('json').loads(x) for x in (controls/group/r['output_path']).read_text().splitlines()]
            engine_total+=raw[-1].get('seconds',0)
    now=utc();awake=(datetime.datetime.fromisoformat(now)-datetime.datetime.fromisoformat(START)).total_seconds()
    watch=OUT/'WATCH1050.json'
    blocked=sum(x['blocked_sleep_seconds'] for x in read(watch)['sessions']) if watch.exists() else 0
    # Charge all elapsed time other than recorded passive scheduler sleeps, plus
    # the full overlapping replay envelope. This includes preparation/closeout.
    conservative=awake-blocked+replay['this_controller_wall_seconds']+1200
    write(OUT/'BUDGET1050.json',dict(utc=now,start_utc=START,awake_seconds=awake,
          awake_limit_seconds=10800,machine_budget_seconds=7200,closeout_reserve_seconds=1200,
          completed_engine_duration_seconds=engine_total,completed_child_wall_seconds=wall_total,
          restart_control_elapsed_seconds=restart['total_control_wall_seconds'],
          replay_controller_elapsed_seconds=replay['this_controller_wall_seconds'],
          recorded_passive_scheduler_sleep_seconds=blocked,
          conservatively_charged_local_machine_seconds=conservative,
          charging_rule='All elapsed except recorded passive scheduler sleeps, plus full replay envelope to cover the at-most-two-child overlap and 1200 seconds charged for closeout/receipt work that can overlap watcher sleeps; restart included. Separately capped long-job work excluded.',
          under_awake_limit=awake<10800,under_machine_budget=conservative<7200,
          helpers='Only own replay controller/children signalled; watcher uses no numerical worker'))
    assert awake<10800 and conservative<7200
    print('Duration summary saved; charged local machine seconds',round(conservative,3))

if __name__=='__main__':
    main()
