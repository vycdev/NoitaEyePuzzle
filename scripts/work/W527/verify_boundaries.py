"""Look up suffixes in reverse by distances and extend left via equality matrices."""
from verify_anywhere import *

def scan():
    panels=rebuild()
    idx=defaultdict(list)
    for k,b in panels.items():
        for end in range(25,len(b)+1):
            idx[distances(b[end-25:end][::-1])].append((k,end))
    res={key:Counter() for key in ['any','words']}
    for row in book():
        seq=[x for u,v in row for x in ([u,'#'+v] if v else [u])]
        for e in range(25,len(seq)+1):
            for label,j in idx.get(distances(seq[e-25:e][::-1]),[]):
                for n in range(25,min(j,e)+1):
                    t=seq[e-n:e]
                    if matrix(t)!=matrix(panels[label][j-n:j]):break
                    cuts=[]
                    for k in range(1,n):
                        a=b=0
                        novel=False
                        for q in range(k,n):
                            if t[q] not in t[:k]:continue
                            if not t[q].startswith('#'):
                                a+=1
                                continue
                            b+=1
                            if q>k and t[q-1] in t[:k]:
                                novel|=not any(t[i:i+2]==t[q-1:q+1] for i in range(k-1))
                        cuts.append((a+b,novel and min(a,b)>=2,novel))
                    for key,c in res.items():
                        if key=='words' and (t[0].startswith('#') or (e<len(seq) and seq[e].startswith('#'))):continue
                        c['pairs']+=1
                        c['longest']=max(c['longest'],n)
                        c['splits']+=n-1
                        for name,sub in [('free',cuts),('registered',[cuts[2*n//3-1]])]:
                            c[name+'_max']=max(c[name+'_max'],max(v[0] for v in sub))
                            c[name+'_qualifies']+=any(v[1] for v in sub)
                            c[name+'_novel']+=any(v[2] for v in sub)
    return res

if __name__=='__main__':
    t=time.monotonic()
    res=scan()
    expected=json.loads((out/'boundaries.json').read_text())
    for k,c in res.items():assert dict(c)==expected[k]
    res['seconds']=time.monotonic()-t
    print(res)
    (out/'verify_boundaries.json').write_text(json.dumps(res,indent=2)+'\n')
