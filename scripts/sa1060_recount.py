"""Recount sealed calls without starting another puzzle search."""
from sa1060_common import *
from sa1060_physical import encrypt,decode

def parse(p):
 t=iter(Path(p).read_text().split());n,a,b,rule=int(next(t)),int(next(t)),int(next(t)),int(next(t));cap=float(next(t));seed,mode,order=int(next(t)),int(next(t)),int(next(t));domain=[int(next(t))for _ in range(6)];q=[int(next(t))for _ in range(n)];ct=[];cr=[]
 for _ in range(b):
  length,known=int(next(t)),int(next(t));ct.append([int(next(t))for _ in range(length)]);cr.append([int(next(t))for _ in range(known)])
 extra=list(t);assert mode==3 or (mode==4 and len(extra)==6)or not extra
 return dict(n=n,a=a,rule=RULES[rule],cap=cap,seed=seed,mode=mode,order=order,domain=domain,q=q,ct=ct,cr=cr)

def main():
 clock('recount_before')
 from sa1060_campaign import checkpins
 checkpins()
 for p in read(R/'PINS1060.json')['files']:assert sha(p['path'])==p['sha256'],p['path']
 calls=[];characters=0;witnesses=0;scored=0;max_score_error=0
 import numpy as np
 table=np.memmap(G/'models/A27_order4.bin',dtype='<f4',mode='r')
 offsets={n:sum(27**j for j in range(1,n))for n in range(1,5)}
 for op in sorted((G/'outputs').glob('*.jsonl')):
  ip=G/'inputs'/(op.stem+'.txt');assert ip.exists();p=parse(ip);rows=[json.loads(s)for s in op.read_text().splitlines()];summary=[r for r in rows if r['type']=='summary'];assert len(summary)==1;ww=[r for r in rows if r['type']=='witness'];assert len(ww)==summary[0]['keys']
  for z in ww:
   assert sorted(z['q'])==list(range(p['n']));assert all(0<=x<p['a']for x in z['w']);assert encrypt(z['text'],z['w'],z['q'],p['rule'],p['a'],p['n'])==p['ct'];assert decode(p['ct'],z['w'],z['q'],p['rule'],p['a'],p['n'])==z['text'];assert all(row[:len(r)]==r for row,r in zip(z['text'],p['cr']))
   for j,k in itertools.combinations(range(len(z['text'])),2):
    n=target_lcp(j,k)if len(z['text'])==9 else 2;assert z['text'][j][:n]==z['text'][k][:n]
   witnesses+=1;characters+=sum(map(len,z['text']))
  if p['a']==27 and not op.stem.startswith(('control_','truth_','fault_')):
   for z in rows:
    if z['type']not in ['best','witness']:continue
    score=0.
    for row in z['text']:
     for i in range(len(row)):
      n=min(4,i+1);code=0
      for x in row[i-n+1:i+1]:code=code*27+x
      score+=float(table[offsets[n]+code])
    error=abs(score-z['logp']);assert error<1e-6,(op,error)
    max_score_error=max(max_score_error,error);scored+=1
  calls.append(dict(name=op.stem,mode=p['mode'],output=pin(op),keys=len(ww),seconds=summary[0]['seconds'],proposals=summary[0]['proposals']))
 stages={}
 for name in ['REACH','SANITY','R48','R0','GATE','EYE']:
  path=R/f'{name}1060.json'
  if path.exists():stages[name]=pin(path)
 source_cases=0;source_characters=0
 from sa1060_sources import normalize
 for stage in ['REACH','SANITY','R48','R0','GATE']:
  seal=R/f'{stage}_INPUT_SEAL1060.json'
  if not seal.exists():continue
  for c in read(seal)['cases']:
   assert sha(c['answer']['path'])==c['answer']['sha256'];answer=read(c['answer']['path']);rebuilt=[]
   for body in answer['source']['sources']:
    row=''
    for segment in body['segments']:
     raw=(G/f'books/pg{segment["book"]}.txt').read_text(encoding='utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',raw).end();hi=re.search(r'\*\*\* END OF .*?\*\*\*',raw).start();text=normalize(raw[lo:hi][segment['offset']:segment['offset']+1800],27);assert len(row)==segment['start'];row+=text[:segment['length']]
    rebuilt.append([ABC[27].index(x)for x in row])
   assert rebuilt==answer['text'];p=read(c['input']['path']);assert encrypt(rebuilt,answer['w'],answer['q'],c['rule'],27)==p['ct'];source_cases+=1;source_characters+=sum(map(len,rebuilt))
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1060.json',dict(files=manifest,regeneration='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/sa1060_stage0.py; sa1060_run.py; sa1060_controls.py; sa1060_campaign.py freeze; commit/push; campaign build reach L1 T1; campaign run reach; only admitted later rungs; sa1060_recount.py. Recount never launches search.',dependencies='Python3.12,numpy,clang++C++17; existingvenv; no packageinstallation',seeds='1060xxxxxx'))
 write(R/'RECOUNT1060.json',dict(status='PASS',calls=len(calls),native_calls=calls,witnesses=witnesses,independently_reencrypted_characters=characters,independently_scored_states=scored,max_score_error=max_score_error,source_cases_rebuilt=source_cases,source_characters_rebuilt=source_characters,stages=stages,generated_manifest=pin(R/'GENERATED_MANIFEST1060.json'),eye_calls=sum('Eye'in c['name']or'eye'in c['name']for c in calls),no_recovery_reruns=True))
 clock('recount_complete',calls=len(calls),witnesses=witnesses,characters=characters)
if __name__=='__main__':main()
