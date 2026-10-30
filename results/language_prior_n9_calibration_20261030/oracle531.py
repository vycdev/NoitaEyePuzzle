"""Independent tiny brute-force oracle and saved448/457 numerical replay."""
from base531 import *

def brute(n,ct):
    # Deliberately no one-step filters, nogoods, native code or deck-gather
    # decoder: enumerate full action triples and scatter card positions.
    sites=list(range(n));sets=collections.defaultdict(collections.Counter);combinations=0
    for reads in itertools.combinations(sites,3):
        if 0 not in reads:continue
        inside=set(reads)
        for s in itertools.permutations(sites):
            domains=[]
            for letter in range(3):
                actions=[]
                for x,y in itertools.combinations(sites,2):
                    u=list(s);u[x],u[y]=u[y],u[x]
                    if reads[letter] in {u[v] for v in reads}:continue
                    inverse=[u.index(v) for v in sites]
                    actions.append((inverse,x,y))
                domains.append(actions)
            for triple in itertools.product(*domains):
                combinations+=1;plain=[];valid=True
                for body in ct:
                    positions=sites.copy()
                    for observed in body:
                        where=positions[observed]
                        if where not in reads:valid=False;break
                        letter=reads.index(where);plain.append(letter)
                        inverse=triple[letter][0]
                        positions=[inverse[pos] for pos in positions]
                    if not valid:break
                if not valid:continue
                k=sum(s.index(r) not in inside for r in reads);nf=ng=0
                for a,(_,x,y) in enumerate(triple):
                    if s.index(reads[a]) in inside:continue
                    nf+=x in inside and y in inside;ng+=x not in inside and y not in inside
                sets[canon(plain)][100*k+10*nf+ng]+=1
    return sets,combinations

def tiny_checks():
    clock('stage1_tiny_before');receipts=[]
    for i in range(2):
        tag=518900000+i;r=random.Random(tag);n=5;p=dict(n=5,a=3,f=3,m=1)
        key=old.make_key(p,r)
        # Include varying first letters, one-symbol resets, and unused letters.
        text=[[r.randrange(1 if i==4 else 3) for _ in range(1+(i+b)%7)] for b in range(9)]
        ct=old.encode(key,text)
        if i==5:ct=[[r.randrange(5) for _ in b] for b in text]
        p['lengths']=list(map(len,ct));stem=f'tiny{tag}'
        save(f'generated/solver/{stem}.input.json',dict(tag=tag,params=p,ciphertext=ct))
        got=enumerate_packet(stem);expected,combos=brute(5,split(canon(x for b in ct for x in b),p['lengths']))
        actual={tuple(row['plaintext']):collections.Counter({int(k):v for k,v in row['coefficients'].items()}) for row in got['classes']}
        assert actual==expected,(tag,len(actual),len(expected))
        assert combos==got['stats']['key_combinations_containing_first_label']
        receipts.append(dict(tag=tag,classes=len(actual),coefficient_cells=sum(len(c) for c in actual.values()),complete_keys=sum(sum(c.values()) for c in actual.values()),full_combinations=combos,class_set_mismatches=0,exact_count_mismatches=0))
    return receipts

