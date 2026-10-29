"""Independent reconstruction of the supplementary non-menu physical audits."""
import json,math,hashlib
from pathlib import Path
from validators import scatter,validate_component
P=Path(__file__).resolve().parent

def menu_set(row,D,U,options):
 entries=set(); base=[opts.index(U[a]) for a,opts in enumerate(options)]
 for v in row['menu']:
  d=list(D);indices=base[:]; kind=v['kind']
  if kind=='initial_deck':x,y=v['sites'];d[x],d[y]=d[y],d[x]
  elif kind=='layer':
   a=v['letter'];choices=[i for i,u in enumerate(options[a]) if u!=U[a]];indices[a]=choices[v['rank']]
  else:assert kind=='base'
  entries.add((tuple(d),tuple(indices)))
 assert len(entries)==len(row['menu']);return entries

def run():
 data=json.loads((P/'generated/packets.json').read_text())['rows'];rows=json.loads((P/'generated/CENSUS.json').read_text());audit=json.loads((P/'generated/FOLLOWUP.json').read_text());total=bodies=chars=0
 for item,row,rec in zip(data,rows,audit['cases']):
  p=item['packet'];k=item['key'];D=tuple(k['D']);U=list(map(tuple,k['U']));r=k['r'];opts=[[tuple(x['action']) for x in z['actions']] for z in row['letters']];menu=menu_set(row,D,U,opts)
  count=math.factorial(p['N']-len(row['initial_query_sites']))*math.prod(len(x) for x in opts);assert int(rec['class_size'])==count
  available=count-len(menu);assert available==int(rec['available_nonmenu']);assert len(rec['samples'])==min(16,available)
  seen=set()
  for sample in rec['samples']:
   d=tuple(sample['deck']);idx=tuple(sample['action_indices']);key=(d,idx);assert key not in menu and key not in seen;seen.add(key)
   assert sorted(d)==sorted(D) and all(d[q]==D[q] for q in row['initial_query_sites'])
   acts=[]
   for a,j in enumerate(idx):
    u=opts[a][j];recipe=row['letters'][a]['actions'][j]['transcript'];assert len(recipe)==p['m'] and validate_component(k['S'],recipe,u,r,r[a]);acts.append(u)
   for b in p['known']:
    assert scatter(d,acts,r,b['pt'])==tuple(b['ct']);bodies+=1;chars+=len(b['pt'])
   total+=1
 assert total==240 and bodies==audit['training_bodies'] and chars==audit['training_characters']
 out={'distinct_nonmenu_samples':total,'bodies':bodies,'characters':chars,'exhausted_class':'main_1_0','status':'PASS_WITH_EXHAUSTED_CLASS'}
 (P/'generated/FOLLOWUP_VERIFY.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':run()
