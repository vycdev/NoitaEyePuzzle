"""Price the complete signed delay menu on controls before target scoring."""
import struct
import subprocess
import sys
import time
from fractions import Fraction
import core as c

LIMIT = 32*60


def launch(packet):
    tag,rows,bases = packet
    p = subprocess.Popen([str(c.TMP/'delay')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(b''.join(bytes(r[:51]) for r in rows)+b''.join(map(bytes,bases)))
    return p


def send(p,arm,tag,i):
    p.stdin.write(struct.pack('<iQ',arm,c.seed('delay',tag,arm,i)))
    p.stdin.flush()


def receive(p):
    a = list(map(int,p.stdout.readline().split()))
    assert len(a)==7 and a[1] in (50918,56134)
    return a


def close(p):
    p.stdin.close()
    assert p.wait()==0


def main():
    assert len((c.OUT/'delay_plants.tsv').read_text().splitlines())==3997
    start = time.monotonic()
    def elapsed():
        return time.monotonic()-start
    results = {}
    scans = 0
    timed = None
    samples = None
    for packet in list(c.batch())+[('eyes',c.W.EYES,c.BASE)]:
        tag = packet[0]
        if tag=='eyes':
            timed = [elapsed(),scans]
            samples = max([199]+[n for n in (199,499,999,1999)
                            if timed[0]+1.1*(1+n*3)*timed[0]/scans<=LIMIT])
            if sys.argv[1:]:
                # Reproduce the original numerical range without repricing.
                samples = int(sys.argv[1])
            n = samples
            stop = n+1
            print('price',timed,n,flush=True)
        else:
            n,stop = 199,2
        if elapsed()>=LIMIT:
            break
        workers = [launch(packet),launch(packet)]
        send(workers[0],3,tag,0)
        real = receive(workers[0])
        scans += 1
        obs = Fraction(*real[:2])
        arms = [dict(ge=0,draws=[]) for _ in range(3)]
        while elapsed()<LIMIT:
            jobs = []
            for j in sorted(range(3),key=lambda j:len(arms[j]['draws'])):
                i = len(arms[j]['draws'])
                if arms[j]['ge']<stop:
                    for m in range(i,min(i+2-len(jobs),n,i+stop-arms[j]['ge'])):
                        jobs.append((j,m))
            if not jobs:
                break
            for w,(arm,i) in zip(workers,jobs):
                send(w,arm,tag,i)
            for w,(arm,i) in zip(workers,jobs):
                v = receive(w)
                scans+=1
                arms[arm]['ge'] += Fraction(*v[:2])>=obs
                arms[arm]['draws'].append(v[:5])
            if tag=='eyes' and sum(len(x['draws']) for x in arms)%200==0:
                print('target draws',scans-timed[1]-1,round(elapsed(),2),flush=True)
        for w in workers:
            close(w)
        results[tag]=dict(real=real,arms=arms)
        print(tag,real,[len(a['draws']) for a in arms],[a['ge'] for a in arms],
              round(elapsed(),3),flush=True)
        c.m.dump('delay.json',dict(samples=samples,timing=timed,scans=scans,
                                    elapsed=elapsed(),results=results))


if __name__=='__main__':
    main()
