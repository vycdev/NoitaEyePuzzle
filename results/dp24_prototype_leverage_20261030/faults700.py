"""Execute deliberately broken calculations against serialized fixtures."""
import json,copy,datetime
from pathlib import Path
from consumer700 import report,markdown
from instrument700 import paired,decide
P=Path('results/dp24_prototype_leverage_20261030');f=json.loads((P/'generated/control_allocation.json').read_text()); b=f['balanced'];c=f['concentrated']; checks={}
def check(name,bad,expected):
 assert bad!=expected,(name,bad,expected);checks[name]={'expected':expected,'faulty':bad}
truth=report(c)['pooled']['paired']['DP24-K0']['counts']
check('wrong_discordant_direction',paired((r['K0'],r['DP24']) for r in c)['counts'],truth)
check('lost_pairing',paired((r['DP24'],s['K0']) for r,s in zip(c,c[1:]+c[:1]))['counts'],truth)
check('replica_pool_across_alphabets',len({r['replica'] for r in b}),len({(r['language'],r['replica']) for r in b}))
# K0 allocation tags are not a key identifier: the authenticated original key fingerprints are unique per block.
check('K0_key_reuse',len({(r['language'],r['replica']) for r in b}),len({r['block'] for r in b}))
# A measured opportunity of143 changes the early boundary; substituting144 reverses it.
def bad_denominator(h):return h*144<=6*144
check('denominator_substitution',bad_denominator(6),144*6<=6*143)
check('role_swap',paired((r['DP24_NULL'],r['DP24']) for r in b)['counts'],report(b)['pooled']['paired']['DP24-DP24_NULL']['counts'])
v=dict(passages=18,extras=13,closures=69,closure_status='UNKNOWN',noncommuting=119,triangle_agreements=25,triangle_failures=0,max_offsets=0);l={'bins':[6,8,20,20,0],'denominators':[144]*5,'S2':45}
def faulty_decision(v,l,kind):
 q=v.copy()
 if kind=='unknown':q['closure_status']='AT_LEAST'
 if kind=='conflict':q['triangle_failures']=0
 result=decide(q,l)['C5']
 return result and (q['max_offsets']>=4 if kind=='offset' else True)
check('unknown_closure',faulty_decision(v,l,'unknown'),decide(v,l)['C5'])
v['closure_status']='AT_LEAST';v['triangle_failures']=1
check('triangle_conflict',faulty_decision(v,l,'conflict'),decide(v,l)['C5'])
v['triangle_failures']=0
check('offset_rebinding',faulty_decision(v,l,'offset'),decide(v,l)['C5'])
# Full allocation with group-dependent gains/losses, deletion reverses aggregate.
assert report(c)['pooled']['paired']['DP24-K0']['difference']>0
assert report(c)['deletions']['en/0']['paired']['DP24-K0']['difference']<0
assert sum(x['DP24']-x['K0'] for x in c)==4
# JSON and markdown both checked against synthetic serialized values.
for rows in (b,c):
 r=report(json.loads(json.dumps(rows))); s=markdown(r)
 for label,t in [('pooled',r['pooled'])]+list(r['strata'].items())+list(r['deletions'].items()):
  v=t['paired']['DP24-K0']; assert '| '+label+' | '+str(v['n'])+' | '+' | '.join(map(str,v['counts']))+' |' in s
(P/'FAULTS.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'allocation_reversal':'concentrated fixture, eight gains in EN/0 and four losses in FI; delete EN/0 reverses', 'serialized_json_markdown':'PASS'},indent=2)+'\n')
print('PASS',', '.join(checks))
