"""Literal opening forms and histogram-matched segment-shuffle decoys.

Six reasoning perspectives of one executor. No solver, Eye packet or fitted
cipher parameters enter construction. Structural checks use the complete
published C12 tree and the published cell4 E1/W2 unequal-glyph certificate.
Unknown numeric same-cell relations remain for the post-freeze sound filter.
"""
from m104_1193_common import *
import unicodedata
PERSONAS=[
 dict(id='GLOSS',persona='monastery marginal-gloss editor',angle='A tutorial explains how to read its own signs.',A='the {x} reads the hidden word',B='this word {y} the reader',C='this noted {z} is a clue',D='this text {w} the rule',E='this note {z} the order',words='reader writer novice master keeper scribe margin symbol letter secret answer riddle cipher lesson puzzle mirror circle line page verse word voice sign book mark'.split()),
 dict(id='FERRY',persona='underworld ferry guide',angle='A dead traveller receives a warning at a threshold.',A='the {x} waits below the gate',B='this door {y} the traveller',C='this signal {z} the dead',D='this path {w} the road',E='this sign {z} the gate',words='shade ghost spirit keeper ferryman river cavern pilgrim wanderer shadow lantern vessel crossing border silence sleeper stranger torch hollow silver ash dream soul water stone'.split()),
 dict(id='ASSAY',persona='crucible assay apprentice',angle='A recipe names a substance and an ordered operation.',A='the {x} enters the vessel',B='this dose {y} the metal',C='this sealed {z} is ready',D='this cup {w} holds salt',E='this seal {z} the vessel',words='copper silver sulphur mercury iron gold lead tin salt water powder vapour flame glass earth spirit oil ash ore crystal stone sand dust acid mixture furnace'.split()),
 dict(id='TABLE',persona='tide-table compositor',angle='Rows and numbered marks describe a repeated schedule.',A='the {x} row gives the tide',B='this line {y} the number',C='this marked {z} is first',D='this row {w} the table',E='this mark {z} the order',words='first second third fourth fifth sixth seventh eighth ninth tenth north south east west upper lower morning evening winter summer rising falling outer inner next last'.split()),
 dict(id='LETTER',persona='Finnish parish message carrier',angle='A short Finnish question and reply name what is known.',A='tuli {x} talon luo',B='tunne {y} ja muista sana',C='tunnetaanko {z} viela',D='tunneli {w} vie alas',E='tunnetaan {z} nyt',words='hiljaa kerran kotiin kylasta kaukaa tanaan eilen yolla aamulla illalla metsa vesi ilma valo nimi sana tieto kuva merkki portti kirje maa taivas tuli kivi salaa'.split()),
 dict(id='EPITAPH',persona='elegiac epitaph mason',angle='A short memorial repeats a name and a place of rest.',A='the {x} sleeps beneath the stone',B='this tomb {y} the sleeper',C='this named {z} is gone',D='this urn {w} the dust',E='this name {z} the verse',words='child mother father sister brother lover pilgrim sailor stranger king queen keeper singer poet scholar hunter soldier elder widow orphan silent nameless lost weary gentle young'.split())]
VERBS='opens closes marks hides names guards shows keeps turns holds bears gives brings calls leads binds reads tells counts seals'.split()

def normalize(s):return re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).strip()
def signature(rows):return tuple(s[:12]for s in rows)
def errors(rows):
 e=[]
 if len(rows)!=9 or any(len(s)!=12 or any(c not in ABC for c in s)for s in rows):return ['framing']
 if any('  'in s for s in rows):e.append('double_space')
 for i,j,k in TREE:
  if next((t for t,(a,b)in enumerate(zip(rows[i],rows[j]))if a!=b),12)!=min(k,12):e.append(f'tree:{i}:{j}:{k}')
 # Complete logical consequences at each same cell of the exposed tree.
 # Equal previous+current implies equal M1 glyph, regardless of tau.
 # At every published first fork, current letters must differ; preceding
 # histories are equal, so this also checks M1 same-phase injectivity.
 for i,j,k in TREE:
  for t in range(min(k+1,12)):
   prev_equal=t==0 or rows[i][t-1]==rows[j][t-1]
   if prev_equal and ((rows[i][t]==rows[j][t])!=(t<k)):e.append(f'same_cell:{i}:{j}:{t}')
 if rows[0][3:5]==rows[3][3:5]:e.append('published_cell4_E1_W2')
 return e

def history_collisions(rows):
 return [(i,j,t)for i,j,k in TREE for t in range(k+1,12)if rows[i][t-1:t+1]==rows[j][t-1:t+1]]

def form(p,rng):
 vals=dict(x=rng.choice(p['words']),y=rng.choice(VERBS if p['id']!='LETTER'else p['words']),z=rng.choice(VERBS if p['id']!='LETTER'else p['words']),w=rng.choice(VERBS if p['id']!='LETTER'else p['words']))
 five=[normalize(p[k].format(**vals))[:12]for k in 'ABCDE']
 return [five[i]for i in [0,0,0,1,2,3,4,4,4]],vals

def segment_shuffle(rows,seed):
 rng=random.Random(seed)
 # Unique tree segments; each body's exact character histogram is preserved.
 segments=[(list(range(9)),0,2),([0,1,2],2,12),([3,4,5,6,7,8],2,5),([3],5,12),([5],5,12),([4,6,7,8],5,9),([4],9,12),([6,7,8],9,12)]
 for attempt in range(10000):
  out=[list(s)for s in rows]
  for group,a,b in segments:
   chars=list(rows[group[0]][a:b]);rng.shuffle(chars)
   for body in group:out[body][a:b]=chars
  out=[''.join(s)for s in out]
  if out!=rows and not errors(out) and not history_collisions(out):
   assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(out,rows))
   return out,attempt+1
 raise RuntimeError('segment shuffle exhausted')

def inventory():
 # Read only committed bank/menu artifacts, never private/scratch data or the
 # explicitly forbidden1190/1192output directories. No reference traversal.
 paths=subprocess.check_output(['git','ls-files','results/*/*'],text=True).splitlines()
 paths=[p for p in paths if re.search(r'(?:bank|menu)',Path(p).name,re.I)and Path(p).suffix in('.json','.jsonl')and not re.search(r'(?:1190|1192|jointfit|namefirst|marathon104_1193)',p,re.I)]
 seen=set();pins=[];parse_faults=[];format_normalizations=[]
 def visit(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if k in('prefixes','openings','bodies','letters')and isinstance(v,list)and len(v)==9 and all(isinstance(s,str)and len(s)>=12 for s in v):seen.add(signature(v))
    visit(v)
  elif isinstance(x,list):
   if len(x)==9 and all(isinstance(s,str)and len(s)>=12 for s in x):seen.add(signature(x))
   for v in x:visit(v)
 for rel in paths:
  p=ROOT/rel
  try:
   text=p.read_text(encoding='utf-8-sig')
   if rel in ('results/hidden_wheel_graph_design_v1/menu.json','results/hidden_wheel_graph_design_v1/attempt_02/menu.json','results/hidden_wheel_graph_design_v1/attempt_03/menu.json'):
    text=text.rstrip()+'}';format_normalizations.append(dict(path=rel,normalization='Supply the missing outer object terminator in parser memory only; synthetic rule menu, no opening text.'))
   if rel=='results/prefix_common_key_design_v1/menu.json':
    text=text.rstrip().removesuffix(chr(92)+'n');format_normalizations.append(dict(path=rel,normalization='Remove literal trailing backslash-n in parser memory only; synthetic rule menu, no opening text.'))
   decoder=json.JSONDecoder();pos=0
   while pos<len(text):
    while pos<len(text)and text[pos].isspace():pos+=1
    if pos==len(text):break
    obj,pos=decoder.raw_decode(text,pos);visit(obj)
   pins.append(pin(p))
  except (ValueError,UnicodeError)as ex:parse_faults.append(dict(path=rel,error=str(ex)))
 # Explicit read-only cached historical banks required by this task.
 cache=['generated/tf1172/menu/FULL_MENU4096.json','generated/fg1179/menu/real.json','generated/fg1179/menu/legacy.json','generated/mg1189/menu/real.json','generated/mg1189/menu/decoy.json']
 for rel in cache:
  p=ROOT/rel
  if p.exists():visit(read(p));pins.append(pin(p))
 return seen,dict(files=pins,distinct_C12=len(seen),parse_faults=parse_faults,format_normalizations=format_normalizations,scope='Every accessible committed bank/menu JSON or JSONL plus explicit1172/1179/1189cachedbanks; forbidden1190/1192outputs excluded. Exact-new is scoped to this inventory, not an unverifiable global claim.')

def main():
 clock('stage1_before');seen_old,inv=inventory();out=[];seen=set();rejected=collections.Counter();builder_errors=[dict(error='Pre-freeze form audit: shared y field forced same-cell space-letter histories across unrelated branches; door/book also forced oo at cell7.',fix='Give branch D an independent w field; change book to path, vial to cup, and page to row (the audit also caught l-space and e-space at cell9); reject unforced same-cell bigram collisions before emitting any bank entry.',scope='Conservative source-form restriction: accidental numeric glyph equalities are unknown before Eye access; no numeric match is assumed.')]
 # A builder regression deliberately reproduces the prior double-space fault.
 bad=['ab  xxxxxxxx']*3+['ab  yyyyyyyy']*6
 assert errors(bad);builder_errors.append(dict(test='prior padded double-space construction',caught=errors(bad)))
 rng=random.Random(1193600100)
 for p in PERSONAS:
  made=0
  for attempt in range(50000):
   rows,values=form(p,rng);es=errors(rows)
   if es:rejected.update(es);continue
   if history_collisions(rows):rejected['unforced_same_cell_bigram']+=1;continue
   sig=signature(rows)
   if sig in seen:rejected['duplicate']+=1;continue
   seen.add(sig);out.append(dict(id=p['id']+f'_{made:04d}',alphabet='A27',rung='C12',body_order=NAMES,letters=rows,persona=p['id'],provenance=dict(form={k:p[k]for k in 'ABCDE'},fields=values,angle=p['angle'],original_composition=True),exact_new=sig not in seen_old));made+=1
   if made==180:break
  assert made==180,(p['id'],made,rejected)
 decoys=[]
 for i,e in enumerate(out):
  rows,tries=segment_shuffle(e['letters'],1193550000+i)
  decoys.append(dict(id='D_'+e['id'],paired_real=e['id'],alphabet='A27',rung='C12',body_order=NAMES,letters=rows,persona='SHUFFLE',provenance=dict(seed=1193550000+i,attempts=tries,law='shuffle each shared and divergent tree segment separately; exact per-body and per-segment letter bags')))
 assert len(out)==1080 and all(not errors(e['letters'])and not history_collisions(e['letters'])for e in out+decoys)
 assert sum(e['exact_new']for e in out)>=len(out)//2
 for name,bank in [('BANK1193',out),('DECOYS1193',decoys)]:
  p=R/(name+'.jsonl');p.write_text(''.join(json.dumps(e,separators=(',',':'),ensure_ascii=False)+'\n'for e in bank))
 write(R/'PERSONAS1193.json',dict(personas=PERSONAS,prior_notes=[pin(ROOT/'notes'/n)for n in ('MARATHON68_FORM_CRIBS_20261103.md','MARATHON97_20261106.md','MARATHON102_20261107.md','MARATHON103_20261108.md')],single_executor=True,A30='Cached1186engine hardcodes27; no A30 decoding claim. Finnish forms use disclosed A27 transliteration.'))
 write(G/'bank_inventory.json',inv)
 write(R/'BANK_CHECK1193.json',dict(status='PASS_PUBLIC_STRUCTURE',real=len(out),decoy=len(decoys),new=sum(e['exact_new']for e in out),new_fraction=sum(e['exact_new']for e in out)/len(out),inventory=pin(G/'bank_inventory.json'),inventory_files=len(inv['files']),inventory_distinct_C12=inv['distinct_C12'],builder_errors=builder_errors,generator_rejections=dict(rejected),checks='all36C12forks, framing, alphabets, no double spaces, every same-cell logical relation supplied by the public tree and1189cell4certificate; decoy exact per-body/segment histograms',limitation='No prefreeze numeric Eye same-cell relation table is among the allowed public inputs. Unknown equalities cannot be checked without Eye bytes; all1080entries must pass the full frozen sound1189prefilter after FREEZE1193. No complete numeric relation certification is claimed.',bank=pin(R/'BANK1193.jsonl'),decoys=pin(R/'DECOYS1193.jsonl')))
 clock('stage1_complete');checkpoint('stage1 six persona C12 bank and matched segment decoys')
if __name__=='__main__':main()
