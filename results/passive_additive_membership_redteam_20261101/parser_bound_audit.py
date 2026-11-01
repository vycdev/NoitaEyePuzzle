"""DELIVERY-ONLY independent static schema audit; no engine or rerun.

This detects a frozen accounting failure. It does not repair or authorize it.
"""
import json
from pathlib import Path
def audit():
    d=Path(__file__).resolve().parent;s=json.loads((d/'schedule.json').read_text())
    rows=12*(40+2*6);events=12*(102+2*7);states=12*(5+83+83);cells=12*(25+6889+6889)
    # Count scalar leaves directly from the FROZEN full report schema:
    # selection/header4; source row 7*length+11; each kernel id/q/owner/p;
    # 120 histogram headers and624atoms;18 pair-mass headers/312atoms;
    #18decisions with12scalar leaves;12summary fields.
    leaves=4+(7*events+11*rows)+(36+states+2*cells)+(120*3+events+rows)+(18+events//2+rows)+(18*12)+12
    assert leaves==353914
    lawful_passes=3 # production.parse + C scalar traversal + worker.parse
    mutant_passes=2
    per_lawful=lawful_passes*leaves;per_mutant=mutant_passes*leaves
    assert per_lawful>s['full_bounds']['parser']
    fixed=sum(x['parser'] for x in s['fixed_components'].values())
    worst16=fixed+16*per_lawful
    assert worst16>s['limits']['parser']
    for name in ['coldA','coldB','mainA','mainB','suppress','global12']:
        receipt=json.loads((d/(name+'.json')).read_text());assert receipt['consumer']['scalar_checks']==leaves
    return dict(status='REQUIRED_PARSER_COMPONENT_BOUND_FAILED_DISCOVERED_AFTER_MAIN',audit_kind='independent literal schema arithmetic, not observed-cost rebate',frozen_report_scalar_leaves=leaves,lawful_passes=lawful_passes,mutant_passes=mutant_passes,lawful_scalar_visits=per_lawful,mutant_scalar_visits=per_mutant,frozen_per_catalogue_parser_bound=s['full_bounds']['parser'],excess_per_lawful_catalogue=per_lawful-s['full_bounds']['parser'],affected_executed_catalogues=['coldA','coldB','mainA','mainB'],strict_sixteen_equivalent_parser_bound=worst16,frozen_global_parser_limit=s['limits']['parser'],strict_excess=worst16-s['limits']['parser'],actual_six_catalogue_scalar_visits=4*per_lawful+2*per_mutant,scientific_main='EXECUTED_NUMERICALLY_NOT_COMPLIANT',no_repair_reseal_rerun=True,cadence_renewal=False,explanation='The frozen numeric loop sum and per-catalogue parser ceiling paid two complete scalar traversals. The lawful worker also deserializes its entire report to extract six masses. Its third pass was not explicitly included in that component. Actual six-catalogue aggregate slack cannot repair the required worst-case full-equivalent authorization.')
if __name__=='__main__':print(json.dumps(audit(),sort_keys=True))
