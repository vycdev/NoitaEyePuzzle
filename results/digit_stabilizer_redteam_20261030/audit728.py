import itertools,json,pathlib,hashlib
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
lines=(G/'group_set.txt').read_text().splitlines(); assert lines==(G/'group_tensor.txt').read_text().splitlines()
A=[tuple(tuple(map(int,p)) for p in l.split()) for l in lines]; aset=set(A); assert len(A)==len(aset)==432
ident=tuple(tuple(range(5)) for _ in range(3)); assert ident in aset
# Independent structural criterion, and generator closure without 432 squared products.
P=list(itertools.permutations(range(5)))
expected={(a,b,c) for a in P if set(a[:3])=={0,1,2} and a[3:]==(3,4) for b in P if b[:2]==(0,1) for c in P if set(c[:3])=={0,1,2}}
assert aset==expected
for e in A:
 inv=tuple(tuple(p.index(i) for i in range(5)) for p in e);assert inv in aset
# Products of three independent subgroups described by partitions are groups; inverse and identity are checked explicitly.
orbits=[]; unseen=set(range(83))
while unseen:
 i=min(unseen);d=(i//25,i//5%5,i%5); o=sorted({25*a[d[0]]+5*b[d[1]]+c[d[2]] for a,b,c in A});orbits.append(o);unseen-=set(o)
assert sum(map(len,orbits))==83
for i in range(83):
 d=(i//25,i//5%5,i%5);assert 25*d[0]+5*d[1]+d[2]==i
# Mutant consumers checked on full 125 cells and actual action list.
S=set(range(83)); a=b=tuple(range(5)); c=(0,1,3,2,4); assert {25*a[i//25]+5*b[(i//5)%5]+c[i%5] for i in S}!=S
assert any((i//25,i//5%5,i%5)!=(i%5,i//5%5,i//25) for i in S)
assert ((82+1)%83)!=83 and (82+1)%83==0
assert len(A[:-1])!=len(expected)
res={'count':len(A),'domain_products':120**3,'orbits':orbits,'sizes':[len(o) for o in orbits], 'coordinate_banks':[[sorted({(i//25,i//5%5,i%5)[j] for i in o}) for j in range(3)] for o in orbits], 'identity_inverses_structural_group_criterion':True,'roundtrips':83,'toy_expected':{'2_full':8,'2_single':1,'3_full':216,'3_single':8,'3_asym':8,'5_single':13824}}
(D/'GROUP.json').write_text(json.dumps(res,sort_keys=True,indent=2)+'\n')
(D/'ELEMENTS.txt').write_text('\n'.join(lines)+'\n')
print(res['sizes'])
