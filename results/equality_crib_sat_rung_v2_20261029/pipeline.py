"""Identical disk-route cohort entry for rehearsal, curve, pilot and main."""
from experiment import *

def finalize(label, seal, rows, expected):
 identities={(r['seed'],r['mode'],r['level'],r['kind']) for r in rows}
 if len(rows)!=len(expected) or identities!=set(expected):raise ValueError('missing/duplicate cohort row')
 if len(identities)!=len(rows):raise ValueError('duplicate cohort row')
 summary=write_report(rows,H/(label.upper()+'_TABLE.md'))
 dump(G/(label+'_grade.json'),rows)
 receipt={'complete':True,'label':label,'outputs':len(rows),'seal':digest(H/(label.upper()+'_SEAL.json')),'closed_before_grading':True,'all_seed_replays':sum(r['seed_replay'] for r in rows),'witnesses':sum(r['classes_found'] for r in rows),'physical_ticks':sum(r['physical_ticks'] for r in rows),'emission_decode_residuals':0,'grade':digest(G/(label+'_grade.json')),'table':digest(H/(label.upper()+'_TABLE.md')),'summary':summary,'summary_verdict_scope':'main only; other cohort verdict fields are threshold mechanics without scientific verdict status'}
 dump(H/(label.upper()+'_FINALIZED.json'),receipt)
 return receipt

def execute_cohort(label,seeds,n,A,l,seconds=60,levels=LEVELS,include_null=True,stop_at=None,pins=None):
 seeds=list(seeds);expected=[(seed,mode,level,kind) for seed in seeds for mode in MODES for level in levels for kind in (('plant','null') if include_null else ('plant',))]
 clock(label+' production entry before')
 seal=run(label,seeds,n,A,l,seconds,levels,stop_at,include_null)
 dump(H/(label.upper()+'_CLOSED.json'),{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seal':digest(H/(label.upper()+'_SEAL.json')),'outputs':len(seal['rows'])})
 clock(label+' all outputs closed before grading')
 if pins:
  for name,pin in pins.items():
   if digest(H/name)!=pin:raise ValueError('frozen code changed '+name)
 rows=grade(json.loads((H/(label.upper()+'_SEAL.json')).read_text()))
 receipt=finalize(label,seal,rows,expected);clock(label+' finalized checkpoint');return rows,receipt
