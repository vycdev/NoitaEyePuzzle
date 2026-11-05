"""Sleep between ten-minute scheduler checks; never inspect a running job copy."""
import sys
sys.dont_write_bytecode = True
import argparse
import datetime
import time
from lj1050_common import OUT, START, read, utc, write
from lj1050_requests import observe

def main():
    p=argparse.ArgumentParser();p.add_argument('--interval',type=float,default=600)
    p.add_argument('--until-minutes',type=float,default=150);a=p.parse_args()
    assert a.interval>=600
    deadline=datetime.datetime.fromisoformat(START)+datetime.timedelta(minutes=a.until_minutes)
    path=OUT/'WATCH1050.json'
    saved=read(path) if path.exists() else dict(sessions=[])
    row=dict(start_utc=utc(),status_interval_seconds=a.interval,blocked_sleep_seconds=0,
             numerical_workers=0,own_helper_process=True,deadline_utc=deadline.isoformat())
    saved['sessions'].append(row)
    next_check=time.monotonic()
    while True:
        now=datetime.datetime.now(datetime.timezone.utc)
        if now>=deadline:
            row.update(end_utc=utc(),reason='QUEUE1009_DEADLINE')
            break
        remaining=next_check-time.monotonic()
        if remaining>0:
            duration=min(30,remaining,(deadline-now).total_seconds())
            begin=time.monotonic();time.sleep(duration)
            row['blocked_sleep_seconds']+=time.monotonic()-begin
            continue
        slot=observe('ten_minute_watch')
        row['latest_status']=slot;row['latest_check_utc']=utc()
        write(path,saved)
        print(slot,flush=True)
        if 'long job: tt1015_remainder_1050 ' in slot and any(' '+s+',' in slot for s in ('finished','failed','expired','stopped')):
            row.update(end_utc=utc(),reason='1015_TERMINAL_READY_TO_COLLECT')
            break
        next_check=time.monotonic()+a.interval
    write(path,saved)
    print(row['reason'],flush=True)

if __name__=='__main__':
    main()
