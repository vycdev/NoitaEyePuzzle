import itertools, random

def legal_actions(n, readers, letter):
    actions=[]
    for subset in [()] + list(itertools.combinations(range(n),3)):
        for cycle in ([()] if not subset else [subset,(subset[0],subset[2],subset[1])]):
            mapping=list(range(n))
            for i,site in enumerate(cycle): mapping[site]=cycle[(i+1)%3]
            if all((mapping[r]+1)%n != readers[letter] for r in readers): actions.append(mapping)
    assert len({tuple(t) for t in actions}) == len(actions)
    return actions

def scatter(p,k,check=True):
    n=p['n']; readers=p['reads']; actions=k['actions']; initial=k['deck']
    assert p['shuffle']==[(i+1)%n for i in range(n)]
    assert sorted(initial)==list(range(n)) and len(actions)==len(readers)
    for a,t in enumerate(actions):
        assert t in legal_actions(n,readers,a)
    out=[]
    for word in p['words']:
        deck=initial[:]; row=[]
        for a in word:
            c=deck[readers[a]];row.append(c)
            assert sum(deck[r]==c for r in readers)==1
            deck=[deck[(actions[a][site]+1)%n] for site in range(n)]
        out.append(row)
    if check: assert out==p['cipher']
    return out

def plant(n,a,seed):
    rng=random.Random(seed); readers=[2*i for i in range(a)]
    deck=rng.sample(range(n),n)
    actions=[rng.choice(legal_actions(n,readers,i)) for i in range(a)]
    prefix=[i%a for i in range(8)]; shared=[rng.randrange(a) for _ in range(8)]
    words=[]
    for length,k in zip((40,48,56),(16,16,8)):
        words.append((prefix+shared)[:k]+[rng.randrange(a) for _ in range(length-k)])
    p={'n':n,'reads':readers,'shuffle':[(i+1)%n for i in range(n)],'words':words}
    key={'deck':deck,'actions':actions}; p['cipher']=scatter(p,key,False)
    return p,key
