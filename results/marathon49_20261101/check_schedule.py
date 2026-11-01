"""Separately written long-addition checker; NEVER authorizes science here."""
import json
from pathlib import Path


def check(path):
    s = json.loads(Path(path).read_text())
    required = {
        'six_actual_per_screen', 'eight_ADDITIONAL_unused_per_screen',
        'sixteen_equivalent_pre_main', 'scientific_components',
        'administrative_caps', 'selected_screens', 'scientific_authorization'
    }
    if required.difference(s):
        raise ValueError('OMITTED_REQUIRED_RESERVE_OR_COMPONENT_FIELDS')
    if s['proposals'] != s['new'] + s['unresolved'] + s['extension']:
        raise ValueError('PROPOSAL_PARTITION')
    eligible = 2*s['new'] >= s['proposals']
    if eligible or s['selected_screens'] or s['scientific_authorization']:
        raise ValueError('CATALOGUE_STOP_CANNOT_AUTHORIZE_SCIENCE')
    if s['scientific_budget_certificate'] != 'NOT_REACHED_NO_SELECTION':
        raise ValueError('ZERO_WORK_IS_NOT_A_SCIENTIFIC_RESERVE_CERTIFICATE')
    if any(s['scientific_components'].values()):
        raise ValueError('UNAUTHORIZED_SCIENTIFIC_WORK')
    a = s['administrative_caps']
    # Long addition, deliberately separate from the supervisor's measured sums.
    terms = [a['fixed_inclusive_unmetered_cpu_seconds']]
    for _ in range(a['maximum_owned_children']):
        terms.append(a['cpu_seconds_per_child'])
    terms.append(a['supervisor_cpu_seconds'])
    ceiling = 0
    for x in terms:
        if type(x) is not int or x < 0:
            raise ValueError('BAD_LITERAL_CPU_TERM')
        ceiling += x
    if ceiling > s['global_caps']['inclusive_cpu_seconds']:
        raise ValueError('INCLUSIVE_CPU_CAP')
    if a['role_phrases']*a['input_bytes'] > a['role_character_visits']:
        raise ValueError('UNPAID_ROLE_REREAD')
    if a['hash_byte_visits'] < a['input_bytes']:
        raise ValueError('UNPAID_INPUT_HASH')
    # This checker does not have any per-scientific-catalogue charge schedule.
    # It must fail closed rather than interpreting zero rows as eight reserves.
    return dict(administrative_bound_pass=True, scientific_authorization=False,
                scientific_accounting='NOT_REACHED_NO_SELECTION',
                inclusive_admin_cpu_ceiling=ceiling,
                minimum_new=(s['proposals']+1)//2,
                actual_new=s['new'], unresolved_not_promoted=s['unresolved'],
                optimistic_new=s['new']+s['unresolved'],
                selection='MANDATORY_CATALOGUE_ONLY_PARTIAL',
                unused_scientific_reserves='NOT_FUNDED_OR_CLAIMED')
