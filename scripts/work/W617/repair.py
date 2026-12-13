from inventory import CLEAN,WIDE
import itertools
import time
from marker import A, MENU, TMP, books, data, fifo, save
import subprocess


def job(m,pal,row,mod=83):
    seed = [ord(c)%mod for c in m[0]]
    return ' '.join(map(str,[mod,len(row),m[1],m[2],len(pal),*sorted(pal),*seed,*row]))


def solve(jobs):
    x = subprocess.check_output([str(TMP/'repair')],text=True,input='\n'.join(jobs)+'\n')
    assert len(x.splitlines())==len(jobs)
    return [list(map(int,t.split())) for t in x.splitlines()]


def brute(m,pal,row,mod):
    parents = [t-8+int(m[2][t%4]) for t in range(len(row))]
    roots = sorted({t for t in parents if t<0})
    key = [ord(m[0][i])%mod for i in roots]
    def trial(seed):
        best = len(row)
        for src in itertools.product(pal,repeat=len(row)):
            prev = dict(zip(roots,seed))
            mismatch = 0
            for t,x in enumerate(src):
                y = (x+prev[parents[t]])%mod
                mismatch += int(y!=row[t])
                prev[t] = x if m[1]=='x' else y
            best = min(best,mismatch)
        return best
    return [trial(key),min(trial(v) for v in itertools.product(range(mod),repeat=len(roots)))]


def main():
    start = time.perf_counter()
    jobs,expect = [],[]
    for i,m in enumerate(MENU[:48]):
        p = [(i*t+t*t+1)%3 for t in range(8)]
        jobs.append(job(m,[0,2],p,3))
        expect.append(brute(m,[0,2],p,3))
    assert solve(jobs)==expect and max(b for a,b in expect)>0
    for lang,texts in books():
        for j,m in enumerate(MENU):
            x = [A.index(c) for c in texts[j%50][:135]]
            jobs.append(job(m,CLEAN,fifo(m,x,True)))
            expect.append([0,0])
    assert solve(jobs)==expect
    w = data()[2]
    for name,pal in [('clean',CLEAN),('wide',WIDE)]:
        costs = solve([job(m,pal,b) for m in MENU for b in w])
        rows = [costs[i:i+9] for i in range(0,len(costs),9)]
        assert all(rows[i][k][1]==rows[i+48][k][1] for i in range(48) for k in range(9))
        save('repair_'+name+'.json',rows)
        for f in 'yx':
            for j in (0,1):
                group = [[a[j] for a in r] for m,r in zip(MENU,rows) if m[1]==f]
                print(name,f,j,'min joint, single, printed both',
                      min(map(sum,group)),min(map(min,group)),sum(group[0]),sum(group[24]))
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
