"""Small batches at <=7% of one CPU on average while workers are unavailable."""
import time
import sys

wall=time.monotonic()
cpu=time.process_time()


def pace():
    # Bound running average, don't accumulate unused time as extra credit.
    global wall,cpu
    used=time.process_time()-cpu
    if used<0.015:
        return
    time.sleep(max(0,used/0.07-(time.monotonic()-wall)))
    wall=time.monotonic()
    cpu=time.process_time()


import primary as p
import source as s
import ctypes as ct
from itertools import accumulate
pace()
lib=ct.CDLL(str(s.TEMP/'fast.so'))
lib.batch.argtypes=p.lib.recount.argtypes
lib.batch.restype=None
ordinary=p.independent
check=p.checked
primary_actual=p.actual
pair=s.pair
makehead=s.head
draw=s.draw


def light(fn):
    def f(*a,**kw):
        value=fn(*a,**kw)
        pace()
        return value
    return f


def batches(packet,decks):
    parts=[]
    for j in range(0,len(decks),64):
        parts.extend(primary_actual(packet,decks[j:j+64]))
        pace()
    return parts


def rotated(packet,decks,width=32):
    # Direct physical check on the fixed decks. The remaining decks reuse
    # rotations of position lists with counting sort rather than std::sort.
    direct=ordinary(packet,decks[:2],width)
    pace()
    cols=p.traversal(packet,width)
    stops=(p.I*width)(*accumulate(map(len,cols)))
    obs=bytes(x for r in cols for x in r)
    out=[]
    for j in range(0,len(decks),128):
        chunk=decks[j:j+128]
        buf=(p.I*len(chunk))()
        lib.batch(obs,stops,width,b''.join(chunk),len(chunk),buf)
        out.extend(buf)
        pace()
    assert out[:len(direct)]==direct
    return out


if __name__=='__main__':
    assert __debug__
    p.actual=batches
    p.independent=rotated
    s.pair=light(pair)
    s.draw=light(draw)
    s.head=light(makehead)
    s.packet=light(s.packet)
    p.checked=light(check)
    p.tiny=light(p.tiny)
    import reference,gap,resolution
    tasks=dict(calibrate=p.calibrate,eyes=p.eyes,gap=gap.run,reference=reference.reference,
               evaluate=reference.evaluate,resolution=resolution.run)
    for name in sys.argv[1:]:
        tasks[name]()
        pace()
