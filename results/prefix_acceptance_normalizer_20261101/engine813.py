"""Main complete retained-domain science; literal812 forward observer as oracle."""
import hashlib,time
from fractions import Fraction
from common813 import *
from schema812 import validate,PAIRS
from observer812 import observe
from project813 import classify,complete,assignments,prefix_cells,preedit_base_coordinates
from decision813 import certificate_row,fixture_decisions,validate_report
import micro813
import controls813

def build(bulk=None):
    ps=packets();domain=load('DOMAIN.json');rows=[]
    ledger=bulk.open('w') if bulk else None
    try:
        for d in domain['rows']:
            p=ps[d['packet']];validate(p)
            assert preedit_base_coordinates(p)==d['base']
            theory=classify(p);fault=classify(p,True);digest=hashlib.sha256()
            n=accepted=failures=disagreements=0;mass=Fraction(0);amass=Fraction(0);fweight=Fraction(0)
            for h,w in assignments(p,d):
                out=observe(p,h);good,sources=prefix_cells(p,h)
                pred=all(e['child'] in s for e,s in zip(h['edits'],theory['safe']))
                mutant=all(e['child'] in s for e,s in zip(h['edits'],fault['safe']))
                assert good==out['accepted']==pred
                if any(out['output'][i][:t]!=out['output'][j][:t] for (i,j),t in zip(PAIRS,p['prefix'])):failures+=1
                n+=1;accepted+=pred;mass+=w
                if pred:amass+=w
                if mutant:fweight+=w
                disagreements+=pred!=mutant
                record={'packet':p['id'],'tape':h,'weight':str(w),'sources':sources,'output':out['output'],'accepted':pred}
                line=canonical(record)+'\n';digest.update(line.encode())
                if ledger:ledger.write(line)
            assert n==d['assignments'] and mass==1 and amass==Fraction(theory['Z']) and fweight==Fraction(fault['Z'])
            stats={'assignments':n,'accepted_assignments':accepted,'total_weight':str(mass),'accepted_weight':str(amass),
              'pre_split_equality_failures':failures,'fault_Z':str(fweight),'fault_disagreements':disagreements,
              'assignment_semantics_sha256':digest.hexdigest(),
              'equality_obligations':d['equality_obligations'],'inequality_obligations':d['inequality_obligations']}
            rows.append(certificate_row(p,stats,theory,complete,observe))
    finally:
        if ledger:ledger.close()
    micros=[micro813.run(m) for m in load('MICRO_DOMAIN.json')['domains']]
    controls=controls813.run(rows,ps,classify,complete,observe,prefix_cells,micros)
    result={'label':'PREFIX_NORMALIZER_THEOREM','scope':'all WELL_FORMED LPS812-v1 and ORDER packets; owned ideal law only',
      'historical_provenance':'UNVERIFIED','packets':rows,'fixtures':fixture_decisions(rows,ps),
      'micro':micros,'controls':controls,'total_assignments':sum(r['assignments'] for r in rows),
      'fault_disagreements':sum(r['fault_disagreements'] for r in rows),'counterexample':'committed812 B-zero',
      'readable_Eye_text':False,'Eye_access':False}
    assert parse(render(result))==result;validate_report(parse(render(json.loads(json.dumps(result)))))
    return result
