"""Ready command for a future authorized slot; this step never executes it."""
from m69c_989_common import *
from m69c_989_engine import Engine,ranges
from m69c_989_nulls import null904
from m69c_989_nullcert import certificate
import argparse

def main():
 p=argparse.ArgumentParser();p.add_argument('--id',required=True);p.add_argument('--seconds',type=float,required=True);p.add_argument('--out',required=True);p.add_argument('--begin',type=int);p.add_argument('--end',type=int);a=p.parse_args();fr=read(R/'FREEZE989.json');qi,q=next((i,q)for i,q in enumerate(fr['proposals'])if q['id']==a.id);gate=next((x for x in read(R/'GATE_RESULTS989.json')['rows']if x['q']==qi),None);assert gate and gate['label']=='GATED','OWNER_GATE_REQUIRED'
 for path,h in fr['code_hashes'].items():assert sha(ROOT/path)==h
 for n,h in fr['binaries'].items():assert sha(G/n)==h
 assert sha(G/'EYE_INPUT.json')==fr['eye_packet_sha256'];ct=read(G/'EYE_INPUT.json')['ciphertext'];outdir=(ROOT/a.out).resolve();assert outdir.is_relative_to((ROOT/'results/m69run_1064_20261105/generated').resolve());assert not outdir.exists(),'NO_RETRY';outdir.mkdir(parents=True);e=Engine(q['mode']);start=time.monotonic();deadline=start+a.seconds
 def run(ct,rr,name):
  rows=[];hits=[]
  for lo,hi in rr:
   while lo<hi and time.monotonic()<deadline:
    z=e.sweep(q['j'],ct,lo,min(hi,lo+2**24),min(40,deadline-time.monotonic()));assert z['end']>lo;rows.append(z);hits+=z['hits'];lo=z['end'];write(outdir/f'{name}.json',dict(rows=rows,hits=hits,ranges=rr,input_sha256=digest(ct),complete=False))
   if lo<hi:break
  complete=sum(r['seed_count']for r in rows)==sum(hi-lo for lo,hi in rr);result=dict(rows=rows,hits=hits,ranges=rr,input_sha256=digest(ct),complete=complete);write(outdir/f'{name}.json',result);return result
 nullouts=[]
 for i in range(4):
  seed=989900000+4*qi+i;nul,cert=null904(ct,seed);assert nul is not None;ind=certificate(ct,nul,cert['permutation']);assert ind['label']=='NULL_CERTIFIED';rr=[q['domain']]if q['mode']else ranges(q,random.Random(seed).randrange(*q['domain']),q['W'],0);write(outdir/f'null{i}_input.json',dict(ciphertext=nul,production=cert,independent=ind,ranges=rr));nullouts.append(run(nul,rr,f'null{i}'))
 assert all(o['complete']and not o['hits']for o in nullouts),'PARENT_BLOCKED_NULL'
 lo=q['domain'][0]if a.begin is None else a.begin;hi=q['domain'][1]if a.end is None else a.end;assert q['domain'][0]<=lo<hi<=q['domain'][1];result=run(ct,[[lo,hi]],'eye');write(outdir/'SEAL.json',dict(sha256=sha(outdir/'eye.json'),before_decode=True))
 # All survivors require independent physical replay; no language acceptance.
 import m69c_989_reference as V
 from m69c_989_engine import key
 for idx in result['hits']:
  k=key(q,idx);pt=V.codec(q['j'],k,ct,True);assert pt is not None and V.codec(q['j'],k,pt)==ct;write(outdir/f'survivor_{idx}.json',dict(index=idx,effective_seed=k,text=[''.join(ABC[v]for v in b)for b in pt],reencrypts=True));print('SURVIVOR',a.id,k,'\n'.join(''.join(ABC[v]for v in b)for b in pt),flush=True)
 write(outdir/'FINISH.json',dict(seconds=time.monotonic()-start,label='EYE_PARTIAL'if not result['complete']else'EYE_EMPTY'if not result['hits']else'EYE_CANDIDATE'if len(result['hits'])==1 else'EYE_LOOSE'))
if __name__=='__main__':main()
