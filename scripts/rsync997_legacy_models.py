"""Finite arithmetic/circuit puzzle hypotheses; no changing card inventories.

All nominal keys are (m,q,b): 1<=m<=82, 0<=q,b<=82. Fixed naming
permutations and fixed letter tables are part of the public mechanism, not
unpaid key freedom. The scalar rules update before emitting.
"""
from rsync997_common import *
DOMAIN = 82*83*83
IDS = ['QW','TD','TC','SJ','RJ','HC','DD','LR','GJ','QR','PW','PL']
AA = [27,27,27,30,30,30,27,27,27,30,27,27]
def unpack(k):
    m,k=divmod(k,83*83); q,b=divmod(k,83)
    return m+1,q,b
def lfsr_cycle():
    x=1; seen=[]
    while x not in seen:
        seen.append(x); x=((x<<1)&127)|(((x>>6)^(x>>5))&1)
    assert x==1 and len(seen)==127
    return [x-1 for x in seen if x<=83]
QR_VALUES=sorted(pow(4,k,167) for k in range(83))
assert len(set(QR_VALUES))==83
QR_LOG={pow(4,k,167):k for k in range(83)}
GRAY_ORDER=sorted(range(83),key=lambda x:int(f'{x:07b}'[::-1],2))
GRAY_NAME=[GRAY_ORDER.index(x) for x in range(83)]
NAMES={0:[pow(x,3,83) for x in range(83)],1:[pow(x,81,83) for x in range(83)],3:[pow(x,5,83) for x in range(83)],4:[pow(x,3,83) for x in range(83)],7:lfsr_cycle(),8:GRAY_NAME,9:[QR_VALUES.index(pow(4,x,167)) for x in range(83)]}
STEPS={0:[(a+1)**2%83 for a in range(27)],1:[(a+1)*(a+2)//2%83 for a in range(27)],3:[((1 if a%2==0 else -1)*(a//2+1))%83 for a in range(30)],4:[pow(a+1,-1,83) for a in range(30)],7:list(range(1,28)),8:[((a+1)^((a+1)>>1))+1 for a in range(27)],9:[QR_LOG[(a+2)**2%167] for a in range(30)]}
for j in NAMES:
    assert sorted(NAMES[j])==list(range(83))
    assert len(set(STEPS[j]))==AA[j] and 0 not in STEPS[j]
FREQ=' etaoinshrdlucmfwypvbgkjqxzäöå'
assert sorted(FREQ)==sorted(ALPH['A30'])
HC_COUNTS=[3 if a in FREQ[:23] else 2 for a in ALPH['A30']]
HC_START=[sum(HC_COUNTS[:a]) for a in range(30)]
assert sum(HC_COUNTS)==83
def encode(j,k,pt):
    m,q,b=unpack(k); out=[]
    for row in pt:
        x=q; v=1; counters=[(q+a)%HC_COUNTS[a] for a in range(30)]
        phase=q%3; times=0; carries=q%2; z=q%81; prev=None; body=[]
        for a in row:
            if j in NAMES:
                x=(x+m*STEPS[j][a])%83; y=(NAMES[j][x]+b)%83
            elif j==2:
                aa=(a+q//3)%27; y=3*aa+phase
                if aa==26 and phase<2 and (times+m)%2: y=81+phase
                if aa==26: times+=1
                phase=(phase+1)%3; y=(m*y+b)%83
            elif j==5:
                y=HC_START[a]+counters[a]; counters[a]=(counters[a]+1)%HC_COUNTS[a]
                y=(m*y+b)%83
            elif j==6:
                v=(v+m*(a+1))%83; x=(x+(v or 1))%83
                y=(pow(x,3,83)+b)%83
            elif j==10:
                # Infinity is integer83. 0 and infinity share one output glyph.
                for _ in range(168):
                    x=m if x==83 else 83 if (x+a+1)%83==0 else (m+pow((x+a+1)%83,-1,83))%83
                    raw=0 if x==83 else x; y=(raw+b)%83
                    if y!=prev: break
                else: raise ValueError('PROJECTIVE_STUTTER_CYCLE')
            elif j==11:
                step=1+(m*(a+1))%27; nxt=z+step
                if nxt>=81: y=81+carries; carries^=1
                else: y=nxt
                z=nxt%81; y=(y+b)%83
            else: raise ValueError(j)
            body.append(y); prev=y
        out.append(body)
    return out
def decode_scalar(j,k,ct):
    """Unique plaintext for a specified complete scalar key, or exact illegality."""
    assert j in NAMES
    m,q,b=unpack(k); inverse=[NAMES[j].index(y) for y in range(83)]
    letter={m*d%83:a for a,d in enumerate(STEPS[j])}; out=[]
    for row in ct:
        x=q; body=[]
        for y in row:
            z=inverse[(y-b)%83]; a=letter.get((z-x)%83)
            if a is None: return None
            body.append(a); x=z
        out.append(body)
    return out
def facts(ct,src):
    counts=collections.Counter(flatten(ct)); n=1027
    numerator=83*sum(v*v for v in counts.values())-n*n
    copies=[pattern(ct[i][s:s+k])==pattern(ct[j][t:t+k]) for i,s,j,t,k in src['pairs']]
    forks=[ct[i][:k]==ct[j][:k] and ct[i][k]!=ct[j][k] for i,j,k in TREE]
    doubles=sum(a==b for row in ct for a,b in zip(row,row[1:]))
    checks=dict(shifted_isomorphs=sum(copies)>=16,opening_forks=all(forks),no_adjacent_doubles=doubles==0,all_83_labels=len(counts)==83,flatness=0<=numerator<=159644)
    # Report the additional published E1/W1 mask explicitly. The source recipe
    # conditions the 933 reset-prefix tree, not the entire same-clock mask.
    expected=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    observed=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]
    return dict(checks=checks,compatible=all(checks.values()),shifted_copies=sum(copies),total_copies=18,copy_passes=copies,opening_forks=sum(forks),doubles=doubles,labels=len(counts),flatness_numerator=numerator,flatness_denominator=n,flatness=numerator/n,flatness_range=[0,FLAT_MAX],e1_w1_full49_mask=observed==expected,e1_w1_full49_mask_matches=sum(a==b for a,b in zip(expected,observed)),histogram=[counts[i] for i in range(83)])
