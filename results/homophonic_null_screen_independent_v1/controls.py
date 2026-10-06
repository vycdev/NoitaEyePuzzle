"""Fixed synthetic differential and normalization controls; no corpus I/O."""
import itertools, json, random, time
from pathlib import Path
from matcher import match, normalize_pg_text

SEED=2026100603
CASE_COUNT=250

def oracle(bodies, source):
    out=set(); labels=sorted({x for b in bodies for x in b})
    for q in labels:
        projected=[[x for x in b if x!=q] for b in bodies]
        if any(not b for b in projected): continue
        choices=[range(len(source)-len(b)+1) for b in projected]
        for starts in itertools.product(*choices):
            key={}; ok=True
            for body,s in zip(projected,starts):
                for x,c in zip(body,source[s:s+len(body)]):
                    if x in key and key[x]!=c: ok=False; break
                    key[x]=c
                if not ok: break
            if ok and len(set(key.values()))>=2:
                out.add((q,tuple(starts),tuple(sorted(key.items()))))
    return sorted(out)

def run():
    rng=random.Random(SEED); checked=0
    for _ in range(CASE_COUNT):
        alphabet="ABC"; source="".join(rng.choice(alphabet) for _ in range(rng.randint(4,8)))
        q=7; bodies=[]
        for _b in range(rng.randint(2,3)):
            start=rng.randrange(len(source)-1); length=rng.randint(2,min(5,len(source)-start))
            raw=[rng.randrange(4) for _ in range(length)]
            # Sometimes guarantee a planted mapping, sometimes leave arbitrary constraints.
            if rng.random()<0.7:
                raw=[ord(source[start+i])-65 for i in range(length)]
            insert=rng.randrange(length+1); raw.insert(insert,q); bodies.append(raw)
        got=match(bodies,source,max_witnesses=1000)
        expected=oracle(bodies,source)
        if got["status"]!="PASS" or got["witnesses"]!=expected:
            raise AssertionError(f"differential mismatch case {_}")
        checked+=1
    # A repeated-label gap of 116 proves the mask horizon is derived from body length.
    source="ABCD"*34
    longbody=[1000]+[1001+i for i in range(115)]+[1000,2000]
    got=match([longbody],source,max_witnesses=1000)
    longkey={1000:"A", **{1001+i:source[1+i] for i in range(115)}}
    planted=(2000, (0,), tuple(sorted(longkey.items())))
    if got["max_gap"]!=117 or planted not in got["witnesses"]:
        raise AssertionError("dynamic gap>114 planted witness failed")
    pg="header\n*** START OF THE PROJECT GUTENBERG EBOOK TEST ***\na\u0308 é ß I\u0307 λ\n*** END OF THE PROJECT GUTENBERG EBOOK TEST ***\nfooter"
    normalized=normalize_pg_text(pg)
    if normalized!="ÄÉSSİΛ": raise AssertionError(f"normalization mismatch: {normalized!r}")
    try: normalize_pg_text("*** START OF THE PROJECT GUTENBERG EBOOK A ***x*** END OF THE PROJECT GUTENBERG EBOOK A ***")
    except ValueError: pass
    else: raise AssertionError("malformed envelope accepted")
    return {"status":"PASS","seed":SEED,"differential_cases":checked,"long_gap":116,
            "long_body_length":len(longbody),"normalization_expected":"ÄÉSSİΛ","malformed_envelope_rejected":True}

if __name__=="__main__":
    result=run(); print(json.dumps(result))
    (Path(__file__).parent/"controls_result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
