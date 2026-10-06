"""Independent exact matcher for a shared one-character null label."""
from __future__ import annotations
import time

class UnknownCap(RuntimeError):
    pass

def normalize_pg_text(text: str) -> str:
    import re, unicodedata
    starts = list(re.finditer(r"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", text, re.M))
    ends = list(re.finditer(r"^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", text, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError("expected exactly one ordered Gutenberg envelope")
    inner = text[starts[0].end():ends[0].start()]
    upper = unicodedata.normalize("NFC", unicodedata.normalize("NFC", inner).upper())
    return "".join(c for c in upper if c.isalpha())

def equal_gap_masks(source: str, max_gap: int, deadline: float | None = None) -> list[int]:
    masks: dict[str,int] = {}
    for i,c in enumerate(source):
        masks[c] = masks.get(c,0) | (1 << i)
    out = [0] * (max_gap + 1)
    for d in range(1,max_gap+1):
        if deadline is not None and time.monotonic() > deadline: raise UnknownCap("time cap building equality masks")
        bits = 0
        for mask in masks.values(): bits |= mask & (mask >> d)
        out[d] = bits
    return out

def local_options(cipher: list[int], source: str, gaps: list[int], deadline: float | None = None, cap: int = 5000):
    if not cipher or len(cipher) > len(source): return []
    locs: dict[int,list[int]] = {}
    for i,x in enumerate(cipher): locs.setdefault(x,[]).append(i)
    starts = (1 << (len(source)-len(cipher)+1))-1
    for places in locs.values():
        for pos in places[1:]:
            d=pos-places[0]
            if d >= len(gaps): raise ValueError("missing dynamic gap")
            starts &= gaps[d] >> places[0]
            if not starts: return []
    result=[]
    while starts:
        if deadline is not None and time.monotonic() > deadline: raise UnknownCap("time cap enumerating starts")
        bit=starts & -starts; s=bit.bit_length()-1; starts ^= bit
        mapping=tuple(sorted((label,source[s+positions[0]]) for label,positions in locs.items()))
        result.append((s,mapping))
        if len(result)>cap: raise UnknownCap("local match cap")
    return result

def match(cipher_bodies: list[list[int]], source: str, max_local: int=5000, max_joins: int=2_000_000, max_witnesses: int=1000, deadline: float|None=None):
    if not cipher_bodies or any(not b for b in cipher_bodies): return {"status":"INFEASIBLE", "witnesses":[]}
    max_gap=max(len(b)-1 for b in cipher_bodies)
    gaps=equal_gap_masks(source,max_gap,deadline)
    witnesses=[]; joins=0
    labels=sorted({x for b in cipher_bodies for x in b})
    for q in labels:
        options=[]
        for body in cipher_bodies:
            projected=[x for x in body if x!=q]
            opts=local_options(projected,source,gaps,deadline,max_local)
            if not opts: break
            options.append(opts)
        if len(options)!=len(cipher_bodies): continue
        order=sorted(range(len(options)),key=lambda i:len(options[i]))
        def visit(depth, mapping, starts):
            nonlocal joins
            if deadline is not None and time.monotonic()>deadline: raise UnknownCap("time cap joining")
            if depth==len(order):
                if len(set(mapping.values()))>=2:
                    witness=[None]*len(options)
                    for ix,s in zip(order,starts): witness[ix]=s
                    witnesses.append((q,tuple(witness),tuple(sorted(mapping.items()))))
                    if len(witnesses)>max_witnesses: raise UnknownCap("witness cap")
                return
            i=order[depth]
            for s,local in options[i]:
                joins+=1
                if joins>max_joins: raise UnknownCap("join cap")
                if all(k not in mapping or mapping[k]==v for k,v in local):
                    merged=dict(mapping); merged.update(local)
                    visit(depth+1,merged,starts+[s])
        visit(0,{},[])
    unique=sorted(set(witnesses))
    return {"status":"PASS", "witnesses":unique, "join_nodes":joins, "max_gap":max_gap}
