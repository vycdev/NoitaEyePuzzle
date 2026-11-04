"""Only the frozen, gated, one-shot Eye searches; no source/LM fitting."""
from geo998_search import *
from geo998_nulls import generate,independent_blocks

def main():
 clock('stage4_before')
 gate=read(R/'GATE998.json');proof=read(R/'FREEZE_PUSHED998.json');freeze=read(R/'FREEZE998.json')
 subprocess.run(['git','merge-base','--is-ancestor',proof['commit'],'origin/main'],check=True)
 assert subprocess.check_output(['git','show',proof['commit']+':results/glyph_orders_998_20261104/GATE998.md'])==(R/'GATE998.md').read_bytes()
 assert sha(G/'engine')==freeze['build']['engine_sha256']
 eligible=[r['prior']for r in gate['rows']if r['passed']];assert eligible
 assert not (R/'EYE_ACCESS998.json').exists(),'NO_SECOND_EYE_ACCESS'
 write(R/'EYE_ACCESS998.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_commit=proof['commit'],eligible=eligible,prior_all_nine_geometry_known=True))
 packet=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/c1k1_eye_run_20261102/generated/EYE_INPUT.json')
 if not packet.exists():packet=ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json'
 assert sha(packet)==freeze['packet933']['packet_sha256']
 parent=read(packet)['ciphertext'];validate_framing(parent);hits=independent_blocks(parent);rows=[];certs=[]
 for p in eligible:
  assert elapsed()+1300<12000,'MACHINE_RESERVE'
  j=FAMILIES.index(p);null_s=[]
  for i in range(4):
   null,cert=generate(parent,998900000+4*j+i,hits=hits);assert cert['label']=='NULL_CERTIFIED'
   name=f'eye_{p}_null{i}';write(G/'inputs'/f'{name}.json',dict(ciphertext=null));certs.append(dict(prior=p,index=i,certificate=cert));write(R/'EYE_NULL_CERTIFICATES998.json',dict(rows=certs))
   w,s=solve(name,p,null,cap=freeze['cap_seconds']);null_s.append(s)
   for z in w:replay_witness(p,z,null);write(G/'outputs'/f'{name}_legal.json',dict(witness=z,text=[''.join(ABC[a]for a in b)for b in z['text']]))
  write(R/f'EYE_{p}_NULL_SEAL998.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in null_s]))
  assert not (R/f'EYE_STARTED_{p}998.json').exists(),'NEVER_REPEAT_EYE_SEARCH'
  write(R/f'EYE_STARTED_{p}998.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),domain=freeze['domains'][p],cap=1200,allowed_searches=1))
  w,s=solve(f'eye_{p}',p,parent,cap=freeze['cap_seconds'])
  for z in w:
   replay_witness(p,z,parent)
   text=[''.join(ABC[a]for a in b)for b in z['text']];print('EYE_LEGAL',p,json.dumps(text),flush=True)
   write(R/f'EYE_LEGAL_{p}998.json',dict(witness=z,text=text,exact_independent_reencryption=True))
  verdict='EYE_LEGAL'if w else'EYE_EMPTY'if s['status']=='EMPTY'else'UNKNOWN'
  row=dict(prior=p,verdict=verdict,keys=len(w),eye=s,nulls=null_s,null_keys=sum(x['hits']for x in null_s),legal_texts=[[''.join(ABC[a]for a in b)for b in z['text']]for z in w],readability='No legal text'if not w else'Executor must directly inspect printed complete text before continuing')
  rows.append(row);write(R/'EYE998_RESULT.json',dict(rows=rows,report_only_depth=True,scope='Only frozen720GEO orders x stated action keywords; no family-wide free-naming exclusion.'))
  clock('stage4_prior_checkpoint',prior=p,verdict=verdict,keys=len(w),eye_depth=s['max_legal_depth'],null_depths=[x['max_legal_depth']for x in null_s])
  if w:raise RuntimeError('EYE_LEGAL: inspect and report complete printed text; no automatic continuation')
 clock('stage4_checkpoint',priors=len(rows))
if __name__=='__main__':main()
