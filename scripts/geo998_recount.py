"""Independent accounting and witness replay; never calls a search engine."""
from geo998_common import *

def body_packet(tokens,B,start):
 rows=[];at=start
 for _ in range(B):
  n=int(tokens[at]);at+=1;rows.append(list(map(int,tokens[at:at+n])));at+=n
 assert at==len(tokens);return rows

def main():
 clock('stage5_recount_before')
 calls=[json.loads(s)for s in(R/'CALLS998.jsonl').read_text().splitlines()];assert len({x['name']for x in calls})==len(calls),'Repeated named call'
 import geo998_search as N
 import geo998_port_search as P
 import geo998_arithmetic as S
 rows=[];witnesses=characters=0;tot=0;wall=cpu=0
 for s in calls:
  name=s['name'];ip=G/'inputs'/f'{name}.in';op=G/'outputs'/f'{name}.jsonl';assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];tok=ip.read_text().split()
  if s.get('branch')=='arithmetic':
   A,B,O,M,Q,V=map(int,tok[:6]);domain=O*M*Q*V;start=7+A+84*O+M+Q+V;module=S
  else:
   family,A,B,O,W=map(int,tok[:5]);assert N.FAMILIES[family]==s['prior'];domain=O*W;start=6+84*O+4*W;module=N if A==27 else P
  assert domain==s['domain'];data=[json.loads(z)for z in op.read_text().splitlines()];summary=data[-1];hits=data[:-1];assert summary['hits']==len(hits)==s['hits'];assert sum(summary['depth_histogram'].values())==summary['keys'];assert max(map(int,summary['depth_histogram']))==summary['max_legal_depth']
  assert summary['keys']<=domain
  if summary['status']in['EMPTY','EXHAUSTIVE']:assert summary['keys']==domain
  if hits:
   ct=body_packet(tok,B,start)
   for w in hits:
    chars=module.replay_witness(s['prior'],w,ct);assert chars==sum(map(len,ct));characters+=chars;witnesses+=1
  tot+=s['keys'];wall+=s['wall_seconds'];cpu+=s['cpu_seconds'];rows.append(dict(name=name,domain=domain,keys=s['keys'],witnesses=len(hits),status=s['status']))
 # Rebuild GEO with a distinct digit-key expression and compare sets.
 all_orders=set()
 for f in itertools.permutations(range(5)):
  for positions in itertools.permutations([0,1,2]):
   rank={y:sum(f[(y//(5**p))%5]*5**k for k,p in enumerate(positions))for y in range(83)}
   all_orders.add(tuple(sorted(range(83),key=rank.get)));all_orders.add(tuple(sorted(range(83),key=rank.get,reverse=True)))
 assert all_orders=={tuple(x['order'])for x in N.orders()}and len(all_orders)==720
 # A reversal equals complementing the five digit names; hence no extra factor2.
 eye=[x for x in calls if '_eye_'in x['name']or x['name'].startswith('eye_')]
 actual=[x for x in eye if '_null'not in x['name']];nulls=[x for x in eye if '_null'in x['name']]
 keys=[(x.get('branch','deck'),x['alphabet'],x['prior'])for x in actual];assert len(set(keys))==len(keys),'Repeated Eye prior'
 assert len(nulls)==4*len(actual)
 result=dict(label='PASS',calls=len(calls),nominal_keys_checked=tot,witnesses=witnesses,independently_reencrypted_characters=characters,serial_solver_wall_seconds=wall,serial_child_cpu_seconds=cpu,geo_orders=720,independent_geo_rebuild=True,eye_searches=len(actual),eye_parent_null_searches=len(nulls),eye_keys=sum(x['hits']for x in actual),eye_null_keys=sum(x['hits']for x in nulls),unknown_calls=sum(x['status']=='UNKNOWN'for x in calls),repeated_eye_searches=0,rows=rows,limitations='Separate accounting/replay code bysameexecutor. Noindependenthumanreview. NoEyeenginecallsornewEyeinference inthisaudit. NominalARITHqkeysarecountedexactlywhilelegalitysufficesareshared.')
 write(R/'RECOUNT998.json',result);clock('stage5_recount_checkpoint',calls=len(calls),witnesses=witnesses,eye_searches=len(actual))
if __name__=='__main__':main()
