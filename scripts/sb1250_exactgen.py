"""Prospective exact-support correction, before any corrected pilot or grade."""
from sb1250_model import *
def main():
 clock('exact_support_amendment')
 dump('GENERATOR_AMENDMENT1250',dict(utc=utc(),cause='Initial generator uniformly permuted a selecteds-set, permitting fixed points. The task asks for a permutation whose support is that s-set. Use uniform derangements instead.',originals='All initial Stage1 probes and initialpilot_s4/s2 outputs remain historical engineering/development receipts and receive0target ladder credit. No initial pilot output or answer was inspected before this prospective correction.',solver_change='None: scalar encoder, support<=s legality, consensus estimator, exact completion, budget and pilot tree unchanged. Only synthetic key generation changes.',fresh_seeds=[1250001000000,1250001999999],stop_policy='Let the already-owned bounded initial controller reap its existing children normally; do not alter the running frozen controller or detach descendants.',no_Eye_call=True))
 # Preserve the first80probe receipt and20encoder-control receipt unchanged.
 dump('PROBES_PERMISSIVE1250',read(R/'PROBES1250.json'));dump('ENCODER_PERMISSIVE1250',read(R/'ENCODER1250.json'))
 rows=[];faults=[];ns=dict(functools=functools);defs('scripts/kc1152_models.py',{'banks','readers','encode','decode'},ns);defs('scripts/tc2_1165_models.py',{'canonical_tape','endpoint','physical'},ns)
 for i in range(20):
  s=[2,4,8,16,24,32,48,83][i%8];p,a=plant('EN'if i%2==0 else'FI',1250001000000+i,s);k=a['key'];assert all(sum(j!=v for j,v in enumerate(T))==s for T in k['T']);assert verify(p,k);U=moves(k['B'],k['T']);assert ns['encode'](a['plaintext'],U,k['q'])==p['ciphertext'];assert ns['decode'](p['ciphertext'],U,k['q'])==a['plaintext'];assert ns['physical'](a['plaintext'],[[(x-1)%83 for x in row]for row in U],k['q'])==p['ciphertext'];rows.append(dict(seed=a['seed'],s=s,characters=1027,exact_support=True,input_sha256=sha(json.dumps(p,sort_keys=True).encode())))
  if i<2:
   bad=json.loads(json.dumps(p));bad['ciphertext'][i][0]=(bad['ciphertext'][i][0]+1)%83
   try:verify(bad,k)
   except AssertionError:faults.append(dict(case=i,rejected=True,fault='wrong_reset_glyph'))
   else:raise AssertionError('FAULT_ACCEPTED')
 dump('ENCODER1250',dict(utc=utc(),roundtrips=rows,faults=faults,total_characters=20540,generator='exact support s',pinned_pull_and_literal_rotate_swap=True))
 out=[]
 for s in(2,4,8,16,24,32,48,83):
  cases=[]
  for i in range(10):
   p,a=plant('EN'if i%2==0 else'FI',1250001100000+s*100+i,s);hit,bhit=probes(a['plaintext'],a['key']);k=a['key'];alt=None
   for z,T in enumerate(k['T']):
    sites=[j for j,v in enumerate(T)if j not in hit[z]and j!=v]
    if len(sites)>=2:
     kk=dict(k,T=[r[:]for r in k['T']]);x,y=sites[:2];kk['T'][z][x],kk['T'][z][y]=kk['T'][z][y],kk['T'][z][x]
     if sum(j!=v for j,v in enumerate(kk['T'][z]))<=s and encode(a['plaintext'],kk)==p['ciphertext']:
      alt=dict(letter=z,rows=[x,y]);break
   cases.append(dict(seed=a['seed'],language=a['language'],probed_per_letter=[len(h)for h in hit],unprobed_rows_total=sum(83-len(h)for h in hit),unprobed_active_rows=sum(sum(j!=v and j not in hit[z]for j,v in enumerate(T))for z,T in enumerate(k['T'])),B_probed=len(bhit),alternative=alt,input_sha256=sha(json.dumps(p,sort_keys=True).encode())))
  out.append(dict(s=s,cases=cases,mean_probed_per_letter=sum(sum(c['probed_per_letter'])for c in cases)/270,unprobed_rows_mean=sum(c['unprobed_rows_total']for c in cases)/10,unprobed_rows_range=[min(c['unprobed_rows_total']for c in cases),max(c['unprobed_rows_total']for c in cases)],alternative_cases=sum(c['alternative']is not None for c in cases)))
 dump('PROBES1250',dict(utc=utc(),plants=80,rows=out,generator='exact support s',definition=read(R/'PROBES_PERMISSIVE1250.json')['definition'],certified_alternatives=sum(r['alternative_cases']for r in out)))
 clock('exact_support_controls_complete')
if __name__=='__main__':main()
