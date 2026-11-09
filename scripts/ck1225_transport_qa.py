"""Independent literal finite puzzle oracles before stronger fault grading."""
from ck1225_dihedral import *
def brute(maps,lens):
    size=sum(lens);order=math.lcm(*lens);perms=[permutation(lens,k)for k in range(order)];out=set()
    for names in itertools.permutations(range(size)):
        vals=[]
        for mm in maps:vals.append([q for q,t in enumerate(perms)if all(t[names[g]]==names[h]for g,h in mm.items())])
        out.update(itertools.product(*vals))
    return out
def brute_dihedral(maps,p):
    out=set()
    for names in itertools.permutations(range(p)):
        vals=[]
        for mm in maps:vals.append([(s,q)for s in [1,-1]for q in range(p)if all((s*names[g]+q)%p==names[h]for g,h in mm.items())])
        for v in itertools.product(*vals):out.add(tuple(s for s,q in v)+tuple(q for s,q in v))
    return out
def main():
    clock('transport_qa');rng=random.Random(1262529000);rows=[]
    for lens in [[5],[2,3],[1,4],[2,2,3],[3,4]]:
        size=sum(lens)
        for i in range(8):
            names=rng.sample(range(size),size);inv={v:j for j,v in enumerate(names)};mm=[]
            for w in range(2):
                t=permutation(lens,rng.randrange(math.lcm(*lens)));mm.append({g:inv[t[names[g]]]for g in rng.sample(range(size),rng.randrange(1,size+1))})
            if i%3==0:
                w=0;g=next(iter(mm[w]));mm[w][g]=(mm[w][g]+1)%size
                if len(set(mm[w].values()))!=len(mm[w]):continue
            expected=brute(mm,lens)
            # The production CRT join is used only for coprime distinct blocks.
            if any(math.gcd(a,b)!=1 for a,b in itertools.combinations(set(lens),2)):continue
            got,cert=assignments(mm,lens);assert got==expected,(lens,i,len(got),len(expected));rows.append(dict(lens=lens,case=i,assignments=len(got),status='PASS'))
    for p in (3,5,7):
        for i in range(5):
            names=rng.sample(range(p),p);inv={v:j for j,v in enumerate(names)};mm=[]
            for w in range(2):
                s=rng.choice([1,-1]);q=rng.randrange(p);mm.append({g:inv[(s*names[g]+q)%p]for g in rng.sample(range(p),rng.randrange(1,p+1))})
            got,cert=dihedral_assignments(mm,p);expected=brute_dihedral(mm,p);assert got==expected,(p,i,len(got),len(expected));rows.append(dict(dihedral=p,case=i,assignments=len(got),status='PASS'))
    dump('TRANSPORT_ORACLE1225',dict(status='PASS',checks=len(rows),rows=rows,independent_literal_naming_and_key_enumeration=True));print('ORACLE',len(rows),'PASS',flush=True)
if __name__=='__main__':main()
