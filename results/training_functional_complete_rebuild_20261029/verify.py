"""Reconstruct exported products, transcripts, closure and scatter audits."""
import json,math,random,sys
from pathlib import Path
from validators import validate_component,verify_rooted,scatter
from primitives import prefix_dependencies,reverse_dependencies
P=Path(__file__).resolve().parent

def check(item,row,index):
 p=item['packet'];k=item['key'];n=p['N'];D=tuple(k['D']);r=tuple(k['r']);U=list(map(tuple,k['U']));S=k['S'];bodies=[b['pt'] for b in p['known']]
 I,Q=prefix_dependencies(bodies,r,U);assert (I,Q)==reverse_dependencies(bodies,r,U) and sorted(I)==row['initial_query_sites']
 choices=[]
 for a,info in enumerate(row['letters']):
  assert sorted(Q[a])==info['action_query_sites']; opts=[]
  for entry in info['actions']:
   u=tuple(entry['action']);rec=entry['transcript']; assert len(rec)==p['m'] and validate_component(S,rec,u,r,r[a]) and all(u[x]==U[a][x] for x in Q[a]);opts.append(u)
  assert len(opts)==len(set(opts)) and U[a] in opts;choices.append(opts)
 count=math.factorial(n-len(I))*math.prod(map(len,choices));assert str(count)==row['count'] and str(math.factorial(n-len(I)))==row['initial_deck_count']
 parents={v['site']:None if v['parent'] is None else (v['parent'],v['letter']) for v in row['closure']}; assert len(parents)==len(row['closure'])
 if len(parents)==n: assert verify_rooted(n,r,U,choices,parents) and row['status']=='PASS'
 else: assert row['status']=='UNKNOWN'
 menu=[];unused=sorted(set(range(n))-I)
 for desc in row['menu']:
  d=list(D);us=list(U)
  if desc['kind']=='initial_deck':
   x,y=desc['sites'];assert x in unused and y in unused;d[x],d[y]=d[y],d[x]
  elif desc['kind']=='layer':
   a=desc['letter'];info=row['letters'][a];assert desc['layer']==info['selected_layer']
   candidates=[e for e in info['actions'] if tuple(e['action'])!=U[a]];e=candidates[desc['rank']]; assert e['transcript'][desc['layer']]==desc['pair'];us[a]=tuple(e['action'])
  else: assert desc['kind']=='base'
  menu.append((d,us))
 pools=[[u for u in opts if u!=U[a]] for a,opts in enumerate(choices)]
 d=list(D)
 for x,y in zip(unused,reversed(unused)):
  if x>=y:break
  d[x],d[y]=d[y],d[x]
 menu.append((d,[pool[-1] if pool else U[a] for a,pool in enumerate(pools)]))
 rng=random.Random(246000000+index)
 for _ in range(16):
  d=list(D);vals=[d[x] for x in unused];rng.shuffle(vals)
  for x,y in zip(unused,vals):d[x]=y
  menu.append((d,[rng.choice(opts) for opts in choices]))
 assert len(menu)==row['physical_members']
 for d,us in menu:
  for b in p['known']:assert scatter(d,us,r,b['pt'])==tuple(b['ct'])
 return {'id':row['id'],'count':str(count),'closure':len(parents),'members':len(menu),'bodies':len(menu)*len(bodies),'characters':len(menu)*sum(map(len,bodies))}

def main():
 data=json.loads((P/'generated/packets.json').read_text());rows=json.loads((P/'generated'/sys.argv[1]).read_text()); byid={x['id']:x for x in rows};out=[]
 for i,item in enumerate(data['rows']):
  if item['packet']['id'] in byid:out.append(check(item,byid[item['packet']['id']],i))
 assert len(out)==len(rows)
 (P/'generated'/('VERIFY_'+sys.argv[1])).write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps(out))
if __name__=='__main__':main()
