print('788_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
# Independent construction from the owner's prose, frozen before adapter787 or
# machine740 IRREG was opened. No imports from either implementation.
import random,hashlib,json

def bank_draw(rng,A,N=83):
    # Uniform positive composition of N-A empty sites; uniform labelled start.
    # Each independent subset has exactly A representations of equal mass.
    cuts=[0]+sorted(rng.sample(range(1,N-A),A-1))+[N-A]
    gaps=[cuts[j+1]-cuts[j] for j in range(A)]
    F=[rng.randrange(N)]
    for gap in gaps[:-1]:F.append((F[-1]+gap+1)%N)
    return F

def build(seed,A=27,sx=14,sy=13,scattered=False,N=83):
    rng=random.Random(seed)
    read=bank_draw(rng,A,N)
    F=sorted(read);C=[p for p in range(N) if p not in F]
    X=sorted(rng.sample(F,sx)) if scattered else F[:sx]
    Y=sorted(rng.sample(C,sy)) if scattered else C[:sy]
    deck=list(range(N));rng.shuffle(deck)
    swaps=[];U=[]
    for a in range(A):
        row=[]
        for support in (X,Y):
            v=rng.sample(support,6)
            row.extend([[v[i],v[i+1]] for i in range(0,6,2)])
        swaps.append(row)
        T=list(range(N))
        for x,y in row:T[x],T[y]=T[y],T[x]
        # Apply swaps to site identities, then S: U[p] = S[T[p]].
        U.append([(T[p]+1)%N for p in range(N)])
    return dict(N=N,A=A,S=[(p+1)%N for p in range(N)],read=read,
                D=deck,X=X,Y=Y,swaps=swaps,U=U,delay=3)

def encode(key,text):
    N=key['N'];A=key['A'];D=key['D'][:];q=[];out=[]
    for a in text:
        shift=sum(x+1 for x in q)
        out.append(D[key['read'][(a+shift)%A]])
        action=key['U'][q.pop(0)] if len(q)==3 else key['S']
        D=[D[action[p]] for p in range(N)]
        q.append(a)
    return out

def decode(key,tape):
    # Separate inverse state routine, deliberately no call to encode or U.
    deck=dict(enumerate(key['D']));memory=[];answer=[]
    for face in tape:
        positions={v:k for k,v in deck.items()}
        pos=positions[face]
        if pos not in key['read']:raise ValueError('face outside current bank')
        offset=sum(v+1 for v in memory)%key['A']
        a=(key['read'].index(pos)-offset)%key['A']
        if len(memory)==3:
            leaving=memory[0];memory=memory[1:]
            advanced={p:deck[key['S'][p]] for p in range(key['N'])}
            for x,y in key['swaps'][leaving]:advanced[x],advanced[y]=advanced[y],advanced[x]
        else:advanced={p:deck[key['S'][p]] for p in range(key['N'])}
        deck=advanced
        memory.append(a);answer.append(a)
    return answer

def smoke(slot):
    from pathlib import Path
    import time
    out=[]
    for j in range(64):
        A=27 if j%2==0 else 30;seed=788000000+slot*10000+j
        k=build(seed,A);r=random.Random(seed+1)
        text=[r.randrange(A) for _ in range(1027)]
        c=encode(k,text)
        assert decode(k,c)==text
        assert all(x!=y for x,y in zip(c,c[1:]))
        out.append(dict(seed=seed,A=A,key_hash=hashlib.sha256(json.dumps(k,sort_keys=True).encode()).hexdigest(),doubles=0))
        if __import__('os').getenv('HEARTBEAT_PATH'):Path(__import__('os').environ['HEARTBEAT_PATH']).write_text(str(time.process_time()))
    Path(__file__).with_name(f'REBUILD_FIRST_{slot}.json').write_text(json.dumps(dict(rows=out,source='owner prose only; before adapter read'),indent=2)+'\n')

if __name__=='__main__':
    import sys
    smoke(int(sys.argv[1]))
