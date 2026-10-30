"""Independent N5 physical fibre experiments; no TC prior is defined here."""
from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json, time
from pathlib import Path
N=5
SWAPS=list(combinations(range(N),2))

def action(s,pair):
    x,y=pair; v=list(s); v[x],v[y]=v[y],v[x]; return tuple(v)

def rename(rows):
    names={}; out=[]
    for row in rows:
        for a in row:
            if a not in names: names[a]=len(names)
            out.append(names[a])
    return tuple(out)

def coefficient(bank,s,pairs):
    f=set(bank); k=sum(s[x] not in f for x in f)
    nf=sum(x in f and y in f for x,y in pairs)
    ng=sum(x not in f and y not in f for x,y in pairs)
    return (k,nf,ng)

def encrypt(bank,s,pairs,rows):
    actions=[action(s,p) for p in pairs]; result=[]
    for row in rows:
        deck=list(range(N)); out=[]
        for a in row:
            out.append(deck[bank[a]])
            deck=[deck[x] for x in actions[a]]
        result.append(out)
    return result

def oracle(ct):
    # Literal full-key traversal: scatter card positions, independently of the
    # deck-vector implementation used in the incremental enumerator.
    classes=defaultdict(Counter); checks=0
    for bank in combinations(range(N),3):
        for s in permutations(range(N)):
            for pairs in product(SWAPS,repeat=3):
                acts=[action(s,p) for p in pairs]
                if any(bank[a] in [acts[a][r] for r in bank] for a in range(3)): continue
                checks+=1; inv=[]
                for u in acts:
                    iv=[0]*N
                    for dest,src in enumerate(u):iv[src]=dest
                    inv.append(iv)
                rows=[]
                for row in ct:
                    pos=list(range(N)); out=[]
                    for card in row:
                        site=pos[card]
                        if site not in bank:break
                        a=bank.index(site);out.append(a)
                        pos=[inv[a][v] for v in pos]
                    else:
                        rows.append(out);continue
                    break
                else:classes[rename(rows)][coefficient(bank,s,pairs)]+=1
    return classes,checks

def incremental(ct):
    # Branch on the action only when its letter is encountered. Complete
    # unobserved actions at the leaf; count each legal extension once.
    classes=defaultdict(Counter); witnesses={}
    for bank in combinations(range(N),3):
        if ct[0][0] not in bank:continue
        for s in permutations(range(N)):
            choices=[[p for p in SWAPS if bank[a] not in [action(s,p)[r] for r in bank]] for a in range(3)]
            def visit(body,t,deck,assigned,rows):
                if body==len(ct):
                    for ps in product(*(choices[a] if assigned[a] is None else [assigned[a]] for a in range(3))):
                        key=rename(rows); classes[key][coefficient(bank,s,ps)]+=1
                        witnesses.setdefault(key,(bank,s,ps,[r[:] for r in rows]))
                    return
                if t==len(ct[body]):
                    visit(body+1,0,list(range(N)),assigned,rows+[[]] if body+1<len(ct) else rows);return
                card=ct[body][t]
                try:site=deck.index(card); a=bank.index(site)
                except ValueError:return
                for pair in choices[a] if assigned[a] is None else [assigned[a]]:
                    new=assigned[:];new[a]=pair
                    u=action(s,pair);rows[-1].append(a)
                    visit(body,t+1,[deck[x] for x in u],new,rows)
                    rows[-1].pop()
            visit(0,0,list(range(N)),[None]*3,[[]])
    for bank,s,pairs,rows in witnesses.values():assert encrypt(bank,s,pairs,rows)==ct
    return classes,witnesses

def main():
    start=time.monotonic(); fixtures=[]
    for bank in combinations(range(N),3):
      for s in permutations(range(N)):
       options=[[p for p in SWAPS if bank[a] not in [action(s,p)[r] for r in bank]] for a in range(3)]
       if all(options):
        ps=tuple(c[0] for c in options)
        fixtures=[('used',encrypt(bank,s,ps,[[0,1,2,0],[0,2,1,1]])),('unused',encrypt(bank,s,ps,[[0,0,0],[0,0]])),('empty',[[0,0]])];break
      if fixtures:break
    result=[]
    for name,ct in fixtures:
        a,checks=oracle(ct); b,w=incremental(ct)
        if a!=b:raise AssertionError((name,'class/coefficient mismatch'))
        if name=='empty' and a:raise AssertionError('empty fixture is not empty')
        result.append({'fixture':name,'classes':len(a),'legal_keys_visited':checks,'consistent_keys':sum(map(lambda x:sum(x.values()),a.values())),'coefficient_cells':sum(map(len,a.values())),'witnesses_reencrypted':len(w),'exact_match':True})
    print(json.dumps({'fixtures':result,'elapsed_seconds':time.monotonic()-start},indent=2))
if __name__=='__main__':main()
