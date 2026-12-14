from verify import build
from inputs import OUT,TMP,SEED,cells,save
from edits import distance
import json,random,subprocess,time


def brute(mask,s,w):
    def ok(a,b):
        for i,(x,y) in enumerate(zip(a,b)):
            if x<30:
                if x!=y:
                    return False
            elif (mask>>y)&1:
                return False
            if any((u==x)!=(v==y) for u,v in zip(a[:i],b[:i])):
                return False
        return True
    valid = {}
    longest = 0
    n = len(w)
    for i in range(n):
        for j in range(i+1,n+1):
            valid[i,j] = any(ok(w[i:j],s[k:k+j-i]) for k in range(len(s)-j+i+1))
            if valid[i,j]:
                longest = max(longest,j-i)
    count = 99
    for cuts in range(1<<(n-1)):
        positions = [0]+[k for k in range(1,n) if cuts>>(k-1)&1]+[n]
        if all(valid[a,b] for a,b in zip(positions,positions[1:])):
            count = min(count,len(positions)-1)
    # Ordinary distance on the projected alphabet, with absent names collapsed.
    a = [c if c<30 else 30 for c in w]
    b = [v if (mask>>v)&1 else 30 for v in s]
    edit = min(distance(a,b[i:j]) for i in range(len(s)+1) for j in range(i,len(s)+1))
    return count,longest,edit


def checks(exe):
    rng = random.Random(SEED)
    todo,answers = [],[]
    for k in range(180):
        mask = rng.choice((3,5,9,10,12))
        s = rng.choices(range(4),k=rng.randrange(5,20))
        w = rng.choices([j for j in range(4) if mask>>j&1]+[31,112],k=rng.randrange(3,10))
        if k%3==0:
            sub = s[:4]+s[-4:]
            w = [v if mask>>v&1 else 31+v for v in sub]
        answers.append(brute(mask,s,w))
        todo.append(f"{mask} "+''.join(chr(65+k) for k in s)+' '+bytes(w).hex())
    for audit in ('0','1'):
        lines = subprocess.check_output([exe,audit,'1'],cwd=TMP,input='\n'.join(todo)+'\n',text=True)
        got = [tuple(map(int,line.split())) for line in lines.splitlines()]
        assert answers==got,[(todo[i],x,y) for i,(x,y) in enumerate(zip(answers,got)) if x!=y][:3]
    return len(todo)


if __name__=='__main__':
    exe = build('bounds')
    start = time.perf_counter()
    trials = checks(exe)
    print(trials,flush=True)
    prev = json.loads((OUT/'splice.json').read_text())['cells']
    data = {}
    timings = []
    for audit in ('0','1'):
        t = time.perf_counter()
        proc = subprocess.Popen([exe,audit,'0'],cwd=TMP,stdout=subprocess.PIPE,text=True)
        for line in proc.stdout:
            l,c,n,k,d,longest,digest,*counts = map(int,line.split())
            name = list(cells())[c].name+'-'+('EN','FI')[l]
            assert n==prev[name]['histories'] and sum(counts[25:])==n
            assert k>2
            row = dict(n=n,min_pieces=k,min_distance=d,max_piece=longest,
                       pieces=counts[:25],edits=counts[25:],check=digest)
            if audit=='0':
                data[name]=row
            else:
                assert data[name]==row
            print(audit,name,n,k,d,longest,flush=True)
        assert not proc.wait() and len(data)==24
        timings.append(time.perf_counter()-t)
        save('bounds',dict(cells=data,tiny=trials,timings=timings,seconds=time.perf_counter()-start))
