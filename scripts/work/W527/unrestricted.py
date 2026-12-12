"""Any nonempty literal stem followed by zero or one nonempty literal suffix."""
from main import *
from optional import books
from verify_optional import layouts

def shapes(s):
    for widths in layouts(len(s)):
        marks=''.join('ST'[:w] for w in widths)
        if len(set(zip(s,marks)))>len(set(s)):continue
        if not forecasts([(-x-1 if role=='T' else x+1) for x,role in zip(s,marks)]):continue
        k=0
        groups=[]
        for w in widths:
            groups.append(tuple(s[k:k+w]))
            k+=w
        yield groups

def possible(words,groups):
    # Small domains first. Every choice assigns all signs of one word.
    dom=[]
    for group,w in zip(groups,words):
        opts=[(w,)] if len(group)==1 else [(w[:j],'/'+w[j:]) for j in range(1,len(w))]
        dom.append((group,opts))
    dom.sort(key=lambda t:len(t[1]))
    def walk(i,bound,rev):
        if i==len(dom):return True
        keys,opts=dom[i]
        for choice in opts:
            if all(bound.get(k,v)==v and rev.get(v,k)==k for k,v in zip(keys,choice)):
                if walk(i+1,{**bound,**dict(zip(keys,choice))},{**rev,**dict(zip(choice,keys))}):return True
        return False
    return walk(0,{},{})

def plant(groups):
    words=[''.join(chr(65+x) for x in group) for group in groups]
    assert possible(words,groups)
    repeated=next(k for k in set(sum(groups,())) if sum(groups,()).count(k)>1)
    j=next(i for i,g in enumerate(groups) if repeated in g)
    z=groups[j].index(repeated)
    words[j]=words[j][:z]+'Z'+words[j][z+1:]
    assert not possible(words,groups)

def screen_book(shapes,rows):
    flat=[]
    offsets=[]
    for r,row in enumerate(rows,1):
        offsets.extend((r,w) for w in range(len(row)))
        offsets.extend([None]*28)
        flat+=row+['']*28
    def bits(items):
        return int(''.join('1' if x else '0' for x in items)[::-1],2)
    real=bits(flat)
    long=bits(len(w)>1 for w in flat)
    same={(j,d):bits(a and b and a[j]==b[j] for a,b in zip(flat,flat[d:]))
          for j in [0,-1] for d in range(1,28)}
    z=Counter()
    survivors=[]
    for groups in shapes:
        n=len(groups)
        starts=real & (real>>(n-1))
        z['in_bounds']+=bin(starts).count('1')
        seen={}
        for i,g in enumerate(groups):
            if len(g)==2:starts&=long>>i
            for pos,x in enumerate(g):
                j=seen.setdefault(x,i)
                if i>j:starts &= same[-pos,i-j]>>j
        z['edges']+=bin(starts).count('1')
        while starts:
            i=(starts&-starts).bit_length()-1
            starts^=1<<i
            ok=possible(flat[i:i+n],groups)
            z['exact']+=ok
            survivors.append([*offsets[i],''.join(str(len(g)) for g in groups),ok])
    return dict(counts=z,edge_pass=survivors)

if __name__=='__main__':
    start=time.monotonic()
    sig=screen.inputs()[1][2]['core_signature']
    menu=list(shapes(sig))
    for g in menu:plant(g)
    d=dict(layouts=len(menu),lengths=Counter(map(len,menu)))
    for i,name in enumerate(['plain','join']):
        d[name]=screen_book(menu,books(i))
    d['seconds']=time.monotonic()-start
    print(d['layouts'],d['lengths'],d['plain']['counts'],d['join']['counts'],d['seconds'])
    (out/'unrestricted.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
