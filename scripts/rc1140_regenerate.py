"""Standalone synthetic regenerator: no Eye reader and no historical answer inputs."""
from rc1140_power import *
import argparse

def main(download_missing=False):
 clock('stage4_synthetic_regeneration_before');prepare_detector();outdir=G/'regenerated';outdir.mkdir(exist_ok=True);sources=read(R/'SOURCES1140.json')['books'];texts=[];records=[]
 for b in sources:
  path=ROOT/b['normalized']['path']
  if path.exists():assert pin(path)==b['normalized'];corpus=path.read_text()
  else:
   assert download_missing,'Run with --download-missing to fetch the exact pinned public book'
   raw=urllib.request.urlopen(b['url'],timeout=30).read();assert hashlib.sha256(raw).hexdigest()==b['raw']['sha256'];text=raw.decode('utf-8-sig');body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0];corpus=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip();assert hashlib.sha256(corpus.encode()).hexdigest()==b['normalized']['sha256']
  texts.append(corpus)
 parents=[]
 for i in range(2):
  seed=1140100000+i;rng=random.Random(seed);corpus=texts[i];pt=[list(map(ABC.index,corpus[(p:=rng.randrange(len(corpus)-l)):p+l])) for l in L];key=[rng.randrange(1,83),rng.randrange(83)];family=['FINITE','DECK'][i];mask=[0,16383][i];ct=literal35(family,mask,key,pt);p=outdir/f'wrong_parent_{i}.json';write(p,dict(seed=seed,book=sources[i]['book'],family=family,mask=mask,key=key,plaintext=pt,ciphertext=ct));records.append(pin(p))
 for i,d in enumerate(read(R/'POWER_PROTOCOL1140.json')['members']):
  rng=random.Random(d['seed']);rng.randrange(6664);key=[rng.randrange(1,83),rng.randrange(83)];pt,prov=source(texts[i+2][:25000],d['seed']);assert pt is not None;ct=literal35(d['family'],d['mask'],key,pt);p=outdir/f'power_plant_{i}.json';write(p,dict(seed=d['seed'],member=d,key=key,plaintext=pt,ciphertext=ct,provenance=prov));records.append(pin(p));parents.append(ct)
 for i in range(4):
  seed=1140150000+i;ct,cert=strict_null(parents[i%2],seed);p=outdir/f'power_null_{i}.json';write(p,dict(seed=seed,ciphertext=ct,certificate=cert));records.append(pin(p))
 ns=dict(NEW);defs(M95/'scripts/m95_1137_literal.py',{'literal'},ns)
 for j,model in enumerate(NEW_MODELS):
  seed=1140320000+j;rng=random.Random(seed);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=ns['literal'](model,key,pt);p=outdir/f'context_{model}.json';write(p,dict(seed=seed,model=model,key=key,plaintext=pt,ciphertext=ct));records.append(pin(p))
 write(outdir/'manifest.json',dict(records=records,original_Eye_imports=0));write(R/'REGENERATION1140.json',dict(status='PASS',synthetic_records=len(records),manifest=pin(outdir/'manifest.json'),public_books=[b['book'] for b in sources],original_Eye_imports=0,reads_old_answers=False,command='/Users/vycdev/eyeloop/venv/bin/python -B scripts/rc1140_regenerate.py --download-missing',dependencies='Python3.12,NumPy,clang++;pure source definitions from pinned1135/1137public rules. OptionalHTTPSpublicGutenberg fetches are content-hash checked. No package install.',scope='Rebuilds bothwrong-designparents,bothexactpowerplants,four strictsyntheticnulls,andall24full-sizecontextcontrols from frozen seeds and publicbooks. HistoricalEyeandadmission caches remain separately pinned prerequisites for production/replay; no source substitutes or new originalEyeimport.'))
 clock('stage4_synthetic_regeneration_complete',records=len(records))
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--download-missing',action='store_true');main(parser.parse_args().download_missing)
