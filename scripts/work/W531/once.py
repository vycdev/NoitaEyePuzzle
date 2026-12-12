"""One authorized invocation. The start receipt is exclusive even on failure."""
import subprocess
import sys
import time
from check import HERE, OUT, TEMP, PRE, ROOT, preflight, read, write, pin, dumps, utc

if __name__ == '__main__':
    counts,_,wire,proof = preflight()
    assert proof == read(OUT/'preflight.json')['checks']
    payload = dumps(dict(wire=wire,counts=counts))
    write(OUT/'started.json',dict(utc=utc(),preflight=pin(OUT/'preflight.json'),
          plan=(ROOT/'notes/work/WORK_W531.md').read_text(),
          scripts={f:pin(HERE/f) for f in ('check.py','once.py','replay.py')}))
    start = time.monotonic()
    raw = subprocess.check_output([sys.executable,'-I','-B',str(ROOT/'scripts/work/W517/running.py')],
                                  input=payload,cwd=TEMP)
    elapsed = time.monotonic()-start
    with (OUT/'sealed.json').open('xb') as f:
        f.write(raw)
    write(OUT/'seal.json',dict(utc=utc(),started=pin(OUT/'started.json'),
          outputs=pin(OUT/'sealed.json'),wall_seconds=elapsed))
