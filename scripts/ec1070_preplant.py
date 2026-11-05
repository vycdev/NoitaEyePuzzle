"""Seal the tested implementation and report-only language card before plants."""
from ec1070_campaign import *
def main():
 clock('stage1_preplant_freeze')
 rows=read(R/'CONTROLS1070.json')['machines'];assert len(rows)==15
 for p in read(R/'PINS1070.json')['files']:assert sha(ROOT/p['path'])==p['sha256'],p['path']
 for item in read(R/'PINS1070.json')['copies']:
  original=(ROOT/item['original']['path']).read_text().splitlines();copy=(ROOT/item['copy']['path']).read_text().splitlines();assert original[0]==copy[1];assert [s for s in original if not s.startswith('from na1058_common import')and not s.startswith('from m82_1061_common import')]==copy[1:]
 indep=read(R/'INDEPENDENT_ADMISSIBILITY1070.json')['machines']
 for r in rows:
  if r['machine']in NA:
   z=next(x for x in indep if x['machine']==r['machine']);assert z['admissible_keys']==r['lawful_domain'];assert z['admissible_core_keys']==r['lawful_core_keys']
 books=[fetch(bid)for bid in [11,84]]
 from ec1070_readability import model
 model()
 controls=read(R/'ENGINE_FREEZE1070.json');assert sha(G/'ec1070_engine')==controls['engine']['sha256']
 write(R/'CAMPAIGN_FREEZE1070.json',dict(before_any_plant=True,engine_freeze=pin(R/'ENGINE_FREEZE1070.json'),independent_admissibility=pin(R/'INDEPENDENT_ADMISSIBILITY1070.json'),files=[pin(ROOT/f'scripts/{n}')for n in ['ec1070_campaign.py','ec1070_readability.py','ec1070_run.py','ec1070_preplant.py']],language_training_books=books,language_table=pin(G/'readability27.npy'),readability_rule='Unchanged1061 A27v3, report-only; never selects/prunes keys. All legal text emissions retained.',key_prior='1058: uniform admissible core times uniform q0..82, no rejection/redraw; other machines uniform full nominal integer domain. Exact original admissibility unchanged.',control_development='Initial qualification mistakenly sampled nominal1058 keys; these diagnostics check raw mechanics only; lawful controls supplied after complete domain census. No failed valid-key control regraded. Three zero-lawful-domain machines remain CONTROL_FAIL; cannot generate a legal full-size plant without changing frozen recipe.',controls_summary=[dict(machine=r['machine'],status=r['status'],raw_fullsize_roundtrip=r['raw_fullsize_roundtrip'],fullsize_key_lawful=r['fullsize_key_lawful'],fault_classes_caught=r['fault_classes_caught'])for r in rows],source_preflight='Before plants only: English header,25000normalized characters,>=.45 fraction of nonempty lines longer than55characters, first4 eligible in each immutable8candidate pool. All source/raw/normalized/collapsed hashes disjoint from foreign union. Pilot/gate books distinct and unique per machine.',pilot_and_gate='Both4/4 exact and all9bodies reencrypt, all4nulls zero legal emissions, all8outputs pushed before answers. No Eye call after failed/capped cohort.',nulls='Common83-label bijections; all observed equality/isomorph structure exactly transported. No claim of null exchangeability or copy truth.'))
 checkpoint('freeze tested census implementation, independent lawful domains and report-only v3 card before plants')
 clock('stage1_preplant_complete')
if __name__=='__main__':main()
