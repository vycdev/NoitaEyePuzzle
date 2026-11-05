"""Independent literal-site puzzle oracle, not the circular-deck decoder."""
from m82_1061_common import *
def move(model,key,ch,n,a):
    u,v,_=key;route=list(range(n))
    if model=='SD_SWAP':
        x=3*((ch+u)%a);y=3*((ch*2+v)%a);route[x],route[y]=route[y],route[x]
    elif ch!=0:
        c=(u+ch)%a
        if model=='RAIL3':
            places=[3*c,3*((c+1)%a),3*((c+2+v)%a)]
            for i in range(3):route[places[i]]=places[(i+1)%3]
        else:
            places=[3*((c+j*v)%a) for j in range(4)]
            route[places[0]],route[places[1]]=route[places[1]],route[places[0]]
            route[places[2]],route[places[3]]=route[places[3]],route[places[2]]
    return route[1:]+route[:1]
def replay(model,key,plain,n=83,a=27):
    tables=[move(model,key,ch,n,a) for ch in range(a)];result=[]
    for word in plain:
        deck=list(range(key[2],n))+list(range(key[2]));out=[]
        for ch in word:out.append(deck[ch*3]);deck=[deck[j] for j in tables[ch]]
        result.append(out)
    return result
def literal_decode(model,key,cipher,n=83,a=27):
    tables=[move(model,key,ch,n,a) for ch in range(a)];result=[]
    for row in cipher:
        deck=[(j+key[2])%n for j in range(n)];word=[]
        for label in row:
            bank=deck[:3*a:3]
            if label not in bank:return None
            ch=bank.index(label);word.append(ch);deck=[deck[j] for j in tables[ch]]
        result.append(word)
    return result
def params(model,n,a):
    # Canonicalise actual complete move tables rather than production formulas.
    seen=set();out=[]
    for u in range(a):
        vs=range(1,a) if model=='FOLD4' else range(a-2) if model=='RAIL3' else range(a)
        for v in vs:
            if model=='FOLD4' and math.gcd(v,a)!=1:continue
            signature=tuple(tuple(move(model,(u,v,0),ch,n,a)) for ch in range(a))
            if signature in seen:continue
            seen.add(signature);out.append((u,v))
    return out
def forward_set(model,cipher,n=17,a=5):
    words={len(row):list(itertools.product(range(a),repeat=len(row))) for row in cipher}
    found=[];witnesses=[]
    for u,v in params(model,n,a):
        for q in range(n):
            key=[u,v,q];plain=[]
            for row in cipher:
                matches=[list(word) for word in words[len(row)] if replay(model,key,[word],n,a)[0]==row]
                if len(matches)!=1:break
                plain+=matches
            else:found.append(key);witnesses.append(dict(key=key,plaintext=plain))
    return found,witnesses
