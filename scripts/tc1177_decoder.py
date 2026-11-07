"""Complete finite phase-image/Hall decoder for the TOFFOLI19 puzzle.

The exact CSP has phase-map choices K[p], inverse naming Q[g], and a bijective
Q. For each observed (phase,context,glyph), Q[g] belongs to that context's
phase image; a supplied letter narrows that image to a singleton. This is both
necessary and sufficient: the phase maps are injective on the source bank,
so every admitted observation has one and only one source letter. There are
no source equalities, dictionary scores, or unprovided letters in this engine.
"""
from tc1177_common import *
from tc1177_reference import phase_value,public_charts,encrypt
import ctypes

def solve(ct,crib=None,seconds=590,supplied_key=None,supplied_sigma=None,restricted=None,naming_options=None,matching=True,candidate_hall=True,alphabet=27,**kw):
 tick=time.monotonic();charts=[list(range(83))]+public_charts();obs=collections.defaultdict(set)
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   p=(t if t<49 else t-ALIGN[b])%19;c=0 if t<49 else b+1
   a=-1 if crib is None or b>=len(crib)or t>=len(crib[b])or crib[b][t]is None else crib[b][t]
   obs[p,g].add((c,a))
 kd=[list(range(5312))for _ in range(19)]
 if supplied_key is not None:kd=[[83*k+w]for k,w in supplied_key]
 if restricted is not None:
  for p,keys in enumerate(restricted):kd[p]=sorted(set(kd[p])&{83*k+w for k,w in keys})
 if any(not d for d in kd):return dict(status='UNSAT',reason='empty_supplied_phase_domain',seconds=time.monotonic()-tick)
 lines=[f'{alphabet} {seconds} {int(matching)} {int(candidate_hall)}']+[' '.join(map(str,r))for r in charts]
 lines += [str(len(d))+' '+' '.join(map(str,d))for d in kd]
 for g in range(83):lines.append('-1'if supplied_sigma is None else f'1 {supplied_sigma.index(g)}')
 names=[]if naming_options is None else [[s.index(g)for g in range(83)]for s in naming_options]
 lines.append(str(len(names)));lines+=[' '.join(map(str,r))for r in names];lines.append(str(len(obs)))
 for(p,g),cs in sorted(obs.items()):lines.append(f'{p} {g} {len(cs)} '+' '.join(f'{c} {a}'for c,a in sorted(cs)))
 stem=G/'tmp'/f'engine_{os.getpid()}';ip=stem.with_suffix('.txt');op=stem.with_suffix('.json');ip.write_text('\n'.join(lines)+'\n');op.unlink(missing_ok=True)
 lib=ctypes.CDLL(str(G/'engine.dylib'));lib.tc1177_solve.argtypes=[ctypes.c_char_p,ctypes.c_char_p];lib.tc1177_solve.restype=ctypes.c_int
 rc=lib.tc1177_solve(str(ip).encode(),str(op).encode());assert rc==0,'native_exact_engine_error'
 out=read(op);out.update(alphabet=alphabet,cells=sum(map(len,ct)),total_seconds=time.monotonic()-tick,complete=out['status']in('SAT','UNSAT'),selection='First exact finite CSP witness; deterministic binary phase partitions; no language score')
 if out['status']=='SAT':
  q=out['q'];assert sorted(q)==list(range(83));sigma=[q.index(i)for i in range(83)];plain=[]
  for b,row in enumerate(ct):
   pr=[]
   for t,g in enumerate(row):
    p=(t if t<49 else t-ALIGN[b])%19;k,w=out['key'][p];site=q[g]if t<49 else charts[b+1].index(q[g]);vals=[(boolean_phase(a,k)+w)%83 for a in range(alphabet)];assert len(set(vals))==alphabet;a=vals.index(site);pr.append(a)
    if crib is not None and b<len(crib)and t<len(crib[b])and crib[b][t]is not None:assert a==crib[b][t]
   plain.append(pr)
  # Independent Boolean-polynomial encrypter and explicit A30 port when used.
  assert independent_encrypt(plain,out['key'],sigma,alphabet)==ct
  out.update(sigma=sigma,plaintext=plain,exact_reencryption=True,solved_horizon=sum(map(len,ct)))
 ip.unlink(missing_ok=True);op.unlink(missing_ok=True);return out

def boolean_phase(a,k):
 x=pow(a+1,5,83)
 if x>=64:return x
 return sum(((x>>j&1)^((k>>j&1)*int(all(x>>i&1 for i in range(j)))))<<j for j in range(6))
def independent_encrypt(pt,key,sigma,alphabet=27):
 charts=public_charts();out=[]
 for b,row in enumerate(pt):
  seq=[]
  for t,a in enumerate(row):
   assert 0<=a<alphabet;p=(t if t<49 else t-ALIGN[b])%19;k,w=key[p];x=pow(a+1,5,83);bits=[x>>j&1 for j in range(6)];z=x if x>=64 else sum((bits[j]^((k>>j&1)*int(all(bits[:j]))))<<j for j in range(6));z=(z+w)%83;seq.append(sigma[z if t<49 else charts[b][z]])
  out.append(seq)
 return out
if __name__=='__main__':write(sys.argv[2],solve(**read(sys.argv[1])))
