"""Pre-pilot serialized controls, including deliberate mutations."""
import copy,json,pathlib,shutil,tempfile
import recount491 as R
import route491 as T
D=R.D

def failure(f):
 try:f()
 except (AssertionError,KeyError,ValueError):return
 raise AssertionError('expected rejection')
def run():
 root=D/'generated'/'preparation';root.mkdir(exist_ok=False)
 # First divergence is at tick 1, with an exactly 13-long delayed run.
 a=[0,1]+list(range(2,67));b=[0,80]+list(range(2,67));S=[a,b]+[[i+20] for i in range(7)]
 v=R.measure(S,[]); assert v['Lmax']==64 and v['N4']==1 and v['N8']==1 and v['RF']==1 and v['S2']==32 and v['E8']==.25
 z=R.measure([[0,1],[0,2]],[]);assert z['S2']==0 and z['E8'] is None and z['RF'] is None
 x=list(range(24)); y=[i+30 for i in x];h=dict(i=0,j=1,start=0,end=24,other_start=0,other_end=24,offset=0,length=24,strength=0,distinct=24,literal_equalities=0,arrows=list(zip(x,y)))
 R.check_h([x,y],[h]);bad=copy.deepcopy(h);bad['other_start']=1;failure(lambda:R.check_h([x,y],[bad]))
 graph=dict(passages=18,extras=13,max_offsets=4,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0)
 assert all(T.hits(graph).values())
 for k,vv in [('closure_status','UNKNOWN'),('triangle_failures',1)]:
  g=dict(graph);g[k]=vv;assert not all(T.hits(g).values())
 rows=[]
 for trial in range(32):
  for arm in R.ARMS:
   for control in (False,True):
    r=dict(trial=trial,id=arm+('_NULL' if control else ''),language='en' if trial%2==0 else 'fi',control=control,**v,graph=dict(graph))
    r['hits']=T.hits(r['graph']);r['joint']=all(r['hits'].values());rows.append(r)
 p=root/'rows.jsonl';T.write(p,rows);rows=T.read(p)
 # Same format as producer, with separate graph flattened.
 producer=[dict({k:v for k,v in r.items() if k!='graph'},**r['graph']) for r in rows]
 assert not T.compare_rows(rows,producer)
 wrong=copy.deepcopy(producer);wrong[0]['S2']+=1;assert T.compare_rows(rows,wrong)
 # 32-group delayed-run / loss-of-floor instrument survives serialization and renderer.
 for r in rows:
  if r['id']=='HASH8':r['graph']['passages']=0;r['hits']=T.hits(r['graph']);r['joint']=all(r['hits'].values())
 out=T.aggregate(rows,32,True);assert out['HASH8']['Lmax_ge13']==32 and out['HASH8']['joint_count']==0
 text=T.render(out);(root/'render.md').write_text(text);assert T.render(json.loads(json.dumps(out)))==text
 failure(lambda:T.aggregate(rows[:-1],32,True));failure(lambda:T.aggregate(rows+[rows[0]],32,True))
 # Zero/zero does not kill; same-rate null ties do. Test each partial null.
 def setarm(a, s2,e8,joint,doubles=0):
  for r in rows:
   if r['id']==a:
    r['S2']=s2;r['E8']=e8;r['doubles']=doubles
    r['graph']['passages']=18 if r['trial']<joint else 0;r['hits']=T.hits(r['graph']);r['joint']=all(r['hits'].values())
 setarm('K0',70,.4,16);setarm('HASH8',70,.4,16);setarm('HASH8_NULL',70,.4,16)
 assert T.aggregate(rows,32,False)['HASH8']['verdict']=='PARTIAL'
 assert T.aggregate(rows,32,True)['HASH8']['verdict']=='NULL_REACHES'
 setarm('HASH8_NULL',100,.2,16);assert T.aggregate(rows,32,True)['HASH8']['verdict']=='NULL_REACHES'
 setarm('HASH8_NULL',0,None,0);setarm('HASH8',0,None,0);setarm('K0',0,None,0)
 assert T.aggregate(rows,32,True)['HASH8']['verdict']=='NONE'
 setarm('HASH8',70,.2,16,1);assert T.aggregate(rows,32,True)['HASH8']['verdict']=='DOUBLES_KILL'
 # Proof of mutation detection checks content, even after hashing modified data.
 initial=R.digest(p);wrong[0]['S2']+=3;T.write(root/'wrong.jsonl',wrong);assert R.digest(root/'wrong.jsonl')!=initial and T.compare_rows(T.read(p),T.read(root/'wrong.jsonl'))
 (root/'wrong.md').write_text(text.replace('HASH8','WRONG8'));assert (root/'wrong.md').read_text()!=T.render(out)
 # Plant 21 genuine paired kernels, then remove them: graph scoring itself must
 # detect the passage-floor loss while the delayed 64-tick return remains.
 ps=S[:2]+[[(t%30+7*i)%83 for t in range(67)] for i in range(7)]
 ph=[]
 for i in range(2,9):
  for j in range(i+1,9):
   x,y=ps[i],ps[j];arrows=sorted(dict(zip(x,y)).items())
   ph.append(dict(i=i,j=j,start=0,end=67,other_start=0,other_end=67,offset=0,length=67,strength=67-len(arrows),distinct=len(arrows),literal_equalities=sum(a==b for a,b in zip(x,y)),arrows=arrows))
 for trial in range(32):
  base=dict(trial=trial,id='HASH8',control=False,language='en' if trial%2==0 else 'fi',S=ps,H=ph)
  hit=T.score(base);loss=T.score(dict(base,H=[]))
  assert hit['Lmax']==loss['Lmax']==64 and hit['hits']['passages'] and not loss['hits']['passages']
 # Complete serialized route, starting from a separate, empty artificial projection.
 synthetic=[]
 for trial in range(32):
  for arm in R.ARMS:
   for control in (False,True):
    synthetic.append(dict(trial=trial,id=arm+('_NULL' if control else ''),parent=arm,control=control,language='en' if trial%2==0 else 'fi',S=S,H=[]))
 projection=root/'projection.jsonl';T.write(projection,synthetic)
 rebuilt=T.rebuild(projection,root/'empty_rebuild')
 assert len(rebuilt)==384 and all(r['Lmax']==64 for r in rebuilt)
 result=T.aggregate(rebuilt,32,True)
 pseudo={a:dict(o) for a,o in result.items()}
 assert not T.compare_summary(result,pseudo)
 pseudo['HASH8']['S2']+=1;assert T.compare_summary(result,pseudo)
 g=dict(graph);g['passages']=0
 for r in rebuilt:
  if r['id']=='HASH8':r['graph']=dict(g);r['hits']=T.hits(g);r['joint']=all(r['hits'].values())
 assert T.aggregate(rebuilt,32,True)['HASH8']['joint_count']==0
 aa=[0,1]+list(range(2,68));bb=[0,80]+list(range(2,68))
 capped=R.measure([aa,bb],[]);assert capped['Lmax']==64 and capped['RF_denominator']==64
 aa=[0,1,2,3,4];bb=[0,80,2,3,90]; assert R.measure([aa,bb],[])['Lmax']==2
 R.dump(D/'PREPARATION.json',dict(status='PASS',passed=['serialized 32-group delayed-return and floor-loss instrument','independent lag/run agreement and censoring','zero S2 and undefined E8','passage endpoint mutation','UNKNOWN and conflict veto','duplicate and missing row','null partial S2/E8, ties, zero/zero, doubles','artificial producer rows and wrong count','renderer and wrong prose mutation','empty artificial projection rebuild','artificial aggregate comparator and joint versus marginal']))

if __name__=='__main__':run()
