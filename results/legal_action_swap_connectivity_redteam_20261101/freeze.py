import json,hashlib,math,datetime
from fractions import Fraction
from pathlib import Path
D=Path(__file__).resolve().parent
def put(name,x):(D/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
rows=[]
for n in [3,4,5,6]:
    legal=(n-2)*math.factorial(n-1);degree=n*(n-1)//2-2
    harmonic=sum((Fraction(1,k) for k in range(1,n)),Fraction())
    steps=legal*(n-harmonic)-math.factorial(n-1);assert steps.denominator==1
    rows.append({'N':n,'A':2,'permutations':math.factorial(n),'legal':legal,'rejected':2*math.factorial(n-1),
        'degree':degree,'edges':legal*degree//2,'candidates':math.factorial(n)*n*(n-1)//2,'path_steps':int(steps)})
arithmetic={'per_name':rows,'both_names':{'vertices':1740,'legal':1132,'rejected':608,'edges':6866,'candidates':24324,
 'tiny_paths':1132,'native_paths':4,'paths':1136,'path_steps':4070,'menus':1140,'rows':7980,'events':11400,'epsilon':1140},
 'effects':{'identity':{'bad_rows':4560,'unchanged_rows':3420,'source_failures':2042,'replay_failures':2042,
   'terminal_errors':4446,'rule_errors':5700,'doubles':1140},
 'pre':{'bad_rows':6840,'unchanged_rows':1140,'source_failures':6840,'replay_failures':6840,
   'terminal_errors':0,'rule_errors':11400,'emission_errors':11400,'doubles':242}}}
assert 2*sum(x['legal'] for x in rows)==1132
assert 2*sum(x['edges'] for x in rows)==6866
assert 2*sum(x['candidates'] for x in rows)==24324
assert 2*sum(x['path_steps'] for x in rows)+4*82==4070
put('ARITHMETIC.json',arithmetic)
files=sorted(list(D.glob('*.py'))+[D/n for n in ['THEOREM.md','PROTOCOL.md','EFFECTS.md','ACCOUNTING.md','ARITHMETIC.json','STATIC_CHECK.json']])
for p in D.glob('*.py'):compile(p.read_text(),str(p),'exec')
static=json.loads((D/'STATIC_CHECK.json').read_text());assert static['status']=='PASS'
pins=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
put('FREEZE.json',{'start_UTC':'2026-11-01T23:25:23Z','frozen_UTC':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'paper_within_45minutes':True,'disclosed_targets_not_blind':True,'detailed862_read':False,'physical_runs':0,
 'source_pins':pins,'bounds':static['bounds'],'bootstrap_original':'results/key_selected_return_20261031/boot754.py',
 'administrative_failure_126_retained':True})
print('FROZEN',len(pins),'sources',flush=True)
