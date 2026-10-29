"""Pin only completed definition dependencies; extract key factories, never old engines."""
import pathlib,json,hashlib,re
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=pathlib.Path(__file__).resolve().parent

def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return (ROOT/p).read_text()
def between(p,start,end):
 s=read(p);return s[s.index(start):s.index(end,s.index(start))]
def main():
 pins=json.loads((OUT/'DEPENDENCIES.json').read_text())['definition_closure']
 for p in json.loads((OUT/'SCOPE.json').read_text())['initial_allowlist']:
  b=(ROOT/p).read_bytes();pins[p]={'bytes':len(b),'sha256':sha(b)}
 for p in ['results/lf4_independent_replication_20261029/factory.cjs','results/lf4_independent_replication_20261029/INPUTS.json','results/lf4_independent_replication_20261029/PROTOCOL.json','results/marathon18_late_resync_20261029/source.cjs','results/fingerprint_catalogue_20261029/PROTOCOL.json']:
  b=(ROOT/p).read_bytes();pins[p]={'bytes':len(b),'sha256':sha(b)}
 cat=json.loads((OUT/'BOOK_CATALOGUE_PIN.json').read_text())['books'];books=[cat[0],cat[3]]
 spec={'books':books,'normalization':'Strip Gutenberg START/END wrappers; uppercase; replace maximal non A-Z (EN) / non A-Z ÄÖÅ (FI) runs with one space; trim. Same JS normalize definition as inherited source.','alphabet':{'en':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ','fi':'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '},'selector':'Ascending IDs from namespace, select first half with trial%9<3 for EN and first half otherwise FI; interleave EN,FI.','pilot_namespace':343010000,'pilot_keys':4,'main_namespace':343100000,'main_keys':32,'fixture_namespace':343000000,'key_law':'TC109.makeKey({m:16,level:3,c:.015673386,trial},A), then 271 encoders.key(RA12,base,trial); RA12 TC8 actions and inherited base deck/read arrays. Only these factory definitions reused.','source_law':'For each fixed length pair (0,0),(3,8),(8,3),(32,32), independent uniform corpus start offsets for left prefix, right prefix and common 96-token suffix, keyed by SHA256 namespace343 natural-source tags; no conditioning or resampling.','guard_off':'Allowed adjacent equal faces, reported.','independence':'Physical machines, covariance and visited counters newly implemented. Shared inherited factory definitions limit independence.'}
 (OUT/'DESIGN.json').write_text(json.dumps(spec,indent=2)+'\n') # allowlist fixed before reading books
 for b in books:
  raw=(ROOT/b['path']).read_bytes();assert len(raw)==b['bytes'] and sha(raw)==b['sha256'];pins[b['path']]={'bytes':len(raw),'sha256':sha(raw)}
 (OUT/'INPUTS.json').write_text(json.dumps(pins,indent=2)+'\n')
 code="'use strict';\n// Definition-only excerpts from pinned completed factories. No inherited engine/counter/source invoked.\nconst crypto=require('crypto');\nconst assert=(x,s='assert')=>{if(!x)throw Error(s);}; const eq=(a,b)=>assert(JSON.stringify(a)===JSON.stringify(b));\n"
 code+=between('scripts/anomaly_scan_20261025.cjs','function rng(seed)','function legacyRng')
 code+=between('scripts/family_discrimination_20261027.cjs','function cyclebase','function encode').replace('function key(f,','function familyKey(f,')
 code+="\nconst R={A:{rng},ids,shuffle,sample,assert,eq,key:()=>{throw Error('unneeded key branch')}}; const F={key:familyKey};\n"
 code+=between('scripts/mixing_dial_flatness_20261029.cjs','function makeKey(m,','function repeatMask').replace('function makeKey(m,','function dialKey(m,')
 code+="\nconst K={makeKey:dialKey};\n"
 code+=between('results/marathon18_late_resync_20261029/tc109.cjs','function rand(','function codec(').replace('function shuffle(a,r)', 'function tcShuffle(a,r)').replace('shuffle(', 'tcShuffle(').replace('function tcShuffle(', 'function tcShuffle(')
 # Above lexical rename changes only TC block; its rand refers to R.A.rng.
 code+=between('results/marathon18_late_resync_20261029/encoders.cjs','function rng(...tags)','function engine(').replace('function rng(...tags)','function chartRng(...tags)').replace('function shuffle(xs,r)','function chartShuffle(xs,r)').replace("rng('core8'","chartRng('core8'").replace("rng('affine'","chartRng('affine'").replace('function key(id,','function chartKey(id,')
 code+="\nfunction key8(trial,A){return chartKey('RA12',makeKey({m:16,level:3,c:.015673386,trial},A),trial);}\nmodule.exports={key8,rng};\n"
 # dial factory's unused full/cycle3 branches deliberately remain unreachable.
 (OUT/'factories.cjs').write_text(code)
 print('Pinned',len(pins),'inputs; two books; definition-only factories ready')
if __name__=='__main__':main()
