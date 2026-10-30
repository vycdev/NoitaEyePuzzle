"""Independent physical replay through card positions and inverse pull maps."""
def inverse(p):
    assert sorted(p)==list(range(len(p)))
    q=[0]*len(p)
    for i,x in enumerate(p):q[x]=i
    return q

def replay(key,values,decrypt=False):
    n=len(key['deck']);A=len(key['read']);positions=inverse(key['deck'])
    inverse_shuffle=inverse(key['S']);inverse_actions=[inverse(x) for x in key['actions']]
    queue=[None]*key['d'];last=None;out=[];guards=selected=0
    for value in values:
        shift=sum(x+1 for x in queue if x is not None) if key['kind']=='RAIL' else 0
        sites=[2*((a+shift)%(n//2)) for a in range(A)] if key['kind']=='RAIL' else key['read'][:]
        if key['guard'] and last is not None:
            old=positions[last]
            if old in sites:sites[sites.index(old)]=key['spare'];guards+=1
        if decrypt:
            letter=sites.index(positions[value]);label=value;out.append(letter)
        else:
            letter=value;assert 0<=letter<A
            label=positions.index(sites[letter]);out.append(label)
        selected+=int(key['guard'] and sites[letter]==key['spare'])
        commit=queue.pop(0) if key['d'] else letter
        movement=inverse_shuffle if commit is None else inverse_actions[commit]
        positions=[movement[p] for p in positions]
        if key['d']:queue.append(letter)
        last=label
    return out,guards,selected

def verify(packet):
    key=packet['key'];n=len(key['deck']);A=len(key['read'])
    assert n==83 and A==(27 if packet['language']=='en' else 30)
    assert len(key['actions'])==A and len(set(key['read']))==A
    for pairs,action in zip(key['tapes'],key['actions']):
        p=list(range(n))
        for x,y in pairs:p[x],p[y]=p[y],p[x]
        assert action==[key['S'][x] for x in p]
    total=guards=selected=0
    for plain,cipher in zip(packet['pt'],packet['S']):
        got,g,s=replay(key,plain);decoded,gd,sd=replay(key,cipher,True)
        assert got==cipher and decoded==plain and (g,s)==(gd,sd)
        total+=len(plain);guards+=g;selected+=s
    assert total==1027 and guards==packet['guards'] and selected==packet['selected_guards']
    return total
