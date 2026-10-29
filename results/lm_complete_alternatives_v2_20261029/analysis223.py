"""Predeclared strict ranks, non-vacuous contests, signed LLR summaries."""
import math,statistics
TOL=1e-10

def median(xs):return statistics.median(xs) if xs else None

def metrics(truth,scores):
    if not scores:return dict(rank=None,tied_wrong=0,strict_first=False,margin_nats=None,fraction_wrong_beaten=None,wrong_classes=0)
    return dict(rank=1+sum(x>truth+TOL for x in scores),tied_wrong=sum(abs(x-truth)<=TOL for x in scores),strict_first=all(truth>x+TOL for x in scores),margin_nats=truth-max(scores),fraction_wrong_beaten=sum(truth>x+TOL for x in scores)/len(scores),wrong_classes=len(scores))

def uniform_floor(counts):
    # Independent uniform ranks, conditional on actual contestant counts.
    probabilities=[1/(n+1) if n else 0 for n in counts]
    dist=[1.]
    for p in probabilities:
        nxt=[0.]*(len(dist)+1)
        for j,x in enumerate(dist):nxt[j]+=x*(1-p);nxt[j+1]+=x*p
        dist=nxt
    return sum(dist[7:]) if len(counts)==8 else None

def decision(cases):
    ps=[c for c in cases if c['kind']=='plant'];ns=[c for c in cases if c['kind']=='null']
    first=sum(c['plus']['strict_first'] for c in ps);nullfirst=sum(c['plus']['strict_first'] for c in ns)
    margins=[c['plus']['margin_nats'] for c in ps if c['plus']['margin_nats'] is not None]
    med=median(margins)
    passed=len(ps)==8 and len(ns)==4 and first>=7 and len(margins)==8 and med>TOL and nullfirst<=2
    return dict(passed=passed,plant_count=len(ps),null_count=len(ns),strict_first_plants=first,strict_first_nulls=nullfirst,median_plant_margin_nats=med,finite_margins=len(margins),uniform_rank_probability_at_least7=uniform_floor([c['wrong_classes'] for c in ps]))

def bits(rows):
    bins={}
    for r in rows:
        if r['hamming']<=0:continue
        bins.setdefault(r['hamming_bin'],[]).append(r)
    return {b:dict(classes=len(rs),differing_tokens=sum(r['hamming'] for r in rs),sum_llr_nats=sum(r['gap_nats'] for r in rs),pooled_bits_per_differing_token=sum(r['gap_nats'] for r in rs)/sum(r['hamming'] for r in rs)/math.log(2),median_bits_per_differing_token=median([r['gap_nats']/r['hamming']/math.log(2) for r in rs])) for b,rs in sorted(bins.items())}

def generator_pass(cases):
    counts={str(a):sum(c['wrong_classes']>=16 and c['total_seconds']<=240 for c in cases if c['a']==a) for a in (4,6)}
    return dict(passed=len(cases)==8 and all(v>=3 for v in counts.values()),productive_plants=counts,required='at least3of4 perA with>=16verified wrongclasses within240s')

def line_fit(points):
    if len(points)<3:return dict(slope=None,intercept=None,n=len(points),extrapolation98=None)
    x=[r['characters'] for r in points];y=[r['margin_nats'] for r in points];xm=sum(x)/len(x);ym=sum(y)/len(y);den=sum((v-xm)**2 for v in x)
    if not den:return dict(slope=None,intercept=None,n=len(points),extrapolation98=None)
    slope=sum((v-xm)*(w-ym) for v,w in zip(x,y))/den;intercept=ym-slope*xm
    # No conversion from ranking margin to98%-character accuracy is identified.
    return dict(slope=slope,intercept=intercept,n=len(points),extrapolation98=None,reason='A class-rank margin is not calibrated to character accuracy; no98% length estimate.')
