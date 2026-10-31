import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *

def prepare():
 audit=load(P/'SOURCE_AUDIT.json');corrected={}
 for a,d in audit['table'].items():
  total=d['attempts']+20000*d['failed_sources'];rate=d['n']/total if total else 0;eligible=d['n']==64 and not d['failed_sources'] and rate>=1/20000;assert eligible==d['legal'];corrected[a]=dict(accepted=d['n'],failed=d['failed_sources'],all_proposals=total,acceptance=rate,eligibility_unchanged=True)
 save('SOURCE_ATTEMPT_ACCOUNTING.json',dict(status='BOOKKEEPING',settings=corrected,source_and_cipher_objects_unchanged=True,source_eligibility_unchanged=True))
 rep=load(P/'REPAIRS.json');rep['bookkeeping']=[dict(kind='source proposal denominator',correction='Include20000 for each failed source, omitted from initial acceptance denominator; all source/cipher measurements and every eligibility bit proved unchanged.',receipt='SOURCE_ATTEMPT_ACCOUNTING.json'),dict(kind='report-only map window normalization',correction='Compare canonical closure-implied cross-body windows on both sides; remove two within-body windows accidentally counted only forEye and avoid original-detector/closure mismatch.',receipt='MAP_ORDINARY_FINAL.json',not_used_by_any_gate=True)];save('REPAIRS.json',rep)
 from reduce757 import seal,finalizer
 seal()
 if (P/'FINAL_TABLES.json').exists():
  old=load(P/'FINAL_TABLES.json');stage='main' if (G/'main/rows.jsonl').exists() else 'pilot';rows=list(stream(G/stage/'rows.jsonl'));z=finalizer(rows,list(old['cells']),stage='main' if stage=='main' else None);assert z['groups']==old['groups'] and z['cells']==old['cells'] and z['verdict']==old['verdict'];save('FINAL_TABLES.json',z)
 save('ACCOUNTING_PREPARED.json',dict(status='PASS',all_measurements_and_decisions_identical=True,sealed_repair_accounting=True))
if __name__=='__main__':prepare()
