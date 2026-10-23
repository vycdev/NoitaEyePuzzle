"""Exhaust only two structural affine slopes for each named public phrase.

These are discrepancy maps between aligned occurrences, NOT per-letter keys,
decks, plaintext guesses, or a recovery/gate rerun. Rejecting every slope by a
forced coordinate collision proves no injective embedding. A survivor is only
UNKNOWN here: no complete injective coordinate assignment is sought or output.
"""
from collections import Counter
import itertools
import json
import time

from solitaire83_and_affine_audit import OUT, save, sha, check_time
from affine_isomorph_audit import direct_certificates


def add_row(basis, row, modulus=83):
    row={k:v%modulus for k,v in row.items() if v%modulus}
    while row:
        col=min(row)
        if col not in basis:
            inv=pow(row[col],-1,modulus)
            basis[col]={k:v*inv%modulus for k,v in row.items()}
            return
        factor=row[col]
        for k,v in basis[col].items():
            new=(row.get(k,0)-factor*v)%modulus
            if new:row[k]=new
            else:row.pop(k,None)


def coordinate_rows(basis,nletters,ncols,modulus=83):
    free=[c for c in range(ncols) if c not in basis]
    value={c:{i:1} for i,c in enumerate(free)}
    for c in sorted(basis,reverse=True):
        row={}
        for k,factor in basis[c].items():
            if k==c:continue
            for j,v in value[k].items():
                new=(row.get(j,0)-factor*v)%modulus
                if new:row[j]=new
                else:row.pop(j,None)
        value[c]=row
    return [tuple(sorted(value[c].items())) for c in range(nletters)]


def equation_rows(pairs,slope,li,intercept_col):
    for x,y in pairs:
        row={intercept_col:-1}
        row[li[y]]=row.get(li[y],0)+1
        row[li[x]]=row.get(li[x],0)-slope
        yield row


def forced_collision(maps,slopes):
    letters=sorted({v for m in maps for pair in m for v in pair});li={v:i for i,v in enumerate(letters)}
    basis={};ncols=len(letters)+len(maps)
    for i,(pairs,a) in enumerate(zip(maps,slopes)):
        for row in equation_rows(pairs,a,li,len(letters)+i):add_row(basis,row)
    rows=coordinate_rows(basis,len(letters),ncols)
    seen={}
    for c,row in zip(letters,rows):
        if row in seen:return [seen[row],c]
        seen[row]=c
    return None


def controls():
    import random
    rng=random.Random(2026102303);coords=list(range(83));rng.shuffle(coords);inv={v:i for i,v in enumerate(coords)}
    maps=[[(x,inv[(a*coords[x]+b)%83]) for x in range(50)] for a,b in ((3,7),(4,11))]
    assert forced_collision(maps,[3,4]) is None
    assert forced_collision([[(0,0),(1,1),(2,3)]],[1]) is not None
    assert forced_collision([[(0,0),(1,1),(2,3)]],[2]) is not None
    # Independent equation-substitution check against supplied public coordinates.
    for pairs,a,b in zip(maps,(3,4),(7,11)):
        assert all((coords[y]-a*coords[x]-b)%83==0 for x,y in pairs)
    return dict(status="PASS",public_known_coordinates_checked=True,positive_true_slopes_not_rejected=True,
                negative_forced_merge=True,seed=2026102303,no_original_key_recovery=True,gate_credit=0)


def main():
    assert not (OUT/"AFFINE_SLOPES.json").exists()
    checked=controls()
    data=json.loads((OUT/"AFFINE.json").read_bytes())
    packet=data["packets"]["community_tail_phrases"]["maps"]
    # Exactly three occurrences, no alignment mining or alternative boundaries.
    # For set2 and set3, the third relative map is implied by these first two.
    names=("isomorph_set_2","isomorph_set_3")
    save("AFFINE_SLOPES_DECLARATION.json",dict(controls=checked,phrases=names,slopes=list(range(1,83)),
        source_sha256=sha(__import__("pathlib").Path(__file__).read_bytes()),
        no_coordinate_assignments_sought=True,budget_seconds=600,
        verdict="All slope pairs forced to merge distinct labels proves conditional impossibility. Survivors do not certify an injective solution; no key/deck recovered."))
    start=time.monotonic();results=[];qr={x*x%83 for x in range(1,83)}
    for name in names:
        chosen=[p for p in packet if p["name"] in (name+"_0_1",name+"_0_2")]
        assert len(chosen)==2
        maps=[p["map"] for p in chosen];rejects=Counter();survive=Counter();receipts=[];capped=False
        for a,b in itertools.product(range(1,83),repeat=2):
            check_time()
            if time.monotonic()-start>=600:
                capped=True;break
            collision=forced_collision(maps,[a,b]);family="both_QR" if a in qr and b in qr else "other"
            if collision:rejects[family]+=1
            else:survive[family]+=1
            receipts.append([a,b,collision])
        results.append(dict(phrase=name,maps=[p["name"] for p in chosen],equations=maps,executed=len(receipts),
                            rejected=dict(rejects),surviving_not_certified=dict(survive),capped=capped,receipts=receipts))
        print(json.dumps({k:v for k,v in results[-1].items() if k not in ("equations","receipts")}),flush=True)
        if capped:break
    save("generated/AFFINE_SLOPE_ROWS.json",dict(elapsed_seconds=time.monotonic()-start,results=results,
                                 all_slopes_count=6724,all_QR_slopes_count=1681,unknown_key_recovery_runs=0,gate_credit=0))
    # Full per-slope rows are generated evidence, outside the compact commit.
    raw=(OUT/"generated/AFFINE_SLOPE_ROWS.json").read_bytes()
    compact=json.loads(raw)
    for row in compact["results"]:
        row.pop("receipts")
        row["per_slope_rows"]="generated/AFFINE_SLOPE_ROWS.json"
    compact["bulk_receipt"]=dict(path="generated/AFFINE_SLOPE_ROWS.json",bytes=len(raw),sha256=sha(raw))
    save("AFFINE_SLOPES.json",compact)


if __name__=="__main__":main()
