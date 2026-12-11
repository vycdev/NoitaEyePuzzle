"""No-double sensitivity of the primary fixed-site role-exchange orbits."""
from evaluate import *

def legal_spectra(t,plan,roles):
    loc=[i for i,x,j in plan['sites']['plant'] if j>=0]
    assert all(v-u>=2 for u,v in zip(loc,loc[1:]))
    pairs=list(zip(loc[::2],loc[1::2]))
    spectrum=Counter()
    common=[None,None]
    for bits in product([0,1],repeat=len(pairs)):
        changed=t[:]
        allowed=True
        for bit,(i,j) in zip(bits,pairs):
            if bit:
                for u,v in [(i,j),(j,i)]:
                    if t[v]==t[u-1] or (u+1<len(t) and t[v]==t[u+1]):allowed=False
                changed[i],changed[j]=t[j],t[i]
        assert allowed==all(x!=y for x,y in zip(changed,changed[1:]))
        if allowed:
            pair=tuple(counts(changed[24:],*roles))
            spectrum[pair]+=1
            if not any(bits):common[0]=pair
            if all(bits):common[1]=pair
    return spectrum,common

def calc(t,plans,roles):
    h,signs=zip(*(legal_spectra(t[i],plans[i],roles) for i in TEST))
    d=sum(p[0][0]-p[0][1] for p in signs)
    dist=convolve(h)
    den=sum(dist.values())
    rank=sum(w for (a,b),w in dist.items() if a-b>=d)
    calls=sum(prod(v[k] for k,v in zip(fr,h)) for fr in product(*h) if passes(fr))
    grouped=[]
    for group in (1,2):
        hit=n=0
        for bits in product([0,1],repeat=6//group):
            fr=[s[bits[j//group]] for j,s in enumerate(signs)]
            if None in fr:continue
            n+=1
            hit+=passes(fr)
        grouped.append([hit,n])
    return dict(denom=den,rank=rank,size=calls,group=grouped)

def main():
    start=time.monotonic()
    key=load(G/'key.json')
    earlier=load(R/'plant.json')
    out={}
    summary=defaultdict(Counter)
    for (tag,mode,profile,arm),seq in zip(key['index'],load(G/'flat.json')):
        if arm!='plant':continue
        k='.'.join([tag,mode,profile])
        rec=key['records'][tag]
        obs=earlier[k]
        stats=summary['.'.join([tag[:2],mode,profile])]
        detail={}
        for name,roles in [('law',[obs['chosen'][:3],obs['chosen'][3:]]),('oracle_law',obs['true'])]:
            old=obs[name]
            new=calc(seq,rec['plans'],roles)
            assert new['denom']<=old['denom']
            if new['denom']==old['denom']:
                assert all(old[x]==new[x] for x in old)
            else:
                assert profile=='omit'
                stats[name+'_reduced']+=1
            stats[name+'_tail_changes']+=(20*old['rank']<=old['denom'])!=(20*new['rank']<=new['denom'])
            stats[name+'_calls']+=new['size']/new['denom']/24
            if name=='law':
                for i,(hit,n) in enumerate(new['group']):stats['group'+str(i)]+=hit/n/24
            detail[name]=new
        out[k]=detail
    for k,s in sorted(summary.items()):print(k,dict(s))
    (R/'legal.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,summary=summary,rows=out),
                                     separators=(',',':'),sort_keys=True)+'\n')
if __name__=='__main__':main()
