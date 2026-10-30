#!/usr/bin/env python3
"""Candidate-only extraction and independent reconstruction; no historical grading."""
import os
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
import datetime, hashlib,json,pathlib,sys,time
from engine468 import analyse, canonical, h
from physical468 import check
R=pathlib.Path(os.environ.get('N9_468_DEST',pathlib.Path(__file__).resolve().parent)).resolve()
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030')
G=R/'generated'; (G/'exports').mkdir(parents=True,exist_ok=True);(G/'pools').mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def verified(path,manifest,seal=None):
 f=P/path
 if path not in manifest or not f.is_file():raise ValueError('missing allowed file: '+path)
 expected=manifest[path]['sha256'];actual=sha(f)
 if actual!=expected or (seal is not None and seal.get(path)!=actual):raise ValueError('hash mismatch: '+path)
 return json.loads(f.read_text())
def select_seed(obj,stem,packet,seed_id=None):
 required=('classes','stats','accepted','exact_reencryption','selected_key','selected_text')
 if not all(k in obj for k in required):return {'id':stem,'status':'incomplete','missing_fields':[k for k in required if k not in obj]}
 cs=[]
 for row in obj['classes']:
  t=canonical(row['plaintext'])
  if len(t)!=476 or set(t)!={0,1,2}:raise ValueError('expected three classes and 476 cells')
  cs.append({'text':list(t),'source':row['source'],'conditional':row['class_mass']})
 key=obj['selected_key'];txt=obj['selected_text'];phys=None
 if key is not None and txt is not None:
  ok,why=check(key,txt,packet['ciphertext'],packet['params']);phys={'valid':ok,'reason':why}
 elif key is not None or txt is not None:phys={'valid':False,'reason':'partial witness'}
 return {'id':stem,'recorded_seed':seed_id,'status':'completed_output','draws':obj['stats']['draws'],'classes':cs,'selected_key':key,'selected_text':txt,'physical':phys,'accepted':obj['accepted'],'reported_reencryption':obj['exact_reencryption'],'seconds':obj.get('seconds'),'best_decoded_prefix':obj['stats'].get('best_decoded_prefix'),'full_decode_hits':obj['stats'].get('full_decode_hits')}
def select_aggregate(obj,packet):
 key=obj.get('selected_key');txt=obj.get('selected_text');phys=None
 if key is not None and txt is not None:
  ok,why=check(key,txt,packet['ciphertext'],packet['params']);phys={'valid':ok,'reason':why}
 elif key is not None or txt is not None:phys={'valid':False,'reason':'partial witness'}
 return {'status':'completed_output' if all(k in obj for k in ('classes','stats','accepted','replicate_stems','stopping_history')) else 'incomplete','accepted':obj.get('accepted'),'reported_reencryption':obj.get('exact_reencryption'),'physical':phys,'selected_key':key,'selected_text':txt,'stems':obj.get('replicate_stems'),'stopping_history':obj.get('stopping_history'),'seconds':obj.get('seconds')}
def export(tag):
 manifest={x['path']:x for x in json.loads((P/'GENERATED_MANIFEST.json').read_text())['files']}
 if tag in (289100001,289100003,289100005,289100007):group='miss';stage='STAGE2';prefix=None
 elif 349200000<=tag<=349200007:group='dev';stage='DEVELOPMENT';prefix='dev'
 elif 349300000<=tag<=349300007:group='rung';stage='RUNG';prefix='rung'
 else:raise ValueError('tag outside allowlist')
 inseal=json.loads((P/f'{stage}_INPUT_SEAL.json').read_text())['files'];outseal=json.loads((P/f'{stage}_OUTPUT_SEAL.json').read_text())['files']
 inp=f'generated/solver/packet{tag}.input.json';packet=verified(inp,manifest,inseal)
 if packet['tag']!=tag or packet['params']['a']!=3 or sum(packet['params']['lengths'])!=476:raise ValueError('input schema')
 agg=None
 if group=='miss':
  schedule=json.loads((P/'STAGE2_PROTOCOL.json').read_text())['schedule']; rows=sorted([x for x in schedule if x['tag']==tag],key=lambda x:x['replicate']);stems=[x['stem'] for x in rows];seedids=[x['seed'] for x in rows];scheduled=8
  if len(stems)!=scheduled or [x['replicate'] for x in rows]!=list(range(8)):raise ValueError('miss schedule')
 else:
  name=f'generated/solver/{prefix}{tag}.output.json'; original=verified(name,manifest,outseal); agg=select_aggregate(original,packet);stems=agg['stems']; seedids=[None]*len(stems);scheduled=len(stems)
  if not stems or stems!=[f'{prefix}{tag}_r{i}' for i in range(len(stems))] or len(stems) not in (2,3,4):raise ValueError('invalid recorded schedule')
 seeds=[]
 for stem,seedid in zip(stems,seedids):
  path=f'generated/solver/{stem}.output.json';obj=verified(path,manifest,outseal if group=='miss' else None)
  if group!='miss' and original['replicate_seals'].get(stem)!=manifest[path]['sha256']:raise ValueError('constituent seal mismatch')
  seeds.append(select_seed(obj,stem,packet,seedid))
 result={'tag':tag,'group':group,'scheduled_count':scheduled,'status':'complete' if all(s['status']=='completed_output' for s in seeds) and (agg is None or agg['status']=='completed_output') else 'incomplete','input':{'ciphertext':packet['ciphertext'],'params':packet['params']},'aggregate':agg,'seeds':seeds,'input_sha256':inseal[inp]}
 path=G/'exports'/f'{tag}.json';save(path,result);return {'path':str(path.relative_to(R)),'sha256':sha(path),'bytes':path.stat().st_size}
def process(tag):
 inp=G/'exports'/f'{tag}.json'; packet=json.loads(inp.read_text())
 if packet['status']!='complete':return {'tag':tag,'status':'incomplete'}
 s,p=analyse(packet,476);s.update({'tag':tag,'group':packet['group'],'status':packet['status'],'export_sha256':sha(inp),'physical_seeds':[x['physical'] for x in packet['seeds']],'physical_aggregate':packet['aggregate']['physical'] if packet['aggregate'] else None,'reported_aggregate':{k:packet['aggregate'][k] for k in ('accepted','reported_reencryption','stopping_history')} if packet['aggregate'] else None})
 if packet['aggregate'] and packet['aggregate']['selected_text'] is not None:
  actual=h(canonical(sum(packet['aggregate']['selected_text'],[])));s['selected_matches_aggregate']=s['selected'] is not None and s['selected']['centre']==actual
 path=G/'pools'/f'{tag}.json';save(path,s);return {'path':str(path.relative_to(R)),'sha256':sha(path),'bytes':path.stat().st_size}
def main():
 op=sys.argv[1];tags=[int(x) for x in sys.argv[2:]]
 for tag in tags:
  start=time.monotonic();ret=export(tag) if op=='export' else process(tag) if op=='pool' else None
  print(json.dumps({'operation':op,'tag':tag,'seconds':time.monotonic()-start,'result':ret}),flush=True)
if __name__=='__main__':main()
