print('794_PIPELINE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import json,re
import criterion794 as C

LABELS=['FAILED_CONTROL','INPUT_LIMITED','INCOMPLETE','PILOT_WEAK',
        'CRITERION_COMPLETE','CRITERION_PARTIAL']
def finalize(s):
    required={'controls_pass','input_complete','stages_complete','pilot_pass',
              'proof_complete','exhaustive_agreement','actual_generator_complete'}
    if not required<=s.keys():raise ValueError('missing finalizer state')
    if not s['controls_pass']:label='FAILED_CONTROL'
    elif not s['input_complete']:label='INPUT_LIMITED'
    elif not s['stages_complete']:label='INCOMPLETE'
    elif not s['pilot_pass']:label='PILOT_WEAK'
    elif s['proof_complete'] and s['exhaustive_agreement'] and s['actual_generator_complete']:
        label='CRITERION_COMPLETE'
    else:label='CRITERION_PARTIAL'
    return dict(label=label,family_points=0,actual_key_bits=0,recovery_credit=0)

def report(row,final):
    return '\n'.join([
      '# K0 support criterion receipt',
      '|id|proposal-language possible|seeded generator|acceptance probability|cap success probability|',
      '|---|---|---|---|---|',
      '|'+str(row['id'])+'|'+str(row['proposal_language_possible']).lower()+'|'+row['seeded_generator_verdict']+'|'+row['acceptance_probability']+'|'+row['cap_success_probability']+'|',
      'FINAL_LABEL: '+final['label'],
      'FAMILY_POINTS: 0','ACTUAL_KEY_BITS: 0','RECOVERY_CREDIT: 0',
      'CAP_IS_PROOF: false','EXISTENCE_IS_LIKELIHOOD: false',''])

def parse_report(text):
    lines=text.splitlines()
    data=[s for s in lines if s.startswith('|')][2:]
    if len(data)!=1:raise ValueError('wrong rendered data count')
    fields=data[0].split('|')[1:-1]
    if len(fields)!=5:raise ValueError('wrong rendered columns')
    if fields[1] not in ('true','false'):raise ValueError('not a Boolean')
    def one(k):
        v=[s[len(k)+2:] for s in lines if s.startswith(k+': ')]
        if len(v)!=1:raise ValueError('missing/duplicate rendered field '+k)
        return v[0]
    label=one('FINAL_LABEL')
    if label not in LABELS:raise ValueError('unknown label')
    return dict(id=fields[0],proposal_language_possible=fields[1]=='true',
       seeded_generator_verdict=fields[2],acceptance_probability=fields[3],
       cap_success_probability=fields[4],label=label,
       family_points=int(one('FAMILY_POINTS')),actual_key_bits=int(one('ACTUAL_KEY_BITS')),
       recovery_credit=int(one('RECOVERY_CREDIT')),cap_is_impossibility_proof=one('CAP_IS_PROOF')=='true',
       existence_is_likelihood=one('EXISTENCE_IS_LIKELIHOOD')=='true')

def chain(text,state):
    x=C.parse(text)
    row=json.loads(json.dumps(C.decide(x),allow_nan=False))
    f=finalize(json.loads(json.dumps(state)))
    rendered=report(row,f)
    return x,row,f,rendered,parse_report(rendered)
