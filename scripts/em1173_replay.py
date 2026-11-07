"""Independent literal-card replay, pins, seals, sources and resource audit."""
from em1173_common import *
defs(ROOT/'scripts/em1170_replay.py',{'literal_encode','literal_decode'},globals())
def main():
 clock('stage5_replay_before');certs=[];enum=0;chars=0
 for p in sorted((G/'outputs').glob('*.raw.json')):
  tag=p.name[:-9];sp=read(G/f'inputs/{tag}.cert.json')
  if p.stat().st_size==0:
   assert read(G/f'outputs/{tag}.certified.json')['status']=='CAPPED';continue
  raw=read(p)
  if 'coord' in raw:
   o=decode(raw,sp);k=o['key'];pt=literal_decode(k,sp['ciphertext']);assert pt==o['plaintext'];assert literal_encode(k,pt)==sp['ciphertext'];chars+=sum(map(len,pt));certs.append(dict(output=pin(p),status=o['status'],characters=sum(map(len,pt)),literal_decode_encode_pass=True))
  for v in raw.get('key_rows',[]):
   n=sp.get('n',83);A=sp.get('A',27);reset=[0]*n
   for g,x in enumerate(v[:n]):reset[x]=g
   key=dict(n=n,A=A,reset=reset,bank=v[n+A:],shifts=v[n:n+A]);pt=literal_decode(key,sp['ciphertext']);assert literal_encode(key,pt)==sp['ciphertext'];enum+=1
 folds=[];ledger=(ROOT/'notes/IDEAS.md').read_bytes()
 for row in read(R/'LEDGER_FOLD1173.json')['files']:
  marker=f'<!-- FOLDED1173 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=ledger.index(marker)+len(marker);assert hashlib.sha256(ledger[at:at+row['bytes']]).hexdigest()==row['sha256'];folds.append(dict(path=row['path'],bytes_preserved=True))
 pins=read(R/'PINS1173.json');assert all(pin(ROOT/r['path'])==r for r in pins['files']);assert pin(G/'lm.npz')==pins['LM_table'];assert pin(G/'certifier')==pins['certifier']
 seals=[]
 for p in (G/'outputs').glob('*.seal.json'):
  s=read(p)
  for key in ('input','output'):
   assert pin(ROOT/s[key]['path'])==s[key]
  seals.append(pin(p))
 from em1173_inputs import plaintext,parent_null
 exposed=[];metas={1170:'results/emdec_1170_20261107/SOURCES1170.json',1167:'results/zsucc_1167_20261107/SOURCES1167.json'}
 for step in (1170,1167):
  for i in range(2):
   seed=step*1000000+100000+i;ap=ROOT/(f'generated/em1170/answers/ladder{i}.json' if step==1170 else f'generated/zs1167/answers/ladder_M1{i}.json');ip=ROOT/(f'generated/em1170/inputs/ladder{i}.json' if step==1170 else f'generated/zs1167/inputs/ladder_M1{i}.json');tr=read(ap);book=next(x for x in read(ROOT/metas[step])['books'] if x['book']==tr['book']);corpus=ROOT/book['normalized']['path'];assert pin(corpus)==book['normalized'];pt,windows=plaintext(seed,corpus.read_text());assert pt==tr['plaintext'] and json.dumps(windows,sort_keys=True)==json.dumps(tr['windows'],sort_keys=True);key=draw(seed)
   assert key['reset']==tr['key']['reset'] and key['shifts']==tr['key']['shifts'];assert literal_encode(tr['key'],pt)==read(ip)['ciphertext'];exposed.append(dict(seed=seed,source_key_ciphertext_pass=True))
 fresh=[]
 for stage in ('ladder','gate'):
  p=R/f'{stage.upper()}_INPUT_SEAL1173.json'
  if not p.exists():continue
  for row in read(p)['rows']:
   tr=read(ROOT/row['answer']['path']);ct=read(ROOT/row['input']['path'])['ciphertext'];book=next(x for x in read(R/'SOURCES1173.json')['books'] if x['book']==tr['book']);pt,windows=plaintext(tr['seed'],(ROOT/book['normalized']['path']).read_text());assert json.dumps((pt,windows),sort_keys=True)==json.dumps((tr['plaintext'],tr['windows']),sort_keys=True);assert draw(tr['seed'])==tr['key'];assert literal_encode(tr['key'],pt)==ct;assert json.dumps(parent_null(ct,row['null_seed']),sort_keys=True)==json.dumps(read(ROOT/row['null']['path']),sort_keys=True);fresh.append(dict(seed=row['seed'],null_seed=row['null_seed'],replay=True))
 linear=[]
 from em1173_linear import equations
 for p in (G/'outputs').glob('power_*.linear.json'):
  tag=p.name[:-12];sp=read(G/f'inputs/{tag}.json');data=read(p)
  for v in data['solutions']:
   assert all((sum(a*b for a,b in zip(eq[:-1],v))-eq[-1])%83==0 for eq in equations(sp));assert sorted(v[27:])==list(range(83)) and all(1<=r<=56 for r in v[:27]);linear.append(dict(tag=tag,legal_solution=True))
 write(R/'REPLAY1173.json',dict(status='PASS',certified_key_records=len(certs),characters=chars,certified=certs,enumerated_key_rows_reencrypted=enum,historical_pins_preserved=len(pins['files']),ledger_fold_checks=folds,sealed_outputs_verified=len(seals),exposed_seed_replays=exposed,fresh_seed_replays=fresh,linear_solutions_verified=len(linear),Eye_reopened=False))
 print('Independent replay PASS',len(certs),chars,enum,flush=True)
if __name__=='__main__':main()
