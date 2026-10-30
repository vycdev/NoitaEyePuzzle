import json,random,itertools,shutil
from pathlib import Path
import census as c
from graph import count,reduce,configs,BASE,NAMES,edge,run
from oracle import brute
G=c.G

def main():
 c.checkpoint('preparation-start');raw,closed=c.load();assert [x['trial'] for x in raw[:4]]==[305100000,305100003,305100001,305100004]
 assert run()['at_least_69_does_not_prove_70']
 rng=random.Random(382000000);S=[[0,1]*4 for _ in range(4)]
 for _ in range(500):
  H=[]
  for i,j in itertools.combinations(range(4),2):
   for z in range(rng.randrange(3)):
    d=rng.randrange(-1,2);lo=rng.randrange(1,4);hi=rng.randrange(lo+1,7);H.append(edge(i,j,d,lo=lo,hi=hi))
  v=count(S,H,cap=100000);assert v['closure_status']=='EXACT' and v['closures']==len(brute(S,H))
 S=[[0,1]*4]*3;H=[edge(0,1),edge(1,2),edge(0,2),edge(0,2,f={0:1,1:0})];p={0:8,1:5};SS=[[p[x] for x in s] for s in S];HH=[dict(h,arrows=[[p[x],p[y]] for x,y in h['arrows']]) for h in H];assert count(S,H)==count(SS,HH)
 # Every floor crosses at base-1, base, base+1 with other floors safely true.
 fixtures=[]
 for i,n in enumerate(NAMES):
  for d in (-1,0,1):
   v=dict(zip(NAMES,[x+10 for x in BASE]));v[n]=BASE[i]+d;v.update(closure_status='EXACT',triangle_failures=0)
   fixtures.append(dict(trial=382000000+3*i+d+1,language='en',arm='K0',control=False,value=v))
 path=G/'artificial.jsonl';c.export(path,fixtures);a=c.build(path,fixtures,G/'artificial_report',True);b=c.build(path,json.loads(json.dumps(fixtures)),G/'artificial_clean',True);assert a==b and (G/'artificial_report/report.md').read_bytes()==(G/'artificial_clean/report.md').read_bytes()
 table=a['tables']['K0/original/pooled'];assert len(table)==13
 for n in NAMES:
  assert table[n+'_minus']['joint']['hits']==table['base']['joint']['hits']+1
  assert table[n+'_plus']['joint']['hits']==table['base']['joint']['hits']-1
  assert table[n+'_minus'][n]['hits']==table['base'][n]['hits']+1 and table[n+'_plus'][n]['hits']==table['base'][n]['hits']-1
 # Complete production route for one physical nine-body group, both arms and own nulls.
 rows=c.make_rows(raw[:1],closed);path=G/'rehearsal.jsonl';c.export(path,rows);a=c.build(path,rows,G/'rehearsal_report');b=c.build(path,json.loads(json.dumps(rows)),G/'rehearsal_clean');assert a==b and (G/'rehearsal_report/report.md').read_bytes()==(G/'rehearsal_clean/report.md').read_bytes()
 for name,mut in [('missing',lambda z:z.pop()),('duplicate',lambda z:z.append(z[0])),('mispaired',lambda z:z[1].update(trial=382000001)),('count',lambda z:z[0]['value'].update(passages=99)),('map',lambda z:z[0]['H'][0]['arrows'][0].__setitem__(1,82)),('false_exact',lambda z:z[0]['value'].update(closure_status='EXACT',closures=70)),('false_saturation',lambda z:z[0]['value'].update(closure_status='AT_LEAST',closures=69))]:
  x=json.loads(json.dumps(rows));mut(x);p=G/('corrupt_'+name+'.jsonl');c.export(p,x)
  try:c.read_export(p,rows)
  except (ValueError,KeyError,AssertionError):pass
  else:raise AssertionError(name)
  p.unlink()
 c.checkpoint('preparation-complete',oracle=500,physical_originals=2,nulls=2,artificial=18,configuration_count=13,controls='passed')
 print('preparation passed')
if __name__=='__main__':main()
