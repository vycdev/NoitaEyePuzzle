#!/usr/bin/env python3
"""Post-seal checks of other saved return summaries and full-body flatness."""
import collections,fractions,itertools,json,math,statistics
import pipeline as p
import evaluate
pred=json.loads((p.G/'sealed/predictions.json').read_text());packets,scores=evaluate.load_inputs(pred);sm=evaluate.score_join(pred,scores);pm={p.identity(x):x for x in packets};bad=[];count=0
for x in pred:
 ident=tuple(x['identity']);pkt=pm[ident];s=sm[ident];pt=pkt['pt'];out=pkt['S'];onsets=[]
 for i,j in itertools.combinations(range(len(pt)),2):
  stop=min(len(pt[i]),len(pt[j]));d=next((t for t in range(stop) if pt[i][t]!=pt[j][t]),None)
  if d is not None:
   first=next((lag for lag in range(1,min(32,stop-d-1)+1) if out[i][d+lag]==out[j][d+lag]),None)
   if first is not None:onsets.append(first)
 c=x['counts'];o=x['opportunities'];ranges=[(0,4),(4,8),(8,16),(16,32),(32,64)];s2=sum(c[:32]);hist=collections.Counter(itertools.chain.from_iterable(out));M=sum(map(len,out));flat=fractions.Fraction(83*sum(v*v for v in hist.values())-M*M,M)
 checks={'counts':[sum(c[a:b]) for a,b in ranges],'bin_opportunities':[sum(o[a:b]) for a,b in ranges],'S2':s2,'pairs_with_returns':len(onsets),'median_onset':statistics.median(onsets) if onsets else None,'E8':sum(c[:8])/s2 if s2 else None,'P8':sum(t<=8 for t in onsets)/len(onsets) if onsets else None,'b':x['b'][0]/x['b'][1],'C6':x['C6'][0]/x['C6'][1],'flat_fraction':[flat.numerator,flat.denominator],'flatness':float(flat)}
 for field,actual in checks.items():
  expected=s[field];same=math.isclose(actual,expected,rel_tol=1e-12,abs_tol=1e-12) if isinstance(actual,float) and isinstance(expected,(int,float)) else actual==expected
  if not same:bad.append([list(ident),field,actual,expected])
  count+=1
p.dump(p.G/'extra_audit.json',{'checks':count,'discrepancies':bad});print(json.dumps({'checks':count,'discrepancies':bad}));assert not bad
