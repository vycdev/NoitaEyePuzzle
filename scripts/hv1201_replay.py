"""Independent scalar physical replay of owned step1201 returned keys."""
from hv1201_common import *
def physical(c,k,sigma,pt):
 A=c['alphabet']
 for f,d in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]:assert k[f]in c[d]
 assert len(k['offsets'])==9 and all(v in c['body_offsets'][b]for b,v in enumerate(k['offsets']))
 assert sorted(sigma)==list(range(83));assert len(k['tau'])==A and all(v in range(3)for v in k['tau']);rows=[];prev=None
 for b,plain in enumerate(pt):
  if not c['carry']:prev=None
  row=[]
  for t,a in enumerate(plain[::-1]if c['reverse']else plain):
   assert type(a)is int and 0<=a<A
   offset=t if t<49 else t-ALIGN[b]+k['offsets'][b];phase=(offset+(0 if prev is None else k['tau'][prev]))%k['period'];h=phase+k['period']*k['rank'];x=(k['multiplier']*pow(a+1,k['power'],83)+k['shift'])%83
   order=sorted(range(83),key=lambda y:(((y+7*h+5)%83).bit_count()%(1+h%6),(y+7*h+5)%83));site=order.index(x)
   if t>=49 and b:
    e=next(j for j in range(2*b+1,166)if math.gcd(j,82)==1);site=(pow((site+3*b)%83,e,83)+b*b)%83
   row.append(sigma[site]);prev=a
  rows.append(row[::-1]if c['reverse']else row)
 return rows
def main():
 clock('independent_physical_replay');count=chars=reflections=enumerated=0;rows=[]
 for sp in sorted(R.glob('SEAL_*.json')):
  seal=read(sp);out=seal.get('output')
  if not out:continue
  op=Path(out['path']);assert pin(op)==out;o=read(op)
  if o.get('status')!='SAT':continue
  ip=Path(seal['input']['path']);assert pin(ip)==seal['input'];x=read(ip);c=x['config'];tau=o['tau'][:c['alphabet']];pt=o['plaintext'];native=o.get('engine')!='independent_CP_SAT'
  if native and c['reverse']:pt=[r[::-1]for r in pt]
  k=o['key']|dict(tau=tau);assert physical(c,k,o['sigma'],pt)==x['ct'],sp.name
  if k['power']==1:
   A=c['alphabet'];rk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+(A+1)*k['multiplier'])%83,tau=k['tau'][::-1]);rp=[[A-1-a for a in r]for r in pt];assert physical(c,rk,o['sigma'],rp)==x['ct'];reflections+=1
  for q in o.get('complete_keys',[]):
   tt=tau.copy()
   for a,v in zip(x['active_letters'],q['active_tau']):tt[a]=v
   assert physical(c,k|dict(tau=tt),o['sigma'],q['plaintext'])==x['ct'];enumerated+=1
  n=sum(map(len,pt));count+=1;chars+=n;rows.append(dict(tag=sp.stem,characters=n,exact=True))
 write(R/'REPLAY1201.json',dict(status='PASS',keys=count,characters=chars,reflections=reflections,enumerated_CP_keys=enumerated,rows=rows,algorithm='Scalar literal sort of all83sites at every cell; no rankmap cache or native engine code used.'))
if __name__=='__main__':
 if '--worker'in sys.argv:main()
 else:
  from hv1201_harness import child
  m=child(['scripts/hv1201_replay.py','--worker'],300,'final_physical_replay');assert m['reason']=='EXIT'
