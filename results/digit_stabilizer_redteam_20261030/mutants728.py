import itertools,json,pathlib
D=pathlib.Path(__file__).resolve().parent
p=list(itertools.permutations(range(5))); ident=tuple(range(5)); swap=(0,1,3,2,4)
S=set(range(83))
def transform(s,a,b,c):return {25*a[x//25]+5*b[(x//5)%5]+c[x%5] for x in s}
def accepts(s,a,b,c):return transform(s,a,b,c)==s
# Consumer with wrong predicate drops boundary: its result disagrees with actual set equality.
wrong=set(range(82)); assert accepts(wrong,ident,ident,swap) != accepts(S,ident,ident,swap)
# Actual swapped-digit round-trip consumer compared against frozen positional convention.
def wrong_roundtrip(x):return 25*(x%5)+5*(x//5%5)+(x//25)
assert any(wrong_roundtrip(x)!=x for x in S)
# Actual carry and modulo-83 consumers cannot be substituted for coordinatewise actions.
carry=[x+1 for x in range(83)];wheel=[(x+1)%83 for x in range(83)]
assert max(carry)==83 and set(wheel)==S
orbits=json.loads((D/'GROUP.json').read_text())['orbits'];lookup={x:i for i,o in enumerate(orbits) for x in o}
assert any(lookup[x]!=lookup[wheel[x]] for x in S)
# Omitted product consumer is rejected by the independently proved structural list.
actual=(D/'ELEMENTS.txt').read_text().splitlines(); omitted=actual[:-1];assert len(omitted)==431 and len(actual)==432 and set(omitted)!=set(actual)
print('wrong membership, reversed digits, carry, modulo wheel, omitted product rejected')
