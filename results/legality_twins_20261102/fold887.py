"""One-author prose rebuild, first written before opening any 882 implementation.
Neutral key form: D site->face, R ordered bank, S and U pull permutations.
Guard spare convention will be filled from the post-protocol comparison.
"""
# Serialization resolution after prose freeze: 882/source use space LAST and
# Finnish ÄÖÅ, not the provisional space-first ordering in the initial prose.
EN = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
FI = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
FOLDS = {'en':dict(zip('JQXZ','IKSS')),
         'fi':dict(zip('BCFQWXZÅ','PKVKVSSO'))}

def alphabet(lang):
    return ''.join(c for c in (EN if lang=='en' else FI) if c not in FOLDS[lang])

def fold(texts,lang):
    old=EN if lang=='en' else FI; new=alphabet(lang); f=FOLDS[lang]
    return [[new.index(f.get(old[a],old[a])) for a in s] for s in texts]

def legal(key,route):
    R=key['R']; bank=set(R); N=len(key['D']); A=len(R)
    if len(bank)!=A or any(sorted(p)!=list(range(N)) for p in [key['D'],key['S'],*key['U']]):return False
    if route=='W':return all(not bank.intersection(p[x] for x in R) for p in [key['S'],*key['U']])
    return all(R[a] not in {p[x] for x in R} for a,p in enumerate(key['U']))

def encrypt(key,texts,d,route,spare=None):
    A=len(key['R']);out=[];active=selected=0
    for text in texts:
        deck=list(key['D']);hist=[];prev=None;body=[]
        for a in text:
            shift=sum(x+1 for x in hist[-3:])%A
            site=key['R'][(a+shift)%A]
            if prev is not None and any(deck[r]==prev for r in key['R']):active+=1
            if route=='K' and prev is not None and deck[site]==prev:
                if spare is None:raise ValueError('guard spare unresolved by prose')
                site=spare;selected+=1
            prev=deck[site];body.append(prev)
            action=key['U'][a] if d==0 else key['U'][hist[-d]] if len(hist)>=d else key['S']
            deck=[deck[x] for x in action];hist.append(a)
        out.append(body)
    return out,dict(active=active,selected=selected)

def neutral(k):
    return dict(D=k['deck'],R=k['read'],S=k['S'],U=k['actions'])
