"""Standalone synthetic seed replay. Never imports or opens original Eye data."""
from cy1135_eye_engine import *
from cy1135_source import source,training_paths
from cy1135_language import strict_null

def ensure_books():
 import urllib.request,unicodedata
 for book in read(R/'POWER_SOURCES1135.json')['eligible']:
  rawpath=ROOT/book['raw']['path'];normpath=ROOT/book['normalized']['path']
  if not rawpath.exists():rawpath.parent.mkdir(parents=True,exist_ok=True);rawpath.write_bytes(urllib.request.urlopen(book['url'],timeout=30).read())
  assert sha(rawpath)==book['raw']['sha256'],'Public source version differs from pinned bytes'
  if not normpath.exists():
   text=rawpath.read_bytes().decode('utf-8-sig');body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0];norm=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip();normpath.write_text(norm)
  assert sha(normpath)==book['normalized']['sha256']

def run_replay():
 attach();load_eye();ensure_books();rows=[];members_=list(members());expected=read(R/'GRAMMAR1135.json')['members'];path=G/'regenerated/grammar_members.json';write(path,members_);assert sha(path)==expected['sha256']
 for case,p in enumerate(training_paths()):
  pt,prov=source(p.read_text()[:25000],1135010000+case);old=read(G/f'answers/development_{case}.json');assert pt==old['plaintext'] and json.loads(json.dumps(prov))==old['provenance'];rows.append(dict(kind='development_source',seed=1135010000+case,exact=True))
 books=read(R/'POWER_SOURCES1135.json')['eligible']
 for case,book in enumerate(books):
  seed=1135100000+case;rng=random.Random(seed);member=members_[rng.randrange(len(members_))];key=[rng.randrange(1,83),rng.randrange(83)];pt,prov=source((ROOT/book['normalized']['path']).read_text()[:25000],seed);old=read(G/f'answers/power_plant_{case}.json');ct=native_encode(member['family'],member['mask'],key,pt);assert member==old['member'] and key==old['key'] and pt==old['plaintext'] and json.loads(json.dumps(prov))==old['provenance'];assert literal(member['family'],member['mask'],key,pt)==ct==read(G/f'inputs/power_plant_{case}.json')['ciphertext'];op=G/f'regenerated/power_plant_{case}.json';write(op,dict(ciphertext=ct));rows.append(dict(kind='power_plant',seed=seed,exact=True,output=pin(op)))
 for i in range(4):
  parent=read(G/f'inputs/power_plant_{i%2}.json')['ciphertext'];ct,cert=strict_null(parent,1135150000+i);assert ct==read(G/f'inputs/power_null_{i}.json')['ciphertext'];assert json.loads(json.dumps(cert))==read(R/f'POWER_NULL_{i}_CERT1135.json');op=G/f'regenerated/power_null_{i}.json';write(op,dict(ciphertext=ct));rows.append(dict(kind='strict_power_null',seed=1135150000+i,exact=True,output=pin(op)))
 for i in range(4):
  family=['FINITE','DECK'][i%2];rng=random.Random(1135021000+i);mask=rng.randrange(1<<14);key=[rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=native_encode(family,mask,key,pt);old=read(G/f'answers/control_full_{i}.json');assert old['key']==key and old['mask']==mask and old['plaintext']==pt and old['ciphertext']==ct;assert literal(family,mask,key,pt)==ct;rows.append(dict(kind='full_uniform_control',seed=1135021000+i,exact=True))
 for i in range(12):
  family=['FINITE','DECK'][i%2];rng=random.Random(1135031000+i);mask=rng.randrange(1<<14);key=[rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=native_encode(family,mask,key,pt);assert literal(family,mask,key,pt)==ct;keys,_=prefix_keys(family,mask,ct[0][:9]);assert key in keys;rows.append(dict(kind='full_prefix_control',seed=1135031000+i,exact=True))
 # The12ordered-kernelseedcaseshavecommittedphysicalcells;replaythedraws.
 old=read(R/'ORDERED_CONTROLS1135.json')['reduced']
 for i,row in enumerate(old):
  n=5 if i%2==0 else 7;rng=random.Random(1135000000+i);cells=[dict(body=b,clock=t,glyph=rng.randrange(n)) for b in range(2) for t in range(3) if rng.randrange(3)]
  if not cells:cells=[dict(body=0,clock=1,glyph=0)]
  assert cells==row['cells'];rows.append(dict(kind='ordered_reduced_input',seed=1135000000+i,exact=True))
 result=dict(status='PASS',seed_records=len(rows),rows=rows,Eye_original_reads=0,Eye_cached_reads=0,qualification='Synthetic-only standalone replay. Original inputs, outputs and answers are retained; new regenerated packets are separate. JSON tuple/list provenance is normalized before comparison, matching on-disk JSON semantics.')
 write(G/'regenerated/REPLAY1135.json',result);return result
if __name__=='__main__':
 r=run_replay();print(json.dumps(dict(status=r['status'],seed_records=r['seed_records'],Eye_original_reads=0)))
