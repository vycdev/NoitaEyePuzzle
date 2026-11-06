"""COUNT1140: cached packets and committed cores only; no raw Eye import."""
from rc1140_support import *
def enc(cls,model,key,pt,n=83,A=27):
 if cls in ['FINITE','DECK']:return GRAM['encode'](cls,int(model),key,pt,n,A)
 if cls=='1131/1133':return OLD['encode'](model,key,pt,n,A)
 if cls=='1137':return NEW['encode'](model,key,pt,n,A)
 return RJMOD['encode'](model,key,pt,n,A)
def controls():
 rows=[]
 classes=['FINITE','DECK','1131/1133','1137','1130']
 for i in range(15):
  cls=classes[i%5];n=5+2*(i%2);A=2;model=i%2 if cls in ['FINITE','DECK'] else MODELS[i%len(MODELS)] if cls=='1131/1133' else NEW_MODELS[i%len(NEW_MODELS)] if cls=='1137' else RJMOD['MODELS'][i%12];rng=random.Random(1140000000+i);ct=[rng.randrange(n) for _ in range(4)];r=hist(cls,model,ct,n,A);K=1 if cls in ['FINITE','DECK'] else 4;expected=[0]*5
  for k in range(K):
   for u in range(1,n):
    if math.gcd(u,n)>1:continue
    for v in range(n):
     maxlen=0
     for word in itertools.product(range(A),repeat=4):
      out=enc(cls,model,([u,v] if K==1 else [k,u,v]),[word],n,A)[0];same=lcp(ct,out);maxlen=max(maxlen,same)
     expected[maxlen]+=1
  assert r['failed_after_valid_cells']==expected,(cls,model,r,expected)
  rows.append(dict(case=i,cls=cls,model=model,n=n,A=A,all_keys_and_words=True,complete_histograms_equal=True))
 write(R/'COUNT_CONTROLS1140.json',dict(status='PASS',reduced=rows,new_Eye_imports=0))
def percentile(x,p):
 a=sorted(x);return a[round((len(a)-1)*p)]
def summary(x):return dict(n=len(x),min=min(x),mean=sum(x)/len(x),median=percentile(x,.5),band95=[percentile(x,.025),percentile(x,.975)],max=max(x),histogram=dict(sorted(collections.Counter(x).items())))
def main():
 clock('stage1_before');build();controls();rng=random.Random(1140200000);designs=[]
 for cls in ['FINITE','DECK']:
  for mask in sorted(rng.sample(range(1,1<<14),150)):designs.append((cls,mask))
 designs += [('1130',m) for m in RJMOD['MODELS'] if m!='PREFIX_FOLD']+[('1131/1133',m) for m in MODELS]+[('1137',r['design']) for r in read(R95/'KILL_TABLE1137.json')['rows'] if r['screen']=='EYE_FULL_DOMAIN']
 books=read(R/'SOURCES1140.json')['books'];plants=[]
 for i in range(2):
  seed=1140100000+i;rng=random.Random(seed);corpus=(ROOT/books[i]['normalized']['path']).read_text();pt=[list(map(ABC.index,corpus[(p:=rng.randrange(len(corpus)-l)):p+l])) for l in L];cls=['FINITE','DECK'][i];mask=[0,16383][i];key=[rng.randrange(1,83),rng.randrange(83)];ct=enc(cls,mask,key,pt);obj=dict(seed=seed,book=books[i]['book'],cls=cls,model=mask,key=key,plaintext=pt,ciphertext=ct);write(G/f'answers/wrong_parent_{i}.json',obj);plants.append(obj)
 # Cached prior import and strict nulls are expressly authorized for COUNT.
 eye=read(C35/'inputs/EYE_INPUT1135.json')['ciphertext'];nulls=[read(C35/f'inputs/EYE_NULL_{i}.json')['ciphertext'] for i in range(4)];assert all(n[0][:49]==eye[0][:49] for n in nulls)
 records=[];op=G/'count_rows.jsonl';op.write_text('');reaches=collections.defaultdict(set);true_controls=[]
 for idx,(cls,model) in enumerate(designs):
  row=dict(cls=cls,model=model,N=6806 if cls in ['FINITE','DECK'] else 27224,random=[],wrong=[],nulls=[])
  for rep in range(8):
   seed=1140200000+1+idx*8+rep;ct=[random.Random(seed).randrange(83)] if False else []
   rr=random.Random(seed);ct=[rr.randrange(83) for _ in range(49)];r=hist(cls,model,ct);assert r['first_death'] is not None;row['random'].append(dict(seed=seed,death=r['first_death']));reaches[cls].add(tuple(r['reach']))
  for i,p in enumerate(plants):
   assert (cls,model)!=(p['cls'],p['model']);r=hist(cls,model,p['ciphertext'][0][:49]);row['wrong'].append(dict(seed=p['seed'],death=r['first_death']))
  for ct in nulls:row['nulls'].append(hist(cls,model,ct[0][:49])['first_death'])
  row['Eye']=hist(cls,model,eye[0][:49])['first_death'];assert row['Eye'] is not None
  # Every sampled design has a fresh own-design natural-prose true-key control.
  rr=random.Random(1140210000+idx);key=[rr.randrange(1,83),rr.randrange(83)];key=key if cls in ['FINITE','DECK'] else [rr.randrange(4),*key];pt=plants[idx%2]['plaintext'];ct=enc(cls,model,key,pt);r=hist(cls,model,ct[0][:49]);assert r['first_death'] is None;true_controls.append(dict(cls=cls,model=model,seed=1140210000+idx,true_key=key,full49_survives=True));row['own_plant_survives']=True
  with op.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
  records.append(row)
  if (idx+1)%25==0:print('COUNT',idx+1,len(designs),flush=True)
 grouped={};verdicts=[];p=27/83
 for cls in ['1130','1131/1133','FINITE','DECK','1137']:
  rows=[r for r in records if r['cls']==cls];N=rows[0]['N'];randoms=[x['death'] for r in rows for x in r['random']];eyes=[r['Eye'] for r in rows];wrongs=[x['death'] for r in rows for x in r['wrong']];ns=[x for r in rows for x in r['nulls']];band=summary(randoms)['band95'];inside=all(band[0]<=h<=band[1] for h in eyes);verdicts.append(inside)
  quant=lambda q:next(k for k in range(1,50) if (1-p**k)**N>=q)
  grouped[cls]=dict(designs=len(rows),N=N,r=27,observed_reach=sorted(map(list,reaches[cls])),predicted_expectation_one=math.log(N)/math.log(83/27),independent_key_approximation=dict(median=quant(.5),band95=[quant(.025),quant(.975)],cdf=[dict(cells=k,cdf=(1-p**k)**N,expected_surviving_keys=N*p**k) for k in range(1,20)]),random=summary(randoms),wrong_design=summary(wrongs),Eye_parent_nulls=summary(ns),Eye=summary(eyes),every_Eye_inside_random_band=inside,outside=[dict(model=r['model'],first_death=r['Eye'],cells=list(range(r['Eye']))) for r in rows if not band[0]<=r['Eye']<=band[1]],budget49=dict(expected_keys=N*p**49,required_N_for_expected_one=(83/27)**49,required_bits=49*math.log2(83/27),extra_bits=max(0,49*math.log2(83/27)-math.log2(N)),required_r_for_expected_one=83*N**(-1/49)))
 verdict='COUNTING_EXPLAINS' if all(verdicts) else 'EYE_SPECIFIC' if any(len(v['outside'])/v['designs']>.10 for v in grouped.values()) else 'MIXED'
 write(R/'COUNT1140.json',dict(verdict=verdict,classes=grouped,sampled_distinct_designs=len(designs),random_packets=8*len(designs),true_design_controls=len(true_controls),true_design_deaths=0,details=pin(op),controls=pin(R/'COUNT_CONTROLS1140.json'),new_Eye_imports=0,method='D is the shortest complete ordered prefix with zero legal keys; cell clocks are0based soD8kills atclock7. Eight independent uniform strings per design. Four locked strict null parents share the Eye prefix. Two fresh book packets are encrypted by other designs.',prediction_scope='Constant reach27proves E[K_k]=N*(27/83)^k exactly under uniform independent glyphs, and Pr(D>k)<=E[K_k]. Independence between affine keys is false in general; displayed CDF is an approximation, measured random bands decide the verdict. Empirical pooled per-class prediction bands are not simultaneous95%hypothesis tests.',reach_proof='FINITE translates an injective27bank; DECK and1130permute distinct readers;1131/1133use disjoint letter blocks or27edge-disjoint graph columns;1137uses an injective unit rank map/permuted82chart, excludes one site, and affine naming is injective. Therefore every reachable state has exactly27distinct emissions, including feedback states. Observed paths audit this universal structural result.',admission_brief='Before any new small-key marathon, publishN,r,and49cell E[K]. At r27, need79.387bits of naming/mechanical freedom merely for one expected random survivor; withN6806needrabout69.73. Mechanical bits, larger naming classes or genuine per-step fan-out must be paid and tested by powered synthetic recovery. Early affine-slice deaths and locked-null deaths give no mechanism-family or independent null evidence.'))
 write(G/'count_true_controls.json',true_controls);clock('stage1_complete',verdict=verdict,designs=len(designs));checkpoint('stage1 counting horizons exact reach and random calibration')
if __name__=='__main__':main()
