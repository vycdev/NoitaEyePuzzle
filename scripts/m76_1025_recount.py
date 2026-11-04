"""Independent saved-call parser/counter and physical-position oracle; no search imports."""
from m76_1025_common import *
import collections,math,mmap,struct
clock('stage4_recount_start')
def parse(path):
 z=iter(Path(path).read_text().split());n,a,m=int(next(z)),int(next(z)),int(next(z));cap=float(next(z));width,depth,kind=[int(next(z))for _ in range(3)];ct=[];cr=[]
 for _ in range(m):
  ll,cl=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(ll)]);cr.append([int(next(z))for _ in range(cl)])
 assert not list(z)
 return dict(n=n,a=a,m=m,cap=cap,width=width,depth=depth,kind=kind,ct=ct,cr=cr)
def plan(ct,depth):
 ev=[]
 for pos in range(depth):
  seen={}
  for j,row in enumerate(ct):seen.setdefault(tuple(row[:pos+1]),[]).append(j)
  ev.extend(dict(position=pos,bodies=b)for b in seen.values())
 return ev
def encoded(d):
 z=[d['n'],d['a'],d['m'],d['cap'],d['width'],d['depth'],d['kind']]
 for ct,cr in zip(d['ct'],d['cr']):z.extend([len(ct),len(cr),*ct,*cr])
 return ' '.join(map(str,z))+'\n'
subprocess.run(['clang++','-std=c++17','-O3',str(ROOT/'scripts/m76_1025_oracle.cpp'),'-o',str(G/'oracle')],check=True)
verification=[]
def oracle(name,d,expected):
 inp=G/f'inputs/recount_{name}.in';out=G/f'outputs/recount_{name}.jsonl';assert not out.exists()
 inp.write_text(encoded(d));start=time.monotonic()
 with inp.open()as f,out.open('w')as o:p=subprocess.run([str(G/'oracle')],stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=180,env=os.environ)
 assert not p.returncode,(name,p.stderr.decode())
 got=[json.loads(s)for s in out.read_text().splitlines()];assert got==expected,('independent physical root disagreement',name)
 verification.append(dict(name=name,input=pin(inp),output=pin(out),seconds=time.monotonic()-start,agrees=True))
calls=[json.loads(s)for s in (G/'CALLS1025.jsonl').read_text().splitlines()];assert len({r['name']for r in calls})==len(calls)
models={};files=[]
for a in [27,30]:
 f=(H13/f'generated/models/A{a}_order5.bin').open('rb');files.append(f);models[a]=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
rowsummary=[];frontier_rows=0;prefix_records=0;reduced_final_checks=0
for call in calls:
 for key in ['input','output']:assert sha(call[key]['path'])==call[key]['sha256']
 binary=Path(call['binary']['path']);available=binary if sha(binary)==call['binary']['sha256']else G/'grow_v1';assert sha(available)==call['binary']['sha256']
 if call['model']:assert sha(call['model']['path'])==call['model']['sha256']
 d=parse(call['input']['path']);rows=[json.loads(s)for s in Path(call['output']['path']).read_text().splitlines()];summary=rows[-1]
 assert summary['type']=='summary'and summary['keys']==0
 assert all(call[k]==v for k,v in summary.items())
 assert call['kind']==d['kind'];event=plan(d['ct'],d['depth']);offset=65 if 'control_grow_'in call['name']and 'v2_'not in call['name']else 97
 if d['kind']==0:
  frontier=[r for r in rows if r['type']=='frontier'];assert summary['steps']==len(frontier)
  previous={'':0.0};history=[[]for _ in range(d['m'])];complete=[0]*d['m'];previous_word_sum=d['a']**2;complete_parent_tests=0;last_root_tests=0
  for step,row in enumerate(frontier):
   frontier_rows+=1;prefix_records+=row['retained'];e=event[step]
   assert row['step']==step and row['position']==e['position']and row['bodies']==e['bodies']
   assert len(row['prefixes'])==row['retained']and row['retained']<=d['width']and row['retained']<=row['candidates_before_trim']
   assert len({p[0]for p in row['prefixes']})==row['retained']
   complete_parent_tests+=previous_word_sum;assert row['parent_tests']==complete_parent_tests
   assert last_root_tests<=row['root_tests']<=d['a']*row['parent_tests'];last_root_tests=row['root_tests']
   scores=[];exact={}
   for code,score,words in row['prefixes']:
    assert len(code)==step+1 and code[:-1]in previous and 0<words<=d['a']**2
    assert all(0<=ord(c)-offset<d['a']for c in code)
    expected=previous[code[:-1]];letter=ord(code[-1])-offset
    for j in e['bodies']:
     n=min(5,e['position']+1)
     if not call['model']:expected-=math.log(d['a'])
     else:
      seq=[ord(code[index])-offset for index in history[j][-(n-1):]]if n>1 else[];seq.append(letter);index=0
      for value in seq:index=index*d['a']+value
      base=sum(d['a']**k for k in range(1,n));expected+=struct.unpack_from('<f',models[d['a']],4*(base+index))[0]
    assert abs(expected-score)<3e-7,('language score differs',call['name'],step,code,score,expected)
    exact[code]=expected
    scores.append((code,score,words))
   assert [p[0]for p in scores]==sorted(exact,key=lambda code:(-exact[code],code))
   previous=exact;previous_word_sum=sum(p[2]for p in row['prefixes'])
   for j in e['bodies']:history[j].append(step);complete[j]+=1
   assert row['complete_depth']==min(complete)
  assert summary['retained']==len(previous)and summary['complete_depth']==min(complete)
  assert summary['root_tests']==summary['children_tested']and summary['root_tests']>=last_root_tests
  if summary['status']=='CAPPED':assert complete_parent_tests<summary['parent_tests']<=complete_parent_tests+previous_word_sum
  else:assert summary['parent_tests']==complete_parent_tests and summary['root_tests']==last_root_tests
  if summary['status']=='EMPTY':assert not previous
  elif summary['status']=='FRONTIER':assert len(frontier)==len(event)and previous
  else:assert summary['status']=='CAPPED'
  if call['name'].startswith('control_grow_'):
   for index,(code,score,words)in enumerate(frontier[-1]['prefixes']):
    crib=[[]for _ in d['ct']]
    for char,e in zip(code,event):
     for j in e['bodies']:crib[j].append(ord(char)-offset)
    test={**d,'kind':1,'cr':crib};actual=[]
    # The final complete set was exhaustively checked at construction; this
    # independent native oracle now verifies each emitted prefix's keyword set.
    inp=G/f'inputs/recount_{call["name"]}_{index}.in';out=G/f'outputs/recount_{call["name"]}_{index}.jsonl';assert not out.exists();inp.write_text(encoded(test))
    with inp.open()as f,out.open('w')as o:p=subprocess.run([str(G/'oracle')],stdin=f,stdout=o,timeout=60,env=os.environ)
    assert not p.returncode;got=json.loads(out.read_text());assert len(got['legal_words'])==words
    verification.append(dict(name=call['name']+f'_{index}',input=pin(inp),output=pin(out),agrees=True));reduced_final_checks+=1
 else:
  expected=[r for r in rows if r['type']in['true_curve','extension']]
  if d['kind']==2:
   curves=[r for r in rows if r['type']=='true_curve'];er=[r for r in rows if r['type']=='extension']
   assert summary['root_tests']==(len(curves)+len(er))*d['a']**2+d['a']*sum(r['parent_words']for r in er)
  if d['kind']==1:expected=[dict(type='true_curve',length=-1,legal_words=summary['legal_words'])]
  oracle(call['name'],d,expected)
 rowsummary.append(dict(name=call['name'],kind=d['kind'],status=summary['status'],root_tests=summary['root_tests'],keys=0,seconds=summary['seconds'],input_output_seals=True,rows=len(rows)))
# Rebuild every pilot truth rank and extension numerator from sealed outputs.
pilot=read(R/'PILOT1025.json');growth=read(R/'PILOT_OUTPUT_SEAL1025.json')['records'];diag=read(R/'PILOT_DIAGNOSTICS_SEAL1025.json')['records'];extensions={};grades=[]
for grade in pilot['grades']:
 i=grade['case'];answer=read(G/f'answers/pilot_{i}.json');d=parse(next(c for c in calls if c['name']==f'pilot_{i}_plant_grow')['input']['path']);ev=plan(d['ct'],32)
 truth=''.join(chr(97+answer['text'][e['bodies'][0]][e['position']])for e in ev);rec=next(c for c in calls if c['name']==f'pilot_{i}_plant_grow');rankrows=[]
 for row in map(json.loads,Path(rec['output']['path']).read_text().splitlines()):
  if row['type']!='frontier':continue
  rank=next((j+1 for j,p in enumerate(row['prefixes'])if p[0]==truth[:row['step']+1]),None)
  rankrows.append(dict(step=row['step'],position=row['position'],bodies=row['bodies'],complete_depth=row['complete_depth'],rank=rank,candidates_before_trim=row['candidates_before_trim']))
 assert rankrows==read(grade['rank_receipt']['path'])and sha(grade['rank_receipt']['path'])==grade['rank_receipt']['sha256']
 lost=next((r for r in rankrows if r['rank']is None),None);assert lost==grade['first_loss']
 retained=rec['complete_depth']==32 and lost is None;assert retained==grade['true_retained_all_steps']
 grades.append(retained and grade['affordable'])
 for kind in ['plant','null']:
  c=next(r['call']for r in diag if r['case']==i and r['kind']==kind);er=[]
  for row in map(json.loads,Path(c['output']['path']).read_text().splitlines()):
   if row['type']!='extension':continue
   counts=row['legal_words_per_letter'];true=row['true_letter']
   for body in row['bodies']:er.append(dict(body=body,length=row['length'],group=row['bodies'],parent_words=row['parent_words'],true_survives=counts[true]>0,true_words=counts[true],wrong_surviving=sum(v>0 for j,v in enumerate(counts)if j!=true),wrong_total=d['a']-1,wrong_words=sum(v for j,v in enumerate(counts)if j!=true)))
  extensions[f'{i}_{kind}']=er
assert extensions==pilot['per_body_extensions'];assert sum(grades)==pilot['retained_and_affordable']
for length,p in pilot['pooled_extensions'].items():
 for kind in ['plant','null']:
  chosen=[r for key,rr in extensions.items()if key.endswith('_'+kind)for r in rr if r['length']==int(length)]
  assert p[kind]==dict(body_trials=len(chosen),true_survives=sum(r['true_survives']for r in chosen),wrong_survives=sum(r['wrong_surviving']for r in chosen),wrong_total=sum(r['wrong_total']for r in chosen))
# Certificates are checked with separate literal histogram/mask calculations.
nulls=[]
for i in range(4):
 parent=read(G/f'inputs/pilot_{i}_plant.json')['ct'];child=read(G/f'inputs/pilot_{i}_null.json')['ct'];cert=read(G/f'pilot_{i}_null_certificate.json')
 assert all(cert['checks'].values());assert [x==y for x,y in zip(parent[0],parent[1])]==[x==y for x,y in zip(child[0],child[1])]
 assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,child));assert all(x!=y for row in child for x,y in zip(row,row[1:]))
 def lcp(x,y):return next((j for j,(a,b)in enumerate(zip(x,y))if a!=b),min(len(x),len(y)))
 assert all(lcp(parent[j],parent[k])==lcp(child[j],child[k])for j in range(9)for k in range(j))
 def pattern(row):
  seen={};return[seen.setdefault(x,len(seen))for x in row]
 for h in cert['blocks']:
  x=child[h['i']][h['s']:h['t']];y=child[h['j']][h['u']:h['v']];assert pattern(x)==pattern(y)and sum(a==b for a,b in zip(x,y))==h['literal']and len(x)-len(set(x))==h['rich']
 nulls.append(dict(case=i,all_certificates_agree=True,changed=sum(x!=y for x,y in zip(sum(parent,[]),sum(child,[])))))
pins=read(R/'PINS1025.json')['files'];mutable=['notes/IDEAS.md','data/research-map.json']
assert all(sha(p['path'])==p['sha256']for p in pins if not any(p['path'].endswith(x)for x in mutable))
write(G/'RECOUNT_VERIFICATION1025.json',verification)
write(R/'RECOUNT1025.json',dict(status='PASS',primary_native_calls=len(calls),call_counts=dict(collections.Counter(str(c['kind'])for c in calls)),primary_rows=rowsummary,keys=0,primary_frontier_rows=frontier_rows,primary_prefix_records=prefix_records,independent_physical_oracle_replays=len(verification),independent_final_reduced_prefixes=reduced_final_checks,verification=pin(G/'RECOUNT_VERIFICATION1025.json'),oracle_source=pin(ROOT/'scripts/m76_1025_oracle.cpp'),oracle_binary=pin(G/'oracle'),nulls=nulls,pilot_pass=pilot['status']=='PASS',eye_calls=0,eye_null_calls=0,all_historical_scientific_pins_unchanged=True,recount_scope='All call seals, statuses, frontier lengths/order/model scores and pilot ranks/numerators; independent physical-position replay of every supplied-prefix diagnostic and every emitted reduced final prefix. Search is not rerun.'))
for model in models.values():model.close()
for f in files:f.close()
clock('stage4_recount_complete',primary_calls=len(calls),verification_replays=len(verification),status='PASS')
