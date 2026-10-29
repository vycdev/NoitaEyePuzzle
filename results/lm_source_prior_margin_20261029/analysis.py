"""Frozen finite/extended-real metrics; infinities never become finite gains."""
import statistics
from common import *

def real(x):return float(x)
def safe(x):return x if math.isfinite(x) else ('+inf' if x>0 else '-inf')
def med(xs):return statistics.median(xs) if xs else None
def metrics(true,wrong):
    if not wrong:return dict(rank=None,tied_wrong=0,margin=None,fraction_beaten=None,demonstrated_first=False)
    best=max(wrong);margin=true-best if not (true==best and math.isinf(true)) else None
    return dict(rank=1+sum(x>true for x in wrong),tied_wrong=sum(x==true for x in wrong),margin=safe(margin) if margin is not None else None,fraction_beaten=sum(true>x for x in wrong)/len(wrong),demonstrated_first=true>best)
def gain(before,after):
    b=before['margin'];a=after['margin']
    return a-b if isinstance(a,(float,int)) and isinstance(b,(float,int)) else None
def monotonic(rows,field):
    groups={str(L):[r[field] for r in rows if r['walk_length']==L and isinstance(r[field],(int,float))] for L in (1,2,4,8,16)}
    ms={L:med(v) for L,v in groups.items()}
    return dict(medians=ms,counts={L:len(v) for L,v in groups.items()},passes=all(v is not None for v in ms.values()) and all(ms[str(x)]<=ms[str(y)] for x,y in zip((1,2,4,8),(2,4,8,16))))
def decision(cases):
    plants=[r for r in cases if r['kind']=='plant'];nulls=[r for r in cases if r['kind']=='null']
    pg=med([r['margin_gain'] for r in plants if r['margin_gain'] is not None]);ng=med([r['margin_gain'] for r in nulls if r['margin_gain'] is not None])
    wins=sum(r['plus']['demonstrated_first'] for r in plants)
    passed=len(plants)==8 and len(nulls)==4 and wins>=7 and pg is not None and pg>0 and ng is not None and ng<=pg/2
    return dict(passed=passed,plant_strict_first=wins,plants=len(plants),nulls=len(nulls),median_plant_margin_gain=pg,median_null_margin_gain=ng,median_base_margin=med([r['base']['margin'] for r in plants if isinstance(r['base']['margin'],(int,float))]),median_plus_margin=med([r['plus']['margin'] for r in plants if isinstance(r['plus']['margin'],(int,float))]),finite_plant_margin_gains=sum(r['margin_gain'] is not None for r in plants),finite_null_margin_gains=sum(r['margin_gain'] is not None for r in nulls))
