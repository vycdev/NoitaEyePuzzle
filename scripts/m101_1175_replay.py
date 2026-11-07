"""Closeout replay of owned synthetic artifacts; Eye-bearing payloads stay closed."""
from m101_1175_models import *
import urllib.request,unicodedata

def sources():
 for b in read(R/'SOURCES1175.json')['books']:
  rp=ROOT/b['raw']['path'];np=ROOT/b['normalized']['path'];raw=rp.read_bytes() if rp.exists() else urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==b['raw']['sha256'];s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);norm=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',norm).strip();assert hashlib.sha256(norm.encode()).hexdigest()==b['normalized']['sha256'];rp.parent.mkdir(parents=True,exist_ok=True);rp.write_bytes(raw);np.write_text(norm)

def main():
 clock('replay_before');seals=0;keys=0;characters=0;rows=[]
 for p in sorted(R.glob('SEAL_*.json')):
  if p.name.startswith('SEAL_eye_'):continue
  s=read(p);assert pin(ROOT/s['input']['path'])==s['input'];ip=read(ROOT/s['input']['path'])
  if s['output'] is None:continue
  assert pin(ROOT/s['output']['path'])==s['output'];o=read(ROOT/s['output']['path']);seals+=1
  if o['status']=='SAT':
   assert 0<=o['key']<16 and sorted(o['sigma'])==list(range(83));assert physical(ip['name'],o['key'],o['sigma'],o['plaintext'])==ip['ct'];keys+=1;characters+=sum(map(len,ip['ct']))
  rows.append(dict(seal=p.name,status=o['status']))
 # Public source-window and seed receipts for every exposed/fresh planted packet.
 packets=[r['source'] for r in read(R/'DECODE_PROBES1175.json')['rows']]
 packets += [p for pp in read(R/'LADDER_INPUT_SEAL1175.json')['packets'].values() for p in pp]
 packets += read(R/'GATE_INPUT_SEAL1175.json')['packets'];source_windows=0
 for p in packets:
  assert p['status']=='PASS' and p['seed_replayed'];a=read(ROOT/p['answer']['path']);assert a['key']==key_draw(p['name'],p['seed']) and a['sigma']==naming_draw(p['seed']);assert physical(p['name'],a['key'],a['sigma'],a['plaintext'])==a['ciphertext'];book=next(b for b in read(R/'SOURCES1175.json')['books'] if b['book']==p['book']);corpus=(ROOT/book['normalized']['path']).read_text()
  for w in a['windows']:
   seq=[ABC.index(c) for c in corpus[w['offset']:w['offset']+w['length']]];assert seq==a['plaintext'][w['body']][w['start']:w['start']+w['length']];source_windows+=1
 # Every source/admission key is also independently re-encrypted.
 admission=0
 for name in DESIGNS:
  for tag in ('FREE','NAT'):
   a=read(G/f'admission/{name}_{tag}.json');assert independent_encode(name,a['key'],a['plaintext'])==a['ciphertext'];admission+=1
 pins=0;mutable={'notes/IDEAS.md','data/research-map.json'}
 for p in read(R/'PINS1175.json')['files']:
  snap=G/'pinned'/p['path'];assert hashlib.sha256(snap.read_bytes()).hexdigest()==p['sha256']
  if p['path'] not in mutable:assert pin(ROOT/p['path'])==p;pins+=1
 # Critical solver/model/source bytes remain exactly as frozen before plants.
 freeze=read(R/'DECODER_FREEZE1175.json');frozen=0
 for p in freeze['code']:
  assert pin(ROOT/p['path'])==p;frozen+=1
 gate=read(R/'OWNER_GATE1175.json');assert gate['status']=='PASS' and gate['correct']==[1027]*4
 # Eight sealed outputs precede all grades in the saved gate controller.
 for i,p in enumerate(read(R/'GATE_OUTPUT_SEAL1175.json')['outputs']):assert pin(ROOT/p['path'])==p
 write(R/'REPLAY1175.json',dict(status='PASS',sealed_outputs=seals,returned_SAT_keys=keys,characters=characters,planted_packets_seed_replayed=len(packets),public_windows_replayed=source_windows,admission_witnesses_reencrypted=admission,historical_pins_preserved=pins,decoder_freeze_files_preserved=frozen,gate_outputs_sealed=8,rows=rows,Eye_payloads_reopened=0,Eye_verification='All full/prefix SATreturns and nullseedreplays already checked inside Stage5; closeout uses only compact receipts.'))
 print('REPLAY_PASS',keys,characters,flush=True)
if __name__=='__main__':sources() if '--sources' in sys.argv else main()
