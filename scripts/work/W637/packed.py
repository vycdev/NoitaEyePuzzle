"""Word-internal tilings using W621 masks. Lowercase marks a word initial."""
from screen import sources,base,OUT,rng,info
import itertools as it,json,time
from collections import Counter,defaultdict
import tile

def tagged(words,mode):
    return [[w[0].lower()+w[1:] if mode else w for w in group] for group in words]

def stem(s,words,k):
    lo=sum(map(len,words[:k]))
    path=[];i=0
    for v,h in s:
        if lo<=i<lo+4:path.append((v,h))
        i+=len(v)
    return path if sum(len(v) for v,h in path)==4 else None

def join(words,a,b):
    count=Counter()
    panels=defaultdict(int);signs=defaultdict(int);types=defaultdict(int);exact=defaultdict(int)
    # Chunk into 4096-row blocks so Python integer updates stay small.
    for lo in range(0,len(b),4096):
      section=b[lo:lo+4096]
      panels.clear();signs.clear();types.clear();exact.clear()
      for i,(q,k,t,y) in enumerate(section):
        bit=1<<i
        panels[q]|=bit
        for c,v in set(zip(t,y)):
            signs[v]|=bit
            types[c]|=bit
            exact[c,v]|=bit
      for p,j,s,x in a:
        f=tile.free(s,words[0],2)
        mask=((1<<len(section))-1)^panels[p]
        count['pairs']+=bin(mask).count('1')
        for c,v in zip(s,x):
            mask&=~(signs[v]|types[c])|exact[c,v]
            if not mask:break
        while mask:
            bit=mask&-mask;mask^=bit
            q,k,t,y=section[bit.bit_length()-1]
            same=base.code(s+t)==base.code(x+y)
            assert same==(base.conflict(s+t,x+y)[0]==len(x+y))
            assert same
            if same:
                count['joint']+=1
                g=tile.free(t,words[1],0)
                hit=info((s,f),(t,g))['qualifies']
                count['qualified']+=hit
                pref=stem(s,words[0],2)
                count['stem']+=bool(hit and pref and pref==stem(t,words[1],0))
    return count

def run():
    start=time.monotonic()
    tile.brute()
    x=base.eyes();out=[]
    for mode in range(2):
        words=tagged(sources()[1],mode)
        for i in range(1,25):tile.plant(words,i+mode*24)
        stats=[];live=[]
        for w in words:
            freq,v,seen=tile.solve(w,x)
            live.append(v)
            bylen=Counter(len(s) for p,j,s,r in v)
            stats.append(dict(total=sum(freq.values()),lengths=freq,live=len(v),bylen=bylen,
                              offsets=sum(n*sum(len(r)+1-k for r in x) for k,n in freq.items())))
            print(mode,stats[-1],flush=True)
        a,b=[tile.sizes(tile.choices(w)) for w in words]
        menu=sum(n*r*sum((len(x[p])+1-i)*(len(x[q])+1-j)
                  for p,q in it.permutations(range(9),2))
                  for i,n in a.items() for j,r in b.items())
        counts=join(words,*live)
        print(menu,counts,flush=True)
        out.append(dict(local=stats,joint=counts,menu=menu))
    receipt=dict(modes=out,seconds=time.monotonic()-start)
    (OUT/'packed.json').write_text(json.dumps(receipt,indent=1)+'\n')
if __name__=='__main__':run()
