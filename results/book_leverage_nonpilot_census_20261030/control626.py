import json,math,sys,time
from pathlib import Path
from instrument626 import weighted,decisions,lag,graph
from reduce626 import aggregate,bootstrap,rankings
from physical626 import verify
from oracle626 import oracle
from rebuild626 import compare
P=Path(__file__).resolve().parent;root=P.parents[1];pre=json.load(open(P/'PRECHECK.json'));paths={k:v['path'] for k,v in pre['pins'].items()}
def lines(p):return [json.loads(x) for x in open(p)]
def fixture():
 def row(t,lang,book,x):return dict(trial=t,study='T',family='A',language=lang,book=book,closure_status='EXACT',conflicts=0,S2=x,E8=x,occ1=x,occ2=x,occ3=x,occ4=x,occ5=x,passages=x,extras=x,offsets=x,closures=x,noncommuting=x,triangles=x,five=x,six=x,corner=x,hits=dict.fromkeys(['passages','extras','offsets','closures','noncommuting','triangles'],True))
 a=[row(0,'en',1,0),row(1,'en',1,0),row(2,'en',2,10),row(3,'fi',3,4)];w=weighted(a,'S2');assert w['mean']==4.5 and w['median']==4 and w['q025']==0 and w['q975']==10;assert weighted(a,'S2',('en','2'))['mean']==2
 assert weighted([row(1,'en',1,0)],'S2') is None
 a[0]['E8']=None;a[1]['E8']=None; assert weighted(a,'E8')['observed_weight']==.75
 z=aggregate(a,0);assert z['cells']['T:A']['metrics']['S2']['effects']['en:2']==2.5
 g=dict(passages=18,extras=13,offsets=3,closures=69,closure_status='EXACT',noncommuting=119,triangles=25,conflicts=0); l=dict(S2=50,occupancy=[0,1,0,0,0]);d=decisions(g,l);assert d['five'] and not d['six']
 g['conflicts']=1; assert not decisions(g,l)['five'];g['conflicts']=0;g['closure_status']='UNKNOWN';assert not decisions(g,l)['five']
 # A book-only shift: equally weighted English books average 5, irrespective of count.
 b=[row(10,'en',1,0),row(11,'en',1,0),row(12,'en',2,10),row(13,'fi',3,5)];assert weighted(b,'S2')['mean']==5;assert weighted(b,'S2',('en','2'))['mean']==2.5
 # Opposite language directions cancel in standardized paired comparison.
 b=[row(20,'en',1,3),row(21,'fi',2,-3)];assert weighted(b,'S2')['mean']==0
 # Allocation imbalance gives positive pooled difference despite negative EN direction.
 b=[row(30,'en',1,-3),row(31,'fi',2,1),row(32,'fi',2,1),row(33,'fi',2,1),row(34,'fi',2,1)];assert sum(r['S2'] for r in b)/len(b)==.2 and weighted(b,'S2')['mean']==-1;assert aggregate(b)['cells']['T:A']['metrics']['S2']['standardized']['mean']==-1
 # Deleting one shifted book reverses a matched ranking.
 b=[row(40,'en',1,4),row(41,'en',2,-6),row(42,'fi',3,0)];assert weighted(b,'S2')['mean']==-.5 and weighted(b,'S2',('en','2'))['mean']==2;assert aggregate(b)['cells']['T:A']['metrics']['S2']['effects']['en:2']==-2.5
 # Explicit tied distribution and rank tie.
 b=[row(50,'en',1,2),row(51,'fi',2,2)];assert weighted(b,'S2')['median']==2
 boot=bootstrap(a,20,7);assert len(boot['results']['T:A:S2']['interval'])==2
 # Paired identical values must cancel in every whole-block resample.
 paired=[]
 for r in a:
  for family in ('A','B'):paired.append(dict(r,study='570',family=family))
 boot=bootstrap(paired,20,7);assert boot['results']['570:A-B:S2']['interval']==[0,0]
 aa=aggregate(paired);ranks=rankings(aa);assert compare(paired,aa,ranks)>0
 # JSON, Markdown and independent numerical rebuild start from a new empty owned directory.
 import tempfile
 with tempfile.TemporaryDirectory(dir=P/'generated') as tmp:
  path=Path(tmp)/'table.json';path.write_text(json.dumps(aa,sort_keys=True));restored=json.loads(path.read_text());assert compare(paired,restored,ranks)>0
  from census626 import render
  text=render(restored);(Path(tmp)/'table.md').write_text(text);assert (Path(tmp)/'table.md').read_text()==text and '| 570:A |' in text
 # A zero-edge graph has exact zero counters and an obvious lag vector.
 seq=[[1,2,3,4],[1,2,8,4]];lg=lag(seq);gg=graph(seq,[]);oo=oracle(seq,[]);assert lg['lag_counts']==[1]+[0]*63 and lg['opportunities']==[1]+[0]*63 and gg==oo['graph'] and gg['closures']==0 and gg['closure_status']=='EXACT'
 # Real complete archived packets must reject a changed ciphertext symbol.
 samples=[lines(paths['515_packets'])[0],lines(paths['570_k0'])[0],lines(P/'generated/lf_physical.jsonl')[0],next(x for x in lines(paths['582_packets']) if x['id']=='QT_TC6_3' and not x['control'])]
 for packet in samples:
  verify(packet); damaged=json.loads(json.dumps(packet)); damaged['S'][0][0]=(damaged['S'][0][0]+1)%83
  rejected=False
  try:verify(damaged)
  except (AssertionError,ValueError):rejected=True
  assert rejected, 'physical corruption accepted'
 try:aggregate([]);raise AssertionError('empty accepted')
 except ValueError:pass
 from census626 import render
 assert '| T:A |' in render(z)
 return {'status':'PASS','checks':['unequal-count weighted means, quantiles, deletion','missing E8','empty language','book-only shift','Simpson allocation reversal','paired cancellation','ranking deletion','ties','offset-only joint','conflict','unknown'], 'missing':[]}
def pilot():
 src={('515','K0'):lines(paths['515_packets']),('570','K0'):lines(paths['570_k0']),('570','LF4_TC6'):lines(paths['570_lf'])}; data=lines(paths['582_packets'])
 for f in ['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']:src['582',f]=[x for x in data if x['id']==f and not x['control']]
 lf={x['trial']:x for x in lines(P/'generated/lf_physical.jsonl')};out=[];start=time.monotonic()
 for (study,fam),xs in src.items():
  for lang in ['en','fi']:
   p=next(x for x in xs if x['language']==lang);q=lf[p['trial']] if (study,fam)==('570','LF4_TC6') else p
   assert q['S']==p['S'] and q['book']['id']==p['book']['id'];chars=verify(q);g=graph(p['S'],p['H']);l=lag(p['S']);d=decisions(g,l);out.append({'study':study,'family':fam,'trial':p['trial'],'language':lang,'chars':chars,'S2':l['S2'],'five':d['five'],'six':d['six'],'corner':d['corner']})
 return {'rows':out,'seconds':time.monotonic()-start}
if __name__=='__main__':
 mode=sys.argv[1];out=fixture() if mode=='fixture' else pilot();print(json.dumps(out,indent=2))
