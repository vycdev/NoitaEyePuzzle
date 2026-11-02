from common894 import *
MACHINES=['I_ARC','K_N1']
REAL_RATE={'I_ARC':168/512,'K_N1':135/512}
BUDGET={'I_ARC':[0,11,18,62,1],'K_N1':[0,11,16,46,0]}
SETTINGS=[]
for w in [9,12]:
 for h in [24,32,40]:SETTINGS.append(dict(id=f'RW_HEADER_W{w}_H{h}',law='RW_HEADER',width=w,H=h,S=0))
 for q in [.70,.85,.95]:SETTINGS.append(dict(id=f'RW_DRIFT_W{w}_q{int(q*100)}',law='RW_DRIFT',width=w,q=q))
 for s in [4,8,12]:SETTINGS.append(dict(id=f'RW_OFFSET_W{w}_S{s}_H24',law='RW_OFFSET',width=w,H=24,S=s))
BYID={s['id']:s for s in SETTINGS}
def floor(mapw,n,m):return max(.02,.5*mapw/n*REAL_RATE[m])
