"""Corrected audit supplement, retaining the initially exposed inventory intact."""
from an1063_stage0 import *
def main():
    clock('corrected_freshness_before');inv=audit('CORRECTED1063')
    old=read(R/'RESERVATIONS1063.json');clashes=sorted(set(old['reserved_ids'])&set(inv['ids']))
    # This step is excluded from the audit step set, so own reservation is not a clash.
    write(R/'FRESHNESS_CORRECTED1063.json',dict(status='PASS' if not clashes else 'COLLISION',audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},reserved_source_collisions=clashes,protected_aliases_excluded_before_listing=True,initial_exposure=pin(R/'PRECHECK1063.json'),initial_inventory_preserved=old['audit']['inventory']))
    assert not clashes,('Newly discovered reservation collision; do not plant from affected source IDs',clashes)
    clock('corrected_freshness_checkpoint',observations=inv['observations'])
if __name__=='__main__':main()
