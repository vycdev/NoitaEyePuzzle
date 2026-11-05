"""Clarify per-input outcome/status agreement on already sealed replay streams."""
from rt1037_common import *

clock('stage2 per-input comparison supplement')
receipt=read(R/'REPLAY1037.json');assert receipt['status']=='COMPLETE'
def category(status):
    if status in ('UNKNOWN','UNRESOLVED'):return 'CAP'
    if status in ('WITNESS_LIMIT','KEY','EXHAUSTIVE'):return 'KEY'
    return status
for row in receipt['recoveries']:
    new=row['summary'];old=row['historical_summary']
    row['same_output_presence']=bool(new['keys'])==bool(old['keys'])
    row['same_status_category']=category(new['status'])==category(old['status'])
    row['one_succeeds_other_caps']=bool((row['rebuilt']['owner_pass'] and category(old['status'])=='CAP') or
                                       (row['historical']['owner_pass'] and category(new['status'])=='CAP'))
    row['per_input_recovery_agreement']=(row['same_owner_grade'] and row['rebuilt']['correct']==row['historical']['correct']) if row['kind']=='positive' else row['same_output_presence']
receipt['comparison_supplement']='status synonyms normalized; negative output presence compared independently from positive owner grade; no searches rerun'
receipt['one_build_recovers_other_caps']=[x['name'] for x in receipt['recoveries'] if x['one_succeeds_other_caps']]
write(R/'REPLAY1037.json',receipt)
clock('stage2 comparison supplement complete')
