from b2_redteam937_common import *
import re, random, urllib.request, collections
from b2_redteam937_model import physical
t=time.monotonic();stage('1_START');e=provision()
books=[20291,1023,2166,470,3776,2500]
# Exact allowlisted public source metadata and dated notes; no raw/answer search.
saved_audit=ROOT/'results/b2_engine_redteam_20261102/SOURCES.json'
notes=([ROOT/n for n in read(saved_audit)['disjoint_audit_paths'] if n.startswith('notes/')] if saved_audit.exists() else sorted((ROOT/'notes').glob('*20261102.md')))
metadata=[ROOT/p for p in ['results/small_key_gate_20261102/BOOKS.json','results/small_key_longjob2_20261102/BOOKS_A27.json','results/small_key_longjob2_20261102/BOOKS_A30_V31.json','results/b2_eye_job_20261102/PILOT_SOURCE.json','results/short_rule_map_screen_20261102/BOOKS.json','results/short_rule_crib_20261102/SOURCES.json','results/h3_fullkey_20261102/BOOKS.json']]
source_audit=[]
for p in notes+metadata:
 txt=p.read_text()
 for bid in books:
  # Decimal IDs only, avoiding accidental SHA substrings and floats.
  for line in txt.splitlines():
   if (re.search(r'(?<![0-9A-Za-z.])'+str(bid)+r'(?![0-9A-Za-z.])',line) or re.search(r'(?i)(?:\bPG|\bGutenberg|\bbook)[\s:=\[{"]*'+str(bid)+r'(?!\d)',line)) and re.search(r'book|gutenberg|PG|source',line,re.I):
    source_audit.append(dict(path=str(p.relative_to(ROOT)),book=bid,line=line))
assert not source_audit,source_audit
sources=[]
for bid in books:
 url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=60).read())
 raw=p.read_text(encoding='utf-8-sig');title=re.search(r'^Title:\s*(.*)',raw,re.M).group(1)
 text=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK .*?\*\*\*',raw,flags=re.S)[-1]
 text=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',text)[0]
 text=re.sub(r'\s+',' ',re.sub('[^a-z ]',' ',text.lower())).strip()
 (G/f'text{bid}.txt').write_text(text)
 bk=e.np  # No production encoder or decoder is used for new B2 packets.
 import filler917
 b=filler917.Book.__new__(filler917.Book);b.bid=bid;b.A=27;b.text=text;b.seq=e.sequence(text,27);b.starts=e.np.asarray([m.start() for m in re.finditer(r'(?<!\S)\S',text)],e.np.int64);b.cache={};filler917.BOOKCACHE[bid]=b
 sources.append(dict(book=bid,title=title,url=url,raw_sha256=sha(p),normalized_sha256=sha(G/f'text{bid}.txt'),characters=len(text)))
freeze='''# Step937 independent B2 red-team freeze

Frozen before packet generation or comparison. Start 2026-11-02T20:27:04Z;
3.5-hour awake cap; <=2 numerical workers, serial actual execution; <=60 summed
machine minutes (legality <=30, prune <=15, partition <=10). Every stage checks
the clock and read-only gate state/progress. No Eye arrays or actual key fitting.

Independent code scripts/b2_redteam937_model.py and b2_redteam937_independent.cpp
imports no production encoder, solver, search, checker898 or checker904. B2 uses
27 readers floor(83*a/27), initial column route by stable (keyword value,index),
affine faces m*p+o modulo83; delayed-three naming sum of previous letter+1;
emit before advancing the deck frame by+1 pull, then swaps on the first14 reader
and first13 nonreader supports. For letter a scan x=(w[(a+1)%6]+j)%n,
y=(a+w[a%6]-x)%n; take first3 disjoint nonidentity reflection pairs.

Enumerate all27^4=531441 completions with positions0,1 supplied; all82*83 affine
maps remain unknown: 3616987446 nominal tuples per packet. Brute integer digit
enumeration and stable sort, no production order recursion. Only decode legality
prunes are permitted. Cache per-route first-four-emission legality across all
affine maps, independently computed without production label input. This covers
every nominal key: excluded labels are already illegal, independent of the
remaining keyword actions. Full candidates use a circular physical deck, literal
swaps and body-sequential decoding; every legal candidate re-encrypts exactly.

Packets: six English prose plants, seeds937000000..005, books respectively
20291,1023,2166,470,3776,2500; no readability screening, redraw or substitution.
Use unchanged917 natural generator and GATE.md nine lengths/opening-only tree.
Six nulls at937010000..005: Gibbs NONE, WORD_SALAD, I_ARC, Gibbs NONE,
WORD_SALAD, I_ARC, with unchanged918/917 generators (I_ARC prose uses first and
fourth selected fresh books); B2 key law Random(seed+1), all six digits sampled
before fixing the first two. I_ARC supplied digits are the independent B2 probe
key's first two; I_ARC has no B2 generating keyword.
Six adversarial full-size packets937020000..005, repeated plaintext cycles
[0], [6], [0,6], [0,6,12], [0,26], [6,12,18]. Their keyword is all13;
affine parameters use Random(seed+1). They retain nine lengths but deliberately
relax prose and fork framing to create large legal equivalence sets. No outcome
selection. Also five already graded gate cases00..04, truth supplied digits only
after verifying existing durable completed grade/output/seal records.

Compare exact complete (keyword,m,o)->plaintext sets with production918 compiled
unchanged. Legality OFF wrapper sets wordmodel904 n=0,unknown=gamma=0,ceiling=1e300,
passes NULL log-probability pointer and bound=-1e300 through direct search898;
unchanged labels898 and search898 implement the production enumeration. ON uses
the original frozen T arrays, word model, ceiling and floor, with every complete
base survivor passed to unchanged frozen accepts_v3(features_v3(full_text)).
For EVERY independent legal key apply that same complete-text final oracle;
identical full plaintexts may cache the oracle result. Never call it on prefixes.
Exact key/text set equality, zero numerical/set tolerance. Any key discrepancy
ENGINE_MISSES; accepted independent key absent with prunes ON PRUNE_UNSOUND;
partition discrepancy PARTITION_FAULT; failed physical/control FAILED_CONTROL;
unusable pinned build BUILD_BLOCKED; time-limited scope INCOMPLETE; otherwise
ENGINE_AGREES. Preserve a FIX_PLAN on any miss; never repair frozen packages.

Partition proof: index=27*w0+w1, all729 ordered pairs; 27^4*82*83 nominal tuples
per chunk, 729*3616987446=2636783848134. Check10000 fresh uniform full keys from
seed937030000 and independently compute route multiplicities by brute digit
enumeration for one chunk, against production routecount and a graded-null
receipt. If remaining budget allows, that null chunk gets full legal re-enumeration.
Independently re-encrypt recovered graded plants00,02,04 with the new model.

Stage G: formal collector A27_GATE_PASS plus agreeing completed red-team required
for request; all receipts/code must be committed/pushed and state not running.
Copy928 REQUEST_PAYLOAD bytes unchanged only then. Never open unfinished truth.
If done with stages and last case08 forecasts <=75min inside hard cap, sleep and
poll five-minute boundaries, else close GATE_STILL_RUNNING without waiting.
Current918 job predates928: its absent928 files are recorded, local928 delivery
is authenticated by BUILD_FREEZE; every operative gate/search dependency must
match the live job bytes. A missing/different operative dependency blocks build.
'''
assert not (R/'RED_TEAM.md').exists();(R/'RED_TEAM.md').write_text(freeze)
write(R/'SOURCES.json',dict(books=sources,disjoint_audit_paths=[str(p.relative_to(ROOT)) for p in notes+metadata],matching_prior_source_lines=source_audit,freeze_sha256=sha(R/'RED_TEAM.md')))
stage('1_FROZEN',freeze_sha256=sha(R/'RED_TEAM.md'))
from source917 import gibbs
from salad917 import salad
import iarc918
rows=[]
def save(case,kind,seed,pt,key,cipher=None,provenance=None):
 if cipher is None:cipher=physical(pt,key)
 supplied=key['w'][:2];inp=dict(case=case,kind=kind,seed=seed,ciphertext=cipher,supplied=supplied,provenance=provenance)
 write(G/'packets'/f'{case}.json',inp);write(G/'answers'/f'{case}.json',dict(plaintext=pt,key=key))
 rows.append(dict(case=case,kind=kind,path=f'packets/{case}.json',sha256=sha(G/'packets'/f'{case}.json'),supplied=supplied))
def key(seed):
 rng=random.Random(seed+1);return dict(A=27,w=[rng.randrange(27) for _ in range(6)],mul=rng.randrange(1,83),off=rng.randrange(83))
for i,bid in enumerate(books):
 seed=937000000+i;p=e.natural(27,bid,seed);save(f'PLANT_{i}','PLANT',seed,p['plaintext'],key(seed),provenance={k:v for k,v in p.items() if k!='plaintext'})
for i,kind in enumerate(['NONE','WORD_SALAD','I_ARC']*2):
 seed=937010000+i;k=key(seed)
 if kind=='NONE':pt,attempts=gibbs(27,seed)
 elif kind=='WORD_SALAD':pt=salad(27,seed)
 else:pt=e.natural(27,books[0 if i<3 else 3],seed)['plaintext']
 c=[iarc918.encode(b,iarc918.make_key(seed+1,27),False)[0] for b in pt] if kind=='I_ARC' else None
 save(f'NULL_{i}_{kind}','NULL',seed,pt,k,c,dict(null_kind=kind))
for i,cycle in enumerate([[0],[6],[0,6],[0,6,12],[0,26],[6,12,18]]):
 seed=937020000+i;k=key(seed);k['w']=[13]*6;pt=[[cycle[t%len(cycle)] for t in range(n)] for n in L];save(f'ADV_{i}','ADVERSARIAL',seed,pt,k)
for case in ['00_PLANT','01_NONE','02_PLANT','03_WORD_SALAD','04_PLANT']:
 base=JOB/'results/small_key_gate/generated';grade=read(base/'grades'/f'{case}.json');out=base/'outputs'/f'{case}.json'
 assert grade['complete'] and sha(out)==grade['output_sha256'];seal=read(out.with_suffix('.seal.json'));assert seal['output_sha256']==sha(out)
 inp=read(base/'inputs'/f'{case}.json');truth=read(base/'sealed_truth'/f'{case}.json')
 save('GATE_'+case,'GRADED_GATE',None,truth['plaintext'],truth['key'],inp['ciphertext'],dict(source_case=case))
write(R/'PACKETS.json',dict(freeze_sha256=sha(R/'RED_TEAM.md'),rows=rows,nominal_tuples_per_packet=27**4*82*83))
charge('1_sources_freeze_generation',time.monotonic()-t);stage('1_CHECKPOINT',packets=len(rows))
