"""Measure distinguishability in Finnish K independently of the wire."""
from collections import Counter, defaultdict
from itertools import combinations
import json
import re
from time import perf_counter
from unicodedata import normalize
from replay import ROOT, ABC, code
from pathlib import Path

def analyze():
    start = perf_counter()
    s = normalize("NFC",Path("data/reference_texts/kalevala_finnish_pg7000.txt").read_text())
    text = s[s.index("  Ensimmäinen runo"):s.index("*** END OF")]
    runs = re.split(r"^ +\w+ runo *$",text,flags=re.MULTILINE)[1:]
    assert len(runs)==50
    forms = Counter()
    adjacent = Counter()
    freq = Counter()
    pairs = Counter()
    classes = dict(zip(ABC,"".join("BFNC"[x-1] for x in code(ABC))))
    def category(a,b):
        if a==b:
            return "repeat"
        if classes[a]==classes[b]:
            return "CC" if classes[a]=="C" else "VV same"
        if "C" in (classes[a],classes[b]):
            return "CV"
        if "N" in (classes[a],classes[b]):
            return "neutral/harmonic"
        return "front/back"

    k = json.loads((ROOT/"screen.json").read_text())["K"]
    for i,r in enumerate(runs):
        tokens = re.findall(r"[^\W\d_]+",r.upper())
        forms.update(tokens)
        letters = "".join(tokens)
        assert len(letters)==k["lengths"][i]
        f = Counter(letters)
        freq.update(f)
        adjacent.update(a+b for a,b in zip(letters,letters[1:]))
        for a,b in combinations(f,2):
            pairs[category(a,b)] += f[a]*f[b]
        pairs["repeat"] += sum(v*(v-1)//2 for v in f.values())
    assert freq==k["letters"] and adjacent==k["adjacent"]
    assert sum(pairs.values())==sum(x*(x-1)//2 for x in k["lengths"])
    def tabulate(gen):
        result = Counter()
        for a,b,n in gen:
            result[category(a,b)] += n
        return result
    # Compare word types once, independent of how often the spelling occurs.
    holes = defaultdict(list)
    for w in sorted(forms):
        for i in range(len(w)):
            holes[(w[:i],w[i+1:])].append(w[i])
    minimal = Counter()
    examples = {}
    singles = Counter()
    for (l,r),letters in holes.items():
        for a,b in combinations(letters,2):
            key = category(a,b)
            minimal[key] += 1
            if len(l+r)>=3:
                x,y = l+a+r,l+b+r
                examples[key] = max(examples.get(key,(0,"","")),(min(forms[x],forms[y]),x,y))
        # Count doubled spellings versus their single counterpart, no triple runs.
        for a in letters:
            if not l.endswith(a) and not r.startswith(a) and l+a+a+r in forms:
                singles[classes[a]] += 1
    return dict(letters=sum(freq.values()),types=len(freq),absent=sorted(set(ABC)-set(freq)),
                class_counts=dict(Counter(classes[x] for x in freq.elements())),
                inventory=tabulate((a,b,1) for a,b in combinations(ABC,2)),
                used=tabulate((a,b,1) for a,b in combinations(freq,2)),pairs=pairs,
                adjacent=tabulate((a,b,n) for (a,b),n in adjacent.items()),forms=len(forms),
                tokens=sum(forms.values()),minimal=minimal,examples=examples,quantity=singles,
                seconds=perf_counter()-start)

if __name__=="__main__":
    result = analyze()
    print(result)
    (ROOT/"verse.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
