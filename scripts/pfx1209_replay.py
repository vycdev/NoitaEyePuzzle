"""Independent scalar physical replay, including analytic word-start sums.

No model-builder, DFA, transition, phase table or encoder helper is imported.
Only sealed outputs and their own input packets are examined.
"""
from pfx1209_common import *
def physical(cfg,key,sigma,pt,tau):
 assert sorted(sigma)==list(range(83))and tau==list(range(7))
 for a,b in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert key[a]in cfg[b]
 assert len(key['offsets'])==9 and all(x in allowed for x,allowed in zip(key['offsets'],cfg['body_offsets']))
 out=[]
 for b,row in enumerate(pt):
  rr=[]
  for t,a in enumerate(row):
   assert 0<=a<27
   prefix=row[:min(t,24)]
   if cfg['name']=='PFXCOUNT7':slow=sum(x in [0,4,8,14,20,24]for x in prefix)%7
   elif cfg['name']=='PFXWORD7':slow=sum(x+1 for j,x in enumerate(prefix)if x!=26 and(j==0 or prefix[j-1]==26))%7
   else:raise AssertionError('Unfrozen model')
   base=t if t<49 else t-ALIGN[b]+key['offsets'][b]
   h=(base+2*slow)%key['period']+key['period']*key['rank'];site=(key['multiplier']*pow(a+1,key['power'],83)+key['shift'])%83;z=(site+7*h+5)%83
   score=(z.bit_count()%(1+h%6),z);rank=sum((v.bit_count()%(1+h%6),v)<score for v in range(83))
   if t>=49 and b:
    e=2*b+1
    while math.gcd(e,82)!=1:e+=1
    rank=(pow((rank+3*b)%83,e,83)+b*b)%83
   rr.append(sigma[rank])
  out.append(rr)
 return out
def main():
 clock('independent_scalar_replay');rows=[];full=prefixes=bos=cells=0
 for p in sorted(R.glob('SEAL_*.json')):
  seal=read(p)
  if not seal.get('output'):continue
  assert pin(ROOT/seal['output']['path'])==seal['output'];o=read(ROOT/seal['output']['path']);spec=read(ROOT/seal['input']['path']);cfg=spec['config']
  witnesses=[]
  if o['status']=='SAT':witnesses.append(('full',o))
  for field in ('certified_prefix','prefix_witness'):
   if field in o:witnesses.append(('prefix',o[field]))
  for kind,w in witnesses:
   pt=w['plaintext'];ct=[r[:len(s)]for r,s in zip(spec['ct'],pt)];assert physical(cfg,w['key'],w['sigma'],pt,w['tau'])==ct
   for b,row in enumerate(spec.get('crib',[])):
    if b<len(pt):assert all(a<0 or a==pt[b][t]for t,a in enumerate(row[:len(pt[b])]))
   n=sum(map(len,pt));cells+=n;full+=kind=='full';prefixes+=kind=='prefix';rows.append(dict(tag=p.stem,kind=kind,cells=n,physical_reencryption=True))
 for name in ('PFXWORD7','PFXCOUNT7'):
  ff=R/f'FREEZE1209_{name}.json'
  if not ff.exists():continue
  cfg=read(ff)['models'][0]
  for tag in ['Eye_'+name]+[f'Eye_{name}_parent{i}'for i in range(4)]:
   p=G/f'outputs/{tag}_BOS_witness.json'
   if not p.exists():continue
   w=read(p);assert physical(cfg,w['key'],w['sigma'],w['plaintext'],list(range(7)))==w['ciphertext'];cells+=1;bos+=1
 dump('INDEPENDENT_REPLAY1209',dict(utc=utc(),status='PASS',full_keys=full,prefix_keys=prefixes,BOS_witnesses=bos,cells=cells,rows=rows,analytic_word_start_sum=True,analytic_vowel_count=True,no_DFA_transition_encoder_or_rank_helpers=True,code=pin(Path(__file__))))
 print(json.dumps(dict(status='PASS',full=full,prefix=prefixes,BOS=bos,cells=cells)))
if __name__=='__main__':main()
