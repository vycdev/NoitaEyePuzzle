import json, pathlib, hashlib, itertools, collections, time, sys, os
R=pathlib.Path(__file__).resolve().parent; G=R/'generated'; G.mkdir(exist_ok=True)
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(s):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def lcp(a,b):
 k=0
 while k<min(len(a),len(b)) and a[k]==b[k]: k+=1
 return k
def prior(S):return [max([lcp(S[j],a) for a in S[:j]],default=0) for j in range(len(S))]
def quality(a,b,m,den,rep):return len(a)>=m and sum(x==y for x,y in zip(a,b))*den<=len(a) and len(a)-len(set(a))>=rep
def valid(a,b):
 d={};e={}
 for x,y in zip(a,b):
  if (x in d and d[x]!=y) or (y in e and e[y]!=x):return False
  d[x]=y;e[y]=x
 return True
def pack(i,j,x,y,a,b):return [i,j,x,y,len(a),[list(t) for t in sorted(set(zip(a,b)))]]
def detect(S,pair=False,after=False,m=24,den=4,rep=3):
 out=[]; c=prior(S)
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   ci,cj=(lcp(S[i],S[j]),)*2 if pair else (c[i],c[j]); A=S[i][ci:];B=S[j][cj:]
   for delta in range(-len(A)+1,len(B)):
    x=max(0,-delta);y=x+delta;n=min(len(A)-x,len(B)-y)
    # For each left endpoint, enumerate all bijective ends incrementally.
    candidates=[]
    for l in range(n):
     d={};e={};eq=0;best=None; stop=l
     for r in range(l,n):
      a,b=A[x+r],B[y+r]
      if (a in d and d[a]!=b) or (b in e and e[b]!=a):break
      d[a]=b;e[b]=a;eq+=a==b; stop=r+1; length=stop-l
      if length>=m and eq*den<=length and length-len(d)>=rep:best=stop
     if after:
      if best is not None:candidates.append((l,best))
     elif stop-l>=m and (l==0 or not valid(A[x+l-1:x+stop],B[y+l-1:y+stop])):
      aa=A[x+l:x+stop];bb=B[y+l:y+stop]
      if quality(aa,bb,m,den,rep):candidates.append((l,stop))
    maxend=-1
    for l,r in candidates:
     if after and r<=maxend:continue
     maxend=max(maxend,r)
     aa=A[x+l:x+r];bb=B[y+l:y+r];out.append(pack(i,j,ci+x+l,cj+y+l,aa,bb))
 return sorted(out)
def oracle(S,pair=False,after=False,m=24,den=4,rep=3):
 out=[]; c=prior(S)
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   ci,cj=(lcp(S[i],S[j]),)*2 if pair else (c[i],c[j]);A=S[i];B=S[j]; windows=[]
   for x in range(ci,len(A)):
    for y in range(cj,len(B)):
     for n in range(m,min(len(A)-x,len(B)-y)+1):
      a=A[x:x+n];b=B[y:y+n]
      if not valid(a,b):break
      if quality(a,b,m,den,rep):windows.append((x,y,n))
   for x,y,n in windows:
    if after:
     if any(u-x==v-y and u<=x and u+k>=x+n and (u<x or u+k>x+n) for u,v,k in windows):continue
    else:
     if x>ci and y>cj and valid(A[x-1:x+n],B[y-1:y+n]):continue
     if x+n<len(A) and y+n<len(B) and valid(A[x:x+n+1],B[y:y+n+1]):continue
    out.append(pack(i,j,x,y,A[x:x+n],B[y:y+n]))
 return sorted(out)
def allarms(S,fn=detect,**kw):return {str(p)+str(a):fn(S,p,a,**kw) for p in (0,1) for a in (0,1)}
def check(S,arms):
 for name,spans in arms.items():
  assert len(spans)==len({json.dumps(z) for z in spans})
  for i,j,x,y,n,ar in spans:
   assert 0<=i<j<len(S) and x>=0 and y>=0 and x+n<=len(S[i]) and y+n<=len(S[j]);a=S[i][x:x+n];b=S[j][y:y+n]
   assert valid(a,b) and quality(a,b,24,4,3) and ar==[list(t) for t in sorted(set(zip(a,b)))]
def controls():
 seq=[z for n in range(6) for z in itertools.product(range(3),repeat=n)]; n=0
 for a in seq:
  for b in seq:
   for rep in (0,1):
    for den in (1,4):
     for pair in (False,True):
      for after in (False,True):assert detect([a,b],pair,after,2,den,rep)==oracle([a,b],pair,after,2,den,rep)
   n+=1
 dump(R/'PAIR_ORACLE.json',{'ordered_pairs':n,'threshold_combinations':4,'maximality_rules':2,'prefix_rules':2,'discrepancies':0})
 clock('ternary_pairs_complete')
 triples=0
 for S in itertools.product(list(itertools.product(range(2),repeat=4)),repeat=3):
  for p in (False,True):
   for a in (False,True):assert detect(S,p,a,2,4,1)==oracle(S,p,a,2,4,1)
  triples+=1
 dump(R/'TRIPLE_ORACLE.json',{'ordered_triples':triples,'rule_combinations':4,'discrepancies':0})
 clock('binary_triples_complete')
 # High equality extension fails; its 24-long prefix passes with 6 equal sites.
 a=list(range(21))+[0,1,2]+list(range(21,45)); b=[v+100 for v in a[:24]]+a[24:]
 for k in range(12,18):b[k]=a[k]
 S=[a,b]+[[] for _ in range(7)]; z=allarms(S);assert z==allarms(S,oracle);assert any(t[4]==24 for t in z['01']);assert z['00']!=z['01']
 cases=[S]
 for length in (23,24,25):
  a=list(range(length));a[-3:]=a[:3];b=[x+100 for x in a];cases.append([a,b]+[[] for _ in range(7)])
 for S in cases:
  assert allarms(S)==allarms(S,oracle);assert allarms(S[::-1])==allarms(S[::-1],oracle)
 # serialization and map validation mutations
 S=cases[2];arms=allarms(S);check(S,json.loads(json.dumps(arms))); assert any(t[4]==24 for t in arms['00'])
 bad=json.loads(json.dumps(arms));bad['00'][0][5]=[[999,888]]
 try:check(S,bad);raise RuntimeError('mutation survived')
 except AssertionError:pass
 dump(R/'CONTROLS.json',{'ordered_ternary_pairs':n,'threshold_and_definition_combinations_per_pair':16,'ordered_binary_triples':triples,'triple_combinations':4,'nine_body_cases':len(cases),'reversed_cases':len(cases),'quality_difference':True,'length24':True,'bad_map_rejected':True})
def export(dest=G,pinpath=R/'INPUT_PINS.json'):
 src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029');mf=json.loads((src/'GENERATED_MANIFEST.json').read_text());seal=json.loads((src/'STUDY_SEAL.json').read_text()); old=set(json.loads((R.parent/'isomorph_detector_independent_rebuild_20261030/INPUT_PINS.json').read_text())['main_ids']); pins={}
 data={}
 for kind in ('main','pilot'):
  path=src/'generated'/f'{kind}_closed.jsonl'; entry=next(x for x in mf['files'] if x['path']==f'results/lf4_independent_replication_20261029/generated/{kind}_closed.jsonl');pins[kind]=sha(path);assert all(pins[kind][k]==entry[k] for k in ('bytes','sha256'))
  rows=[]
  for line in path.open():
   row=json.loads(line)['row']
   if row['arm'] not in ('K0','LF4'):continue
   z={k:row[k] for k in ('trial','language','arm','control','S')}
   if z['control']:z['permutation']=row['null_info']['permutation']
   rows.append(z)
  data[kind]=rows
 langs={r['trial']:r['language'] for r in data['main']};cnt=collections.Counter();ids=[]
 for trial in seal['main_ids']:
  lang=langs[trial];cnt[lang]+=1
  if 17<=cnt[lang]<=32:ids.append(trial)
 assert len(ids)==32 and not old.intersection(ids)
 pids=[];cnt=collections.Counter()
 for row in data['pilot']:
  t=row['trial']; lang=row['language']
  if t not in pids and cnt[lang]<2:pids.append(t);cnt[lang]+=1
 assert len(pids)==4 and not set(pids)&set(ids)
 for kind,chosen in [('main',ids),('pilot',pids)]:
  rows=[r for r in data[kind] if r['trial'] in chosen];assert len(rows)==4*len(chosen) and len({key(r) for r in rows})==len(rows)
  (dest/f'{kind}_input.json').write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n')
 dump(pinpath,{'source':pins,'study_seal':sha(src/'STUDY_SEAL.json'),'manifest':sha(src/'GENERATED_MANIFEST.json'),'prior_363_pins':sha(R.parent/'isomorph_detector_independent_rebuild_20261030/INPUT_PINS.json'),'main_ids':ids,'pilot_ids':pids,'oracle_main_ids':[t for lang in ('en','fi') for t in [u for u in ids if langs[u]==lang][:4]],'exports':{k:sha(dest/f'{k}_input.json') for k in ('main','pilot')}})
def key(r):return (r['trial'],r['arm'],r['control'])
def run(rows,fn=detect):
 result=[]
 for row in rows:
  a=allarms(row['S'],fn);check(row['S'],a);result.append({k:row[k] for k in ('trial','arm','control','language')}|{'sets':a})
 return result
def verify_ref(rows,results):
 D={key(r):r for r in results};assert len(D)==len(results)==len(rows)
 for r in rows:assert allarms(r['S'],oracle)==D[key(r)]['sets']
def aggregate(results):
 tables={}; witnesses={}; contrasts=[['00','01'],['00','10'],['00','11'],['10','11'],['01','11']]
 for r in results:
  bucket=f"{r['language']}/{r['arm']}/{'null' if r['control'] else 'original'}";t=tables.setdefault(bucket,{'records':0,'passages':collections.Counter(),'comparisons':{f'{a}-{b}':collections.Counter() for a,b in contrasts}});t['records']+=1
  for arm,sp in r['sets'].items():t['passages'][arm]+=len(sp)
  for a,b in contrasts:
   A={json.dumps(z,separators=(',',':')) for z in r['sets'][a]};B={json.dumps(z,separators=(',',':')) for z in r['sets'][b]}; removed=A-B;added=B-A;c=t['comparisons'][a+'-'+b];c['records_differ']+=bool(removed or added);c['removed']+=len(removed);c['added']+=len(added)
   for typ,items in [('removed',removed),('added',added)]:
    if items and a+'-'+b+'/'+typ not in witnesses:witnesses[a+'-'+b+'/'+typ]={'record':{k:r[k] for k in ('trial','language','arm','control')},'span':json.loads(sorted(items)[0])}
   ea={(z[0],z[1],z[2],z[3],z[4]):z[5] for z in r['sets'][a]};eb={(z[0],z[1],z[2],z[3],z[4]):z[5] for z in r['sets'][b]};c['same_endpoints_changed_map']+=sum(ea[k]!=eb[k] for k in ea.keys()&eb.keys())
   for typ,items in [('removed',removed),('added',added)]:
    spans=[json.loads(z) for z in items];c[typ+'_length_sum']+=sum(z[4] for z in spans);c.update({typ+'_length_'+str(k):v for k,v in collections.Counter(z[4] for z in spans).items()});c[typ+'_covered_endpoint_sites']+=len({(z[0],z[2]+q) for z in spans for q in range(z[4])}|{(z[1],z[3]+q) for z in spans for q in range(z[4])})
 return {'tables':tables,'witnesses':witnesses,'contrasts':contrasts}
def main():
 clock('selector_start');export();dump(R/'FROZEN.json',{'code':sha(R/'study.py'),'spec':sha(R/'SPEC.md'),'input_pins':sha(R/'INPUT_PINS.json'),'controls':sha(R/'CONTROLS.json'),'carrier_controls':sha(R/'CARRIER_CONTROLS.json'),'extra_controls':sha(R/'EXTRA_CONTROLS.json'),'budget_seconds':10800,'oracle_groups':'first four per language','forecast_rule':'16 times slower 16-record detector, four times slower 16-record oracle plus 1200 seconds, conservative total limited to 7200 seconds'});clock('selector_frozen')
 pilot=json.loads((G/'pilot_input.json').read_text()); times=[]
 for z in range(2):
  st=time.monotonic();out=run(pilot);d=time.monotonic()-st;st=time.monotonic();verify_ref(pilot,out);ref=time.monotonic()-st;times.append({'detection':d,'oracle':ref})
  if z==0:
   first=out;dump(G/'pilot_output.json',out);restored=json.loads((G/'pilot_output.json').read_text());assert restored==out
   ptable=aggregate(restored);independent_recount(restored,ptable);dump(R/'PILOT_TABLES.json',ptable);(R/'PILOT_REPORT.md').write_text(report(ptable));assert report(aggregate(json.loads((G/'pilot_output.json').read_text())))==(R/'PILOT_REPORT.md').read_text()
  else:assert out==first
 forecast=16*max(z['detection'] for z in times)+4*max(z['oracle'] for z in times)+1200
 dump(R/'PILOT.json',{'seconds':times,'forecast_seconds_including_1200_delivery':forecast,'observations':len(pilot),'oracle_agreement':True,'identical_second_pass':True,'serialized_report_rebuilt':True})
 clock('pilot_complete')
 if forecast>7200 or time.time()+forecast>1793327577:raise RuntimeError('PILOT_STOP forecast')
 rows=json.loads((G/'main_input.json').read_text());clock('census_start');t=time.monotonic();out=run(rows);dump(G/'main_output.json',out);dump(R/'OUTPUT_SEAL.json',{'output':sha(G/'main_output.json'),'seconds':time.monotonic()-t,'code':sha(R/'study.py'),'spec':sha(R/'SPEC.md')});clock('census_sealed')
 pins=json.loads((R/'INPUT_PINS.json').read_text()); subset=[r for r in rows if r['trial'] in pins['oracle_main_ids']];verify_ref(subset,out if len(subset)==len(out) else [r for r in out if r['trial'] in pins['oracle_main_ids']]);clock('oracle_complete')
 tables=aggregate(out);independent_recount(out,tables);dump(R/'TABLES.json',tables);(R/'RECOUNT.md').write_text(report(tables));dump(G/'witnesses.json',make_witnesses(rows,tables));clock('tables_complete')
 # Empty-directory rebuild, using the authenticated serialized observations.
 import tempfile
 with tempfile.TemporaryDirectory(dir=G) as d:
  root=pathlib.Path(d);assert not list(root.iterdir());export(root,root/'pins.json');assert json.loads((root/'pins.json').read_text())==pins;assert (root/'main_input.json').read_bytes()==(G/'main_input.json').read_bytes();rebuilt=run(json.loads((root/'main_input.json').read_text()));dump(root/'output.json',rebuilt);assert rebuilt==out;assert aggregate(rebuilt)==tables;assert report(aggregate(rebuilt))==(R/'RECOUNT.md').read_text();assert make_witnesses(rows,aggregate(rebuilt))==json.loads((G/'witnesses.json').read_text())
 dump(R/'REBUILD.json',{'empty_directory':True,'observations':len(rows),'second_pass_equal':True,'tables_equal':True,'reference_observations':len(subset),'reference_equal':True});clock('rebuild_complete')
def carrier_controls():
 import random,tempfile
 rng=random.Random(377000000);lens=[98,102,117,101,136,123,118,119,113]
 def base():return [[rng.randrange(83) for _ in range(n)] for n in lens]
 # Three-body prior cut: body 1 shares 30 initial labels with body 0;
 # body 2 has a disjoint-label bijection over that interval.
 S=base();v=[k%12 for k in range(30)];S[0][:30]=v;S[1][:30]=v;S[2][:30]=[x+30 for x in v]
 # Distinct quality failure of a bijective extension on body 3/4.
 a=list(range(21))+[0,1,2]+list(range(21,45));b=[v+50 for v in a[:24]]+a[24:]
 for k in range(12,18):b[k]=a[k]
 S[3][10:58]=a;S[4][12:60]=b;S[3][9]=a[0];S[4][11]=b[0]+1
 rows=[]
 for t in range(16):
  bodies=S if t==0 else [([0,1]*70)[:n] for n in lens]
  if 1<=t<=5:
   bodies=base();length=(23,24,25,24,24)[t-1];aa=list(range(length));aa[-3:]=aa[:3];bb=[x+40 for x in aa]
   if t in (4,5):
    for q in range(9,9+(6 if t==4 else 7)):bb[q]=aa[q]
   x=len(bodies[0])-length;y=len(bodies[1])-length;bodies[0][x:]=aa;bodies[1][y:]=bb
   bodies[0][x-1]=aa[0];bodies[1][y-1]=bb[0]+1
  rows.append({'trial':377000000+t,'language':'en' if t<8 else 'fi','arm':'carrier','control':bool(t%2),'S':bodies})
 with tempfile.TemporaryDirectory(dir=G) as d:
  p=pathlib.Path(d);dump(p/'input.json',rows);rr=json.loads((p/'input.json').read_text());out=run(rr);dump(p/'out.json',out);out=json.loads((p/'out.json').read_text());tab=aggregate(out);dump(p/'table.json',tab)
  for r,o in zip(rr[:6],out[:6]):assert allarms(r['S'],oracle)==o['sets']
  for t in range(1,6):
   length=(23,24,25,24,24)[t-1];x=lens[0]-length;y=lens[1]-length
   found=any(z[:5]==[0,1,x,y,length] for z in out[t]['sets']['00'])
   assert found==(t in (2,3,4)),(t,found)
  assert all(not any(r['sets'].values()) for r in out[6:]);a=out[0]['sets'];assert a['00']!=a['01'] and a['00']!=a['10'];assert any(x[4]==24 for x in a['01']);assert json.loads((p/'table.json').read_text())==tab
  # Validate record cardinality and duplicate spans, range and map integrity.
  def audit(rs,outputs):
   idx={key(x):x for x in outputs};assert len(idx)==len(outputs)==len(rs) and set(idx)=={key(x) for x in rs}
   for r in rs:check(r['S'],idx[key(r)]['sets'])
  audit(rr,out)
  for mode in range(6):
   z=json.loads(json.dumps(out))
   if mode==0:z.pop()
   elif mode==1:z.append(z[0])
   elif mode==2:z[0]['sets']['01'].pop()
   elif mode==3:z[0]['sets']['01'].append(z[0]['sets']['01'][0])
   elif mode==4:z[0]['sets']['01'][0][2]=9999
   else:z[0]['sets']['01'][0][5]=[[999,888]]
   try:
    audit(rr,z)
    # Missing span requires comparison to reference, not shape validation.
    assert z==out
    raise RuntimeError('mutation survived')
   except AssertionError:pass
 dump(R/'CARRIER_CONTROLS.json',{'rows':len(rows),'body_lengths':lens,'oracle_full_positive':True,'cut_difference':True,'threshold_difference':True,'serialized_rebuild':True,'mutations_rejected':6,'identical_negative_records':10,'boundary_carriers':5,'oracle_positive_records':6,'random_seed':377000000})

def independent_recount(rows,report):
 for bucket,t in report['tables'].items():
  lang,arm,control=bucket.split('/');chosen=[r for r in rows if r['language']==lang and r['arm']==arm and ('null' if r['control'] else 'original')==control];assert len(chosen)==t['records']
  for aa,bb in report['contrasts']:
   add=remove=different=0
   for r in chosen:
    left={tuple([*z[:5],tuple(map(tuple,z[5]))]) for z in r['sets'][aa]};right={tuple([*z[:5],tuple(map(tuple,z[5]))]) for z in r['sets'][bb]}
    remove+=len(left-right);add+=len(right-left);different+=left!=right
   cell=t['comparisons'][aa+'-'+bb];assert (remove,add,different)==(cell['removed'],cell['added'],cell['records_differ'])

def make_witnesses(rows,tables):
 indexed={key(r):r for r in rows};ans={}
 for typ,w in tables['witnesses'].items():
  row=indexed[key(w['record'])];i,j,x,y,n,_=w['span'];delta=y-x; descriptions={}
  for pair in (0,1):
   c=prior(row['S']);ci,cj=(lcp(row['S'][i],row['S'][j]),)*2 if pair else (c[i],c[j]);a=row['S'][i];b=row['S'][j];wins=[]
   for u in range(ci,len(a)):
    v=u+delta
    if v<cj or v>=len(b):continue
    for length in range(24,min(len(a)-u,len(b)-v)+1):
     aa=a[u:u+length];bb=b[v:v+length]
     if not valid(aa,bb):break
     if quality(aa,bb,24,4,3):wins.append([u,v,length])
   descriptions[str(pair)]={'cuts':[ci,cj],'all_passing_windows':wins}
  ans[typ]={'record':w['record'],'span':w['span'],'bodies':row['S'],'diagonal':delta,'local_exhaustive':descriptions}
 return ans

def report(tables):
 lines=['# Rebuilt finite census tables','', 'Arms: 00 independent/maximal-first; 01 independent/quality-first; 10 pair/maximal-first; 11 pair/quality-first.','', '| Language / reader / control | Records | 00 | 01 | 10 | 11 |','| --- | ---: | ---: | ---: | ---: | ---: |']
 for bucket,t in sorted(tables['tables'].items()):
  p=t['passages'];lines.append(f"| {bucket} | {t['records']} | {p['00']} | {p['01']} | {p['10']} | {p['11']} |")
 lines+=['','| Language / reader / control | Contrast | Changed records | Removed | Added | Equal endpoints, changed map |','| --- | --- | ---: | ---: | ---: | ---: |']
 for bucket,t in sorted(tables['tables'].items()):
  for name,c in sorted(t['comparisons'].items()):lines.append(f"| {bucket} | {name} | {c['records_differ']} | {c['removed']} | {c['added']} | {c['same_endpoints_changed_map']} |")
 lines+=['','Length histograms, length sums and per-record distinct covered-site counts are in TABLES.json; serialized local recounts and input bodies are in generated/witnesses.json.','']
 return '\n'.join(lines)

def extra_controls():
 import random
 rng=random.Random(377000099);lens=[98,102,117,101,136,123,118,119,113];records=[]
 for typ in ('forward','reverse','overlap'):
  S=[[rng.randrange(83) for _ in range(n)] for n in lens]
  if typ=='overlap':
   a=list(range(27))+[0,1,2];a[20:23]=[3,4,5];b=[x+40 for x in a];b[-3:]=[71,72,73];S[0][:30]=a;S[1][:30]=b
  else:
   a=list(range(21))+[0,1,2];b=[x+40 for x in a];S[0][:24]=a;S[1][:24]=b
   if typ=='forward':S[0][24]=a[0];S[1][24]=b[0]+1
   else:S[0][24]=30;S[1][24]=b[0]
  out=allarms(S);assert out==allarms(S,oracle);check(S,out)
  if typ!='overlap':assert any(z[:5]==[0,1,0,0,24] for z in out['00'])
  else:
   spans=[z for z in out['00'] if z[0:2]==[0,1] and z[2]==z[3] and z[2]<30];assert any(a[2]<b[2]<a[2]+a[4] for a in spans for b in spans)
  records.append({'kind':typ,'body_lengths':list(map(len,S)),'counts':{k:len(v) for k,v in out.items()}})
 dump(R/'EXTRA_CONTROLS.json',{'records':records,'oracle_equal':True})

if __name__=='__main__':
 if sys.argv[1:] == ['controls']:clock('controls_start');controls();clock('controls_complete')
 elif sys.argv[1:] == ['carriers']:clock('carrier_start');carrier_controls();clock('carrier_complete')
 elif sys.argv[1:] == ['extras']:clock('extras_start');extra_controls();clock('extras_complete')
 elif sys.argv[1:] == ['main']:main()
