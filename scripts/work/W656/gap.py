"""Close the one unsplit cell with path merging instead of splitting."""
from uniform import build, load, rng, cpu, distinct, save, rows, verify, supported
arcs = {(x,y) for b in load() for x,y in zip(b,b[1:])}
start = cpu()
for i in range(256):
    bank = build([],[],arcs,19,475,rng('gap',i))
    if bank:
        p = rows(bank,83,False)
        verify(p,arcs,83,19,False)
        assert distinct(p) and supported(bank,arcs-{(66,5)})
        assert all(len(g)==25 for g in bank)
        save('gap',dict(triples=bank,attempt=i,cpu=cpu()-start))
        print(i,cpu()-start)
        break
else:
    raise RuntimeError
