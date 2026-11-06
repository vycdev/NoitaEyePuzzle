"""Regenerate synthetic1133 inputs in a NEW ignored directory, never Eye data.

python scripts/em1133_regenerate.py --verify-current
Optional --admission-tables rebuilds the eighteen certified relation envelopes.
No original receipt/output is overwritten and no Eye census is rerun.
"""
import argparse
from em1133_common import *
ap=argparse.ArgumentParser();ap.add_argument('--verify-current',action='store_true');ap.add_argument('--admission-tables',action='store_true');ap.add_argument('--historical-witnesses',action='store_true');args=ap.parse_args()
REF_R=R;REF_G=G;DEST=G/'regenerated'
import em1133_common as common
common.G=DEST;common.R=DEST/'receipts'
for p in [DEST,DEST/'books',DEST/'answers',DEST/'inputs',DEST/'outputs',DEST/'receipts']:p.mkdir(parents=True,exist_ok=True)
from em1133_natural import *
import em1133_language as language

def book_copy(meta):
 old=ROOT/meta['normalized']['path'];new=DEST/'books'/old.name
 if old.exists():
  assert sha(old)==meta['normalized']['sha256'];new.write_bytes(old.read_bytes())
 else:
  fresh=fetch_book(meta['book']);new=ROOT/fresh['normalized']['path'];assert sha(new)==meta['normalized']['sha256']
 return new

def main():
 records=[]
 for i in range(6):
  m=['EDGE_ROTORS','WORD_ERASE','SINGLETON_WORD'][i%3];seed=1133002000+i;rng=random.Random(seed);key=[i%4,1+rng.randrange(82),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];obj=dict(seed=seed,model=m,key=key,plaintext=pt,ciphertext=literal2(m,key,pt));write(DEST/f'answers/core_plant_{i}.json',obj)
  if args.verify_current:assert obj==read(REF_G/f'answers/core_plant_{i}.json')
  records.append(dict(kind='core_plant',seed=seed))
 natbooks=read(REF_R/'NATURAL_SOURCES1133.json')['books'];corpora=[book_copy(b).read_text()[:25000] for b in natbooks]
 for row in read(REF_R/'NATURAL1133.json')['rows']:
  pt,prov=projected_construct(row['k'],1133100000+row['case'],corpora[row['case']]);assert prov['status']==row['status']
  if pt is not None:
   old=read(ROOT/row['witness']['path']) if args.verify_current else None;key=[row['k'],1,0];cy=literal2('EDGE_ROTORS',key,pt)
   if old:assert old['plaintext']==pt and old['ciphertext']==cy
   write(DEST/f'answers/natural_{row["case"]}_{row["k"]}.json',dict(key=key,plaintext=pt,ciphertext=cy,provenance=prov))
  records.append(dict(kind='natural_join',case=row['case'],k=row['k'],status=prov['status']))
 pbooks=read(REF_R/'PILOT_SOURCES1133.json')['books'];parents=[]
 for case,b in enumerate(pbooks):
  corpus=book_copy(b).read_text()[:25000];seed=1133200000+case;rng=random.Random(seed);key=[3,rng.randrange(1,83),rng.randrange(83)];pt=None
  for j in range(32):
   pt,prov=projected_construct(3,seed+10000*j,corpus,30)
   if pt is not None:break
  assert pt is not None;ct=literal2('EDGE_ROTORS',key,pt);parents.append(ct);write(DEST/f'inputs/pilot_{case}.json',dict(ciphertext=ct));write(DEST/f'answers/pilot_{case}.json',dict(seed=seed,book=b['book'],key=key,plaintext=pt,provenance=prov))
  if args.verify_current:assert ct==read(REF_G/f'inputs/pilot_{case}.json')['ciphertext'] and pt==read(REF_G/f'answers/pilot_{case}.json')['plaintext']
  records.append(dict(kind='pilot_plant',seed=seed,base_attempts=j+1))
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(DEST/'independent.dylib')],check=True)
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},language.__dict__)
 for i in range(4):
  null,cert=language.strict_null(parents[i%2],1133250000+i);write(DEST/f'inputs/pilot_null_{i}.json',dict(ciphertext=null));write(DEST/f'pilot_null_{i}_cert.json',cert)
  if args.verify_current:assert null==read(REF_G/f'inputs/pilot_null_{i}.json')['ciphertext'];assert json.loads(json.dumps(cert))==read(REF_R/f'PILOT_NULL_{i}_CERT1133.json')
  records.append(dict(kind='pilot_null',seed=1133250000+i))
 if args.historical_witnesses:
  corpora=[]
  for i,b in enumerate(read(ROOT/'results/marathon94_1131_20261106/DEVELOPMENT_SOURCES1131.json')['books']):
   choices=[Path(b['source']['path']),REF_G/f'books/TRAIN{[11,84][i]}.txt'];p=next((p for p in choices if p.exists() and sha(p)==b['source']['sha256']),None)
   if p is None:
    fresh=fetch_book([11,84][i]);p=ROOT/fresh['normalized']['path'];assert sha(p)==b['source']['sha256'],'Pinned public historical training normalization differs; do not substitute silently.'
   corpora.append(p.read_text().strip()[:25000])
  from em1133_source import mask_construct
  for row in read(ROOT/'results/marathon94_1131_20261106/PROPOSALS1131.json')['rows']:
   for c in row['cases']:
    if c.get('mask')!='WITNESS':continue
    k=c['key'][0];pt,prov,cy=mask_construct(row['id'],k,c['seed'],corpora[c['case']]);assert pt is not None and literal2(row['id'],[k,1,0],pt)==cy;write(DEST/f'answers/historical_{row["id"]}_{c["case"]}.json',dict(model=row['id'],key=[k,1,0],plaintext=pt,ciphertext=cy))
    if args.verify_current:old=read(ROOT/c['artifact']['path']);assert pt==old['plaintext'] and cy==old['ciphertext']
    records.append(dict(kind='historical_synthetic_witness',seed=c['seed'],model=row['id']))
 if args.admission_tables:
  from em1133_refine import tight
  facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts']
  for m in ALL:
   maps=[tight(m,k) for k in range(4)];result=screen(maps,facts);write(DEST/f'{m}_screen.json',result);write(DEST/f'{m}_relations.json',{str(k):{str(ctx):np.flatnonzero(mat).tolist() for ctx,mat in mm.items()} for k,mm in enumerate(maps)})
   records.append(dict(kind='upper_admission_table',model=m,survivors=result['survivors']))
 write(DEST/'REGENERATION.json',dict(status='PASS',records=records,Eye_reads=0,Eye_calls=0,verify_current=args.verify_current))
 print(json.dumps(dict(status='PASS',records=len(records),Eye_reads=0,Eye_calls=0)))
if __name__=='__main__':main()
