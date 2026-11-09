"""Fresh synthetic joint admission and design-legal contrast construction."""
from rc1214_model import *
import numpy as np
import rc1214_model as model
def source_setup():
 model.source_setup();globals()["source_packet"]=model.source_packet
# Extract only independent public feature geometry, avoiding historical imports/writes.
PUBLIC_PATH=ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json';BIN_ENDS=[4,8,16,24,36,48]
defs(ROOT/'scripts/m106_1204_stat.py',{'geometry','components','eligible','statistic'},globals())
TARGET=np.array([50,3,8,12,16,9,2,28,22,4,29,17]);ORDER=['K','d1-4','d5-8','d9-16','d17-24','d25-36','d37-48','same_side','cross_side','A_A','B_B','A_B']
def features(ct):
 x=statistic(ct);return[x['K'],*x['Kd'],x['side']['same'][0],x['side']['cross'][0],x['subtree']['A_A'][0],x['subtree']['B_B'][0],x['subtree']['A_B'][0]]
def sourcebook(lang,role):
 bb=[x['book']for x in read(R/'SOURCES1214.json')['books']if x['language']==lang];return bb[1 if role=='gate'else 0]

def plant(name,seed,lang,tag,role='pilot'):
 source_setup();c=cfg(name);pt,pr=source_packet(lang,seed,book=sourcebook(lang,role));k,s=draw(c,seed^0x12140000);ct=encode(c,k,s,pt);assert ties_hold(pt,read(ROOT/'results/skelr_1205_20261108/SKELETON1205.json')['levels']['S2'])
 ip=G/f'inputs/packet_{tag}.json';ap=G/f'answers/{tag}.json';write(ip,dict(ct=ct));write(ap,dict(plaintext=pt,key=k,sigma=s,provenance=pr,seed=seed,language=lang,variant=name))
 return dict(packet=pin(ip),answer=pin(ap),language=lang,seed=seed,book=sourcebook(lang,role))

def contract(c,seconds=15):
 defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals());cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));neighbors={x:set()for x in roots}
 for a,b in neq:neighbors[a].add(b);neighbors[b].add(a)
 rng=random.Random(1214120000+c['chart_id']);reachable=set()
 for key_attempt in range(32):
  k,s=draw(c,1214120100+c['chart_id']+1000*key_attempt);k.update(offsets=[0]*9,tau=[0]*27)
  reachable={site(c,k,b,49+j,a,0)for b in range(9)for j in range(k['period'])for a in range(27)}
  if len(reachable)==83:break
 else:return dict(status='NO_FULL_COVERAGE_KEY_IN32',key_attempts=32,reachable=len(reachable))
 v={}
 for x in roots:v[x]=rng.choice([a for a in range(27)if all(v.get(y)!=a for y in neighbors[x])])
 def ev():
  pt=[[v[x]for x in row]for row in cc];ct=encode(c,k,s,pt);bad=[];score=0
  for b,row in enumerate(ct):
   for t in range(1,len(row)):
    if row[t]==row[t-1]:score+=1;bad.extend([cc[b][t-1],cc[b][t]])
  for i,j,f in TREE:
   if next((t for t,(a,b)in enumerate(zip(ct[i],ct[j]))if a!=b),min(L[i],L[j]))!=f:score+=4;bad.extend([cc[i][f],cc[j][f]])
  for t,e in enumerate(MASK):
   if (ct[0][t]==ct[1][t])!=e:score+=4;bad.extend([cc[0][t],cc[1][t]])
  hist=collections.Counter(sum(ct,[]));chi=83/1027*sum(n*n for n in hist.values())-1027;score+=max(0,chi-180)/20+3*(83-len(hist))+max(0,max(hist.values())-35)
  return score,bad,pt,ct,dict(labels=len(hist),chi=chi,max_count=max(hist.values()))
 start=time.monotonic();cur=ev();n=0
 while time.monotonic()-start<seconds:
  if cur[0]<1e-9:
   assert replay(c,k,s,cur[2])==cur[3]
   assert all(pattern(cur[3][i][st:st+n])==pattern(cur[3][j][u:u+n])for i,st,j,u,n in COPIES)
   p=G/f'answers/contract_{c["variant"]}.json';write(p,dict(plaintext=cur[2],ciphertext=cur[3],key=k,sigma=s,config=c));return dict(status='WITNESS',seconds=time.monotonic()-start,evaluations=n,key_attempts=key_attempt+1,metrics=cur[4],no_doubles=True,opening_forks=36,mask_cells=49,copied_isomorphs=18,physical_reencryption=True,witness=pin(p))
  x=rng.choice(cur[1]or roots);old=v[x];allowed=[a for a in range(27)if a!=old and all(v[y]!=a for y in neighbors[x])]
  if not allowed:continue
  v[x]=rng.choice(allowed);q=ev();temp=.15+.6*(1-n%100/100)
  if q[0]<=cur[0]or rng.random()<math.exp(max(-100,(cur[0]-q[0])/temp)):cur=q
  else:v[x]=old
  n+=1
 return dict(status='CAPPED_CONSTRUCTION',seconds=time.monotonic()-start,score=cur[0],evaluations=n)

def stage2():
 clock('stage2_before');assert read(R/'ROOTCORE1214.json')['selected']=='FREE_POST49_CHART';source_setup()
 ds=[cfg(n)for n,_,_ in VARIANTS];names=[x['variant']for x in ds]
 write(R/'VARIANTS1214.json',dict(variants=ds,count=len(ds),new_scoped=6,novelty='Six body-chart-only replacements in CARRY+S2; established permutation primitives, no worldwide novelty claim. No1211/1213coordinate warp is used.',separation=[separation(d)for d in ds],selection=dict(retain_at_most=1,rule='Eligible variants in fixed proposal order; keep first only to fund a full pilot, fresh gate and frozen Eye call with closeout reserve. No Eye root survival or pilot outcome enters ranking.'),joint_rule='200 fresh segmented-prose packets per language; frozen1204 12feature2.5–97.5% invertedCDF bands must include every public target and at least10/200 draws must lie jointly within their bands with the exact49mask; full physical geometry/no-double/all83 witness;0<=20extra mechanical bits.',unchanged='AlphabetA27, AFfieldmenus, phase and rank, CARRYpreviousletter, tau0..2, body offsets, framing49/align, commonS83glyphnaming, S2ties, source law. Only fixed body-dependent post49 chart replaced.',before_any_pilot=True));checkpoint('stage2 six chart-only rules and universal separating witnesses before admission')
 # Prefix outputs are exactly identical in all six variants for the same key/text.
 # One paired cohort therefore supplies identical joint panels for all variants.
 joint={};prefixcheck=0
 for li,lang in enumerate(('EN','FI')):
  vv=[];mm=[]
  for i in range(200):
   seed=1214110000+1000*li+i;pt,_=source_packet(lang,seed,book=sourcebook(lang,'panel'));k,s=draw(ds[0],seed^0x12140000);ct=encode(ds[0],k,s,pt);vv.append(features(ct));mm.append([a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK)
   if i<10:
    for d in ds[1:]:assert [r[:49]for r in encode(d,k,s,pt)]==[r[:49]for r in ct];prefixcheck+=1
  a=np.array(vv);lo,hi=np.quantile(a,[.025,.975],axis=0,method='inverted_cdf');ok=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((lo<=a)&(a<=hi),axis=1);count=int(np.sum(inside&mm))if ok else 0
  p=G/f'outputs/joint_{lang}.json';write(p,dict(features=vv,mask=mm));joint[lang]=dict(n=200,joint_pass=count,mask_pass=sum(mm),compatible=ok,misses=[ORDER[i]for i in range(12)if not lo[i]<=TARGET[i]<=hi[i]],bands=list(map(list,zip(lo.tolist(),hi.tolist()))),bulk=pin(p))
 rows=[]
 for d in ds:
  clock('stage2_contract',variant=d['variant']);q=contract(d);contrasts=[]
  if q['status']=='WITNESS':
   for i in range(4):
    p=plant(d['variant'],1214130000+100*d['chart_id']+i,'EN'if i<2 else'FI',f'contrast_{d["variant"]}_{i}')
    a=read(ROOT/p['answer']['path']);ct=read(ROOT/p['packet']['path'])['ct'];assert replay(d,a['key'],a['sigma'],a['plaintext'])==ct;contrasts.append(p|dict(known_legal_key=True,design_legal=True))
  passed=all(v['compatible']and v['joint_pass']>=10 for v in joint.values())and q['status']=='WITNESS'and d['extra_mechanical_bits']<=20
  # Integer nominal key count with aliases counted separately; never an Eye likelihood.
  count=math.prod(len(d[x])for x in ('periods','ranks','multipliers','powers','shifts'))*math.prod(map(len,d['body_offsets']))*3**27
  rows.append(dict(variant=d['variant'],eligible=passed,joint=joint,physical=q,contrasts=contrasts,nominal_mechanical_keys=str(count),mechanical_bits=math.log2(count),naming_bits=math.lgamma(84)/math.log(2),extra_bits=0,counting_pass=d['extra_mechanical_bits']<=20 and (math.log2(count)+math.lgamma(84)/math.log(2))/math.log2(83/27)>=250,first_moment_crossover=(math.log2(count)+math.lgamma(84)/math.log(2))/math.log2(83/27),log2_iid_expected_tuples_1027=math.log2(count)+math.lgamma(84)/math.log(2)+1027*math.log2(27/83),combined_six_rule_menu_bits=math.log2(6)));write(R/'ADMISSION1214.json',dict(rows=rows,retained=[]))
 retained=[r['variant']for r in rows if r['eligible']][:1];write(R/'ADMISSION1214.json',dict(status='COMPLETE',rows=rows,eligible=[r['variant']for r in rows if r['eligible']],retained=retained,prefix_equality_checks=prefixcheck,selection='Prospective first eligible in fixed six-rule proposal order; keep one. Paired prefix cohorts; suffix chart cannot affect any of12prefix features. No target-dependent ranking.',counting_caveat='Nominal keys count aliases and source assumptions; first-moment diagnostics are not recovery or identifiability proofs.',nulls='Structural parents are negative comparator packets, with no promise of variant legality. The four contrasts per eligible design have independent complete known legal keys.'))
 clock('stage2_complete',retained=retained);checkpoint('stage2 fresh joint admission and design-legal contrasts')
if __name__=='__main__':stage2()
