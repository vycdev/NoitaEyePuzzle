"""Independent literal-card replay of every exact certified puzzle key."""
from em1170_common import *
def literal_decode(key,ct):
 n=key['n'];B=key.get('bank',bank(n,key['A']));text=[]
 for body in ct:
  deck=key['reset'][:];row=[]
  for glyph in body:
   at=deck.index(glyph);assert at in B;a=B.index(at);row.append(a);shift=key['shifts'][a];deck=deck[shift:]+deck[:shift]
  text.append(row)
 return text
def literal_encode(key,text):
 ans=[];B=key.get('bank',bank(key['n'],key['A']))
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
 folds=read(R/'LEDGER_FOLD1170.json');ledger=(ROOT/'notes/IDEAS.md').read_bytes();foldchecks=[]
 for row in folds['files']:
  marker=f'<!-- FOLDED1170 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=ledger.index(marker)+len(marker);payload=ledger[at:at+row['bytes']];assert hashlib.sha256(payload).hexdigest()==row['sha256'];foldchecks.append(dict(path=row['path'],payload_byte_verified=True))
 pins=read(R/'PINS1170.json');assert all(pin(ROOT/x['path'])==x for x in pins['files'])
 write(R/'REPLAY1170.json',dict(status='PASS',certified_keys=rows,certified_key_count=len(rows),characters=total,enumerated_key_rows_reencrypted=enum,fresh_seed_replays=seedrows,ledger_fold_checks=foldchecks,historical_pins_preserved=len(pins['files']),Eye_input_reopened=False))
 print('REPLAY PASS',len(rows),total,enum,flush=True)
if __name__=='__main__':main()
