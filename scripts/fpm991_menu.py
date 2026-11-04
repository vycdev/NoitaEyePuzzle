"""New consumer of existing980/944 menus; never invents crib continuations."""
from fpm991_common import *
from fpm991_ladder import SHAPES

def menus(rung):
    idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')
    real=[json.loads(s)for s in (ROOT/idx['A27_real']['path']).read_text().splitlines()]
    decoy=[json.loads(s)for s in (ROOT/idx['A27_decoy']['path']).read_text().splitlines()]
    if rung!='1X':return real,decoy
    natural=read(ROOT/'results/form_templates_20261102/generated/MENU.json')['alphabets']['27']
    # A frozen2000 entry ceiling permits the existing200decoys to supply10%.
    # Deduplicate by actually supplied prefixes,980first then944file order.
    chosen=[];seen=set()
    for origin,entries in [('980',real),('944',natural)]:
        for e in entries:
            prefix=[(s or '')[:n]for s,n in zip(e['prefixes'],OPEN)]
            sig=tuple(prefix)
            if sig in seen:continue
            seen.add(sig);chosen.append(dict(id=origin+':'+str(e['id']),prefixes=prefix,origin=origin))
            if len(chosen)==2000:break
        if len(chosen)==2000:break
    assert len(chosen)>=500 and len(decoy)>=math.ceil(.1*len(chosen))
    return chosen,decoy

def crib(entry,rung):
    return [[ABC.index(c)for c in (s or '')[:n]]for s,n in zip(entry['prefixes'],SHAPES[rung])]
