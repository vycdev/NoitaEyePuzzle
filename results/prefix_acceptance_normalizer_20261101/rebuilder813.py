"""Independent empty-storage semantic rebuild; no main engine/project/observer imports."""
import hashlib
from itertools import combinations
from fractions import Fraction
from common813 import *
from schema812 import validate
from backward813 import formula,tape,enumerate_tapes,observe,factors
from decision813 import certificate_row,fixture_decisions,validate_report
import micro_back813
import controls813

def build(bulk=None):
    ps=packets();rows=[];ledger=bulk.open('w') if bulk else None
    try:
        for d in load('DOMAIN.json')['rows']:
            p=ps[d['packet']];validate(p);theory=formula(p);fault=formula(p,True)
            count=ac=bad_eq=fd=0;total=Fraction(0);az=Fraction(0);fz=Fraction(0);digest=hashlib.sha256()
            # Verify retained base scope by backward pre-edit cell origins, independently.
            seen=set()
            for (i,j),t in zip(combinations(range(9),2),p['prefix']):
                stop=t+(t<min(p['lengths'][i],p['lengths'][j]))
                for k in range(stop):
                    for body in (i,j):
                        hits=[f for f in p['forks'] if f['at']==k and body in f['group']]
                        if not hits:seen.add(k)
            assert sorted(seen)==d['base']
            for h,w in enumerate_tapes(p,d):
                out=observe(p,h);ok,ss=factors(p,h)
                pred=all(h['edits'][i]['child'] in theory['safe'][i] for i in range(len(p['forks'])))
                mutant=all(h['edits'][i]['child'] in fault['safe'][i] for i in range(len(p['forks'])))
                assert out['accepted']==ok==pred
                for (i,j),t in zip(combinations(range(9),2),p['prefix']):
                    if any(out['output'][i][k]!=out['output'][j][k] for k in range(t)):
                        bad_eq+=1;break
                total+=w;count+=1;ac+=ok;fd+=mutant!=ok
                if ok:az+=w
                if mutant:fz+=w
                obj={'packet':p['id'],'tape':h,'weight':str(w),'sources':ss,'output':out['output'],'accepted':ok}
                line=canonical(obj)+'\n';digest.update(line.encode())
                if ledger:ledger.write(line)
            assert count==d['assignments'] and total==1 and az==Fraction(theory['Z']) and fz==Fraction(fault['Z'])
            stats={'assignments':count,'accepted_assignments':ac,'total_weight':str(total),'accepted_weight':str(az),
              'pre_split_equality_failures':bad_eq,'fault_Z':str(fz),'fault_disagreements':fd,
              'assignment_semantics_sha256':digest.hexdigest(),
              'equality_obligations':d['equality_obligations'],'inequality_obligations':d['inequality_obligations']}
            rows.append(certificate_row(p,stats,theory,tape,observe))
    finally:
        if ledger:ledger.close()
    mm=[micro_back813.run(m) for m in load('MICRO_DOMAIN.json')['domains']]
    controls=controls813.run(rows,ps,formula,tape,observe,factors,mm)
    obj={'label':'PREFIX_NORMALIZER_THEOREM','scope':'all WELL_FORMED LPS812-v1 and ORDER packets; owned ideal law only',
      'historical_provenance':'UNVERIFIED','packets':rows,'fixtures':fixture_decisions(rows,ps),
      'micro':mm,'controls':controls,'total_assignments':sum(r['assignments'] for r in rows),
      'fault_disagreements':sum(r['fault_disagreements'] for r in rows),'counterexample':'committed812 B-zero',
      'readable_Eye_text':False,'Eye_access':False}
    validate_report(parse(render(obj)));return obj
