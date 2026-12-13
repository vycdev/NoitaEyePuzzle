from score import *
from array import array


if __name__=='__main__':
    start=time.process_time()
    books,_,replay=sources()
    data=bytearray(array('i',costs(replay)).tobytes())
    for c in generate(books,'development',False):
        for row in c['plain']:data.extend(row)
    for a,b in KEYS:
        for t in range(1,136):data.extend(audit.chart(a,b,t%41))
    lines=subprocess.check_output([BULK/'age'],input=data).decode().splitlines()
    robust=read(OUT/'robust.json')['results']
    gaps=[int(x)/1e6 for x in lines[:-1]]
    print(gaps)
    assert len(gaps)==4 and all(0<=r['strong']-d<0.003 and d>0.01 for r,d in zip(robust,gaps))
    write(OUT/'age.json',dict(cpu=time.process_time()-start,native=float(lines[-1]),gaps=gaps))
