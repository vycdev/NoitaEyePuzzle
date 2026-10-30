"""Third encoder: inverse locations and independent integer batch arithmetic."""
def codec(k,seq,decode=False):
    n=k['n'];loc=[0]*n
    for p,label in enumerate(k['L']):loc[label]=p
    inv=[]
    for tape in k['tapes']:
        z=[0]*n
        for p,a in enumerate(tape):z[a]=p
        inv.append(z)
    clock=0;state=0;held=[];out=[]
    for value in seq:
        bank=[]
        for a in range(k['A']):
            if k['id']=='D_BATCH_SUM':v=a
            elif k['id']=='R_BATCH_XOR':
                v=a
                if state and a//2*2+1<k['m']:v=a//2*2+1-a%2
            else:v=(a+state)%k['m']
            bank.append(2*v+clock%2)
        a=bank.index(loc[value]) if decode else value
        out.append(a if decode else loc.index(bank[a]));held.append(a);clock+=1
        if clock==4:
            if k['id']=='D_BATCH_SUM':loc=[inv[sum(held)%k['m']][p] for p in loc]
            elif k['id']=='R_BATCH_XOR':state=(state+sum(x%2 for x in held))%2
            else:
                amount=sum(held) if k['id']=='R_BATCH_SUM' else held[0]+2*held[1]+2*held[2]+held[3]
                state=(state+amount)%k['m']
            held=[];clock=0
    return out
def verify(p):
    for pt,s in zip(p['pt'],p['S']):assert codec(p['key'],pt)==s and codec(p['key'],s,True)==pt
    return sum(map(len,p['pt']))
