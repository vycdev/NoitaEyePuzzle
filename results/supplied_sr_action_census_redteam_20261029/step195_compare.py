import pathlib,json,hashlib,math,statistics,datetime
r=pathlib.Path('results/supplied_sr_action_census_redteam_20261029');g=r/'generated';old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/supplied_sr_action_ambiguity_20261029');summ=json.load(open(old/'SUMMARY.json'));controls=json.load(open(old/'NONMATCHING_CONTROLS.json'));ours=json.load(open(r/'CENSUS.json'));w=json.load(open(g/'census_witnesses.json'));packets=json.load(open(g/'packets.json')); sel=json.load(open(r/'SELECTED.json'));errs=[];checked=0

def ck(a,b,label):
 global checked
 checked+=1
 if isinstance(a,(float,int)) and isinstance(b,(float,int)) and not isinstance(a,bool) and not isinstance(b,bool):ok=abs(a-b)<=1e-10
 else:ok=a==b
 if not ok:errs.append([label,a,b])
def rankauc(ys,ss):
 n1=sum(ys);n0=len(ys)-n1
 if not n1 or not n0:return None
 ar=sorted(zip(ss,ys));rank=0.;i=0
 while i<len(ar):
  j=i+1
  while j<len(ar) and ar[j][0]==ar[i][0]:j+=1
  rank+=sum(y for _,y in ar[i:j])*(i+1+j)/2;i=j
 return (rank-n1*(n1+1)/2)/(n1*n0)
def ba(ys,ps):
 p=sum(ys);n=len(ys)-p
 return ((sum(a and b for a,b in zip(ys,ps))/p+sum(not a and not b for a,b in zip(ys,ps))/n)/2) if p and n else None
assert rankauc([1,0],[.5,.5])==.5 and rankauc([1,1],[0,1]) is None and ba([1,0],[1,0])==1
for h in range(32):
 i,j=divmod(h,4);o=ours[h];s=summ[h];q=packets[i];id=sel[i];raw=[line.split() for line in open(g/f'rows_{i}_{j}.txt')];oldrows=[line.split() for line in open(old/f'generated/rows_{i}_{j}.txt')];header=oldrows.pop(0); orig=tuple(o['original_pair']);target=next(v[3] for v in raw if tuple(map(int,v[:2]))==orig); available=[k for k,c in enumerate(target) if c!='-'];trainidx=[k for k in available if k<864];testidx=[k for k in available if k>=864];labels=[int(target[k]) for k in testidx];rows=[]
 ck(len(raw),len(oldrows),f'{h} rows');ck(''.join(target[k] for k in available),header[2],f'{h} target');ck(len(trainidx),int(header[1]),f'{h} target-train')
 for a,b in zip(raw,oldrows):
  x,y,eq,bits=a;x2,y2,tr,ar,c,org,test=b; pair=(int(x),int(y));assert len(bits)==1152
  decisions=(int(bits[:864]==target[:864]),int(bits==target),int(eq),int(pair==orig));ck(pair,(int(x2),int(y2)),f'{h} pair');ck(decisions,tuple(map(int,(tr,ar,c,org))),f'{h} filters');ck(''.join(bits[k] for k in testidx),test,f'{h} heldout mask');rows.append((pair,decisions,bits))
 train=[v for v in rows if v[1][0]]; inds=[ba(labels,[int(v[2][k]) for k in testidx]) for v in train];inds=[x for x in inds if x is not None];votes=[sum(int(v[2][k]) for v in train)/len(train) for k in testidx];rates={lag:sum(int(target[k]) for k in trainidx if k%32==lag)/sum(k%32==lag for k in trainidx) for lag in range(32) if any(k%32==lag for k in trainidx)};valid=[k for k in testidx if k%32 in rates];ly=[int(target[k]) for k in valid];ls=[rates[k%32] for k in valid]
 expected={'cohort':id['cohort'],'language':id['language'],'trial':id['trial'],'letter':id['letters'][j],'letter_count':id['counts'][j],'legal':len(rows),'distinct':len(rows),'duplicate':0,'train_observations':len(trainidx),'test_observations':len(testidx),'test_positive':sum(labels),'counts':{'train':o['train_R'],'all':o['all_R'],'C':o['full_C']},'fractions':{key:o[val]/len(rows) for key,val in [('train','train_R'),('all','all_R'),('C','full_C')]},'log2_menu_reduction':{key:math.log2(len(rows)/o[val]) for key,val in [('train','train_R'),('all','all_R'),('C','full_C')]},'individual_test_ba_min':min(inds) if inds else None,'individual_test_ba_median':statistics.median(inds) if inds else None,'individual_test_ba_max':max(inds) if inds else None,'survivor_vote_auc':rankauc(labels,votes),'survivor_vote_ba':ba(labels,[v>=.5 for v in votes]),'lag_only_auc':rankauc(ly,ls),'lag_only_ba':ba(ly,[v>=.5 for v in ls]),'lag_missing':[k+1 for k in range(32) if k not in rates],'lag_test_covered':len(valid)}
 for key,val in expected.items():
  if isinstance(val,dict):
   for k,v in val.items():ck(v,s[key][k],f'{h} {key}.{k}')
  else:ck(val,s[key],f'{h} {key}')
 ck(rankauc(labels,votes),o['vote_auc'],f'{h} vote independent');ck(ba(labels,[v>=.5 for v in votes]),o['vote_ba'],f'{h} vote BA independent');ck(rankauc(ly,ls),o['lag_auc'],f'{h} lag independent');ck(min(inds),o['individual_ba_min'],f'{h} individual min');ck(max(inds),o['individual_ba_max'],f'{h} individual max')
 witnesses=w[f'{i}_{j}'];mapping={'wrong':'first_legal_different','train':'first_train_alternative','all':'first_all_R_alternative','C':'first_full_C_alternative'}
 for cat,name in mapping.items():
  prior=s['witnesses'].get(cat);cur=witnesses.get(name);ck(prior is None,cur is None,f'{h} witness {cat} existence')
  if cur is None:continue
  for aa,bb in [('pair','pair'),('action','action'),('factors','transpositions'),('train_R','train'),('all_R','all'),('full_C','C'),('heldout_ba','test_balanced_accuracy')]:ck(cur[aa],prior[bb],f'{h} {cat}.{aa}')
  ch=hashlib.sha256(json.dumps(cur['ciphertext'],separators=(',',':')).encode()).hexdigest();ck(ch,prior['ciphertext_sha256'],f'{h} {cat}.ciphertext')
  rr=next(v[2] for v in rows if v[0]==tuple(cur['pair']));ck(hashlib.sha256(''.join(rr[k] for k in available).encode()).hexdigest(),prior['return_sha256'],f'{h} {cat}.return')
 prior=s['witnesses']['original'];ck(prior['pair'],list(orig),f'{h} original pair');ck(prior['action'],q['key']['actions'][o['letter']],f'{h} original action');ck(prior['ciphertext_sha256'],hashlib.sha256(json.dumps(q['S'],separators=(',',':')).encode()).hexdigest(),f'{h} original ciphertext');ck(prior['transpositions'],[list(orig)]+q['key']['pairs'][o['letter']][1:],f'{h} original factors')
 ck(prior['train'],True,f'{h} original train');ck(prior['all'],True,f'{h} original all');ck(prior['C'],True,f'{h} original C');ck(prior['test_balanced_accuracy'],ba(labels,labels),f'{h} original BA');ck(prior['return_sha256'],hashlib.sha256(''.join(target[k] for k in available).encode()).hexdigest(),f'{h} original return')
 c=controls[h];ck(c['packet'],i,f'{h} nonmatching packet');ck(c['letter'],o['letter'],f'{h} nonmatching letter');cur=witnesses['first_training_nonmatching']
 for aa,bb in [('pair','pair'),('action','action'),('factors','transpositions'),('train_R','train'),('all_R','all'),('full_C','C'),('heldout_ba','test_balanced_accuracy')]:ck(cur[aa],c[bb],f'{h} nonmatching.{aa}')
 ck(hashlib.sha256(json.dumps(cur['ciphertext'],separators=(',',':')).encode()).hexdigest(),c['ciphertext_sha256'],f'{h} nonmatching ciphertext')
 rr=next(v[2] for v in rows if v[0]==tuple(cur['pair']));ck(hashlib.sha256(''.join(rr[k] for k in available).encode()).hexdigest(),c['return_sha256'],f'{h} nonmatching return')
print('checks',checked,'errors',len(errs));(r/'COMPARISON.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checked,'errors':errs,'menus':32,'candidate_filter_and_heldout_bit_comparisons':sum(x['legal'] for x in ours),'statistics_method':'direct pairwise vs independent tied rank','one_class_and_tie_fixtures':True},indent=2)+'\n');print(errs[:5])
