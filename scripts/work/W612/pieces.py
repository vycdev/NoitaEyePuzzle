"""Generate disposable legal connected rows for physical-cell certificates."""
from packing import *
bulk=ROOT/'generated/work_W612/rows.txt'
if __name__=='__main__':
    t=time.monotonic()
    d=connected(list(chain(*C)))
    assert len(d)==45444
    bulk.parent.mkdir(exist_ok=True,parents=True)
    bulk.write_text(''.join(' '.join(map(str,r))+'\n' for r in d))
    print(len(d),hashlib.sha256(bulk.read_bytes()).hexdigest(),bulk.stat().st_size,time.monotonic()-t)
