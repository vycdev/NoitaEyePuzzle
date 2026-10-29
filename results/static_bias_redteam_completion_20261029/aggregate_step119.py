import json,math,pathlib,sys,collections
from scipy.stats import beta
P=pathlib.Path('results/static_bias_redteam_completion_20261029');sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts');import marathon8b_card_20261029 as C
rows=[]
for q in map(json.loads,(P/'generated/confirm_detected.jsonl').open()):
 if q['w']!=1.6:continue
 v,_=C.score(q);v.update(q['values']);v.update(trial=q['trial'],book=q['book'],trace=q['trace']);rows.append(v)
def count(k,n):return {'k':k,'n':n,'ci95':[0 if k==0 else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]}
def summary(a):
 n=len(a);card=C.summarize(a);s=sorted(x['S2'] for x in a);lo=s[math.ceil(.025*n)-1];hi=s[math.ceil(.975*n)-1];return {'n':n,'corner':count(sum(x['b']>=110.904 and x['S2']<=66 for x in a),n),'triple':count(sum(x['b']>=110.904 and x['S2']<=66 and x['C6']>=32.5091324 for x in a),n),'S2_interval':[lo,hi],'S2_contains_66':lo<=66<=hi,'C6_interval':[C.quantile([x['C6'] for x in a],.025),C.quantile([x['C6'] for x in a],.975)],'card':card,'guard_rate':sum(x['trace']['guards'] for x in a)/(1027*n),'partner_change_rate':sum(x['trace']['changed'] for x in a)/sum(x['trace']['partners'] for x in a)}
z=summary(rows);z['language']={k:summary([x for x in rows if x['book']['language']==k]) for k in ['en','fi']};books=sorted(set(x['book']['id'] for x in rows));z['leave_one_book_out']={b:summary([x for x in rows if x['book']['id']!=b]) for b in books};z['reading']='CORE REPLICATED' if z['corner']['k']>=96 and z['triple']['k']>=64 else 'CORE NOT REPLICATED';(P/'CONFIRM.json').write_text(json.dumps(z,indent=2,allow_nan=False)+'\n');print(z['reading'],z['corner'],z['triple'])
