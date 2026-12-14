"""Follow-up 7. A necessary equal-slot condition for a reprinted pair."""
import csv
from collections import Counter
from itertools import combinations
from math import comb
from fractions import Fraction
import json
import time

from inputs import E, RE, OUT, W, V, rng_for, save
from extend import LATE, gap_list
from surgery import EDGES


def inspect(edges,missing):
    report=[]
    for (p,a,q,b),l,r,d,must,same in gap_list(edges,missing):
        if same and not must:
            continue
        x,y=E[p][a],E[q][b]
        reprint=[k for k in range(1,r+1) if (E[p][a+k],E[q][b+k])==(x,y)]
        matches=[[k for k in range(1,r+1) if E[i][c+k]==z] for i,c,z in [(p,a,x),(q,b,y)]]
        assert bool(reprint)==(bool(matches[0]) and matches[0]==matches[1])
        pre=dict(zip(E[p][a-l:a],E[q][b-l:b]))
        post=dict(zip(E[p][a+1:a+1+r],E[q][b+1:b+1+r]))
        moves=sorted((z,pre[z],post[z]) for z in pre.keys() & post.keys() if pre[z]!=post[z])
        report.append(dict(edge=(p,a,q,b),glyph=(x,y),later=reprint,pre_post=moves))
    return report


def evidence():
    cells=inspect(RE&LATE,set())
    assert len(cells)==1
    main=cells[0]
    assert main["edge"]==(6,90,8,91) and main["later"]==[4]
    # Directly index the CSV independently. Use just the two repaired
    # spans and the short W4/E5 bridge required to establish their ties.
    raw={}
    with open(W.SRC+"/trigrams.csv") as f:
        for record in csv.DictReader(f):
            raw[W.KEYS.index(record["message"]),int(record["index"])]=int(record["digits_base5"],5)
    before,after={},{}
    for a in list(range(61,90))+list(range(91,96)):
        if (6,a,8,a+1) not in RE:
            assert (6,a,7,a+3) in RE and (7,a+3,8,a+1) in RE
        m=before if a<90 else after
        m[raw[6,a]]=raw[8,a+1]
    arrows=[(z,before[z],after[z]) for z in sorted(before.keys() & after.keys()) if before[z]!=after[z]]
    assert arrows==main["pre_post"]==[(26,54,73),(78,75,70)]
    assert (raw[6,90],raw[8,91])==(raw[6,94],raw[8,95])==main["glyph"]==(26,73)
    assert len({g for z,x,y in arrows for g in (x,y)})==4
    records={"R":cells}
    base=json.loads((OUT/"gaps.json").read_text())
    ext=json.loads((OUT/"extend.json").read_text())
    for name,group in [("U",[r for r in base["free"]["cuts"] if r["passes"]]),("V",ext["examples"])]:
        for i,row in enumerate(group):
            rem=set(map(tuple,row["remove"]))
            records[name+str(i)]=inspect(LATE-rem,rem)
    return records


def swaps(A,h):
    # W767 U=S . T. With the readers numbered first, h=S^-1(r)
    # lies outside them. A swap fails iff it moves h into the bank.
    good=[]
    for i,j in combinations(range(83),2):
        u=j if h==i else i if h==j else h
        if u>=A:
            good.append(((i,j),u))
    return good


def exact(A,activity):
    M=83-A
    N=comb(83,2)-A
    q=activity/N
    same=2*q-M*q*q
    disjoint=2*q*q*comb(81,2)  # disjoint from u,v already removes every forbidden swap
    # Independent enumeration by slot and swap support. Each legal
    # transposition has weight activity, and identity has weight
    # (1-activity)*N, in units of 1/N.
    u,v=A,A+1
    left,right=swaps(A,u),swaps(A,v)
    assert len(left)==len(right)==N
    weights=[]
    for group,h in [(left,u),(right,v)]:
        count=Counter(k for pair,k in group)
        mass={k:activity*n/N for k,n in count.items()}
        mass[h]+=1-activity
        assert sum(mass.values())==1
        weights.append(mass)
    assert sum(weights[0][i]*weights[1][i] for i in range(A,83))==same
    by_slot={}
    for pair,k in right:
        by_slot.setdefault(k,[]).append(pair)
    both=0
    for (i,j),k in left:
        for r,s in by_slot[k]:
            if len({i,j,r,s})==4:
                assert (u,v) in ((i,j),(r,s))
                both+=1
    assert both*q*q==disjoint
    return dict(A=A,p=float(activity),legal=N,coincidence=str(same),prob=float(same),
                coincidence_key_bound=float(same*comb(A,2)),disjoint_ordered=both,
                disjoint=str(disjoint),disjoint_prob=float(disjoint),
                disjoint_key_bound=float(disjoint*comb(A,2)))


def physics(A,law,n):
    # True W767 keys, one changed letter and four common steps.
    rng=rng_for("return",A,law)
    stats=Counter()
    for _ in range(n):
        k=V.make_key(law,A,rng)
        exit_slots=[u.index(r) for u,r in zip(k["Ulist"],k["slots"])]
        assert not set(exit_slots)&set(k["slots"])
        count=sum(comb(c,2) for c in Counter(exit_slots).values())
        stats["keys_with_any"]+=bool(count)
        stats["letter_pairs"]+=count
        # Find every colliding pair and evaluate its four-letter continuation.
        # Plus a fixed pair per key, whether colliding or not.
        pairs={(0,1)}
        if count:
            pairs.update((i,j) for i,j in combinations(range(A),2) if exit_slots[i]==exit_slots[j])
        for a,b in sorted(pairs):
            tx=rng.choices(range(A),k=4)
            x,y=[V.encode(law,k,[c]+tx,rng.sample(W.D,83),W.D,None)[0] for c in (a,b)]
            same=exit_slots[a]==exit_slots[b]
            later=[t for t in range(1,5) if x[t]==x[0] and y[t]==y[0]]
            assert not later or same
            if same:
                assert all((x[t]==x[0])==(y[t]==y[0]) for t in range(1,5))
            stats["checked_changes"]+=1
            stats["noncollision"]+=not same
            stats["pair_again"]+=bool(later)
            stats["pair_at_four"]+=4 in later
    return dict(n=n,**stats)


def controlled(A,n):
    # Force T_a to link the two outgoing sites. Force T_b disjoint.
    # Choose the last letter to return the card if the slot is readable.
    rng=rng_for("force",A)
    returned=tries=0
    while returned<n:
        tries+=1
        R=rng.sample(range(83),A)
        outside=[i for i in range(83) if i not in R]
        order=rng.sample(outside,A)
        S=[None]*83
        for r,v in zip(R,order):
            S[r]=v
        for p,v in zip(outside,rng.sample(sorted(set(range(83))-set(order)),len(outside))):
            S[p]=v
        a,b=0,1
        u,v=S.index(R[a]),S.index(R[b])
        tr=[(u,v),rng.sample([i for i in range(83) if i not in (u,v)],2)]
        bank=[]
        for i,j in tr:
            row=S[:]
            row[i],row[j]=row[j],row[i]
            bank.append(row)
        bank.extend([S]*(A-2))
        assert all(row.index(r) not in R for row,r in zip(bank,R))
        k={"slots":R,"U":[V.itemgetter(*row) for row in bank]}
        suffix=rng.choices(range(A),k=3)
        pos=v
        for c in suffix:
            pos=bank[c].index(pos)
        if pos not in R:
            continue
        tail=suffix+[R.index(pos)]
        x,y=[V.encode("NC50",k,[c]+tail,rng.sample(W.D,83),W.D,None)[0] for c in (a,b)]
        assert (x[0],y[0])==(x[4],y[4]) and not V.has_double(x) and not V.has_double(y)
        returned+=1
    return dict(passed=returned,tries=tries)


if __name__=="__main__":
    start=time.perf_counter()
    report={"gaps":evidence(),"counts":{},"positive":{}}
    print(report["gaps"]["R"])
    for name,gaps in report["gaps"].items():
        print(name,[r["edge"] for r in gaps if r["later"]])
    for A in (27,30):
        report["positive"][A]=controlled(A,100)
        for act in (Fraction(1,2),Fraction(1)):
            law="NC"+str(int(100*act))
            entry=exact(A,act)
            entry["controls"]=physics(A,law,5000)
            report["counts"][law+"-"+str(A)]=entry
            print(entry,flush=True)
    report["seconds"]=time.perf_counter()-start
    save("return.json",report)
    print(report["seconds"])
