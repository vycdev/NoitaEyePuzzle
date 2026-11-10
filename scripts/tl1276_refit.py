"""Unscored refit of one pinned synthetic case in new owned storage.

Usage: python -B scripts/tl1276_refit.py pilot26_plant0_EN
Public 1266 corpus bodies must be available at their catalogued pinned paths.
No retained answer file is read, no scientific receipt is overwritten, and
the original600/3600s budget is unchanged. This starts a new <=4h replay window.
"""
import tl1276_common as C
from tl1276_common import *

def main():
    tag=sys.argv[1]
    assert len(sys.argv)==2
    case=next(c for c in read(R/'INPUTS.json')['cases'] if c['tag']==tag)
    for row in read(R/'FREEZE.json')['code']:assert pin(ROOT/row['path'])==row
    # Rebuild missing ignored source copies from the pinned Git objects.
    for row in read(R/'PINS.json')['files']:
        dest=ROOT/row['snapshot']['path']
        if not dest.exists():dest.write_bytes(blob(row['source'],row['commit']))
        assert pin(dest)==row['snapshot']
    h=setup_modules(1)
    p,unused=h.plant(case['language'],case['seed'],case['k'],600,'T',case['role'])
    serialized=(json.dumps(p,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()
    assert hashlib.sha256(serialized).hexdigest()==case['original_input']['sha256']
    p['cap']=600 if case['group']=='qualification' else 3600
    stamp=dt.datetime.now(dt.timezone.utc).strftime('%Y%m%dT%H%M%S_%f')
    replay_tag='refit_'+tag+'_'+stamp;storage=G/'replay'/replay_tag
    storage.mkdir(parents=True,exist_ok=False);ip=storage/'input.json';write(ip,p)
    # Redirect the foreground controller's metadata; child solver bytes stay pinned.
    C.R=storage/'receipts';C.R.mkdir();C.START=utc()
    import tl1276_run as runner
    state=runner.start_child(dict(case,tag=replay_tag,input=pin(ip)))
    try:
        while state['child'].poll() is None:
            elapsed=time.monotonic()-state['tick']
            if state['points'] and elapsed>=state['points'][0]:
                state['states'].append(runner.snapshot(replay_tag,state['points'].pop(0),state['op']))
            if state['log'].stat().st_size>1024**2:state['reason']='LOG_1_MIB_LIMIT';break
            if elapsed>=state['cap']:state['reason']='STRICT_INCLUSIVE_CAP';break
            time.sleep(.25)
        row=runner.reap(state)
    finally:
        if state['child'].poll() is None:state['child'].kill();state['child'].wait()
    write(storage/'REFIT.json',dict(utc=utc(),unscored_already_graded_practice_input=True,
          original=case,row=row,no_fresh_validation_credit=True,original_seals_unchanged=True))
    print('UNSCORED REFIT',storage,row['status'],flush=True)

if __name__=='__main__':main()
