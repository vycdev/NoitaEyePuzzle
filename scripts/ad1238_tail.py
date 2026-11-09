"""ACTDEC tail: literal entry from one matching card, never an Eye fit."""
from ad1238_model import *

def card_source(seed,lang,iid=False):
 # Same opening/mask and S3 classes; omit both full-prefix-product padding words.
 rng=random.Random(str(seed)+':source');raw=[];prov=[]
 for n in L:
  bid,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);raw.append([ABC.index(c)for c in s[off:off+n]]);prov.append(dict(book=bid,offset=off))
 ds=DSU()
 for cl in classes():
  for c in cl[1:]:ds.join(cl[0],c)
 ds.join((5,54),(7,58))
 for b in(0,1):
  for t in(24,32):ds.join((b,t),(b,t+3));ds.join((b,t+1),(b,t+2))
 owner={(b,t):ds.find((b,t))for b,n in enumerate(L)for t in range(n)};rr=random.Random(str(seed)+':classes');vals={x:rr.randrange(27)if iid else raw[x[0]][x[1]]for x in sorted(set(owner.values()))};adj=collections.defaultdict(set)
 neq=[(owner[a,f],owner[b,f])for(a,b),f in geometry().items()]+[(owner[0,t],owner[1,t])for t,e in enumerate(MASK)if not e]
 for a,b in neq:adj[a].add(b);adj[b].add(a)
 for x in sorted(adj):
  if any(vals[x]==vals[y]for y in adj[x]):vals[x]=rr.choice([v for v in range(27)if all(v!=vals[y]for y in adj[x])])
 anchor=owner[5,54];opts=[];aa=actions()
 for v in range(27):
  if any(vals[y]==v for y in adj[anchor]):continue
  vals[anchor]=v;z=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];ps=[]
  for b,end in((5,54),(7,58)):
   h=list(range(83))
   for a in z[b][:end]:h=[h[aa[a][1][x]]for x in range(83)]
   ps.append(h)
  if ps[0]!=ps[1]and ps[0][v]==ps[1][v]:opts.append((v,z,ps))
 if not opts:return None
 v,z,ps=rr.choice(opts);sig=random.Random(str(seed)+':naming').sample(range(83),83);p=render(z);ct=encode(sig,z);assert legal(z,bridge='single')and replay(sig,p)==ct and ct[5][54]==ct[7][58]
 return dict(seed=seed,language=lang,source=prov,latent=z,plaintext=p,sigma=sig,ct=ct,card=v,initial_card=ps[0][v],prefix_products_equal=False,prefix_products=ps,matching_card_candidates=len(opts),iid=iid)

def pattern(x):
 d={};return tuple(d.setdefault(a,len(d))for a in x)

def metrics(ct,p):
 s3=[];nonliteral=[];surface=[]
 for w in windows():
  a=ct[w['i']][w['start']:w['end']];b=ct[w['j']][w['other_start']:w['other_end']];s3.append(pattern(a)==pattern(b));nonliteral.append(a!=b);surface.append(p[w['i']][w['start']:w['end']]!=p[w['j']][w['other_start']:w['other_end']])
 pairs=list(itertools.combinations(range(3),2))+list(itertools.combinations(range(3,9),2));anchors=[ct[a][ENTRY[a]]==ct[b][ENTRY[b]]for a,b in pairs];c=collections.Counter(sum(ct,[]));m=dict(S3=sum(s3),S3_all=all(s3),S3_nonliteral=sum(nonliteral),surface_nonliteral=sum(surface),anchor_nonliteral=sum(not x for x in anchors),labels=len(c),max_count=max(c.values()),mask=[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK,no_doubles=all(x!=y for row in ct for x,y in zip(row,row[1:])),forks=all(next((t for t,(x,y)in enumerate(zip(ct[a],ct[b]))if x!=y),min(L[a],L[b]))==f for(a,b),f in geometry().items()))
 m['strict']=m['S3_all']and m['S3_nonliteral']==18 and m['surface_nonliteral']>=1 and m['anchor_nonliteral']==17;m['physical']=m['strict']and m['labels']==83 and m['max_count']<=35 and m['mask']and m['no_doubles']and m['forks'];return m

@lru_cache(None)
def comparison_cells():
 x=read(ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json');names=x['names'];out=[]
 for t in range(49):
  d=DSU()
  for(a,b),f in geometry().items():
   if t<f:d.join((a,),(b,))
  if MASK[t]:d.join((0,),(1,))
  for a,b in itertools.combinations(range(9),2):
   f=geometry()[a,b]
   if t>f and d.find((a,))!=d.find((b,)):out.append((a,b,t,t-f,names[a].startswith('east')==names[b].startswith('east')))
 return out

def feats(ct,m):
 out=[0]*13
 for a,b,t,delta,same in comparison_cells():
  if ct[a][t]!=ct[b][t]:continue
  out[0]+=1;j=next(i for i,e in enumerate((4,8,16,24,36,48))if delta<=e);out[1+j]+=1;out[7 if same else 8]+=1;out[9 if b<3 else 10 if a>=3 else 11]+=1
 out[12]=m['S3'];return out

def matching(dom):
 owner={}
 def aug(g,seen):
  for x in sorted(dom[g]):
   if x in seen:continue
   seen.add(x)
   if x not in owner or aug(owner[x],seen):owner[x]=g;return True
  return False
 for g in sorted(dom,key=lambda g:len(dom[g])):
  if not aug(g,set()):return False,g
 return True,None

@lru_cache(None)
def reach():
 im=[set(range(27))]
 for _ in range(max(L)-1):im.append({p[x]for _,p,_ in actions()for x in im[-1]})
 return im

def rootR(ct):
 for(a,b),f in geometry().items():
  for t in range(f):
   if ct[a][t]!=ct[b][t]:return dict(status='REJECTS',certificate=dict(reason='COMMON_PREFIX',cells=[[a,t],[b,t]],glyphs=[ct[a][t],ct[b][t]]))
  if ct[a][f]==ct[b][f]:return dict(status='REJECTS',certificate=dict(reason='FIRST_FORK_INJECTIVITY',cells=[[a,f],[b,f]],glyph=ct[a][f]))
 dom={g:set(range(83))for row in ct for g in row};im=reach()
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   dom[g]&=im[t]
   if not dom[g]:return dict(status='REJECTS',certificate=dict(reason='EMPTY_REACHABLE_IMAGE',cell=[b,t],glyph=g))
 ok,g=matching(dom)
 if not ok:return dict(status='REJECTS',certificate=dict(reason='HALL',unmatched=g,domains={str(g):sorted(v)for g,v in dom.items()}))
 return dict(status='SURVIVES',necessary_only=True,full_SAT=False)

def rootOwn(ct):
 r=rootR(ct)
 if r['status']=='REJECTS':return r
 for w in windows():
  a=ct[w['i']][w['start']:w['end']];b=ct[w['j']][w['other_start']:w['other_end']];f={};g={}
  for k,(x,y)in enumerate(zip(a,b)):
   if x in f and f[x][0]!=y:return dict(status='REJECTS',certificate=dict(reason='COPY_MAP_NOT_FUNCTIONAL',clause=w['clause'],offsets=[f[x][1],k],source=x,targets=[f[x][0],y]))
   if y in g and g[y][0]!=x:return dict(status='REJECTS',certificate=dict(reason='COPY_MAP_NOT_INJECTIVE',clause=w['clause'],offsets=[g[y][1],k],target=y,sources=[g[y][0],x]))
   f[x]=(y,k);g[y]=(x,k)
 if ct[5][54]!=ct[7][58]:return dict(status='REJECTS',certificate=dict(reason='SINGLE_CARD_TIED_ENTRY',cells=[[5,54],[7,58]],glyphs=[ct[5][54],ct[7][58]]))
 return dict(status='SURVIVES',necessary_only=True,full_SAT=False,scope='S3 inner words and one matching card; no full prefix-product equality.')

def freeze_tail():
 clock('stage5_freeze');disk('stage5_freeze');layout=read(ROOT/'results/marathon111_1233_20261109/CORRECTED_LAYOUT1233.json');profile=read(ROOT/'results/marathon111_1233_20261109/BRIDGE_FREEZE1233.json');dump('TAIL_FREEZE1238',dict(utc=utc(),code=pin(Path(__file__)),source=pin(R/'SOURCES1238.json'),model='Law0ENDING1; remove full83component prefix-product equality. Retain S3 and sharedanchor letter; choose an anchor that meets at one original card under unequal prefix products. This is a new source prior, not a new independent outercipher.',n=200,languages=['EN']*100+['FI']*100,seeds=[1238006000000+100*j for j in range(200)],attempt_cap=32,selection='Choose all legal anchor values after recomputing bothprefix products withthe entireS3anchor class changed. Require unequal full products and equal selectedcard image. Atmost32freshsource draws percase; no Eye statistics used in selection.',features=profile['features'],targets=profile['targets'],admission='All13targets in invertedCDF2.5/97.5bands;>=10/200jointband+mask+strict;full83label,maxcount35,no-double/fork/strict witness; a cross-body adjacent-clock glyph witness;83! key counting E49>=1,E1027<=1e-6. Optional200iidwitnessdraws/60s,reported separately, do not regradebands.',root_controls='All200positives passR/own;200prefixfaults dieR,200S3patternfaults dieown beforeactualbytes.',actual_inputs=[dict(label=r['packet'],**r['local'])for r in layout['rows']],root_authority='TaskStage5 explicitlyrequests bothnecessaryrootsonEyeand8parents. Run asdesignchecks evenif profile admissionfails; neverfit akey, decode, or claim fullSAT. Roots arethe prior broadrelaxations with fullproduct bridge removed, so survival isnot new Eye contrast.',stage_cap_seconds=1800,no_pilot=True,no_Eye_fit=True));checkpoint('stage5 freeze single matching card source prior and necessary roots')

def main():
 pushed('TAIL_FREEZE1238');start=clock('stage5_start');disk('stage5_start');sp=read(R/'TAIL_FREEZE1238.json');rows=[];vals=[];witness=None;controls=[];full_equal=0;unary=None
 for j,(seed,lang)in enumerate(zip(sp['seeds'],sp['languages'])):
  if j%20==0:assert clock('stage5_plants')-start<1200;disk('stage5_plants')
  a=None
  for attempt in range(32):
   a=card_source(seed+attempt,lang)
   if a is not None:break
  assert a is not None,('SOURCE_SAMPLER_CAP',j);ct=a['ct'];m=metrics(ct,a['plaintext']);v=feats(ct,m);assert rootR(ct)['status']==rootOwn(ct)['status']=='SURVIVES';assert not a['prefix_products_equal'];vals.append(v);ip=G/'tail'/('case'+str(j)+'.json');write(ip,a);rows.append(dict(case=j,seed=a['seed'],language=lang,attempts=attempt+1,matching_cards=a['matching_card_candidates'],prefix_products_equal=False,metrics=m,packet=pin(ip)))
  if m['physical']and witness is None:witness=pin(ip)
  if unary is None:
   hit=next(((a,b,t)for a in range(9)for b in range(9)if a!=b for t in range(1,49)if ct[a][t-1]==ct[b][t]),None)
   if hit:unary=dict(case=j,bodies=list(hit[:2]),clocks=[hit[2]-1,hit[2]],glyph=ct[hit[0]][hit[2]-1])
  fault=[r.copy()for r in ct];fault[1][0]=(ct[0][0]+1)%83;fr=rootR(fault);assert fr['status']=='REJECTS'
  w=windows()[0];x=ct[w['i']][w['start']:w['end']];y=ct[w['j']][w['other_start']:w['other_end']];pair=next(((u,v)for u in range(len(x))for v in range(u+1,len(x))if x[u]==x[v]),None);bad=[r.copy()for r in ct]
  if pair:
   u,vv=pair;t=w['other_start']+vv;neighbors={bad[w['j']][t-1],bad[w['j']][t+1],bad[w['j']][t]};bad[w['j']][t]=next(g for g in range(83)if g not in neighbors)
  else:bad[w['j']][w['other_start']+3]=y[0]
  br=rootOwn(bad);assert br['status']=='REJECTS';controls.append(dict(case=j,R='SURVIVES',own='SURVIVES',prefix_fault=fr,copy_fault=br))
 a=np.asarray(vals);target=np.asarray(sp['targets']);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');inside=np.all((lo<=a)&(a<=hi),axis=1);target_ok=bool(np.all((lo<=target)&(target<=hi)));joint=sum(bool(v)and r['metrics']['mask']and r['metrics']['strict']for v,r in zip(inside,rows))if target_ok else 0;iid_trials=0;tick=time.monotonic()
 while witness is None and iid_trials<200 and time.monotonic()-tick<60:
  p=card_source(1238006100000+iid_trials,'EN',True);iid_trials+=1
  if p is not None and metrics(p['ct'],p['plaintext'])['physical']:
   q=G/'tail/iid_witness.json';write(q,p);witness=pin(q)
 bulk=G/'tail/admission_bulk.json';write(bulk,dict(rows=rows,features=vals,controls=controls));logkeys=math.lgamma(84)/math.log(2);e49=logkeys+49*math.log2(27/83);e1027=logkeys+1027*math.log2(27/83);admitted=joint>=10 and witness is not None and unary is not None and e49>=0 and e1027<=math.log2(1e-6);dump('TAIL_ADMISSION1238',dict(utc=utc(),n=200,EN=100,FI=100,prefix_products_unequal=200,exact_card_meetings=200,unary=unary,log2_keys=logkeys,log2_E49=e49,log2_E1027=e1027,independent_replays=200,R_positive=200,own_positive=200,prefix_deaths=200,copy_deaths=200,bands=list(map(list,zip(lo.tolist(),hi.tolist()))),target_misses=[sp['features'][i]for i in range(13)if not lo[i]<=target[i]<=hi[i]],joint=joint,strict=sum(r['metrics']['strict']for r in rows),physical=sum(r['metrics']['physical']for r in rows),witness=witness,iid_trials=iid_trials,status='PASS'if admitted else'FAIL',bulk=pin(bulk),seconds=clock('stage5_admission_complete')-start));checkpoint('stage5 single-card200 plants admission and400 death controls')
 rows=[]
 for e in sp['actual_inputs']:
  clock('stage5_root_before_access');p=ROOT/e['path'];assert pin(p)=={k:e[k]for k in('path','bytes','sha256')};ct=read(p)['ct'];assert list(map(len,ct))==L;r=dict(label=e['label'],input={k:e[k]for k in('path','bytes','sha256')},R=rootR(ct),own=rootOwn(ct));rows.append(r);event('ACTUAL_ACCESS1238',dict(stage='TAIL_NECESSARY_ROOT_ONLY',label=e['label'],input=r['input'],key_fit=False))
 dump('TAIL_ROOTS1238',dict(utc=utc(),rows=rows,R_survive=sum(r['R']['status']=='SURVIVES'for r in rows),own_survive=sum(r['own']['status']=='SURVIVES'for r in rows),death_certificates=[dict(label=r['label'],root=k,certificate=r[k]['certificate'])for r in rows for k in('R','own')if r[k]['status']=='REJECTS'],verdict='EYE_SURVIVES'if rows[0]['own']['status']=='SURVIVES'else'DIES_WITH_PARENTS'if all(r['own']['status']=='REJECTS'for r in rows[1:])else'EYE_ONLY_DEATH',necessary_only=True,no_key_fit=True,seconds=clock('stage5_complete')-start));checkpoint('stage5 Eye and8parent necessary root verdicts no fitting')
if __name__=='__main__':globals()[sys.argv[1]]()
