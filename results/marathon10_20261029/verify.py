"""Independent physical scatter decoder and NumPy cross-message scorer."""
import hashlib,json,math
import numpy as np
OPEN=[24,24,24,5,9,5,20,20,20]

def c6(S):
    c=np.array([np.bincount(s[o:],minlength=83) for s,o in zip(S,OPEN)],dtype=np.int64)
    n=c.sum(axis=1);N=n.sum()
    # Independent diagonal-subtraction identity, integer cross-dot first.
    cross=sum(int(np.dot(c[i],c[j]))-int(n[i])*int(n[j])/83 for i in range(9) for j in range(i+1,9))
    return float(166*cross/N)

def mulberry(seed):
    x=seed
    while True:
        x=(x+0x6d2b79f5)&0xffffffff;z=((x^(x>>15))*(x|1))&0xffffffff
        z^=(z+(((z^(z>>7))*(z|61))&0xffffffff))&0xffffffff
        yield ((z^(z>>14))&0xffffffff)/4294967296

def independent_decode(p,i):
    k=p['key'];id=k['id'];A=k['A'];base=k['ks'][str(k['sizes'][0])];read=base['read']
    # Maintain label -> physical site. Updating scatters each label through U^-1.
    def coords(deck):return {label:site for site,label in enumerate(deck)}
    pos=coords(base['deck']);second=coords(base['deck']);last=-1;prev=0;word=0;phase=1;regime=0;counts=[0]*A;result=[]
    high=.5735053607123387
    if id=='MB':regime=int(k['schedule'][135]<high*1e6)
    def swap(P,x,y):
        a=next(a for a,s in P.items() if s==x);b=next(a for a,s in P.items() if s==y)
        P[a],P[b]=y,x
    def anchor(P):
        for site in range(8):swap(P,site,P[base['deck'][site]])
    for t,c in enumerate(p['S'][i]):
        if t==25 and id=='MP':
            for x,y in k['perturb'][i]:swap(pos,x,y)
        if t==25 and id=='TI':second=coords(k['message_decks'][i])
        P=second if id=='TI' and t%2 else pos
        if id=='HF' and t%4==0:
            bank=[]
            for a in range(A):
                pool=k['homophone'][2*a:2*a+2];z=counts[a]%2
                bank.append(pool[z] if pool[z]!=last else pool[1-z])
        elif id=='UR':
            tag=json.dumps([101000000,'urn-bank',k['trial'],phase],separators=(',',':')).encode()
            seed=int.from_bytes(hashlib.sha256(tag).digest()[:4],'little');r=mulberry(seed);fav=set(k['favorites'])
            order=sorted(range(83),key=lambda x:-math.log((int(next(r)*1000000000)+.5)/1000000000)/math.exp(.22 if x in fav else -.22))
            bank=[x for x in order if x!=last][:A]
        else:
            if last>=0 and P[last] in read:
                j=next(x for x in range(83) if x not in read);swap(P,P[last],j)
            at={site:label for label,site in P.items()};bank=[at[s] for s in read]
        a=bank.index(c);result.append(a);m=k['sizes'][0]
        if id=='MB':
            if k['schedule'][t]<((1-high) if regime else high)*250000:regime=1-regime
            m=28 if regime else 4
        elif id=='SS':m=24 if regime else 8
        elif id=='PV':m=24 if k['coin'][prev] else 8
        elif id=='WP':m=24 if word%2 else 8
        elif id=='OA':m=24 if last>=0 and last%2 else 8
        if id!='UR':
            U=k['ks'][str(m)]['actions'][a]
            if id=='RC' and counts[a]%2:U=[U.index(s) for s in range(83)]
            inverse=[U.index(s) for s in range(83)]
            # The same physical cards are scattered to their new sites.
            new={label:inverse[site] for label,site in P.items()}
            if id=='TI' and t%2:second=new
            else:pos=new
            if (id=='PR' and (t+1)%8==0) or id=='SR':anchor(pos)
        counts[a]+=1;word=0 if a==A-1 else word+1
        if id=='SS' and a==A-1:regime=1-regime
        phase=(phase*1664525+a+1013904223)&0xffffffff;last=c;prev=a
    assert result==p['pt'][i]
    return len(result)
