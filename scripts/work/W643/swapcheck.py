from sensitivity import *

def recount(s,mask,key):
    b,c,h,y=key
    step=[[P if not z else (b+x+(0 if z==P else c*INV[z]))%P for z in range(P+1)] for x in range(P)]
    back=[[row.index(z) for z in range(P+1)] for row in step]
    counts=[]
    witnesses=[]
    for j,w in enumerate(s):
        pre=[h]
        for x in w:pre.append(step[x][pre[-1]])
        if pre[-1]==y:continue
        suffix=[y]
        for x in reversed(w):suffix.append(back[x][suffix[-1]])
        suffix.reverse()
        legal=hits=0
        for l in range(24,len(w)):
            if l in mask[j]:continue
            for r in range(l+1,len(w)):
                if r in mask[j] or w[l]==w[r]:continue
                if any(w[k]==w[src] for dst,src in ((l,r),(r,l)) for k in (dst-1,dst+1)
                       if k!=src and k<len(w)):continue
                legal+=1
                u=step[w[r]][pre[l]]
                for x in w[l+1:r]:u=step[x][u]
                hit=step[w[l]][u]==suffix[r+1]
                if c not in SQ:
                    check=w[:]
                    check[l],check[r]=w[r],w[l]
                    assert common.clean(check)
                    assert hit==(compute(check,h,b,c,P)==y)
                if hit:
                    if not hits:witnesses.append([j,l,r])
                    hits+=1
        counts.append([j,legal,hits])
    return counts,witnesses

def main():
    t=time.monotonic()
    s=common.data()
    fixed=masks()
    src=json.loads((OUT/'sensitivity.json').read_text())
    target={tuple(k):v for vs in src['solutions'].values() for k,v in vs}
    all_counts=[]
    for key in groups(s):
        counts,swaps=recount(s,fixed,key)
        assert bool(key in target)==all(x[2]>0 for x in counts)
        if key in target:assert target[key]==swaps
        if key[1] not in SQ:print(key,counts)
        all_counts.append((key,counts))
    assert len(all_counts)==61
    out=dict(seconds=time.monotonic()-t,counts=all_counts)
    print(out['seconds'])
    (OUT/'swapcheck.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
