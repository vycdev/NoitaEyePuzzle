print('782_SAVED_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
import reduce782 as V

def run():
 clock('stage1_before');native();rr=list(rows(P779/'generated/main/rows.jsonl'));by={(r['trial'],r['id']):r for r in rr};out={}
 primary=['R63_SB3L','K0_W1L','K0_F1L'];rs={a:[r for r in rr if r['id']==a]for a in primary}
 out['counts']={a:{f:sum(r[f]for r in vv)for f in ['CMm5','CMm','CM5F','CM','MF','RUN5']}for a,vv in rs.items()}
 out['n']={a:len(v)for a,v in rs.items()};out['primary_pairs']={a:{f:paired([x[f]for x in av],[x[f]for x in bv])for f in ['CMm5','CMm','CM5F']}for a in ['K0_W1L','K0_F1L','R63_SB3L_NULL']for av,bv in [V.join(rr,'R63_SB3L',a)]}
 out['language_book']={}
 for a in ['K0_W1L','K0_F1L']:
  out['language_book'][a]={}
  for mode in ['language','book']:
   out['language_book'][a][mode]={}
   for val in sorted({r[mode]for r in rr if r['id']=='R63_SB3L'},key=str):
    av,bv=V.join([r for r in rr if r[mode]==val],'R63_SB3L',a);p=paired([r['CMm5']for r in av],[r['CMm5']for r in bv]);out['language_book'][a][mode][str(val)]=dict(n=len(av),R_corners=sum(r['CMm5']for r in av),K_corners=sum(r['CMm5']for r in bv),pair=p)
 out['same1024']={f:paired([r[f]for r in av],[r[f]for r in bv])for av,bv in [V.join(rr,'R63_SB3L','R63_BXL2')]for f in ['CMm5','CMm','CM5F']}
 # Largest+MF chain and requested corner descriptions; no regrading.
 out['chains']={};out['corners']={}
 for a,v in rs.items():
  remain=v;chain={}
  for name,fn in [('largest_le5_MF',lambda r:r['largest']<=5 and r['MF']),('S2',lambda r:r['gates']['S2_band']),('bin1',lambda r:r['gates']['bin1']),('bin2',lambda r:r['gates']['bin2'])]:remain=[r for r in remain if fn(r)];chain[name]=len(remain)
  out['chains'][a]=chain;c=[r for r in v if r['CMm5']];out['corners'][a]=dict(n=len(c),medians={f:statistics.median(r[f]for r in c)for f in ['S2','E8','R','J','M','passages','closures']},bins=[statistics.median(r['bins'][i]for r in c)for i in range(5)],M_ge12=sum(r['M']>=12 for r in c),passages_ge18=sum(r['passages']>=18 for r in c),closures_ge69=sum(r['closures']>=69 for r in c),bin4_ge28=sum(r['bins'][3]>=28 for r in c),bin4_ge34=sum(r['bins'][3]>=34 for r in c),first_merged=dict(collections.Counter(r['first_failed_merged']for r in v)))
 out['far_drop']={}
 fs={**{k:(lambda r,k=k:r['gates'][k])for k in rr[0]['gates']},**{k:(lambda r,k=k:r['merged_gates'][k])for k in rr[0]['merged_gates']},'largest_le5':lambda r:r['largest']<=5,**{k:(lambda r,k=k:r[k])for k in ['CMm5','CMm','CM5F','MF','CM','RUN5']}}
 for a,b in [('R63_BXL2','R63_BX'),('K0_W1L','K0_W1')]:
  av,bv=V.join(rr,a,b);out['far_drop'][a+':'+b]=dict(n=len(av),gates={k:dict(pair=paired([fn(r)for r in av],[fn(r)for r in bv]),counts=[sum(fn(r)for r in av),sum(fn(r)for r in bv)])for k,fn in fs.items()},largest={c:dict(distribution=describe([r['largest']for r in v]),le5=event([r['largest']<=5 for r in v]))for c,v in [(a,av),(b,bv)]})
 save('779_COUNTS_AND_SPLITS.json',out)
 # Balanced first256 blocks plus every CMm5 corner per reference.
 selected=set();balance=collections.Counter()
 for r in rr:
  if r['id']not in primary:continue
  if balance[r['id'],r['language']]<128:balance[r['id'],r['language']]+=1;selected.add((r['trial'],r['id']))
  if r['CMm5']:selected.add((r['trial'],r['id']))
 om={a:[]for a in primary};locations={a:dict(blocks=0,blocks_with_above5=0,classes=0,by_body=collections.Counter(),by_clock=collections.Counter(),by_body_clock=collections.Counter(),sizes=collections.Counter())for a in ['K0_W1L','R63_SB3L']}
 idschecked=[]
 for q in rows(P779/'generated/main/packets.jsonl'):
  key=q['trial'],q['id'];r=by[key];a=q['id']
  if key in selected:
   z=dict(trial=q['trial'],id=a,language=q['language'],corner=r['CMm5'],balanced=q['ordinal']<256,**omega(q['S']));om[a].append(z)
  if a in locations:
   loc=locations[a];loc['blocks']+=1
   if r['largest']>5:
    _,hs,n=R.detect(q['S']);u=R.UF()
    for h in hs[:n]:
     for d in range(h.n):u.union(OFF[h.i]+h.s+d,OFF[h.j]+h.u+d)
    big=[g for g in u.components()if len(g)>5];assert max(map(len,big))==r['largest'];loc['blocks_with_above5']+=1;loc['classes']+=len(big)
    for group in big:
     loc['sizes'][len(group)]+=1
     for x in group:
      i=max(k for k,o in enumerate(OFF)if o<=x);t=x-OFF[i];loc['by_body'][str(i)]+=1;loc['by_clock'][str(t)]+=1;loc['by_body_clock'][str(i)+':'+str(t)]+=1
  if sum(x['blocks']for x in locations.values())%1024==0:beat()
 def osum(v):
  z=omega_summary(v);lo=EYE_OV['Omega']*.85;hi=EYE_OV['Omega']*1.15;z['within_Eye_relative15pct']=event([lo<=r['Omega']<=hi for r in v]);return z
 oo={}
 for a,v in om.items():
  balanced=[r for r in v if r['balanced']];corners=[r for r in v if r['corner']];assert len(balanced)==256
  oo[a]=dict(balanced=osum(balanced),corners=osum(corners),corners_inside_balanced_distribution_central98=sum(min(1.,2*min((1+sum(x['Omega']<=r['Omega']for x in balanced))/257,(1+sum(x['Omega']>=r['Omega']for x in balanced))/257))>.02 for r in corners),all_corner_placement_above02=osum(corners)['b']>.02,blocks=v)
 save('779_OMEGA.json',dict(groups=oo,Eye=EYE_OV,definition='Eye placement against256 balanced blocks and complete corner subsets separately; corner central98 count is descriptive individual Omega versus balanced reference.'))
 save('779_LARGE_CLASS_LOCATIONS.json',dict(status='DONE',groups=locations,definition='Every saved main block, all detector components >5, counts of nodes by zero-based body and clock; source labels never used as ciphertext classes.'))
 checkpoint('stage1',saved_rows=len(rr),counts=out['counts'],corner_omega={a:oo[a]['corners']['b']for a in primary})
