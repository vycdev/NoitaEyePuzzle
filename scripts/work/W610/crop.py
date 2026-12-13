"""Re-enumerate the crop supermask by rank bitsets and resolve open windows."""
from boundary import *
import csv,time
from collections import defaultdict

def bits(x):
    return int.from_bytes(bytes(x),'little')

def positions(y,m,l,r):
    n=len(y);end=len(m)-n+1
    # Bit 8*a denotes source start a. Keep every touched position whose
    # letter is possible or which the endpoint relaxation discards.
    cur=bits([1]*end)
    letters=[bits((u>>b)&1 for u in m) for b in range(32) if any(u>>b&1 for u in m)]
    left=[bits(t>=j for t in r[:end]) for j in range(max(r)+1)]
    right=[bits(t>=j for t in l[n-1:]) for j in range(max(l)+1)]
    groups=defaultdict(list)
    for j,c in enumerate(y):groups[c].append(j)
    for g in sorted(groups.values(),key=len,reverse=True):
        if len(g)<2 or not cur:break
        merged=0
        for z in letters:
            common=cur
            for j in g:
                free=(left[j] if j<len(left) else 0)|(right[n-1-j] if n-1-j<len(right) else 0)
                common&=(z>>(8*j))|free
            merged|=common
        cur=merged
    while cur:
        yield ((cur&-cur).bit_length()-1)//8
        cur&=cur-1

def spans(lines,a,n):
    base=0;selected=[]
    for line in lines:
        end=base+sum(len(w) for t in line for w in t)
        if base<a+n and end>a:
            selected.append((line,max(0,a-base),min(end-base,a+n-base)))
        base=end
    return selected

def deficit(y,allowed):
    seen=defaultdict(list)
    for label,choices in zip(y,allowed):seen[label].append(choices)
    return sum(len(group)-max(sum(c in t for t in group) for c in set.union(*group)) for group in seen.values())

def clipped(line,i,j,rev):
    for seq in itertools.product(*(options(t,True) for t in line)):
        words=[w for group in seq for w in group]
        if rev:words.reverse()
        offset=0;allowed=[];printed=[]
        for w in words:
            b=offset+len(w)
            if b>i and offset<j:
                part=w[max(0,i-offset):j-offset]
                allowed.extend(set(pair) for pair in zip(part,part[::-1]))
                printed.extend(part[::-1] if len(printed)%2 else part)
            offset=b
        # Separate look-up from intervals intersected with [i,j).
        text=''.join(words)
        bounds=list(itertools.accumulate([0]+list(map(len,words))))
        again=[]
        for q in range(i,j):
            k=next(k for k in range(len(words)) if bounds[k+1]>q)
            other=max(i,bounds[k])+min(j,bounds[k+1])-1-q
            again.append({text[q],text[other]})
        assert allowed==again and len(allowed)==len(printed)==j-i
        yield allowed,printed

def resolve(y,lines,a):
    pieces=spans(lines,a,len(y))
    coarse=strong=999
    tests=0
    for flags in itertools.product((False,True),repeat=len(pieces)):
        approx=[]
        for (line,i,j),flag in zip(pieces,flags):
            masks,*_=reference(line,True)
            if flag:masks.reverse()
            approx.extend([{k for k in range(32) if mask>>k&1} for mask in masks[i:j]])
        # Only the outer two endpoint supports are erased, as in Follow-up 6.
        first,l,_=pieces[0];last,_,r=pieces[-1]
        _,ls,rs=reference(first,True)
        start=max(rs[l],ls[-l-1])+1
        _,ls,rs=reference(last,True)
        stop=len(y)-1-max(ls[r-1],rs[-r])
        coarse=min(coarse,deficit(y[start:stop],approx[start:stop]))
        for candidate in itertools.product(*(clipped(*p,f) for p,f in zip(pieces,flags))):
            allowed=sum((row[0] for row in candidate),[])
            plant=sum((row[1] for row in candidate),[])
            assert len(allowed)==len(y) and deficit(plant,allowed)==0
            strong=min(strong,deficit(y,allowed))
            tests+=1
    return [len(pieces),tests,coarse,strong]

def main():
    start=time.perf_counter()
    meta=json.loads((O/'inputs.json').read_text())
    target=prior.eyes()[1]
    result=[]
    with (O/'boundary.tsv').open() as f:
        rows=[list(map(int,r)) for r in list(csv.reader(f,delimiter='\t'))[1:]]
    manifest=list(reversed(json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text())))
    for limited,h,join,order,crop,p,num,v,k,*rest in rows:
        if v or not (join and order and crop):continue
        y=target[p]
        alpha=meta[['EN','FI'][h]]['alpha']
        chart=str.maketrans(alpha,''.join(chr(65+i) for i in range(len(alpha))))
        count=0
        for r,run in enumerate(chunks(manifest[h],limited),1):
            lines=[[[w.translate(chart) for w in t] for t in line] for line in run]
            m=[];l=[];z=[]
            for line in lines:
                a,b,c=reference(line,True)
                m.extend(u|v for u,v in zip(a,reversed(a)))
                l.extend(map(max,b,reversed(c)))
                z.extend(map(max,c,reversed(b)))
            for a in positions(y,m,l,z):
                result.append([limited,h,p,r,a,*resolve(y,lines,a)])
                count+=1
        assert count==k
    with (O/'crop.tsv').open('w') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow('limited lang panel runo start lines trials coarse_min clipped_min'.split())
        w.writerows(result)
    print(result,time.perf_counter()-start)
if __name__=='__main__':main()
