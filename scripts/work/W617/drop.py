from sync import descendants
from collections import Counter
import time
from marker import A, LENGTHS, MENU, books, circle, fifo, save


def main():
    start = time.perf_counter()
    rows = []
    for lang,texts in books():
        for j,m in enumerate(MENU):
            hits = Counter()
            for s,n in zip(texts,LENGTHS):
                x = [A.index(c) for c in s[:n-1]]
                y,states = circle(m,x,True)
                for t,v in enumerate(y):
                    z = y[:t]+y[t+1:]
                    raw,q = fifo(m,z,False,True)
                    assert fifo(m,raw,True)==z and raw[:t]==x[:t]
                    # Compare states after the same suffix length. The
                    # uncompensated phase difference is always one.
                    equal = q[-1]==states[-1]
                    if m[1]=='y' and len(y)-1-t>=7:
                        assert equal
                    assert len(z)%4!=len(y)%4
                    fixed,u = circle(m,y[:t]+[0]+y[t+1:])
                    lag = descendants(m[2],t%4,m[1]=='x')[1]
                    expect = not v or (lag is not None and t+lag<=len(y))
                    assert (u[-1]==states[-1])==expect
                    if v and expect:
                        assert u[t+lag-1]!=states[t+lag-1] and u[t+lag:]==states[t+lag:]
                    hits['edits'] += 1
                    hits['zero'] += int(not v)
                    hits['queue_only'] += equal
                    hits['corrected_sync'] += expect
                    hits['suffix'] += len(z)-t
                    hits['wrong'] += sum(a!=b for a,b in zip(raw[t:],x[t+1:]))
                    hits['fixed_wrong'] += sum(a!=b for a,b in zip(fixed[t+1:],x[t+1:]))
            rows.append([lang,j,hits])
    save('drops.json',rows)
    for f in 'yx':
        print(f,sum((c for _,j,c in rows if MENU[j][1]==f),Counter()))
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
