"""Post-seal independent aggregate audit; no changes to predeclared analysis."""
import json,hashlib,datetime
from fractions import Fraction
from pathlib import Path
O=Path(__file__).resolve().parent; G=O/'generated'
rows=[json.loads(s) for s in (G/'census.jsonl').read_text().splitlines()];z=json.loads((G/'aggregate.json').read_text())['result']; fields=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements'); tests=fields+('b','C6','S2')
for lang in ('en','fi','pooled'):
    subset=[r for r in rows if lang=='pooled' or r['language']==lang]
    assert z['E8_sensitivity'][lang]=={'n':len(subset),'onset':sum(r['onset'] for r in subset),'E8_only':sum(r['S2']>0 and 1000*r['early']<=227*r['S2'] for r in subset)}
    for o in (True,False):
        a=[r for r in subset if r['onset']==o];lab=str(o).lower();u=z['unknown_and_veto'][lang][lab]
        assert u['closures_unknown']==sum(r['closure_status']=='UNKNOWN' for r in a)
        assert u['triangle_veto']==sum(r['triangle_failures']>0 for r in a)
        assert z['all_hit_intersection'][lang][lab]==sum(all(r['hits'][k] for k in fields) for r in a)
        for k in ('b','C6','S2'):
            xs=sorted(Fraction(r[k]) for r in a); d=z['scalar_distributions'][lang][k][lab]
            assert d['n']==len(xs)
            if xs:assert [Fraction(d[x]) for x in ('min','median','max')]==[xs[0],(xs[(len(xs)-1)//2]+xs[len(xs)//2])/2,xs[-1]]
    for k in fields:
        on=[r for r in subset if r['onset']];off=[r for r in subset if not r['onset']];t=z['tables'][lang][k]
        assert t['onset_hit_miss']==[sum(r['hits'][k] for r in on),sum(not r['hits'][k] for r in on)]
        assert t['nononset_hit_miss']==[sum(r['hits'][k] for r in off),sum(not r['hits'][k] for r in off)]
        if on and off:assert Fraction(t['risk_difference'])==Fraction(t['onset_hit_miss'][0],len(on))-Fraction(t['nononset_hit_miss'][0],len(off))
ps={k:Fraction(z['tests'][k]['numerator'],z['tests'][k]['denominator']) for k in tests};order=sorted(tests,key=ps.get);prior=Fraction()
for rank,k in enumerate(order):
    prior=max(prior,min(Fraction(1),(9-rank)*ps[k]));a=z['tests'][k]['holm_adjusted'];assert Fraction(a['numerator'],a['denominator'])==prior
    assert z['tests'][k]['reject_at_0.01']==(prior<=Fraction(1,100))
b=(G/'aggregate.json').read_bytes();receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','counts_risk_difference_unknown_veto_e8_scalar_distributions':'PASS','independent_holm':'PASS','aggregate_sha256_after_interpretation':hashlib.sha256(b).hexdigest(),'aggregate_bytes':len(b)}
(O/'ADDITIONAL_AUDIT_257.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
