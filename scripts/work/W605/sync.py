"""Natural-language and actual-wire state synchronization, without text recovery."""
from trial import A, MENU, books, eyes, save, replay
import subprocess, time


def eye_times(m,y):
    # For each suffix, find least prefix making the state map constant.
    w,d,s,h = m
    n = len(w)
    f = [list(range(n)) for _ in range(len(y)+1)]
    times = []
    table = replay.transitions(m)
    for start in range(len(y)-1,-1,-1):
        possible = set(range(n))
        first = None
        for t in range(start,len(y)):
            possible = {table[t%83][i][y[t]][1] for i in possible}
            if len(possible)==1:
                first = t-start+1
                break
        # Compose through each end in reverse order, keeping maps by end.
        step = []
        for i,k in enumerate(w[::d]):
            v = y[start] if h=='y' else (y[start]-start-s*(ord(k)-64))%83
            step.append((i+1+v)%n)
        alt = None
        for end in range(len(y),start,-1):
            f[end] = [f[end][j] for j in step]
            if len(set(f[end]))==1:
                alt = end-start
        assert first==alt
        times.append(first)
    return times[::-1]


def main():
    start = time.perf_counter()
    data = {}
    for lang,texts in books():
        encoded = [''.join(chr(65+A.index(c)) for c in s) for s in texts]
        for j,(word,d,s,h) in enumerate(MENU):
            if h=='y':
                continue
            raw = subprocess.check_output(['generated/work_W605/sync'],
                    input='\n'.join([word[::d],str(s)]+encoded)+'\n',text=True)
            rows = [list(map(int,r.split())) for r in raw.splitlines()]
            assert len(rows)==50 and all(sum(row[1:])==len(t)-134 for row,t in zip(rows,texts))
            hist = list(map(sum,zip(*(r[1:] for r in rows))))
            length,b,index = min((next(i for i,c in enumerate(row[1:]) if c),b,row[0])
                                 for b,row in enumerate(rows))
            src = [A.index(c) for c in texts[b][index:index+length]]
            wire = replay.forward(MENU[j],src)
            assert eye_times(MENU[j],wire)[0]==length
            print(lang,j,sum(hist),[sum(hist[:t+1]) for t in (24,97,135)],length,b+1,index,flush=True)
            data[lang+str(j)] = [hist,length,b+1,index]
    packet = eyes()[2]
    actual = [[eye_times(m,y) for y in packet] for m in MENU]
    for j,rows in enumerate(actual):
        print(j,[z[0] for z in rows],sum(t is not None for z in rows for t in z))
    data['eyes'] = actual
    save('sync.json',data)
    print(time.perf_counter()-start)


if __name__=='__main__':
    main()
