"""Finite equality screen. Run from repository root with python3 -B."""
import hashlib, json, random, re, sys, time, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0,'scripts/work/W516')
import screen
out=Path('results/work/W527')
ends='SSA SSÄ STA STÄ LLA LLÄ LTA LTÄ LLE NA NÄ N'.split()

def segment(w):
    for i,e in enumerate(ends,1):
        if len(w)>=len(e)+3 and w.endswith(e):
            return w[:-len(e)], -i
    return w,0

def source():
    runs=[]
    for line in unicodedata.normalize('NFC',screen.K.read_text()).upper().splitlines()[94:23194]:
        if re.fullmatch(r'\s*\w+ RUNO\s*',line):
            runs.append([])
        else:
            for w in re.findall(r'[^\W\d_]+',line):
                assert w.isalpha()
                runs[-1].append(segment(w))
    assert len(runs)==50
    return runs

def rand(arm,c):
    return random.Random(int.from_bytes(hashlib.sha256(f'W527|{arm}|{c}'.encode()).digest(),'big'))

def draw(R,arm,c):
    rng=rand(arm,c)
    for row in R:
        if arm=='word':
            row=row.copy()
            rng.shuffle(row)
        elif arm=='suffix':
            tags=[v for u,v in row if v]
            rng.shuffle(tags)
            it=iter(tags)
            row=[(u,next(it) if v else v) for u,v in row]
        yield row

def pattern(x):
    seen={}
    return tuple(seen.setdefault(a,len(seen)) for a in x)

def forecasts(t):
    k=len(t)*2//3
    known=set(t[:k])
    old=set(zip(t[:k-1],t[1:k]))
    pred=[i for i in range(k,len(t)) if t[i] in known]
    n=sum(t[i]<0 for i in pred)
    pairs=[i for i in pred if i+1 in pred and t[i+1]<0 and (t[i],t[i+1]) not in old]
    return len(pred) if min(n,len(pred)-n)>=2 and pairs else 0

def search(R,menu):
    trials=Counter()
    exact=Counter()
    hist=Counter()
    matches=[]
    for r,row in enumerate(R,1):
        x=[]
        starts=[]
        for a,b in row:
            starts.append(len(x))
            x.append(a)
            if b:x.append(b)
        for sig,legs in menu.items():
            n=len(sig)
            i,j=max((i-sig.index(z),i) for i,z in enumerate(sig))
            p=j-i
            lim=len(x)-n
            x.append(0)
            count=0
            for w,s in enumerate(starts):
                if s>lim:break
                if x[s+n]<0:continue
                count+=1
                if x[s+p]!=x[s+j]:continue
                t=x[s:s+n]
                if pattern(t)!=sig:continue
                exact[legs[0]]+=len(legs)
                f=forecasts(t)
                hist[f]+=len(legs)
                matches.append([r,w,legs,f])
            x.pop()
            trials[legs[0]]+=count*len(legs)
    return dict(score=[max(hist,default=0),sum(hist.values())-hist[0]],windows=sum(trials.values()),
                exact=sum(exact.values()),counts=dict(trials),matches=matches)

def main():
    start=time.monotonic()
    runs=source()
    stems=Counter(a for row in runs for a,b in row)
    suffix=Counter(-b for row in runs for a,b in row if b)
    R=[[(i[a],b) for a,b in row] for i in [dict(zip(stems,range(1,len(stems)+1)))] for row in runs]
    bodies,A=screen.inputs()
    menu=defaultdict(list)
    for a in A:
        for side in range(2):
            menu[tuple(a['core_signature'])].append(a['id']+'ab'[side])
    pos=[(1,-1),(2,-2),(3,0),(4,0),(5,0),(6,0),(1,-2),(2,-1)]
    t=[v for u in pos for v in u if v]
    test={pattern(t):['test']}
    assert search([pos],test)['score']==[4,1]
    assert search([pos],{pattern(t[:-1]+[99]):['test']})['exact']==0
    data=dict(words=sum(stems.values()),stems=len(stems),tags=suffix,
              tokens=sum(stems.values())+sum(suffix.values()),run_inventory=[len(set(v for pair in row for v in pair if v)) for row in R],
              pins={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
                    [screen.K,screen.ATLAS,screen.E/'messages.json',screen.E/'trigrams.csv',Path('scripts/corpus.py'),Path(screen.__file__)]},
              signatures=len(menu),observed=search(R,menu),plant=[4,1],broken=[0,0])
    print(data['observed'],flush=True)
    for arm in ['suffix','word']:
        rows=[]
        for c in range(199):
            d=search(draw(R,arm,c),menu)
            rows.append([d['windows'],d['exact'],*d['score']])
        data[arm]=rows
        data[arm+'_tail']=(1+sum(x[2:]>=data['observed']['score'] for x in rows))/200
        print(arm,data[arm+'_tail'],time.monotonic()-start,flush=True)
    data['seconds']=time.monotonic()-start
    (out/'main.json').write_text(json.dumps(data,indent=1)+'\n')
if __name__=='__main__':main()
