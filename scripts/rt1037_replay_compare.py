"""Clarify per-input outcome/status agreement on already sealed replay streams."""
from rt1037_common import *
from rt1037_run import normalize
from rt1037_physical import grade

clock('stage2 per-input comparison supplement')
receipt=read(R/'REPLAY1037.json');assert receipt['status']=='COMPLETE'
prior=pin(R/'REPLAY1037.json')
write(G/'REPLAY1037_before_historical_schema_correction.json',receipt)
base=ROOT/'results/cl_ladder_1031_20261104'
protocols=read(base/'LADDER_PROTOCOL1031.json')['calls']+read(base/'OWNER_GATE_INPUT_SEAL1031.json')['calls']
byname={x['name']:x for x in protocols}
streams={}
for seal in ('LADDER_151_OUTPUT_SEAL1031.json','OWNER_GATE_OUTPUT_SEAL1031.json'):
    for item in read(base/seal)['outputs']:
        assert sha(item['path'])==item['sha256']
        streams[Path(item['path']).stem]=[json.loads(x) for x in Path(item['path']).read_text().splitlines()]
def category(status):
    if status in ('UNKNOWN','UNRESOLVED'):return 'CAP'
    if status in ('WITNESS_LIMIT','KEY','EXHAUSTIVE'):return 'KEY'
    return status
for row in receipt['recoveries']:
    new=row['summary'];old=row['historical_summary']
    original=byname[row['name']];packet=normalize(read(original['packet']['path']))
    historical=next((dict(x,keyword=x.get('keyword',x.get('w'))) for x in streams[row['name']] if 'q' in x and ('w' in x or 'keyword' in x)),None)
    answer=None
    if row['kind']=='positive':
        answer=read(original['answer']);answer['text']=answer.get('text',answer.get('source',{}).get('plaintext',answer.get('source',{}).get('text')))
    checked=grade(historical,packet,answer);checked.pop('text',None)
    row['historical']=checked
    row['same_owner_grade']=row['rebuilt']['owner_pass']==checked['owner_pass']
    rebuilt_rows=[json.loads(x) for x in Path(new['output']['path']).read_text().splitlines()]
    selected=next((x for x in rebuilt_rows if x.get('type')=='witness'),None)
    row['same_key']=bool(selected and historical and selected['keyword']==historical['keyword'] and selected['q']==historical['q'])
    row['same_output_presence']=bool(new['keys'])==bool(old.get('keys',old.get('hits',0)))
    row['same_status_category']=category(new['status'])==category(old['status'])
    row['one_succeeds_other_caps']=bool((row['rebuilt']['owner_pass'] and category(old['status'])=='CAP') or
                                       (row['historical']['owner_pass'] and category(new['status'])=='CAP'))
    row['per_input_recovery_agreement']=(row['same_owner_grade'] and row['rebuilt']['correct']==row['historical']['correct']) if row['kind']=='positive' else row['same_output_presence']
receipt['comparison_supplement']='status synonyms normalized; negative output presence compared independently from positive owner grade; no searches rerun'
receipt['historical_ladder151_passes']=sum(x['historical']['owner_pass'] for x in receipt['recoveries'] if x['group']=='ladder151')
receipt['historical_gate_positive_passes']=sum(x['historical']['owner_pass'] for x in receipt['recoveries'] if x['group']=='gate1031' and x['kind']=='positive')
receipt['one_build_recovers_other_caps']=[x['name'] for x in receipt['recoveries'] if x['one_succeeds_other_caps']]
receipt['historical_stream_schema_correction']='1031witness rows use w/q without type; summary uses hits. Both mapped explicitly on unchanged sealed streams.'
write(R/'REPLAY1037.json',receipt)
write(R/'HISTORICAL_SCHEMA_CORRECTION1037.json',dict(prior_receipt=prior,
      preserved_prior=pin(G/'REPLAY1037_before_historical_schema_correction.json'),
      explanation=receipt['historical_stream_schema_correction'],new_solver_calls=0,
      historical_ladder_passes=receipt['historical_ladder151_passes'],historical_gate_passes=receipt['historical_gate_positive_passes']))
clock('stage2 comparison supplement complete')
