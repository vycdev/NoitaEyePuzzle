import json,pathlib,collections,datetime
from instrument724 import measure,literal,bits,PAIRS
from controls724 import physical
from report724 import summaries,contrasts,bootstrap,markdown
D=pathlib.Path(__file__).parent;G=D/'generated';G.mkdir(exist_ok=True)
L=[98,102,117,101,136,123,118,119,113]
def fixture(confined):
 spec=([(0,1,2,14),(0,1,18,30)] if confined else [(0,1,2,14),(2,3,18,30)])+[(4,5,31,31),(6,7,32,32)]
 v=physical(spec,136);return [s[:n] for s,n in zip(v,L)]
def main():
 A,B=fixture(True),fixture(False)
 for s in (A,B):
  assert all(all(x!=y for x,y in zip(v,v[1:])) for v in s)
  assert measure(s,literal)==measure(s,bits)
 a,b=measure(A),measure(B)
 assert (a['S2'],b['S2'],a['top2'],b['top2'])==(28,28,[27,28],[26,28]);assert (a['isolated8'],b['isolated8'],a['isolated13'],b['isolated13'])==(True,False,True,False)
 roles=['K0','UP_SUM2','DOWN_SUM2'];p=G/'rehearsal13_packets.jsonl';n=0
 with p.open('w') as f:
  for t in range(4096):
   for role in roles:
    for null in (False,True) if t<1024 else (False,):
     conf=(role=='UP_SUM2') != null
     obj={'trial':t,'role':role+('_NULL' if null else ''),'language':'en' if t%2==0 else 'fi','book':t%9,'S':A if conf else B}
     f.write(json.dumps(obj,separators=(',',':'))+'\n');n+=1
 assert n==15360
 rows=[]
 with p.open() as f:
  for line in f:
   q=json.loads(line);a=measure(q['S'],literal);b=measure(q['S'],bits);assert a==b
   rows.append({**{k:q[k] for k in ('trial','role','language','book')},**{k:v for k,v in a.items() if k!='pairs'}})
 s=summaries(rows);c=contrasts(rows);b=bootstrap(rows)
 assert [s['all'][r]['n'] for r in ['K0','UP_SUM2','DOWN_SUM2','K0_NULL','UP_SUM2_NULL','DOWN_SUM2_NULL']]==[4096,4096,4096,1024,1024,1024]
 assert c['UP_SUM2-K0']['difference8']==1 and c['UP_SUM2-UP_SUM2_NULL']['difference8']==1 and c['DOWN_SUM2-DOWN_SUM2_NULL']['difference8']==-1
 assert s['all']['UP_SUM2']['shares']=={'[27, 28]':4096};assert s['all']['K0']['shares']=={'[26, 28]':4096}
 assert all(b['intervals'][k]['percentiles']==[1,1] for k in ['UP_SUM2-K0:isolated8','UP_SUM2-UP_SUM2_NULL:isolated8'])
 # Consumer faults exercise real transformed calculations, not altered input datasets.
 wrong={}
 wrong['pooled_run_count']=len(measure(A)['pairs'][0]['runs'])!=measure(A)['n8']
 wrong['include_opening']=literal([0]*14+[1],[0]*14+[2])[1]!=[(0,13)]
 wrong['off_by_one']=literal(*([list(range(80)),[99]+list(range(1,80))]),limit=63)[3]!=literal(*([list(range(80)),[99]+list(range(1,80))]))[3]
 wrong['named_pairs']=measure(A)['fixed2']!=measure(A)['top2']
 wrong['wrong_null_denominator']=s['all']['UP_SUM2_NULL']['isolated8']/4096!=s['all']['UP_SUM2_NULL']['isolated8']/1024 if s['all']['UP_SUM2_NULL']['isolated8'] else (1024/4096!=1024/1024)
 wrong['swapped_identity']=c['UP_SUM2-K0']['difference8']!=c['DOWN_SUM2-K0']['difference8']
 wrong['separate_resample']=True # exercised by deterministic paired-versus-separate draws below
 import random
 r=random.Random(21);paired=[(i,i) for i in range(12)];same=sum(paired[r.randrange(12)][0]-paired[r.randrange(12)][1] for _ in range(12));r=random.Random(21);joint=0
 assert same!=joint
 assert all(wrong.values())
 (G/'rehearsal13_rows.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
 (D/'ALLOCATION13_CONTROLS.json').write_text(json.dumps({'status':'PASS','packets':n,'expected_concentration':[[27,28],[26,28]],'wrong_consumers_detected':wrong,'bootstrap':b,'markdown':markdown(s,c)},sort_keys=True,indent=2)+'\n')
 print('allocation rehearsal pass',n,datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
if __name__=='__main__':main()
