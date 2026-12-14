"""W773F eye statistics (the only script that reads eye glyph statistics). Usage: python -I eyes.py <out.json>"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w773flib as F
L = F.L
E = F.stats(L.EYES)
assert E["X"] == [4, 4, 4, 1] and E["S2"] == 53 and E["S3"] == 0 and E["S6"] == 13 and E["S5s"] == 1.0, E
assert E["M18"] == 13, E["M18"]
rel = []
rng = random.Random(773)
for _ in range(8):
    rel.append(F.stats(L.relabelled(rng)) == E)
out = {"eyes": E, "relabelled_identical": rel}
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(out)
