"""Record implementation of the existing overall hard stop; scientific settings unchanged."""
from ec1075_common import *
def main():
 write(R/'BUDGET_ENFORCEMENT1075.json',dict(before_stage2_or_stage3_plants=True,overall_frozen_seconds=12600,compute_cutoff_seconds=11700,reserved_for_recount_and_delivery_seconds=900,change='Implement existing global hard budget as min(per-call cap, remaining compute time). No model/key/domain/null/selector/source/gate change. A global-budget timeout is UNKNOWN and gate failure, never domain rejection. Nominal price1800timeout yields only an unsubmitted request draft and no complete coverage claim.',files=[pin(ROOT/'scripts/ec1075_run.py'),pin(ROOT/'scripts/ec1075_qualify.py')]))
 clock('budget_enforcement_pinned_before_stage2and3')
 checkpoint('pin existing global hard-budget enforcement and nominal price-cap request handling')
if __name__=='__main__':main()
