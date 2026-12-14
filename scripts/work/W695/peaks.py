"""Replay both ends of all peak intervals by forward physical exchanges."""
import json
import time
from rewind import OUT, P, G, SIZES, sc, ph, save, sha


def run():
    t=time.perf_counter()
    period=json.loads((OUT/'period.json').read_text())
    cells=period['cell_and_joint']
    results=[]
    for i,(_,_,peak,terminal) in enumerate(cells):
        checks=[]
        for j in ([i] if i<16 else range(16)):
            count=0
            stride=82+j//8
            inv=bool(j//4%2)
            size=SIZES[j%4]
            x=terminal
            recent=[]
            seen=set()
            for k in range(1,10001):
                x=x*pow(G,-stride,P)%P
                tape,end=ph.swap_tape(x,stride)
                assert end==(terminal if k==1 else last)
                last=x
                q=ph.apply(reversed(tape) if inv else tape)
                site=q[0]
                if not recent:
                    if not site:
                        break
                elif recent[0]==site:
                    break
                recent.append(site)
                if site:
                    seen.add(site)
                if len(seen)>size:
                    break
                if len(seen)==size:
                    if not count:
                        low=k
                    high=k
                    count+=1
            else:
                raise RuntimeError('unresolved peak')
            witnesses=[]
            if count:
                assert count==high-low+1
                for d in sorted({low-1,low,high,high+1}):
                    seed=terminal*pow(G,-stride*d,P)%P
                    end,kept,bank,tops=ph.forward(seed,stride,inv,size,d)
                    works=kept[-1:]==[d] and len(kept)==size
                    assert works==(low<=d<=high)
                    if works:
                        assert end==terminal
                        assert ph.deal(end)['D']==sc.fy(terminal)[0]
                        witnesses.append([d,seed,sha(b''.join(bank))])
            checks.append([j,count,k,witnesses])
        value=sum(int(row[1]>0) if i==17 else row[1] for row in checks)
        assert peak==value
        results.append([i,terminal,value,checks])
    save('peaks',dict(seconds=time.perf_counter()-t,checks=results))
    print('peaks',time.perf_counter()-t,'last two',results[-2][0:3],results[-1][0:3])


if __name__=='__main__':
    run()
