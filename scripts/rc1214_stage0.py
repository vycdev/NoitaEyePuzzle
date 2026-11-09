"""Pin historical frozen puzzle inputs, reserve fresh prose, and update lane1 ledger."""
from rc1214_common import *
import urllib.request

def active(x):
 if isinstance(x,dict):
  if 'book'in x and isinstance(x['book'],(str,int)):yield str(x['book'])
  for k,v in x.items():
   if k.startswith(('excluded','used','metadata','reservation','audit','invalid','prior','historical')):continue
   if k=='books'and isinstance(v,list):
    for a in v:
     if isinstance(a,(str,int)):yield str(a)
   yield from active(v)
 elif isinstance(x,list):
  for v in x:yield from active(v)

def stage0():
 clock('stage0_before');disk('stage0')
 f=read(ROOT/'results/skelr3_1208_20261108/DECODER_FREEZE1208.json');pins=[]
 for x in f['pins']:
  assert pin(ROOT/x['path'])==x,('PIN_CHANGED',x['path']);pins.append(x)
 for p in ['results/skelr3_1208_20261108/DECODER_FREEZE1208.json','results/skelr3_1208_20261108/GATE_FREEZE1208.json','results/carrygate_1212_20261108/FREEZE1212.json']:
  pins.append(pin(ROOT/p))
 ep=pathlib.Path(f['Eye']['packet_source']);eye=pin(ep);assert eye['sha256']==f['Eye']['expected_sha256']
 write(R/'PINS1214.json',dict(status='PASS',pins=pins,Eye_packet=eye,Eye_hash_only=True,Eye_hash_authorization='Explicit Stage0 PINS1214 request; no parse or fit',start=START.isoformat(),deadline=DEADLINE.isoformat(),workers=2))
 paths=subprocess.check_output(['git','ls-tree','-r','--name-only','origin/main',
  'results/marathon106_1204_20261108/','results/skelr_1205_20261108/',
  'results/basepre_1206_20261108/','results/skelr2_1207_20261108/',
  'results/skelr3_1208_20261108/','results/pfxsplit_1209_20261108/',
  'results/m1red_1210_20261108/','results/marathon107_1211_20261108/',
  'results/carrygate_1212_20261108/','results/chartsplit_1213_20261109/']).decode().splitlines()
 paths=[p for p in paths if re.search(r'/(?:RESERVATIONS|SOURCES|GATE_SOURCES|PILOT_FREEZE|FREEZE_JOB|TAIL_PLAN|DECODER_FREEZE).*12(?:04|05|06|07|08|09|10|11|12|13).*json$',p)]
 used=set();audit=[]
 for p in paths:
  raw=subprocess.check_output(['git','show','origin/main:'+p]);bb=sorted(set(active(json.loads(raw))));used.update(bb);audit.append(dict(path=p,sha256=hashlib.sha256(raw).hexdigest(),active_books=bb))
 # Fresh exact identifiers are selected before any plant; language verified in fetched public headers.
 candidates=dict(EN=[76,120,345,1661,2600,2701],FI=[52992,52305,43236,52471,56031,53772,54138,54387,54520,54701])
 chosen=[];attempts=[]
 for lang in ('EN','FI'):
  for bid in candidates[lang]:
   if str(bid)in used:continue
   p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
   try:
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
    raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
    header=raw[:a.start()];language=re.search(r'^Language:\s*(.+)',header,re.M)[1];assert ('English'if lang=='EN'else'Finnish')in language,language
    body=G/f'books/PG{bid}.body.txt';body.write_text(raw[a.end():z.start()]);assert body.stat().st_size>20000
    chosen.append(dict(book=bid,language=lang,role='plant',title=re.search(r'^Title:\s*(.+)',header,re.M)[1],url=url,body=pin(body),raw=pin(p)))
    if sum(x['language']==lang for x in chosen)==2:break
   except Exception as e:attempts.append(dict(book=bid,reason=str(e)))
  assert sum(x['language']==lang for x in chosen)==2,('Need fresh public books',lang,attempts)
 write(R/'RESERVATIONS1214.json',dict(name='RESERVATIONS1214',books=chosen,seed_range=[1214000000,1214999999],metadata=audit,fetch_attempts=attempts,against='Active books in exact committed1204–1213 metadata, not globally unseen books',source_law=pin(ROOT/'scripts/rg1199_sources.py')))
 write(R/'SOURCES1214.json',dict(books=chosen));ledger();clock('stage0_complete');checkpoint('stage0 pins reservations and ledger map')

def ledger():
 p=ROOT/'notes/IDEAS.md';body=p.read_bytes();fold=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes()
  if raw not in body:body+=b'\n\n'+raw
  assert raw in body;fold.append(pin(q)|dict(byte_for_byte=True));q.unlink()
 p.write_bytes(body);write(R/'LEDGER_FOLD1214.json',dict(utc=utc(),rows=fold,byte_for_byte=True))
 data=read(ROOT/'data/research-map.json')
 caveat='Scoped to the exact stated host; parents UNSAT too, little Eye-specific contrast. Necessary-filter survival is not a full legal plaintext witness. No broad cipher-family exclusion or independent SIGNAL.'
 specs=[('rootcore-1211','property','inconclusive','CORE1211 on AF engine P','A27 AF site/rank/chart/offset host with frozen suffix detents; necessary root filter.','Dropping post49 chart/phase or suffix detent constancy allows Eye and8/8 parents; dropping first49 still rejects all.','notes/MARATHON107_20261108.md'),('suffix-exclusion-1211','test','excluded','Frozen suffix host exclusion1211','Every prefix frozen by49 under the pinned A27 AF/chart/linear-suffix-phase/seven-detent interface.','All6,533,760 AF tuples reject Eye and8/8 parents using suffix alone.','results/marathon107_1211_20261108/SUFFIX_EXCLUSION1211.json')]
 for v in ('QUADRATIC_STAIR','GRAY_FOLD'):
  specs.append(('marathon107-1211-'+v.lower().replace('_','-'),'test','excluded',v+' on AF engine P',v+' exact frozen A27 AF host, R decoder and inherited deterministic prefix clock.','Fresh gatePASS4/4; Eye and4/4 parents UNSAT; the four original contrasts are also UNSAT and were not design-legal positives.','notes/MARATHON107_20261108.md'))
 specs.append(('carrygate-1212','test','excluded','CARRY S2 owner gate and Eye1212','Exact frozen A27 CARRY host with S2 literal-copy equalities, 1800s fresh gate and one3600s R Eye call.','GatePASS4/4 exact1027,125–604s; all4 nullsUNSAT. EyeUNSAT238s and4/4 parentsUNSAT at root,zero branches,6,533,760 outer tuples.','notes/CARRYGATE_20261108.md'))
 for id,kind,status,title,rule,obs,evidence in specs:
  node=dict(id=id,parent='stateful',kind=kind,status=status,title=title,rule=rule,observed=obs,limits=caveat,next='Use independently gated host replacements with known legal positive contrasts.',description=title+'; historical receipt incorporation only.',entryCondition='Read-only committed result metadata; no new Eye call.',revisitWhen='A legal key contradicts the exact host verdict or a distinctly changed host passes its own gate.',evidence=[dict(path=evidence,label='Exact report or proof receipt')]);data['nodes']=[n for n in data['nodes']if n['id']!=id]+[node]
 write(ROOT/'data/research-map.json',data)
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
 subprocess.run(['git','add','-A','--','notes/IDEAS.md','notes/pending','data/research-map.json','research-map.html'],check=True)
if __name__=='__main__':stage0()
