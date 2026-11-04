"""Literal finite-memory puzzle mechanisms. No free card naming or crib."""
from m73_1007_common import *
IDS=['LIN3','SQ3','MIR3','CROSS3','XOR3','AFF','LEAK','HOMO','ACC','EXCL','CARRY','PHASE']
DOMAIN=27**3*82*83**2
def unpack(key):
    z,b=divmod(key,83); z,q=divmod(z,83); h,mm=divmod(z,82)
    u=h%27;v=h//27%27;w=h//729
    return u,v,w,mm+1,q,b
def pack(u,v,w,m,q,b):return ((((u+27*v+729*w)*82+m-1)*83+q)*83+b)
def rank(j,a,p,pp,ppp,u,v,w,carry):
    if j==0:return (a+u*p+v*pp+w*ppp)%27
    if j==1:return (a+u*p*p+v*pp*pp+w*ppp*ppp)%27
    if j==2:return ((-a if (p+pp+ppp)%2 else a)+u*p+v*pp+w*ppp)%27
    if j==3:return (a+u*p*pp+v*pp*ppp+w*ppp*p)%27
    if j==4:return (a+u*(p^pp)+v*(pp^ppp)+w*(ppp^p))%27
    if j==10:return (a+carry)%27
    return (a+u*p+v*pp+w*ppp)%27
def encode(j,key,pt):
    u,v,w,m,q,b=unpack(key);out=[]
    counts=[4,4]+[3]*25;starts=[sum(counts[:a])for a in range(27)]
    for row in pt:
        x=q;slope=1;velocity=0;carry=0;p=pp=ppp=26
        counters=[(q+u*a+v+w)%counts[a]for a in range(27)]; phase=q%3;occ=0;body=[]
        for a in row:
            r=rank(j,a,p,pp,ppp,u,v,w,carry)
            if j<=4 or j==10:
                x=(x+m*(r+1))%83;raw=x
            elif j==5:
                x=(x+m*slope*(1+(a+w)%27))%83
                slope=slope*pow(2,1+(u*a+v)%27,83)%83;raw=x
            elif j==6:
                x=(x+m*(1+(r+x)%82))%83;raw=x
            elif j==7:
                raw=starts[a]+counters[a];counters[a]=(counters[a]+1)%counts[a];raw=m*raw%83
            elif j==8:
                x=(x+m*(1+(velocity+r)%82))%83;velocity=(velocity+r)%83;raw=x
            elif j==9:
                digit=(a+27*p+u*pp+v*ppp+w)%82;raw=digit+(digit>=x);x=raw;raw=m*raw%83
            elif j==11:
                aa=(a+u)%27;raw=3*aa+phase
                if aa==26:
                    if phase<2 and (occ+w)%2:raw=81+phase
                    occ+=1
                phase=(phase+1)%3;raw=m*raw%83
            else:raise ValueError(j)
            body.append((raw**3+b)%83)
            carry=(u*p+v*pp+w*ppp)//27
            ppp,pp,p=pp,p,a
        out.append(body)
    return out
def decode(j,key,ct):
    """Literal inverse oracle; small-domain controls, never the production sweep."""
    u,v,w,m,q,b=unpack(key);inv_m=pow(m,-1,83);out=[]
    counts=[4,4]+[3]*25;starts=[sum(counts[:a])for a in range(27)]
    for row in ct:
        x=q;slope=1;velocity=0;carry=0;p=pp=ppp=26
        counters=[(q+u*a+v+w)%counts[a]for a in range(27)];phase=q%3;occ=0;body=[]
        for y in row:
            raw=pow((y-b)%83,55,83)
            if j in (7,9,11):raw=raw*inv_m%83
            admitted=[]
            for a in range(27):
                r=rank(j,a,p,pp,ppp,u,v,w,carry)
                if j<=4 or j==10:expected=(x+m*(r+1))%83
                elif j==5:expected=(x+m*slope*(1+(a+w)%27))%83
                elif j==6:expected=(x+m*(1+(r+x)%82))%83
                elif j==7:expected=starts[a]+counters[a]
                elif j==8:expected=(x+m*(1+(velocity+r)%82))%83
                elif j==9:
                    digit=(a+27*p+u*pp+v*ppp+w)%82;expected=digit+(digit>=x)
                else:
                    aa=(a+u)%27;expected=3*aa+phase
                    if aa==26 and phase<2 and (occ+w)%2:expected=81+phase
                if expected==raw:admitted.append(a)
            if len(admitted)!=1:return None
            a=admitted[0];r=rank(j,a,p,pp,ppp,u,v,w,carry)
            if j==5:slope=slope*pow(2,1+(u*a+v)%27,83)%83
            if j==7:counters[a]=(counters[a]+1)%counts[a]
            if j==8:velocity=(velocity+r)%83
            if j==11:
                if (a+u)%27==26:occ+=1
                phase=(phase+1)%3
            x=raw
            carry=(u*p+v*pp+w*ppp)//27;ppp,pp,p=pp,p,a
            body.append(a)
        out.append(body)
    return out
def facts(ct,src):
    count=collections.Counter(flatten(ct));num=83*sum(v*v for v in count.values())-1027**2
    cp=[pattern(ct[i][s:s+n])==pattern(ct[j][t:t+n])for i,s,j,t,n in src['pairs']]
    forks=sum(ct[i][:n]==ct[j][:n]and ct[i][n]!=ct[j][n]for i,j,n in TREE)
    doubles=sum(a==b for row in ct for a,b in zip(row,row[1:]))
    checks=dict(shifted_isomorphs=sum(cp)>=16,opening_forks=forks==36,no_adjacent_doubles=doubles==0,all_83_labels=len(count)==83,flatness=0<=num<=159644)
    mask=[a==b for a,b in zip(ct[0][:49],ct[1][:49])];expected=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    return dict(checks=checks,compatible=all(checks.values()),copies=sum(cp),copy_passes=cp,forks=forks,doubles=doubles,labels=len(count),pearson=num/1027,flatness_numerator=num,histogram=[count[i]for i in range(83)],e1_w1_mask=''.join('='if x else'!'for x in mask),e1_w1_expected='='*24+'!'*4+'='*4+'!'*4+'='*13,e1_w1_full49=mask==expected,e1_w1_matches=sum(a==b for a,b in zip(mask,expected)))
