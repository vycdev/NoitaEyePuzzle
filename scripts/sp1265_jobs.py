"""At most two own single-thread numerical children, capped and reaped."""
from sp1265_common import *
import ctypes
def batch(cases, mode='solve'):
    pending = list(cases)
    live = []
    rows = []
    lib = ctypes.CDLL('/usr/lib/libproc.dylib')
    try:
        while pending or live:
            while pending and len(live) < 2:
                tag, p = pending.pop(0)
                clock('launch_' + tag)
                assert (DEADLINE - dt.datetime.now(dt.timezone.utc)).total_seconds() > p['cap'] + 900
                ip = G / 'inputs' / (tag + '.json')
                op = G / 'outputs' / (tag + '.json')
                assert not op.exists()
                write(ip, p)
                log = op.with_suffix('.log')
                fd = log.open('w')
                tick = time.monotonic()
                env = os.environ.copy()
                env['TC1245_CASE_STARTED_MONO'] = str(tick)
                child = subprocess.Popen([PY, '-B', 'scripts/sp1265_fit.py', mode, str(ip), str(op)], stdout=fd, stderr=subprocess.STDOUT, env=env)
                live.append(dict(tag=tag, p=p, ip=ip, op=op, log=log, fd=fd, tick=tick, child=child, peak=0))
                event('CHILDREN1265', dict(event='launch', tag=tag, pid=child.pid, cap=p['cap']))
            for d in live[:]:
                ch = d['child']
                elapsed = time.monotonic() - d['tick']
                rc = ch.poll()
                why = None
                if rc is None:
                    buf = ctypes.create_string_buffer(96)
                    got = lib.proc_pidinfo(ch.pid, 4, 0, buf, 96)
                    if got == 96:
                        rss = (ctypes.c_uint64 * 2).from_buffer(buf)[1]
                        d['peak'] = max(d['peak'], rss)
                        if rss > 6 * 1024 ** 3:
                            why = 'OWN_RSS_6_GIB'
                    if elapsed >= d['p']['cap']:
                        why = 'STRICT_INCLUSIVE_TIME_CAP'
                    if why:
                        ch.kill()
                        rc = ch.wait()
                if rc is None:
                    continue
                ch.wait()
                d['fd'].close()
                elapsed = time.monotonic() - d['tick']
                op = d['op']
                if why:
                    if op.exists():
                        op.rename(op.with_suffix('.late_uncredited.json'))
                    write(op, dict(status='CAPPED', reason=why, keys=[], seconds=elapsed))
                assert (rc == 0 or why) and op.exists(), (d['tag'], rc, d['log'].read_text()[-3000:])
                out = read(op)
                r = dict(tag=d['tag'], status=out['status'], keys=len(out['keys']), seconds=elapsed, input=pin(d['ip']), output=pin(op), log=pin(d['log']), peak_rss_bytes=d['peak'])
                event('CHILDREN1265', dict(event='reap', tag=d['tag'], pid=ch.pid, returncode=rc, reason=why, seconds=elapsed, peak_rss_bytes=d['peak']))
                rows.append(r)
                live.remove(d)
                print('DONE', d['tag'], out['status'], round(elapsed, 3), flush=True)
                dump('RUNNING1265', dict(rows=rows, remaining=len(pending) + len(live)))
            if live:
                time.sleep(0.25)
    finally:
        for d in live:
            ch = d['child']
            if ch.poll() is None:
                ch.kill()
            ch.wait()
            d['fd'].close()
    return {r['tag']: r for r in rows}
