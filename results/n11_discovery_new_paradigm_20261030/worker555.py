"""One packet, one solver, input-only; whole-process caps are enforced outside."""
import json,os,resource,sys,time
import common555 as c
c.install();c.history()

def main():
    try:os.nice(5)
    except PermissionError:pass
    mode,tag,stem,cap=sys.argv[1:];tag=int(tag);cap=float(cap)
    packet=json.loads((c.ROOT/f'generated/solver/packet{tag}.input.json').read_text())
    if mode=='P1':from enumerate555 import propose
    elif mode=='P2':from sat555 import propose
    elif mode=='517':from encoder517 import propose
    else:raise ValueError(mode)
    before=time.monotonic();out=propose(packet,stem,cap,555100000+tag%100000)
    out['worker_seconds']=time.monotonic()-before
    out['peak_memory_bytes']=max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    c.save(f'generated/solver/{stem}.output.json',out)
    print(json.dumps(dict(mode=mode,tag=tag,complete=out['complete'],classes=len(out['classes']),seconds=out['worker_seconds'],peak_memory_bytes=out['peak_memory_bytes'])),flush=True)

if __name__=='__main__':main()
