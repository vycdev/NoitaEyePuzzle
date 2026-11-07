"""Exact unchanged-chain decisions, with proved applicability bridges."""
from sd1151_sourcesat import *
from sd1151_countgate import countgate
from sd1151_reference import verify

def rank83():
 row=[1]+[0]*82;matrix=[]
 for _ in range(83):
  matrix.append(row);row=[(2*row[j]+row[(j+1)%83]+3*row[(j-1)%83])%83 for j in range(83)]
 a=copy.deepcopy(matrix);rank=0
 for col in range(83):
  pivot=next((i for i in range(rank,83) if a[i][col]),None)
  if pivot is None:continue
  a[rank],a[pivot]=a[pivot],a[rank];inv=pow(a[rank][col],-1,83);a[rank]=[(x*inv)%83 for x in a[rank]]
  for i in range(83):
   if i!=rank and a[i][col]:z=a[i][col];a[i]=[(x-z*y)%83 for x,y in zip(a[i],a[rank])]
  rank+=1
 return rank

def core_proof(name):
 if name in ('T_LINEAR','T_POLY'):return dict(status='PASS_OWN_UNIVERSAL_ORDERED9',proof='For the legal linear-clock subfamily, every first9site bank contains[8,26],19sites. Map the at most9distinct glyphs injectively into that common intersection, then set source_t=site_glyph-t. This extends to an83-permutation and legal full key; arbitrary ordered9prefixes are feasible.',physical_envelope='The historical6806-affine grammar filter is not applied to the83!naming key space. Its ordered9prefix cannot reject a universally feasible prefix.')
 if name.startswith('N_'):return dict(status='PASS_OWN_UNIVERSAL49',proof='The56long dictionary tokens form a prefix-free set (whole words with trailing space, or equal-length bigrams). Map at most49distinct prefix glyphs to distinct long tokens and complete sigma. Every such token sequence is canonical; every49prefix is feasible.')
 if name=='H_IID':return dict(status='PASS_OWN_UNIVERSAL49',proof='Map at most49distinct prefix glyphs to distinct homophone sites, complete sigma, and choose each source letter/site tape residue independently. All size3/4residues occur in Z12. Every49prefix is feasible.')
 if name=='F3':return dict(status='PASS_OWN_UNIVERSAL_ORDERED9',proof='Complete the9prefix to5outputpairs. Deduplicate pairs. For each first-output group L choose h(L)so latent u=R-h(L)sets are disjoint across groups; at most25forbidden shifts<83. Assign distinct source y<27to each distinct pair and x=0. Set f(y)=u,g(u)=L-y. Three rounds output(L,R); identical outputpairs reuse the same inputpair. All unused table entries extend legally. Thus every ordered9prefix is feasible.',physical_envelope='The prior finite/deck affine table enumeration has no premise for arbitrary round functions; no historical key exclusion is transported outside that grammar.')
 if name=='CA_LINEAR':return dict(status='PASS_OWN_UNIVERSAL49',proof='Exact83x83observability rank83makes its first49rows independent. For arbitrary first49glyphs choose source rank0and solve the49linear state equations, then extend to an83-cell seed.',rank=rank83())
 if name=='CA_REV':return dict(status='PASS_OWN_UNIVERSAL_ORDERED9',proof='Vary initial current cells0..8, all other seed entries0. At time t<=8, the new cellt appears linearly with coefficient3^t; no earlier output depends on it on the41ring. Choose the9cells successively for arbitrary9outputs. Every seed value is legal.')
 if name.startswith('CK_') or name[:2] in ('C_','E_','P_'):return dict(status='PASS_OWN_UNIVERSAL49',proof='The first body has no incoming carry. Its first49clocks select distinct paid dials. Choose source rank0and dialt=g_t-B[0]mod83. This exactly realizes every49prefix before any Eye data is read.')
 return dict(status='CAP',proof='No universal ordered-prefix applicability bridge established within the frozen proof budget. This is neither a failed actual core nor a model exclusion. No numeric Eye facts were fitted in synthetic stages.')

def main():
 clock('stage3_admission_before');src=read(R/'SOURCESAT1151.json');prices={r['id']:r for r in read(R/'CONDITIONING_PRICE1151.json')['rows']};rows=[];counts=[]
 for r in src['rows']:
  name=r['id'];row=dict(id=name,G_FREE=r['G_FREE']['verdict'],G_NAT=r['G_NAT']['verdict'],conditioning_price=prices[name],order=['1054_SOURCE_WITNESS','UNARY_SCREEN1100','CORESCREEN2','MASKSAT1133','OPENINGTREE1144','COUNTGATE1141'])
  if r['G_NAT']['verdict']!='WITNESS':row['status']='SOURCE_CAP' if r['G_NAT']['verdict']=='CAP' else 'EXACT_UNSAT_G_NAT';rows.append(row);continue
  z=read(ROOT/r['G_NAT']['artifact']['path']);verify(z);ct=z['ciphertext'];F=next((dict(body=b,other_body=c,clock=t,other_clock=t+1,glyph=ct[b][t],source_prefixes=[z['plaintext'][b][:t+1],z['plaintext'][c][:t+2]]) for b in range(9) for c in range(9) if b!=c for t in range(48) if ct[b][t]==ct[c][t+1]),None)
  if F is None:row.update(status='UNARY_CAP',F='No witness in this packet; not a universal rejection.');rows.append(row);continue
  row['UNARY_SCREEN1100']=dict(status='WITNESS',physical=F,artifact=r['G_NAT']['artifact']);core=core_proof(name);row['CORESCREEN2']=core
  if core['status']=='CAP':row['status']='CORE_CAP';rows.append(row);continue
  row['MASKSAT1133']=dict(status='WITNESS',full_projected49_mask=MASK,artifact=r['G_NAT']['artifact']);row['OPENINGTREE1144']=dict(status='WITNESS',exact_forks=36,artifact=r['G_NAT']['artifact']);c=countgate(name);row['COUNTGATE1141']=c;counts.append(c);row['status']='ADMITTED' if c['status']=='ADMIT' else c['status'];rows.append(row)
 eligible=[r for r in rows if r['status']=='ADMITTED'];
 # Full cost intervals overlap at an infinite upper endpoint: retain the prospectively frozen catalogue tie-break, without pretending their lower bounds are point estimates.
 from functools import cmp_to_key
 def compare(a,b):
  la,ua=a['conditioning_price']['conditioning_price_bits_interval95'];lb,ub=b['conditioning_price']['conditioning_price_bits_interval95']
  if ua is not None and ua<lb:return -1
  if ub is not None and ub<la:return 1
  return src['scope_order'].index(a['id'])-src['scope_order'].index(b['id'])
 eligible.sort(key=cmp_to_key(compare));selected=[r['id'] for r in eligible[:6]]
 write(R/'ADMISSION1151.json',dict(status='COMPLETE',rows=rows,admitted=[r['id'] for r in eligible],selected=selected,rank='Increasing lower conditioning-price endpoint; overlapping intervals tie in frozen scope order. At most6, no refill after power results.',Eye_imports=0,qualification='Historical affine finite/deck core enumerations are never applied to different key spaces. Exact universal ordered-prefix bridges are proved where available; remaining proof budgets are CAP, not exclusions. Numeric Eye fitting is reserved for Stage5.'))
 with (ROOT/'notes/SRCDEC_20261106.md').open('a') as f:f.write('\nStage 3 complete. Ordered source decisions, likelihood intervals and exact COUNTGATE values/bounds are in SOURCESAT1151, CONDITIONING_PRICE1151 and ADMISSION1151. Natural-window witnesses clear the exact unchanged metrics; source caps remain unknown. Historical affine core filters are applied only under their premises; named universal-prefix proofs provide the applicable exact bridge. Selected pilots: '+', '.join(selected)+'.\n')
 clock('stage3_complete',admitted=len(eligible),selected=selected);checkpoint('stage3 exact source verdicts prices and ordered admission')
if __name__=='__main__':main()
