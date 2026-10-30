"""Add audit links and the censored-cost conversion without changing any row."""
from common import *
import collections

def main():
    report=REPO/'notes/LANGUAGE_PRIOR_N9_CALIBRATION_FAST_20261030.md';raw=report.read_text();base='../results/language_prior_n9_calibration_fast_20261030/'
    bounds=read('POWER_COST_BOUNDS.json')['cohorts']['fresh']['lower'];audit=read('INDEPENDENT_RAW_GRADING.json')
    assert audit['status']=='PASS' and bounds['n_star_strictly_greater_than']==4096
    extra=f'''The fresh confidence-lower forecast is **n*>4096 and >{bounds['hours_strictly_greater_than']:.6f} compute hours**, censored at the unchanged exact-search cap. This is not a no-finite-n proof. [POWER_COST_BOUNDS.json]({base}POWER_COST_BOUNDS.json) contains this unit conversion. The pooled stop is specifically **78 ties > the 60-tie cap**, despite the affordable .691565-hour point estimate.

[Independent raw grading]({base}INDEPENDENT_RAW_GRADING.json) separately reconstructs all {audit['fresh_complete_packets']} fresh selection decisions, all {audit['fresh_graded_ties']} fresh and {audit['pooled_historical_ties']} historical B2 MAP grades, margins and posterior gains from sealed class rows. It also physically re-encrypts the planted witnesses in all {audit['historical_control_planted_witnesses']} saved control packets. Exact A normalization and an independent math.fsum B2 normalizer agree with the frozen grader.

'''
    before,tail=raw.rsplit('NEXT: ',1);updated=before+extra+'NEXT: '+tail
    # Every original line and every scientific table row is retained verbatim.
    assert not (collections.Counter(raw.splitlines())-collections.Counter(updated.splitlines()))
    assert [l for l in raw.splitlines() if l.startswith('|')]==[l for l in updated.splitlines() if l.startswith('|')]
    (ROOT/'generated/editorial_report_first.md').write_text(raw);report.write_text(updated)
    save('EDITORIAL_ADDITIONS.json',dict(existing_lines_and_table_order_preserved=True,scientific_outputs_unchanged=True,renderer_code_unchanged=True,repair_budget_used=0,report_sha256=digest(report),checkpoint=clock('editorial_validation_links_and_cost_bounds_checkpoint')))
if __name__=='__main__':main()
