"""Separate forward puzzle replay: no production emit/advance/encode calls."""
from m95_1137_models import *
def literal(model,key,text,n=83,A=27,switch=49):
    k,u,v=key;M=n-1;units=[j for j in range(1,M) if math.gcd(j,M)==1];m=units[k%len(units)];ans=[]
    for body,word in enumerate(text):
        p=n-1;prev=prev2=-1;carry=0;voices=[0,0];selected=0;direction=1;order=list(range(A));g1=g2=0;run=0;align=0;row=[]
        for t,a in enumerate(word):
            if model in ROUND2:
                if model in ['PAIR_INVOLUTION','EUCLID_READER','DIGRAPH_WEAVE']:
                    W=list(range(M))
                    if model=='PAIR_INVOLUTION':W.sort(key=lambda x:(((x+1)**2+(prev+1)*(x+1)+(prev2+1)*(x%3)+k)%n,x))
                    elif model=='EUCLID_READER':
                        pool=W;W=[];at=(prev2+1)%M;skip=2+(prev+1+k)%max(1,M-1)
                        while pool:at=(at+skip-1)%len(pool);W.append(pool.pop(at))
                    else:
                        width=2+(prev+1)%max(1,min(11,M-1));W.sort(key=lambda x:(x%width,x//width));at=(prev2+1+k)%M;W=W[at:]+W[:at]
                    r=W[(m*a)%M]
                elif model=='CONTEXT_SLOPE':r=(units[((prev+1+k)%4)%len(units)]*a+(prev+1)*(prev2+2))%M
                elif model=='COCHAIN_POLY':r=(m*a+(prev+1)**2+k*(prev+1))%M
                elif model=='COCHAIN_TRIANGLE':r=(m*a+(prev+1)*(prev+2)//2+k*((prev+1)%3))%M
                elif model=='LAG_DIFFERENCE':r=(m*(a+prev-prev2))%M
                else:r=(m*a+(prev+1)*(1+min(4,run)))%M
                raw=(p+r+1)%n;site=(chart(body,k,n)[raw]+align)%n if t>=switch else raw
            else:
                if model=='CT_CHORD':h=g1*(g1+1)//2+g1*g2+k*t
                elif model=='CT_CARRY':h=carry
                elif model=='CT_RUNSTACK':h=(g1-g2)**2+(g1+1)*(1 if g1>g2 else -1)+k*t
                elif model in ['VOICE_LATCH','VOICE_SERVICE','ALT_VOICES','WORD_VOICE']:h=voices[selected]
                elif model=='TRIGRAM_COMPASS':h=(prev+1)*(prev2+1)+(prev-prev2)**2+t
                elif model in ['WALK_REFRACT','WALK_REVERSAL']:h=carry
                elif model=='DELETED_CLOCK':h=t
                elif model=='DELETED_TRIANGLE':h=t*(t+1)//2
                elif model=='PAIR_POLY':h=(prev+1)**2+k*(prev+1)
                elif model=='PAIR_TRIANGLE':h=(prev+1)*(prev+2)//2+k*((prev+1)%3)
                elif model=='TWO_STEP':h=prev+1+k*(prev2+1)**2
                else:h=(prev+1)*(prev+2)
                aa=order.index(a) if model=='RANK_RECENCY' else a
                rank=(m*aa+h)%M;C=chart(body,k,n) if t>=switch else range(n)
                site=next(z for j,z in enumerate(x for x in C if x!=p) if j==rank);raw=site
            glyph=(u*site+v)%n;row.append(glyph)
            if model=='CT_CARRY':carry=(carry+glyph+1)%M
            elif model in ['VOICE_LATCH','VOICE_SERVICE','ALT_VOICES','WORD_VOICE']:
                voices[selected]=(voices[selected]+1+(a+1)**2+prev+1)%M
                if model=='VOICE_LATCH':selected^=int(a==A-1)
                elif model=='VOICE_SERVICE':selected=(int(a in [0,4,8,14,20])+int(a!=prev))%2
                elif model=='ALT_VOICES':selected^=1
                else:selected^=int(a==A-1 or prev==A-1)
            elif model=='WALK_REFRACT':carry=(carry+1+(a+1)**2+k*int(a in [0,4,8,14,20]))%M
            elif model=='WALK_REVERSAL':
                if prev>=0 and a<prev:direction=-direction
                carry=(carry+direction*(a+1))%M
            if model in ROUND2 and t==switch-1:align=(site-chart(body,k,n)[raw])%n
            p=raw;run=run+1 if a==prev else 1;prev2=prev;prev=a;order.remove(a);order.insert(0,a);g2=g1;g1=glyph
        ans.append(row)
    return ans
def literal_decode(model,key,ct,n=83,A=27,switch=49):
    out=[]
    for body,row in enumerate(ct):
        word=[]
        for g in row:
            allowed=[a for a in range(A) if literal(model,key,[[]]*body+[word+[a]],n,A,switch)[body][-1]==g]
            if len(allowed)!=1:return None
            word.append(allowed[0])
        out.append(word)
    return out
