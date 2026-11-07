"""Independent literal-card replay of every exact certified puzzle key."""
from em1170_common import *
def literal_decode(key,ct):
 n=key['n'];B=key.get('bank',bank(n,key['A']));text=[]
 assert sorted(key['reset'])==list(range(n)) and len(set(B))==key['A'];assert all((B[a]-d)%n not in B for a,d in enumerate(key['shifts']))
 for body in ct:
  deck=key['reset'][:];row=[]
  for glyph in body:
   at=deck.index(glyph);assert at in B;a=B.index(at);row.append(a);shift=key['shifts'][a];deck=deck[shift:]+deck[:shift]
  text.append(row)
 return text
def literal_encode(key,text):
 ans=[];B=key.get('bank',bank(key['n'],key['A']))
 assert sorted(key['reset'])==list(range(key['n'])) and len(set(B))==key['A'];assert all((B[a]-d)%key['n'] not in B for a,d in enumerate(key['shifts']))
 for row in text:
  deck=key['reset'][:];body=[]
  for a in row:
   body.append(deck[B[a]]);old=deck[:];d=key['shifts'][a]
   for x in range(key['n']):deck[x]=old[(x+d)%key['n']]
  ans.append(body)
 return ans
def main():
 clock('stage6_replay_before');rows=[];total=0;enum=0
 for p in sorted((G/'outputs').glob('*.raw.json')):
  tag=p.name[:-9];sp=read(G/f'inputs/{tag}.cert.json');raw=read(p)
  if 'coord' not in raw:continue
  o=decode(raw,sp);k=o['key'];pt=literal_decode(k,sp['ciphertext']);assert pt==o['plaintext'];assert literal_encode(k,pt)==sp['ciphertext'];total+=sum(map(len,pt));rows.append(dict(output=pin(p),status=o['status'],characters=sum(map(len,pt)),literal_decode_equal=True,literal_encode_equal=True))
  for v in raw.get('key_rows',[]):
   n=sp.get('n',83);A=sp.get('A',27);reset=[0]*n
   for g,x in enumerate(v[:n]):reset[x]=g
   key=dict(n=n,A=A,reset=reset,bank=v[n+A:],shifts=v[n:n+A]);text=literal_decode(key,sp['ciphertext']);assert literal_encode(key,text)==sp['ciphertext'];enum+=1
 seedrows=[]
 from em1170_inputs import plaintext,parent_null
 books=read(R/'SOURCES1170.json')['books']
 for stage in ('ladder','gate'):
  seal=R/f'{stage.upper()}_INPUT_SEAL1170.json'
  if not seal.exists():continue
  for row in read(seal)['rows']:
   tr=read(ROOT/row['answer']['path']);ct=read(ROOT/row['input']['path'])['ciphertext'];corpus=(ROOT/next(x['normalized']['path'] for x in books if x['book']==tr['book'])).read_text();assert plaintext(tr['seed'],corpus)==(tr['plaintext'],tr['windows']);assert draw(tr['seed'])==tr['key'];assert literal_encode(tr['key'],tr['plaintext'])==ct;assert parent_null(ct,row['null_seed'])==read(ROOT/row['null']['path']);seedrows.append(dict(seed=row['seed'],null_seed=row['null_seed'],source_key_ciphertext_null_replayed=True))
 for ap in sorted((G/'answers').glob('additional_exposed_R_*.json')):
  tr=read(ap);corpus=(ROOT/next(x['normalized']['path'] for x in books if x['book']==tr['book'])).read_text();assert plaintext(tr['seed'],corpus)==(tr['plaintext'],tr['windows']);assert draw(tr['seed'])==tr['key'];ct=read(G/f'inputs/{ap.stem}.em.json')['ciphertext'];assert literal_encode(tr['key'],tr['plaintext'])==ct;seedrows.append(dict(seed=tr['seed'],additional_exposed_source_key_ciphertext_replayed=True))
 for ap in sorted((G/'answers').glob('*control_*.json')):
  tr=read(ap);rng=random.Random(tr['seed']);pt=[[rng.randrange(27) for _ in range(n)] for n in L];assert draw(tr['seed'])==tr['key'] and pt==tr['plaintext'] and literal_encode(tr['key'],pt)==tr['ciphertext'];seedrows.append(dict(seed=tr['seed'],full_control_seed_replayed=True))
 for seed,meta in [(1167100000,'results/zsucc_1167_20261107/SOURCES1167.json'),(1167100001,'results/zsucc_1167_20261107/SOURCES1167.json'),(1164100000,'results/commute_1164_20261107/SOURCES1164.json')]:
  packet=read(G/f'inputs/pilot_K_{seed}.em.json');tr=packet['diagnostic_truth'];book=next(x for x in read(ROOT/meta)['books'] if x['book']==tr['book']);path=ROOT/book['normalized']['path'];assert pin(path)==book['normalized'];assert plaintext(seed,path.read_text())==(tr['plaintext'],tr['windows'])
  if seed==1164100000:
   ns=dict(random=random);defs(ROOT/'scripts/cm1164_z83.py',{'bank','shift_options','draw'},ns);key=ns['draw'](seed);assert key['reset']==tr['key']['reset'] and key['shifts']==tr['key']['shifts']
  else:assert draw(seed)==tr['key']
  assert literal_encode(tr['key'],tr['plaintext'])==packet['ciphertext'];seedrows.append(dict(seed=seed,exposed_source_key_ciphertext_replayed=True))
 folds=read(R/'LEDGER_FOLD1170.json');ledger=(ROOT/'notes/IDEAS.md').read_bytes();foldchecks=[]
 for row in folds['files']:
  marker=f'<!-- FOLDED1170 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=ledger.index(marker)+len(marker);payload=ledger[at:at+row['bytes']];assert hashlib.sha256(payload).hexdigest()==row['sha256'];foldchecks.append(dict(path=row['path'],payload_byte_verified=True))
 pins=read(R/'PINS1170.json');assert all(pin(ROOT/x['path'])==x for x in pins['files'])
 write(R/'REPLAY1170.json',dict(status='PASS',certified_keys=rows,certified_key_count=len(rows),characters=total,enumerated_key_rows_reencrypted=enum,fresh_seed_replays=seedrows,ledger_fold_checks=foldchecks,historical_pins_preserved=len(pins['files']),Eye_input_reopened=False))
 print('REPLAY PASS',len(rows),total,enum,flush=True)
if __name__=='__main__':main()
