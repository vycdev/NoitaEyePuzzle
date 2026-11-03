"""Consolidate extra universal coverage while preserving the original freeze."""
from alph969_common import *
def main():
 original=R/'COVERAGE.json';archive=R/'COVERAGE_DESIGNATED_BASE.json';assert not archive.exists(),'COVERAGE_ALREADY_CONSOLIDATED';archive.write_bytes(original.read_bytes());prior=read(archive);sup=read(R/'COVERAGE_SUPPLEMENT.json');assert sup['original_coverage_sha256']==sha(archive);additional={r['cell']:r for r in sup['rows']};rows=[]
 for r in prior['rows']:
  if r['cell']not in additional:rows.append(r);continue
  a=additional[r['cell']];rows.append(dict(cell=r['cell'],model=r['model'],alphabet=r['alphabet'],base_alphabet='A30',label='COVERED',treat_as_not_covered=False,cases=a['cases'],witness=None,argument=a['proof'],catalogue=a['catalogue'],historical_receipt=a['historical_receipt'],designated_A27_comparison='NOT_COVERED; original eight zero-preimage searches and separate witness retained in COVERAGE_DESIGNATED_BASE.json.'))
 write(original,dict(label='FROZEN_REVISED_UNIVERSAL_IDENTITY',rows=rows,counts=sup['effective_counts'],packet_content_accessed=False,initial_freeze_commit='1933d3c6f',initial_freeze_path=str(archive.relative_to(ROOT)),initial_freeze_sha256=sha(archive),additional_proof_sha256=sha(R/'COVERAGE_SUPPLEMENT.json'),revision='Additional A30P short-rule size30 identity found during Stage2, after original assigned A27 comparisons and gates started. Original comparison proof remains correct and byte-preserved. Pure universal key/plaintext renaming, no gate-output tuning or Eye access. All six covered cells receive zero new Eye credit. Revised effective coverage pushed before Stage3.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 print(canon(dict(counts=sup['effective_counts'],archive_sha256=sha(archive),effective_sha256=sha(original))))
if __name__=='__main__':main()
