"""Audit fitted scores, thresholds, graph and flank features."""
from transfer import *
from bisect import bisect_left,bisect_right

models=['support','z','hidden','marked','generic','vowels','letters','combined']
def auc(x,y):
    v=sorted(y)
    return sum(bisect_left(v,a)+bisect_right(v,a) for a in x)/(2*len(x)*len(y))

def replay(lang):
    chk=json.loads((TMP/(lang+'Check.json')).read_text())
    weights=[]
    for line in (TMP/(lang+'Weights.txt')).read_text().splitlines():
        x=line.split()
        weights.append((float(x[0]),[(int(j),float(z)) for j,z in zip(x[1::2],x[2::2])]))
    scores=[list(map(float,line.split())) for line in (TMP/(lang+'Scores.txt')).read_text().splitlines()]
    assert len(scores)==16 and all(len(x)==11264 for x in scores)
    chart=(TMP/(lang+'.bin')).open('rb').read(28)
    def reduce(x,l):
        if x>=28 or l==2:return x
        return chart[x] if l else 0
    maps=[[30*reduce(j//30,l)+reduce(j%30,l) for j in range(900)] for l in range(3)]
    hist=[[Counter() for j in range(3)] for l in range(3)]
    got=0
    replayed=[[] for _ in scores]
    with (TMP/(lang+'.txt')).open() as f,(TMP/(lang+'LL.txt')).open() as g:
        for i,(line,other) in enumerate(zip(f,g)):
            vals=line.split()
            pairs=list(map(int,vals[250:]))
            if i<12288:
                for l in range(3):
                    hist[l][i%3].update(maps[l][j] for j in pairs)
            j,k=divmod(i,3) if i<15360 else (5120+(i-15360)//4,i%4)
            if j%128==0:
                assert chk[f'{j}_{k}']==[list(map(int,vals[:4])),pairs]
                got+=1
            if i<12288:continue
            log=list(map(float,other.split()))
            if i==12288:
                sizes=[3,4,30 if lang=='EN' else 22]
                lut=[[ [math.log((h[maps[l][j]]+.5)/(sum(h.values())+.5*sizes[l]**2)) for j in range(900)]
                        for h in hs] for l,hs in enumerate(hist)]
            assert log[0]==len(pairs)
            for m,tab in enumerate(z for row in lut for z in row):
                assert abs(math.fsum(tab[t] for t in pairs)-log[m+1])<1e-9
            a=list(map(float,vals[:250]))+log
            for b,(th,w) in enumerate(weights):
                v=sum(a[j]*y for j,y in w)
                assert v==scores[b][i-12288]
                replayed[b].append(v)
    assert got==len(chk)
    out={}
    for i,model in enumerate(models):
        low,high=replayed[2*i:2*i+2]
        cuts=[sorted(row[1+j:3072:3])[927] for j,row in enumerate([low,high])]
        assert cuts==[v[0] for v in weights[2*i:2*i+2]]
        row=[]
        for x in [low,high]:
            row.append([x[3072+j::4] for j in range(4)])
        yes=[sum(a>cuts[0] and b>cuts[1] for a,b in zip(u,v)) for u,v in zip(*row)]
        areas=[auc(t[0],t[j+1]) for j,t in enumerate(row)]
        indiv=[[sum(a>c for a in r) for r in arr] for c,arr in zip(cuts,row)]
        out[model]=dict(calls=yes,auc=areas,marginal=indiv,cut=cuts)
        print(lang,model,yes,areas,flush=True)
    return dict(models=out,featureChecks=got)

if __name__=='__main__':
    lang=sys.argv[1]
    t=time.perf_counter()
    res=replay(lang)
    res['seconds']=time.perf_counter()-t
    (OUT/('eval'+lang+'.json')).write_text(json.dumps(res)+'\n')
