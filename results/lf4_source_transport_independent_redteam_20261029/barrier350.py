#!/Users/vycdev/eyeloop/venv/bin/python
"""Pre-pilot end-to-end barriers. All cases are fixtures, not scientific plants."""
import copy,json,random,sys,importlib.util,hashlib
from pathlib import Path
import study350 as s
import report350
import source350,physical350,returns350,floors350,null350

def carrier(bits,seed):
 rng=random.Random(seed);a=[]
 for _ in range(source350.L[0]):
  v=rng.randrange(83)
  while a and v==a[-1]:v=rng.randrange(83)
  a.append(v)
 b=a[:24]
 for i in range(24,source350.L[1]):
  if i<len(a) and bits(i):v=a[i]
  else:
   v=(a[i]+17)%83 if i<len(a) else rng.randrange(83)
   while v==b[-1] or (i<len(a) and (v==a[i] or (i+1<len(a) and v==a[i+1]))):v=(v+1)%83
  assert v!=b[-1];b.append(v)
 S=[a,b]
 for n in source350.L[2:]:
  z=[]
  while len(z)<n:
   v=rng.randrange(83)
   if not z and any(v==q[0] for q in S):continue
   if z and v==z[-1]:continue
   z.append(v)
  S.append(z)
 return S

def group(trial,a,b):return {'trial':trial,'family':'contiguous','language':'en','book':1400,'arms':{'LF4':a,'K0':b}}
def expect(gs,null=True):return [(g['trial'],a,n) for g in gs for a in s.ARMS for n in ((False,True) if null else (False,))]
def read(p):return [json.loads(x) for x in p.read_text().splitlines()]
def badfile(p,records,expected):
 p.write_text(''.join(json.dumps(x)+'\n' for x in records))
 try:s.validate(p,expected,'contiguous')
 except (ValueError,AssertionError,KeyError,IndexError):return
 raise AssertionError('corruption accepted')
def recount_ref(S,H):
 ours=floors350.evaluate(S,H);ref=s.scalar.structure_count(S,H)
 for k in list(floors350.LIMIT)+['triangle_failures','hits','joint']:
  assert ours[k]==ref[k],(k,ours[k],ref[k])

def main():
 s.clock('barrier_precheck',reserve=2400);attempt=int(sys.argv[1]);D=s.G/f'barrier_attempt_{attempt}';D.mkdir(exist_ok=False);receipt={}
 receipt['tiny_physical_cases']=physical350.test();receipt['return_unit']=returns350.test()
 # Reference comparison of canonical sliding detector against direct maximal-window scan.
 spec=importlib.util.spec_from_file_location('direct_detector',s.O.parent/'lf4_fresh_source_generalization_20261029/detector_audit.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 rng=random.Random(350000800);packets=[]
 for t in range(8):
  S=[[rng.randrange(83) for _ in range(49)] for _ in range(9)];pattern=[rng.randrange(13) for _ in range(30)];S[0][8:38]=pattern;S[1][12:42]=[(x+17+t)%83 for x in pattern];packets.append(S)
 spans=s.detect(packets)
 for S,H in zip(packets,spans):
  key=lambda h:(h['i'],h['j'],h['offset'],h['start'])
  assert sorted(mod.direct(S),key=key)==sorted(H,key=key)
 receipt['detector_direct']={'packets':8,'matched_spans':sum(map(len,spans))}
 # Two full physical fixture groups regenerated independently through the real disk pipeline.
 a=D/'build_a';b=D/'build_b';a.mkdir();b.mkdir();r,seal=s.stage('contiguous',350000000,2,'physical',a);r2,seal2=s.stage('contiguous',350000000,2,'physical',b)
 for suf in ('_raw.jsonl','_closed.jsonl'):assert s.filehash(a/('physical'+suf))==s.filehash(b/('physical'+suf))
 assert s.canon(s.aggregate(r))==s.canon(s.aggregate(r2)) and s.signs(r)==s.signs(r2)
 for q in r:recount_ref(q['S'],q['H'])
 receipt['physical_disk_rebuild']={'records':len(r),'raw':seal['raw'],'closed':seal['closed'],'aggregate_equal':True,'integer_floor_oracle':True}
 groups=[json.loads(x) for x in (a/'physical_raw.jsonl').read_text().splitlines()];k=groups[0]['key'];pt=groups[0]['pt'];good=groups[0]['arms']['LF4'];assert [physical350.pull(k,p,'LF4') for p in pt]==good
 assert [physical350.pull(k,p,'K0') for p in pt]!=good
 altered=copy.deepcopy(k);altered['actions'][0]=list(reversed(altered['actions'][0]));assert [physical350.pull(altered,p,'LF4') for p in pt]!=good
 assert groups[1]['arms']['LF4']!=good
 positive=s.group('contiguous',350000002,'en',0);ex0=returns350.measure(positive['arms']['LF4'])['E8'];ex1=returns350.measure(positive['arms']['K0'])['E8'];assert ex0 and ex1 and ex0[0]*ex1[1]<ex1[0]*ex0[1]
 assert positive['arms']['LF4']!=good
 pp=D/'positive_physical.jsonl';s.finalize([positive],pp,include_null=False);pr=s.validate(pp,expect([positive],False),'contiguous');assert s.signs(pr)['decreases']==1
 report350.render({'contiguous':pr},D,'positive_a');report350.render({'contiguous':s.validate(pp,expect([positive],False),'contiguous')},D,'positive_b')
 for ext in ('_summary.json','_cases.csv'):assert s.filehash(D/('positive_a'+ext))==s.filehash(D/('positive_b'+ext))
 receipt['physical_reader_shift']={'LF4_E8':ex0,'K0_E8':ex1,'favorable':True,'actual_finalizer_report_reconstructed':True,'altered_history_action_wrong_seed_rejected':True}
 # Explicit artificial floor count carriers: no claim that these are physical packets.
 base=groups[0]['arms']['LF4'];gs=[]
 for i,(name,limit) in enumerate(floors350.LIMIT.items()):
  z={k:0 for k in floors350.LIMIT};z['triangle_failures']=0
  low=z.copy();low[name]=limit-1;high=z.copy();high[name]=limit
  g=group(350000100+i,base,base);g['carrier']={'LF4':low,'K0':high};gs.append(g)
 path=D/'artificial_floors.jsonl';s.finalize(gs,path,include_null=False);rr=s.validate(path,expect(gs,False),'contiguous',allow_carriers=True);report=s.aggregate(rr)
 for i,name in enumerate(floors350.LIMIT):
  low=next(q for q in rr if q['trial']==350000100+i and q['arm']=='LF4');high=next(q for q in rr if q['trial']==350000100+i and q['arm']=='K0')
  assert not low['measurement']['structure']['hits'][name] and high['measurement']['structure']['hits'][name]
 assert all(report['LF4/original/pooled']['six_floors'][name]==0 and report['K0/original/pooled']['six_floors'][name]==1 for name in floors350.LIMIT)
 s.dump(D/'artificial_floor_report.json',report);assert s.canon(s.aggregate(s.validate(path,expect(gs,False),'contiguous',True)))==s.canon(report)
 try:s.validate(path,expect(gs,False),'contiguous')
 except ValueError:pass
 else:raise AssertionError('artificial fixture accepted as plant')
 z={k:v for k,v in floors350.LIMIT.items()};z['triangle_failures']=1;assert not floors350.classify(z)['hits']['triangle_agreements']
 receipt['artificial_floor_boundaries']={k:[v-1,v] for k,v in floors350.LIMIT.items()};receipt['artificial_triangle_failure_rejected']=True
 # Mixed histogram, rational ties, no divergence, clipped and end-censored runs on disk.
 mixed=carrier(lambda i:(26<=i<28 or 31<=i<44 or 47<=i<64),350000300)
 m=returns350.measure(mixed);assert all(x in m['histogram'] for x in (2,13,17)),m
 half1=carrier(lambda i:i in (25,35),350000301);half2=carrier(lambda i:i in (25,26,35,36),350000301)
 x,y=returns350.measure(half1)['E8'],returns350.measure(half2)['E8'];assert x==[1,2] and y==[2,4],(x,y)
 zero=carrier(lambda i:False,350000302);clip=carrier(lambda i:80<=i<98,350000303)
 assert returns350.measure(zero)['E8'] is None and any(int(k)>=13 for k in returns350.measure(clip)['full_histogram']) and not any(int(k)>=13 for k in returns350.measure(clip)['histogram'])
 common=carrier(lambda i:False,350000304)[0];nodiv=[(common*((n+len(common)-1)//len(common)))[:n] for n in source350.L]
 end=carrier(lambda i:85<=i<98,350000305)
 fg=[group(350000310,mixed,mixed),group(350000311,half1,half2),group(350000312,zero,clip),group(350000313,nodiv,end)]
 fp=D/'return_fixtures.jsonl';s.finalize(fg,fp,include_null=False);fr=s.validate(fp,expect(fg,False),'contiguous');s.dump(D/'return_fixtures_report.json',s.aggregate(fr))
 assert s.signs([q for q in fr if q['trial']==350000310])['ties']==1
 assert s.signs([q for q in fr if q['trial']==350000311])['ties']==1
 assert s.signs([q for q in fr if q['trial']==350000312])['missing']==1
 assert s.signs([q for q in fr if q['trial']==350000313])['missing']==1
 receipt['disk_return_cases']={'mixed_2_13_17':True,'rational_1_2_vs_2_4':True,'self_pair_tie':True,'zero_and_no_divergence':True,'clipped_and_end_censored':True}
 # Missing, duplicate, family and sufficient count corruption: rehash after mutation.
 records=read(a/'physical_closed.jsonl');exp=expect(groups);bad=D/'bad.jsonl';reject=[]
 for name,arr in [('missing',records[:-1]),('duplicate',records+[records[0]])]:badfile(bad,arr,exp);reject.append(name)
 for name in ('family','count'):
  arr=copy.deepcopy(records);q=arr[0]['row']
  if name=='family':q['family']='markov'
  else:q['measurement']['returns']['S2']+=1
  arr[0]=s.envelope(q);badfile(bad,arr,exp);reject.append(name)
 # Full null fixture with a detectable repeated-substitution block.
 rng=random.Random(350000400);base=[]
 for t in range(source350.L[0]):
  v=rng.randrange(12)
  while base and v==base[-1]:v=rng.randrange(12)
  base.append(v)
 S=[base,base[:24]+[x+20 for x in base[24:]]+[30,31,32,33]]
 for n in source350.L[2:]:
  v=[]
  while len(v)<n:
   a0=rng.randrange(83)
   if (not v and a0==base[0]) or (v and v[-1]==a0):continue
   v.append(a0)
  S.append(v)
 ng=[group(350000400,S,S)];np=D/'null_fixture.jsonl';s.finalize(ng,np);nr=s.validate(np,expect(ng),'contiguous');rec=read(np)
 original=next(q for q in nr if q['arm']=='LF4' and not q['null']);null=next(q for q in nr if q['arm']=='LF4' and q['null']);fixed,blocks=null350.constraints(original['S'],original['H']);assert any(blocks)
 ix=next(i for i,e in enumerate(rec) if e['row']['arm']=='LF4' and e['row']['null'])
 def fault(T):
  arr=copy.deepcopy(rec);q=arr[ix]['row'];q['S']=T;q['H']=s.detect([T])[0];q['measurement']=s.metrics(T,q['H']);arr[ix]=s.envelope(q);badfile(bad,arr,expect(ng))
 T=copy.deepcopy(null['S']);where=next((i,k) for i,v in enumerate(T) for k in range(1,len(v)-1) if k not in fixed[i] and k not in blocks[i]);i,k=where;v=(T[i][k]+1)%83
 while v in (T[i][k-1],T[i][k],T[i][k+1]):v=(v+1)%83
 T[i][k]=v;fault(T);reject.append('rehash_histogram_only')
 found=None
 for i in range(9):
  for j in sorted(blocks[i]-fixed[i]):
   for k in range(len(S[i])):
    if j==k or k in fixed[i] or null['S'][i][j]==null['S'][i][k]:continue
    T=copy.deepcopy(null['S']);T[i][j],T[i][k]=T[i][k],T[i][j]
    if any(a==b for a,b in zip(T[i],T[i][1:])):continue
    if all(T[h][t]==null['null_info']['permutation'][original['S'][h][t]] for h in range(9) for t in blocks[h]):continue
    found=T;break
   if found:break
  if found:break
 assert found is not None;assert all(Counter(a)==Counter(b) for a,b in zip(found,null['S']));fault(found);reject.append('rehash_block_only_histogram_preserved')
 receipt['finalizer_rejections']=reject
 s.dump(s.O/'BARRIER.json',receipt);s.clock('barrier_checkpoint',reserve=2200);print(json.dumps(receipt),flush=True)
if __name__=='__main__':
 from collections import Counter
 main()
