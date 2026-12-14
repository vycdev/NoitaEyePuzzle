"""Added after the main run (rule fixed before running): first-symbol necessary condition under four orientations of
the reader draw. The first body symbol is read from the unchanged deck D, so for any later key material the c1 frame
needs D-slot 54 (card 66) to be a reader, and the c3 frame needs slots 49 and 6 (cards 48, 49)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w697lib as L
res = {}
for name, cur in (('singleton deal, cursor 1914101305', L.H83), ('82-draw deal, cursor 278659395', L.H82)):
    sh = L.Stream(cur, 'poro').shuffle(L.I83, 0)
    inv = [0] * 83
    for j, c in enumerate(sh): inv[c] = j
    for oname, lst in (('first A of shuffle', sh), ('last A of shuffle (reversed)', sh[::-1]),
                       ('first A of inverse', inv), ('last A of inverse (reversed)', inv[::-1])):
        for A in (27, 30):
            rd = set(lst[:A])
            res['%s | %s | A=%d' % (name, oname, A)] = dict(c1_ok=54 in rd, c3_ok_E1W1E2=49 in rd, c3_ok_others=6 in rd)
for k, v in res.items(): print(k, v)
json.dump(res, open(os.path.join(L.HERE, 'orient.json'), 'w'), indent=1)
