import json,pathlib,sys,statistics,datetime,hashlib,math
root=pathlib.Path('results/supplied_sr_action_census_redteam_20261029');g=root/'generated';packets=json.load(open(g/'packets.json'));selected=json.load(open(root/'SELECTED.json'))
def auc(labels,scores):
 p=[s for y,s in zip(labels,scores) if y];n=[s for y,s in zip(labels,scores) if not y]
 if not p or not n:return None
 return sum((a>b)+.5*(a==b) for a in p for b in n)/(len(p)*len(n))
def ba(labels,scores):
 return auc(labels,[int(s>=.5) for s in scores])
def body(q,a,pair):
 k=q['key'];u=k['S'][:]
 for x,y in [pair]+k['pairs'][a][1:]:u[x],u[y]=u[y],u[x]
 acts=k['actions'][:];acts[a]=u;outs=[]
 for msg in q['pt']:
  d=k['deck'][:];out=[]
  for z in msg:
   out.append(d[k['read'][z]])
   # scatter via inverse action
   inv=[0]*83
   for i,v in enumerate(acts[z]):inv[v]=i
   nd=[0]*83
   for i in range(83):nd[inv[i]]=d[i]
   d=nd
  outs.append(out)
 return u,outs

def calc(i,j,path):
 q=packets[i];a=selected[i]['letters'][j];orig=tuple(sorted(q['key']['pairs'][a][0]));rows=[]
 for line in open(path):
  x,y,eq,s=line.split();rows.append((int(x),int(y),int(eq),s))
 target=next(r[3] for r in rows if r[:2]==orig);assert next(r[2] for r in rows if r[:2]==orig)==1
 train=[r for r in rows if r[3][:864]==target[:864]]; allr=[r for r in rows if r[3]==target]; full=[r for r in rows if r[2]]
 assert all(r in train for r in allr) and all(r in allr for r in full)
 # Preserve every missing mask and compare it on each candidate.
 assert all([c=='-' for c in r[3]]==[c=='-' for c in target] for r in rows)
 test=[idx for idx in range(864,1152) if target[idx]!='-'];labels=[int(target[x]) for x in test]
 rates=[]
 for lag in range(32):
  arr=[int(target[p*32+lag]) for p in range(27) if target[p*32+lag]!='-'];rates.append(sum(arr)/len(arr) if arr else None)
 valid=[x for x in test if rates[x%32] is not None]; lagauc=auc([int(target[x]) for x in valid],[rates[x%32] for x in valid]);votes=[sum(int(r[3][x]) for r in train)/len(train) for x in test]
 ib=[ba(labels,[int(r[3][x]) for x in test]) for r in train];ib=[v for v in ib if v is not None]
 def first(lst):return next((r for r in lst if r[:2]!=orig),None)
 controls={'first_legal_different':first(rows),'first_training_nonmatching':next((r for r in rows if r[:2]!=orig and r not in train),None),'first_train_alternative':first(train),'first_all_R_alternative':first(allr),'first_full_C_alternative':first(full)}
 witnesses={}
 for name,r in controls.items():
  if r is None:continue
  u,c=body(q,a,r[:2]);assert (c==q['S'])==bool(r[2]);
  # Reconstruct the observed vector independently for every exported witness.
  ob=''
  for b in range(9):
   for d in range(b+1,9):
    lim=min(len(q['pt'][b]),len(q['pt'][d]));t=next((h for h in range(lim) if q['pt'][b][h]!=q['pt'][d][h]),lim)
    ob+=''.join(str(int(c[b][t+l]==c[d][t+l])) if t+l<lim else '-' for l in range(1,33))
  assert ob==r[3];witnesses[name]={'pair':r[:2],'factors':[list(r[:2])]+q['key']['pairs'][a][1:],'action':u,'ciphertext':c,'train_R':r in train,'all_R':r in allr,'full_C':bool(r[2]),'heldout_ba':ba(labels,[int(r[3][x]) for x in test])}
 result={'packet':i,'letter_rank':j,'letter':a,'original_pair':orig,'legal':len(rows),'train_R':len(train),'all_R':len(allr),'full_C':len(full),'test_n':len(test),'test_positive':sum(labels),'individual_ba_mean':statistics.mean(ib) if ib else None,'individual_ba_min':min(ib) if ib else None,'individual_ba_max':max(ib) if ib else None,'vote_auc':auc(labels,votes),'vote_ba':ba(labels,votes),'lag_auc':lagauc,'lag_test_n':len(valid),'controls':{k:({z:v[z] for z in ('pair','train_R','all_R','full_C','heldout_ba')} if (v:=witnesses.get(k)) else None) for k in controls}}
 return result,witnesses
assert auc([1,0],[.5,.5])==.5 and auc([1,1],[0,1]) is None and ba([0,1],[.4,.6])==1
rehearsal=sys.argv[1]=='rehearsal'; entries=[(0,0,g/'pilot.txt')] if rehearsal else [(i,j,g/f'rows_{i}_{j}.txt') for i in range(8) for j in range(4)]
results=[];ws={}
for i,j,path in entries:
 r,w=calc(i,j,path);results.append(r);ws[f'{i}_{j}']=w
name='PILOT' if rehearsal else 'CENSUS';(root/f'{name}.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n');(g/f'{name.lower()}_witnesses.json').write_text(json.dumps(ws,separators=(',',':'))+'\n')
print(name,'menus',len(results),'legal',sum(x['legal'] for x in results),'utc',datetime.datetime.now(datetime.timezone.utc).isoformat())
