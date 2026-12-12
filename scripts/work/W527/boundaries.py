"""Equality index from length 25 up to each panel edge, every possible training length."""
from main import *

def scan():
    bodies,_=screen.inputs()
    index=defaultdict(list)
    for k,b in bodies.items():
        for i in range(len(b)-24):
            index[pattern(b[i:i+25])].append((k,i))
    ids={}
    res={key:Counter() for key in ['any','words']}
    for row in source():
        seq=[x for u,v in row for x in ([ids.setdefault(u,len(ids)+1),v] if v else [ids.setdefault(u,len(ids)+1)])]
        for i in range(len(seq)-24):
            for label,j in index.get(pattern(seq[i:i+25]),[]):
                b=bodies[label]
                for n in range(25,min(len(seq)-i,len(b)-j)+1):
                    t=seq[i:i+n]
                    if pattern(t)!=pattern(b[j:j+n]):break
                    cuts=[]
                    for cut in range(1,n):
                        seen=set(t[:cut])
                        bound={p for p in range(cut,n) if t[p] in seen}
                        tags={p for p in bound if t[p]<0}
                        old=set(zip(t[:cut-1],t[1:cut]))
                        novel=any(p-1 in bound and (t[p-1],t[p]) not in old for p in tags)
                        ok=len(tags)>=2 and len(bound-tags)>=2 and novel
                        cuts.append((len(bound),ok,novel))
                    for key,c in res.items():
                        if key=='words' and (t[0]<0 or (i+n<len(seq) and seq[i+n]<0)):continue
                        c['pairs']+=1
                        c['longest']=max(c['longest'],n)
                        c['splits']+=len(cuts)
                        for name,sub in [('free',cuts),('registered',[cuts[2*n//3-1]])]:
                            c[name+'_max']=max(c[name+'_max'],max(v[0] for v in sub))
                            c[name+'_qualifies']+=any(v[1] for v in sub)
                            c[name+'_novel']+=any(v[2] for v in sub)
    return res

if __name__=='__main__':
    t=time.monotonic()
    res=scan()
    res['seconds']=time.monotonic()-t
    print(res)
    (out/'boundaries.json').write_text(json.dumps(res,indent=2)+'\n')
