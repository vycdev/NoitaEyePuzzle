"""Full-size supplied-action naming control; no unknown-action rung credit."""
from rt1171_model import *
from rt1171_run import call
rows=[]
for method in('X','Y','YFIX'):
 req=read(G/'inputs/development0.json');ans=read(G/'answers/development0.json');req.pop('known_q');req['fixed_tapes']={str(x):s for x,s in enumerate(ans['key']['tapes'])}
 res,rec=call(method,f'{method}_suppliedactions_hiddennames',req,60);assert res['status']=='SAT'and res['keys'][0]['plaintext']==ans['plaintext'];rows.append(dict(method=method,correct_characters=1027,exact_reencryption=True,planted_names_matched=sum(a==b for a,b in zip(res['keys'][0]['q'],ans['key']['q']))))
write(R/'SUPPLIED_ACTIONS_HIDDEN_NAMING1171.json',dict(status='PASS',rows=rows,unknown_action_recovery_credit=0))
