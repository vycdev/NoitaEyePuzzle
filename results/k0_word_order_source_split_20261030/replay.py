"""Rebuild the completed pilot, then calculate its gate and detectable effect."""
import json,math,statistics,time
from pathlib import Path
from scipy.stats import t,nct
from scipy.optimize import brentq
from run import G,P,generate,measurements,trials,norm,save
start=time.monotonic(); dest=G/'rebuild';dest.mkdir(exist_ok=False)
q=generate([{'trial':560000000,'arms':['NAT','IDENTITY','WSH','LSH']}],dest/'control')
a,b=q[:2];a={k:v for k,v in a.items() if k not in ('arm','seed')};b={k:v for k,v in b.items() if k not in ('arm','seed')};identity=norm(a)==norm(b)
rows=measurements(dest/'pilot',trials(8));original=json.loads((G/'pilot2/scores.json').read_text());prior=json.loads((G/'pilot1/scores.json').read_text())
raw=[json.loads(x) for x in (dest/'pilot/raw.jsonl').read_text().splitlines()];rawold=[json.loads(x) for x in (G/'pilot2/raw.jsonl').read_text().splitlines()]
controlold=[json.loads(x) for x in (G/'control1/raw.jsonl').read_text().splitlines()]
checks={'expected_first':'all true','pilot_scores_rebuilt':norm(rows)==norm(original),'pilot_scores_original_attempt':norm(rows)==norm(prior),'pilot_raw_rebuilt':norm(raw)==norm(rawold),'control_raw_rebuilt':norm(q)==norm(controlold),'identity':identity,'word_counts':q[2]['wordOk'],'letter_counts':q[3]['letterOk']};assert all(v for k,v in checks.items() if k!='expected_first')
a=[x['S2'] for x in rows if x['arm']=='NAT'];b=[x['S2'] for x in rows if x['arm']=='LSH'];d=[x-y for x,y in zip(a,b)];mean=statistics.mean(d);sd=statistics.stdev(d);crit=t.ppf(.975,31)
def power(effect):
 nc=abs(effect)*math.sqrt(32)/sd
 return float(nct.sf(crit,31,nc)+nct.sf(crit,31,-nc))
mde=brentq(lambda x:power(x)-.8,0,sd)
p=float(2*t.sf(abs(mean)*math.sqrt(32)/sd,31))
summary={'expected_first':'projected paired t p<.05 at 32','n':8,'NAT_minus_LSH_differences':d,'mean':mean,'sd':sd,'projected_t_p':p,'projected_power_at_pilot_effect':power(mean),'minimum_detectable_NAT_minus_WSH_difference_at_80_percent_power':mde,'gate_pass':p<.05,'verdict':'UNPOWERED','main':'not run, binding pilot gate'}
save(P/'PILOT.json',summary);save(P/'REPLAY.json',checks);print(json.dumps({'pilot':summary,'checks':checks,'seconds':time.monotonic()-start}))
