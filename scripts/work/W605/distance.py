"""Driver for distance.cpp, run from root."""
import itertools, json, subprocess, time
from trial import A, books, eyes, MENU, OUT, replay, save
from errors import CLEAN, WIDE


def levenshtein(left,right):
    row = list(range(len(right)+1))
    for i,a in enumerate(left):
        step = [i+1]
        for j,b in enumerate(right):
            step.append(min(row[j]+(a!=b),row[j+1]+1,step[-1]+1))
        row = step
    return row[-1]


def batch(m, jobs):
    word,d,s,h = m
    records = [' '.join(map(str,[word[::d],s,h,len(alpha),*alpha,len(y),*y])) for alpha,y in jobs]
    raw = subprocess.check_output(['generated/work_W605/distance'],input='\n'.join(records)+'\n',text=True)
    values = list(map(int,raw.split()))
    assert len(values)==len(jobs)
    return values


def main():
    start = time.perf_counter()
    actual = eyes()[2]
    k = [[A.index(c) for c in texts[0][:97]] for lang,texts in books()]
    out = []
    for j,m in enumerate(MENU):
        controls = [replay.forward(m,s) for s in k]
        bad = [60 if m[2]==1 else 40]
        tiny = [bad+[12,4], [0,0,50],replay.forward(m,[1,0,1])]
        possible = [replay.forward(m,x) for n in range(7) for x in itertools.product(range(2),repeat=n)]
        expect = [min(levenshtein(v,y) for v in possible) for y in tiny]
        jobs = [(range(2),y) for y in tiny]+[(CLEAN,y) for y in controls+[bad+controls[0]]]
        assert batch(m,jobs)==expect+[0,0,1]
        costs = batch(m,[(alphabet,y) for alphabet in (CLEAN,WIDE) for y in actual])
        pairs = list(zip(costs[:9],costs[9:]))
        assert all(0<=b<=a for a,b in pairs)
        print(j,sum(costs[:9]),sum(costs[9:]),flush=True)
        out.append(pairs)
    subs = json.loads((OUT/'errors.json').read_text())
    for i,rows in enumerate(out):
        for j,(a,b) in enumerate(rows):
            assert a<=subs[i][j][0] and b<=subs[i][j][3]
    save('distance.json',out)
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
