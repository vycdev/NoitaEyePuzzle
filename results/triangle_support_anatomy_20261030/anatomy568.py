#!/usr/bin/env python3
import collections,itertools,json,statistics,sys,hashlib,datetime,time
from pathlib import Path
from scipy.stats import spearmanr
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
K=ROOT/'results/k0_nat_all_books_transfer_completed_20261030/generated/main'
L=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated')
def read(p):return json.loads(p.read_text())
def lines(p):return [json.loads(s) for s in p.open()]
def norm(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'))
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def stamp(stage,status):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'status':status,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def triangle(S,H):
 edges=[]
 for h in H:
  m=dict(h['arrows']); a,b=h['i'],h['j'];d=h['offset'];s=h['start'];t=h['other_start'];n=h['length']
  edges.append([(a,b,s,s+n,d,m),(b,a,t,t+n,-d,{v:k for k,v in m.items()})])
 triangles=[];bad=0;best=0
 for ids in itertools.combinations(range(len(H)),3):
  es=[edges[i][0] for i in ids]; verts=set(sum(([e[0],e[1]] for e in es),[]))
  if len(verts)!=3 or any(sum(v in (e[0],e[1]) for e in es)!=2 for v in verts):continue
  root=min(verts); traversals=[]
  for order in itertools.permutations(ids):
   for bits in itertools.product((0,1),repeat=3):
    a,b,c=[edges[i][bit] for i,bit in zip(order,bits)]
    if a[0]!=root or a[1]!=b[0] or b[1]!=c[0] or c[1]!=root or a[4]+b[4]+c[4]!=0:continue
    lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]); hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
    if hi<=lo:continue
    vals=set(S[root][lo:hi]); conflicts=sum(c[5][b[5][a[5][x]]]!=x for x in vals)
    traversals.append((hi-lo,len(vals),conflicts))
  if not traversals:continue
  assert len(traversals)==2
  # The frozen counter visits every root and direction; rotate the six directed walks.
  directed_bad=0
  for root2 in sorted(verts):
   for order in itertools.permutations(ids):
    for bits in itertools.product((0,1),repeat=3):
     a,b,c=[edges[i][bit] for i,bit in zip(order,bits)]
     if a[0]!=root2 or a[1]!=b[0] or b[1]!=c[0] or c[1]!=root2 or sum((a[4],b[4],c[4])):continue
     lo=max(a[2],b[2]-a[4],c[2]-a[4]-b[4]);hi=min(a[3],b[3]-a[4],c[3]-a[4]-b[4])
     if lo<hi:
      vals=set(S[root2][lo:hi]); directed_bad+=sum(c[5][b[5][a[5][x]]]!=x for x in vals)
  length,distinct,_=traversals[0];ok=directed_bad==0
  bad+=directed_bad
  if ok:best=max(best,distinct)
  triangles.append({'passage_ids':ids,'overlap_length':length,'distinct_labels':distinct,'agreeing':ok,'directed_conflicts':directed_bad})
 return {'triangles':len(triangles),'agreeing_triangles':sum(t['agreeing'] for t in triangles),'conflicts':bad,'support':best,'effective_support':best if not bad else 0,'details':triangles}
def toy(swap=False):
 H=[]
 for a,b in [(0,1),(1,2),(0,2)]:
  m=[[i,(1-i if swap and (a,b)==(0,2) and i<2 else i)] for i in range(3)]
  H.append(dict(i=a,j=b,start=0,other_start=0,offset=0,length=3,arrows=m))
 return [[0,1,2]]*3,H
def basic(x):return {k:x[k] for k in ('triangles','agreeing_triangles','conflicts','support')}
def main(out):
 out.mkdir(parents=True,exist_ok=True);E=read(P/'EXPECTED.json');checks={}
 for name,sw in [('identity',False),('one_conflicting_triangle',True)]:
  s,h=toy(sw);checks[name]=basic(triangle(s,h))
 checks['empty']=basic(triangle([],[]))
 for name in checks:assert norm(checks[name])==norm(E['toys'][name]),(name,checks[name])
 raw=read(ROOT/'data/derived/messages.json');S=[raw['messages'][n]['values'][1:] for n in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
 H=read(ROOT/'results/eye_deletion_independent_rebuild_20261029/PASSAGES.json')[0]['detector'];eye=triangle(S,H); assert len(H)==18
 assert norm({'triangle_agreements':eye['support'],'triangle_failures':eye['conflicts']})==norm(E['eye']),basic(eye)
 kp=lines(K/'raw.jsonl');ks=lines(K/'scores.jsonl');lp=[r for r in lines(L/'main_packets.jsonl') if r['id']=='TC6'];ls=[r for r in lines(L/'main_scores.jsonl') if r['id']=='TC6']
 records=[];actual={'K0':[],'TC6':[]}
 for family,packets,scores in [('K0',kp,ks),('TC6',lp,ls)]:
  assert len(packets)==len(scores)==len(E[family]);
  for q,sc in zip(packets,scores):
   assert q['trial']==sc['trial']; t=triangle(q['S'],q['H']); graph=sc['graph'] if family=='K0' else sc
   flag=t['support']>=25 and t['conflicts']==0
   row={'trial':q['trial'],'pass':flag}
   if family=='TC6':row.update(triangle_agreements=t['support'],triangle_failures=t['conflicts'])
   actual[family].append(row)
   assert t['support']==graph['triangle_agreements'] and t['conflicts']==graph['triangle_failures'],(family,q['trial'])
   records.append((family,q,sc,t))
  assert norm(actual[family])==norm(E[family]),family
 save(out/'CONTROL.json',{'status':'PASS','toys':checks,'eye':basic(eye),'K0_compared':len(kp),'K0_pass':sum(x['pass'] for x in actual['K0']),'TC6_compared':len(lp),'canonical_json_equality':True})
 stamp('stage1','PASS')
 def anatomy(S,H,t):
  pairs=[]
  for i,j in itertools.combinations(range(len(H)),2):
   for body in set((H[i]['i'],H[i]['j'])) & set((H[j]['i'],H[j]['j'])):
    def bounds(h):
     a=h['start'] if h['i']==body else h['other_start'];return a,a+h['length']
    a,b=bounds(H[i]);c,d=bounds(H[j]);lo=max(a,c);hi=min(b,d)
    if hi>lo:pairs.append({'passage_ids':[i,j],'body':body,'length':hi-lo,'distinct_labels':len(set(S[body][lo:hi]))})
  tri=t['details']; lens=[x['overlap_length'] for x in tri];ds=[x['distinct_labels'] for x in tri]
  return {'passages':len(H),'passage_lengths':[h['length'] for h in H],'pairwise_overlaps':pairs,'triangle':t,'mean_triangle_overlap':statistics.mean(lens) if lens else None,'mean_triangle_distinct':statistics.mean(ds) if ds else None,'max_triangle_distinct':max(ds,default=0)}
 def classify(a):
  t=a['triangle']
  if t['support']>=25 and not t['conflicts']:return 'PASS'
  if a['passages']<3:return 'F1'
  if t['conflicts']:return 'F3'
  if t['triangles'] and a['max_triangle_distinct']<25:return 'F2'
  return 'F4'
 rows=[]
 for family,q,s,t in records:
  a=anatomy(q['S'],q['H'],t);rows.append({'family':family,'trial':q['trial'],'language':q['language'],'book':q['book']['id'],'class':classify(a),'anatomy':a,'other_hits':{k:v for k,v in s['hits'].items() if k!='triangle_agreements'}})
 eye_a=anatomy(S,H,eye)
 save(out/'GROUPS.json',rows)
 def group(rs):
  ct=collections.Counter(r['class'] for r in rs);return {'n':len(rs),'classes':dict(sorted(ct.items())),'failures':len(rs)-ct['PASS'],'failure_rate':(len(rs)-ct['PASS'])/len(rs)}
 summary={'eye':{'class':classify(eye_a),'passages':eye_a['passages'],'triangles':eye['triangles'],'agreeing_triangles':eye['agreeing_triangles'],'support':eye['support'],'conflicts':eye['conflicts'],'mean_triangle_overlap':eye_a['mean_triangle_overlap'],'mean_triangle_distinct':eye_a['mean_triangle_distinct']},'families':{}}
 for fam in ('K0','TC6'):
  rs=[r for r in rows if r['family']==fam];z=group(rs);z['language']={str(k):group([r for r in rs if r['language']==k]) for k in sorted(set(r['language'] for r in rs))};z['book']={str(k):group([r for r in rs if r['book']==k]) for k in sorted(set(r['book'] for r in rs))}
  z['correlations']={}
  for axis in ('mean_triangle_overlap','mean_triangle_distinct'):
   rr=[r for r in rs if r['anatomy'][axis] is not None];v=spearmanr([r['anatomy']['triangle']['support'] for r in rr],[r['anatomy'][axis] for r in rr]).statistic
   x=eye_a[axis];z['correlations'][axis]={'n':len(rr),'spearman':float(v) if v==v else None,'eye':x,'groups_below_eye':sum(r['anatomy'][axis]<x for r in rr),'groups_equal_eye':sum(r['anatomy'][axis]==x for r in rr)}
  z['support_eye_rank']={'below':sum(r['anatomy']['triangle']['support']<eye['support'] for r in rs),'equal':sum(r['anatomy']['triangle']['support']==eye['support'] for r in rs)}
  summary['families'][fam]=z
 common=[c for c in ('F1','F2','F3','F4') if all(summary['families'][f]['classes'].get(c,0)>=.6*summary['families'][f]['failures'] and summary['families'][f]['failures']>0 for f in ('K0','TC6'))]
 summary['verdict']='SAME_MECHANISM' if common else 'DIFFERENT_MECHANISM';summary['common_class']=common
 save(out/'SUMMARY.json',summary);stamp('stage2','PASS')
 table={}
 for fam in ('K0','TC6'):
  rs=[r for r in rows if r['family']==fam];table[fam]={}
  for limit in (0,1):
   for threshold in (20,25,30):
    n=sum(all(v is True for v in r['other_hits'].values()) and r['anatomy']['triangle']['support']>=threshold and r['anatomy']['triangle']['conflicts']<=limit for r in rs)
    table[fam][f't{threshold}_c{limit}']={'joint':n,'n':len(rs),'rate':n/len(rs)}
 table['eye']={f't{threshold}_c{limit}':{'support_margin':eye['support']-threshold,'conflict_margin':limit-eye['conflicts'],'passes_triangle':eye['support']>=threshold and eye['conflicts']<=limit} for limit in (0,1) for threshold in (20,25,30)}
 save(out/'COUNTERFACTUAL.json',table);stamp('stage3','PASS')
if __name__=='__main__':main(Path(sys.argv[1]))
