"""Independent geometry, placements, group slicing and pair matrix audit."""
from guide import OUT, load, plants, simulate, words, H, S, NAMES
import json,csv,time,re
from collections import defaultdict,Counter
from itertools import combinations
from pathlib import Path

def reader():
    m=json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        rows=list(csv.DictReader(f))
    out={}
    for name in NAMES:
        key={'E':'east','W':'west'}[name[0]]+name[1]
        rows0=[r for r in rows if r['message']==key]
        seq=[]
        for i,r in enumerate(rows0):
            a,b=m[key]['rows'][2*int(r['row_pair']):][:2]
            j=sum(x['row_pair']==r['row_pair'] for x in rows0[:i])
            u=j//2*3
            digits=[a[u],a[u+1],b[u]] if j%2==0 else [b[u+2],b[u+1],a[u+2]]
            v=int(''.join(map(str,digits)),5)
            assert v==int(r['value'])==m[key]['values'][i]
            seq.append(v)
        out[name]=seq[1:]
    return out

def layout(d,h=H,s=S):
    for k in ('S-letters','HS-letters','S-spaces','HS-spaces','split-letters','split-spaces','split-left','split-right'):
        x,y=h,s
        if 'letters' in k:
            x,y=x.replace(' ',''),y.replace(' ','')
        if k.startswith('S-'):
            x=''
        if k in ('HS-spaces','split-left'):
            x+=' '
        if k=='split-right':
            y=' '+y
        for i,n in enumerate(NAMES):
            if k.startswith('split'):
                if not i or len(y)>=len(d[n]):
                    continue
                prev=NAMES[i-1]
                end=len(d[prev])
                if end>len(x):
                    yield k,x,y,((prev,end-len(x),end),(n,1,len(y)+1)),d[prev][-len(x):]+d[n][1:1+len(y)]
            else:
                size=len(x+y)
                for end in range(size+1,len(d[n])+1):
                    yield k,x,y,((n,end-size,end),),d[n][end-size:end]

def matrix(t,p=1):
    groups=defaultdict(list)
    for i,x in enumerate(t):
        groups[x].append(i)
    return {(i,j) for g in groups.values() for z in range(p) for i,j in combinations(g[z::p],2)}

def stems(a,b):
    # Find whole words before deleting spaces, then map offsets back to the excerpt.
    out={}
    for word in ('DEFEAT','THE','DRAGON'):
        for src,part in ((H,a),(S,b)):
            if not part:
                continue
            starts=[]
            for m in re.finditer(r'\b'+word+r'(?:ING)?\b',src):
                prefix=src[:m.start()]
                if ' ' not in part:
                    prefix=prefix.replace(' ','')
                starts.append(len(prefix)+(len(a)+int(b.startswith(' ')) if src==S else 0))
            out[word+('-H' if src==H else '-S')]=starts
    ans={}
    for word in ('DEFEAT','THE','DRAGON'):
        h=out.get(word+'-H',[])
        s=out[word+'-S']
        for i,j in combinations(h+s,2):
            assert (a+b)[i:i+len(word)]==(a+b)[j:j+len(word)]==word
            ans[word+f'@{i},{j}']={(i+t,j+t) for t in range(len(word))}
    return ans

def scan(d,h=H,s=S,details=None):
    cache={}
    hits=[]
    for k,x,y,site,v in layout(d,h,s):
        obs=matrix(v)
        for p in (1,2):
            if (k,p) not in cache:
                cache[k,p]=matrix(x+y,p)
            ref=cache[k,p]
            if obs==ref:
                hits.append((k,p,site))
            if details is None:
                continue
            i,j=min(obs^ref,key=lambda ij:ij[::-1])
            assert obs=={(i,j) for i,j in combinations(range(len(v)),2) if v[i]==v[j]}
            e=stems(x,y)
            cross={(i,j) for i,j in ref if i<len(x)<=j}
            details[k,p,site]=dict(first=[i,j,(i,j) in ref],required=len(ref),found=len(obs&ref),
              extra=len(obs-ref),independent=len({j for i,j in ref}),cross=len(cross),
              cross_channels=len({v for v in {min(i for i,t in cross if t==j) for _,j in cross}}),
              cross_cells=len({j for i,j in cross}),cross_found=len(cross&obs),
              stems={name:[len(q&ref),len(q&ref&obs),len(q-ref),len((q-ref)&obs)] for name,q in e.items()})
    return hits

def main():
    t=time.monotonic()
    report=json.loads((OUT/'primary.json').read_text())
    raw=reader()
    d=load()
    assert [sorted(set(sum(raw.values(),[])))[x] for x in sum(d.values(),[])]==sum(raw.values(),[])
    for data,k,site,e,j in plants(d):
        assert ((k,2,site) in scan(data))!=e
    details={}
    assert len(scan(raw,details=details))==report['total']
    assert len(details)==len(report['log'])
    for k,p,s,c in report['log']:
        assert details[k,p,tuple(map(tuple,s))]['first']==c
    for i in range(999):
        q=simulate(d,i)
        assert all(w[0]==d[n][0] and sorted(w)==sorted(d[n]) and all(x!=y for x,y in zip(w,w[1:])) for n,w in q.items())
        assert len(scan(q))==report['nulls']['N1'][i]
        assert len(scan(raw,*words(i)))==report['nulls']['words'][i]
    seconds=time.monotonic()-t
    (OUT/'pairs.json').write_text(json.dumps(dict(seconds=seconds,rows=list(details.items())))+'\n')
    print(seconds)
    for k,p in sorted(set((k,p) for k,p,s in details)):
        a=[r for (n,m,s),r in details.items() if (k,p)==(n,m)]
        print(k,p,len(a),Counter(tuple(r['first']) for r in a),{x:a[0][x] for x in ['required','independent','cross','cross_cells','cross_channels']},'found',max(r['found'] for r in a),'cross found',max(r['cross_found'] for r in a))
        if k.startswith('split'):
            print(a[0]['stems'])
if __name__=='__main__':
    main()
