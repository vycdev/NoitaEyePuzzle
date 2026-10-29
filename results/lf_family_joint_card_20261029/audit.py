"""Post-seal independent arithmetic, inverse-site support and clean replay."""
from common import *
from study import score,checkpins
from physical import inverse
from collections import Counter

def rng(trial):
 b=json.dumps([304000000,'four-unequal-support',trial],separators=(',',':')).encode();state=int.from_bytes(hashlib.sha256(b).digest()[:4],'little')
 def below(n):
  nonlocal state
  state=(state+0x6D2B79F5)&0xffffffff;t=((state^(state>>15))*(1|state))&0xffffffff;t^=(t+(((t^(t>>7))*(61|t))&0xffffffff))&0xffffffff
  return ((t^(t>>14))*n)//2**32
 return below
def supports(q):
 k=q['key'];U=[inverse(u) for u in k['actions']];L=inverse(k['deck']);R=L[:];by={x['after_inputs']:x for x in q['delta_trace']};H=k.get('H',0);latin=k['id'].startswith('LF')
 for t in range(50):
  if t in by:
   z=by[t];assert sum(a!=b for a,b in zip(L,R))==z['support']
   h=(q['pt'][0][max(0,t-H):t]==q['pt'][1][max(0,t-H):t]) if latin else True
   assert h==z['history_aligned'];assert (t==0 or q['S'][0][t-1]==q['S'][1][t-1])==z['last_aligned']
   assert sum(q['pt'][0][i]!=q['pt'][1][i] for i in range(t))==z['input_disagreements']
  if t<49:L=[U[q['pt'][0][t]][p] for p in L];R=[U[q['pt'][1][t]][p] for p in R]
 r=rng(q['trial']);out=[]
 for _ in range(64):
  L=list(range(83));R=L[:]
  for _ in range(4):
   a=r(len(k['read']));b=r(len(k['read'])-1);b+=b>=a;L=[U[a][p] for p in L];R=[U[b][p] for p in R]
  out.append(sum(a!=b for a,b in zip(L,R)))
 assert out==q['four_unequal_support']
def stratified(ss,arm,key):
 from scipy.stats import beta
 z={}
 for lang in ['en','fi']:
  vals=[s[key] for s in ss if s['id']==arm and s['language']==lang];n=len(vals);k=sum(vals);alpha=.025
  # Each stratum has97.5% two-sided coverage; Bonferroni mixture >=95%.
  lo=0 if not k else float(beta.ppf(alpha/2,k,n-k+1));hi=1 if k==n else float(beta.ppf(1-alpha/2,k+1,n-k))
  z[lang]=dict(k=k,n=n,exact97_5=[lo,hi])
 return dict(strata=z,equal_weight_interval95=[sum(z[l]['exact97_5'][j] for l in z)/2 for j in range(2)],method='Post-seal conservative stratified refinement: two exact97.5% Clopper-Pearson intervals, Bonferroni, then half-weighted endpoints; no endpoint/arm/verdict change.')
def main():
 clock('4 before independent audit');checkpins();old=load('older_card304',ROOT/'scripts/marathon8b_card_20261029.py');exact=load('exact_scalar304',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py');counts=Counter();coverage={};replays=[]
 extra=[ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/exact_rational_scalar_census_20261029/scalars.py']
 save('AUDIT_INPUTS.json',dict(pins=[pin(p) for p in extra],scope='Published scalar-only card constants and independent algorithms; no Eye arrays. Audit written after sealed main, without changes to primary methods.'))
 for name in ['development','calibration','main']:
  clock('4 '+name+' before independent arithmetic')
  qs=rows(GEN/(name+'_packets.jsonl'));ss=rows(GEN/(name+'_scores.jsonl'))
  for q,s in zip(qs,ss):
   v=old.score(q)[0]
   for k in [*C.SCALARS,'doubles','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures']:
    assert abs(v[k]-s[k])<1e-9,(name,q['id'],q['trial'],k,v[k],s[k])
   assert v['hits']==s['hits'];assert abs(float(exact.b(q['S']))-s['b'])<1e-9;assert abs(float(exact.c6(q['S']))-s['C6'])<1e-9
   counts['arithmetic_packets']+=1
   if not q['control']:supports(q);counts['support_packets']+=1;counts['four_tick_support_replays']+=64
  if name=='main':coverage={a:{key:stratified(ss,a,key) for key in ['onset','run13','mask']} for a in ['K0','TB3',*read('SELECTION.json')['advanced']]}
  clock('4 '+name+' independent arithmetic checkpoint')
  # Exact regeneration writes exclusively to a fresh owned generated prefix.
  clock('4 '+name+' before clean replay');jobs=json.loads((GEN/(name+'_jobs.json')).read_text());tag='clean_'+name
  fresh=node(jobs,tag);a=pin(GEN/(name+'_packets.jsonl'));b=pin(GEN/(tag+'_packets.jsonl'));assert (a['bytes'],a['sha256'])==(b['bytes'],b['sha256'])
  dest=GEN/(tag+'_scores.jsonl')
  with dest.open('x') as f:
   for q in fresh:f.write(json.dumps(clean(score(q)),separators=(',',':'))+'\n')
  x=pin(GEN/(name+'_scores.jsonl'));y=pin(dest);assert (x['bytes'],x['sha256'])==(y['bytes'],y['sha256'])
  replays.append(dict(stage=name,packets=len(fresh),packet_sha256=a['sha256'],score_sha256=x['sha256'],byte_identical=True));clock('4 '+name+' clean replay checkpoint')
 save('STRATIFIED_INTERVALS.json',coverage)
 save('INDEPENDENT_AUDIT.json',dict(status='PASS',counts=dict(counts),canonical_vs_older_card_all=True,exact_rational_b_C6_all=True,inverse_location_support_all=True,clean_replays=replays,post_seal=True))
 clock('4 independent audit checkpoint')
if __name__=='__main__':main()
