"""Natural record mining and finite bilingual persona forms. No text sampler."""
from form944_common import *
import urllib.request

PERSONAS=['Marta the archive clerk','Aino the Finnish correspondence writer','Simeon the inscription writer']
DOMAINS={
 27:dict(numbers='one two three four five six seven eight nine'.split(),ordinals='first second third fourth fifth sixth seventh eighth ninth'.split(),compass='north south east west above below'.split(),days='monday tuesday wednesday thursday friday saturday sunday'.split(),names='albert boris charles david erik felix gunnar henrik ida'.split()),
 30:dict(numbers='yksi kaksi kolme neljä viisi kuusi seitsemän kahdeksan yhdeksän'.split(),ordinals='ensimmäinen toinen kolmas neljäs viides kuudes seitsemäs kahdeksas yhdeksäs'.split(),compass='pohjoinen etelä itä länsi ylhäällä alhaalla'.split(),days='maanantai tiistai keskiviikko torstai perjantai lauantai sunnuntai'.split(),names='aino bertta cecilia david elina fredrik gunnar heikki ilkka'.split())}
HEADERS={27:[['in the book of the king ','in the roll of the lord '],['in the name of the king ','in the name of the lord '],['in the sign of the seer ','in the name of the sage ']],30:[['se on tallennettu tänne '],['se on kirjoitettu tänne '],['se on vahvistettu tänne ']]}
SECONDARY_NAMES='albert alfred arthur boris brian bruno charles carl clive david daniel douglas edgar edmund edward erik felix frank frederick george gunnar harold henrik hugh isaac james john joseph karl lars louis martin nikolai oliver oscar peter philip robert richard samuel simon thomas ulrich victor walter william xavier yuri zachary aino bertta cecilia elina heikki ilkka juha jussi kalle lauri matti mikko pekka tuomas'.split()
def secondary_names(A):
 # A finite grammar design using the already exposed E4/W4/E5 mask.
 # Lexically first ordered names with the required four modular sums.
 for ws in itertools.permutations(sorted(set(SECONDARY_NAMES)),3):
  if len({w[0] for w in ws})!=3:continue
  xs=[sequence(w[:4],A) for w in ws]
  masks=[''.join('1' if sum(a[:t+1])%A==sum(b[:t+1])%A else '0' for t in range(4)) for a,b in [(xs[0],xs[1]),(xs[0],xs[2]),(xs[1],xs[2])]]
  if masks==['0001','0000','0100']:return ws
 raise RuntimeError('NO_FINITE_NAME_TRIPLE')
# Each first branch is24characters. Fixed secondary branches exactly realize
# the 2/5/9/20 tree. Variable ordered triples are exhaustively enumerated.
def hand(A,persona,header,domain,words):
 names=SECONDARY[A]
 if A==27: texts=[header+x+' ' for x in words]+['into an age ','into the darkness ','into exile ']+['into the chamber of '+x+' ' for x in names]
 else: texts=[header+x+' ' for x in words]+['sen takia ','sen tiedot ovat ','sen tähden ']+['sen tiedon saa vain '+x+' ' for x in names]
 assert len(header)==24,(A,header,len(header))
 for i,j,f in TREE: assert texts[i][:f]==texts[j][:f] and texts[i][f]!=texts[j][f],(A,i,j,f,texts[i],texts[j])
 return dict(A=A,source='finite_persona',persona=persona,grammar_header=header,domain=domain,blank=list(words),prefixes=texts,plausibility=2.5 if persona!=PERSONAS[2] else 2.0,domain_size=len(DOMAINS[A][domain])**3)

SECONDARY={A:secondary_names(A) for A in [27,30]}

TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def find_tree(records):
 """Complete existence search on distinct next-character buckets;one witness/node."""
 def solve(node,rs):
  if isinstance(node,int): return {node:rs[0]} if rs else None
  ids,depth,children=node;groups=collections.defaultdict(list)
  for s,loc in rs:
   if len(s)>depth: groups[s[:depth]].append((s,loc))
  for prefix,ss in sorted(groups.items()):
   buckets=collections.defaultdict(list)
   for s,loc in ss:buckets[s[depth]].append((s,loc))
   if len(buckets)<len(children):continue
   choices=[]
   for child in children:
    cs=[]
    for ch,br in sorted(buckets.items()):
     z=solve(child,br)
     if z:cs.append((ch,z))
    choices.append(cs)
   for selected in itertools.product(*choices):
    if len({c for c,_ in selected})==len(children):return {b:v for _,z in selected for b,v in z.items()}
  return None
 return solve(TOPO,records)

def records_sources():
 docs=[];sources=[]
 # Exact public907 source files; fetch same pinned bytes if absent.
 old=read(ROOT/'results/natural_forms_20261102/BOOKS.json')['sources']
 for language,A in [('en',27),('fi',30)]:
  row=old[language];src=Path(row['path']);dest=G/f'books/{row["file"]}.json'
  raw=src.read_bytes() if src.exists() else urllib.request.urlopen(row['url'],timeout=60).read();assert hashlib.sha256(raw).hexdigest()==row['sha256'];dest.write_bytes(raw)
  data=json.loads(raw)
  sources.append(dict(id=row['file'],A=A,url=row['url'],sha256=sha(dest),path=str(dest.relative_to(ROOT))))
  for book in data['books']:
   records=[(normalize(v['text'],A),dict(chapter=c['chapter'],verse=v['verse'])) for c in book['chapters'] for v in c['verses']]
   docs.append(dict(A=A,id=row['file']+':'+book['name'],records=records,source=row['file']))
 # Exact public911 catalog, no broad generated-tree search.
 for row in read(ROOT/'results/formulaic_forms_20261102/BOOKS.json')['sources']:
  if not row['id'].startswith('pg'):continue
  A=27 if row['language']=='en' else 30;src=ROOT/row['path'];dest=G/'books'/Path(row['path']).name
  raw=src.read_bytes() if src.exists() else urllib.request.urlopen(row['url'],timeout=60).read();assert hashlib.sha256(raw).hexdigest()==row['sha256'];dest.write_bytes(raw);text=raw.decode('utf-8-sig')
  start=re.search(r'\*\*\* START OF .*?\*\*\*',text);end=re.search(r'\*\*\* END OF .*?\*\*\*',text);text=text[start.end():end.start()] if start and end else text
  # Paragraphs, letters/dates/sections retained as actual editorial records;
  # verse lines are separate records in runic and litany sources.
  chunks=re.split(r'\n\s*\n',text)
  if row['genre'] in ['runic_songs','litanies']:chunks=text.splitlines()
  records=[(normalize(s,A),dict(record=i)) for i,s in enumerate(chunks) if len(normalize(s,A))>=10]
  docs.append(dict(A=A,id=row['id'],source=row['id'],records=records));sources.append(dict(id=row['id'],A=A,url=row['url'],sha256=sha(dest),path=str(dest.relative_to(ROOT)),genre=row['genre']))
 return docs,sources

def group_menu(entries):
 """Exact union search: common known prefix positions are a necessary predicate.
 Key search for that conjunction is exhaustive; each hit then tests EACH member.
 Grouping by same six-letter body0 prefix only changes shared computation.
 """
 groups=collections.defaultdict(list)
 for e in entries:groups[e['prefixes'][0][:6]].append(e)
 out=[]
 for prefix,es in sorted(groups.items()):
  arrays=[known(e['prefixes'],e['A']) for e in es];common=[x[0] if all(v==x[0] for v in x) else -1 for x in zip(*arrays)]
  out.append(dict(prefix6=prefix,entries=[e['id'] for e in es],known=common,fixed_positions=sum(x>=0 for x in common)))
 return out

def compatible(e,masks):
 A=e['A'];pr=e['prefixes'];xs=[sequence(p,A) if p else [] for p in pr]
 for row in masks:
  i,j,f=row['i'],row['j'],row['first_fork'];a,b=xs[i],xs[j]
  n=min(len(a),len(b),f+4)
  for t in range(n):
   delta=sum(a[s]-b[s] for s in range(max(0,t-3),t+1))%A
   if (delta==0)!=(row['agreement_mask'][t]=='1'):return False
 return True

def main():
 clock('stage2_before');t=time.monotonic()
 (R/'MENU_RULE.md').write_text('''# Pre-timing natural menu and truncation rule —944

No statistical text generator. Scan every verse/paragraph/line record in the exact907 Bible and911 Gutenberg source catalogs. Natural document hits are repeated record prefixes of at least10 letters, assigned concretely to bodies0/1 with an equality prefix of at most24; a complete nine-body tree is sought separately, without splicing records. These partial templates assert only the named openings. Count qualifying prefix groups and document incidences against one within-record letter shuffle with seed944110000+document_index, preserving exact lengths and letter bags. A pair fixes20–48 letters; no six-letter standalone entry is admitted.

Three named design perspectives (personas, no claim of three independent agents): Marta the archive clerk; Aino the Finnish correspondence writer; Simeon the inscription writer. Their complete nine-body grammars and every value of the five blank domains are enumerated in GRAMMARS.json. Ordered blank triples whose first letters differ realize the24 fork; repeated initials are filtered. Fixed secondary branches realize2/5/9/20 forks exactly. English compass/day/number strings and Finnish uninflected slot values can be field labels; a named menu is a hypothesis about a form, not a claim of polished connected prose in every row.

Cheapness×plausibility rank = plausibility×fixed_letter_positions/(1+log2(domain_size)). Public record=3; archive/correspondence=2.5; prophecy=2. Ties source,persona,header,domain,blank,prefixes lexically. Retain at most512 corpus entries/A, then4096 persona entries/A by round-robin across the three separately ranked personas. Total at most4608/A. Deduplicate identical assignments. Exact923 six-letter entries are excluded as standalone; sharing their first6 in a longer multi-body hypothesis is allowed and reported.

Search groups have a common six-letter body0 prefix and use the intersection of member known positions as an exhaustive necessary superset. Each admitted superset key is decoded fully and compared with every member's complete fixed positions. This is an exact union computation, not a relaxation of an admitted template. Calls count groups; entry results are counted separately. A nonempty superset with no matching member is not an admitted key.

Before gate plants, time synthetic menu slices and extrapolate full grouped menu cost including4 full-menu Eye decoys/A. Truncation retains an ordered PREFIX of each alphabet's ranked corpus+interleaved-persona menu, taking the largest prefix whose conservative forecast across all12 rule/A cells fits2700machine seconds. Forecast uses twice the largest observed normalized grouped-menu pilot cost, includes the12 warmup initializations and120s verification reserve; cap4608/A. No actual Eye key search or Eye-dependent warmup timing may inform truncation. Freeze retained menu and group hashes before plants. Failed gate means NO_GATE_PASS for that cell.
''')
 write(R/'GRAMMARS.json',dict(personas=PERSONAS,headers=HEADERS,domains=DOMAINS,secondary_name_domain=SECONDARY_NAMES,selected_secondary_names=SECONDARY,secondary_choice='lexically first complete ordered name triple satisfying exposed0001/0000/0100 modular sum pattern; finite grammar design, not recovered names',secondary_english=['into an age ','into the darkness ','into exile ']+['into the chamber of '+x+' ' for x in SECONDARY[27]],secondary_finnish=['sen takia ','sen tiedot ovat ','sen tähden ']+['sen tiedon saa vain '+x+' ' for x in SECONDARY[30]]))
 docs,sources=records_sources();write(R/'MENU_SOURCES.json',sources); corpus={27:[],30:[]};stats=[]
 for di,doc in enumerate(docs):
  A=doc['A'];rs=[(s,loc) for s,loc in doc['records'] if len(s)>=10];rng=random.Random(944110000+di);shuffled=[]
  for s,loc in rs:v=list(s);rng.shuffle(v);shuffled.append((''.join(v),loc))
  counts=[]
  for kind,rr in [('natural',rs),('letter_shuffle',shuffled)]:
   groups=collections.defaultdict(list)
   for s,loc in rr:groups[s[:10]].append((s,loc))
   hits=[v for _,v in sorted(groups.items()) if len(v)>=2];full=find_tree(rr)
   counts.append(dict(kind=kind,records=len(rr),prefix_groups=len(hits),records_in_groups=sum(map(len,hits)),full_tree_hit=full is not None))
   if kind=='natural':
    for vv in hits:
     a,b=vv[:2];lcp=next((i for i,(x,y) in enumerate(zip(a[0],b[0])) if x!=y),min(len(a[0]),len(b[0])));n=min(24,lcp);prefix=a[0][:n];pr=[prefix,prefix]+[None]*7
     corpus[A].append(dict(A=A,source='public_records',document=doc['id'],record_locations=[a[1],b[1]],prefixes=pr,plausibility=3.,domain_size=1))
    if full:
     pr=[full[b][0][:min(len(full[b][0]),64)] for b in range(9)]
     corpus[A].append(dict(A=A,source='public_records_full_tree',document=doc['id'],record_locations=[full[b][1] for b in range(9)],prefixes=pr,plausibility=3.,domain_size=1))
  stats.append(dict(document=doc['id'],A=A,rows=counts))
 write(R/'CORPUS_SCAN.json',dict(documents=len(docs),controls='one fixed within-record letter shuffle/document; descriptive paired rates, no population significance claim',rows=stats))
 menus={}; summaries={};masks=read(R/'SKELETON_INPUT.json')['pairs']
 for A in [27,30]:
  handmade={p:[] for p in PERSONAS}
  for pi,p in enumerate(PERSONAS):
   for header in HEADERS[A][pi]:
    for domain,values in DOMAINS[A].items():
     for words in itertools.product(values,repeat=3):
      if len({w[0] for w in words})!=3:continue
      entry=hand(A,p,header,domain,words)
      if compatible(entry,masks):handmade[p].append(entry)
  def rank(e):return (-e['plausibility']*sum(len(p) for p in e['prefixes'] if p)/(1+math.log2(e['domain_size'])),canon(e))
  seen=set();cc=[]
  for e in sorted(corpus[A],key=rank):
   h=digest(e['prefixes'])
   if h not in seen:seen.add(h);cc.append(e)
  lists=[sorted(handmade[p],key=rank) for p in PERSONAS];hh=[]
  for j in range(max(map(len,lists))):
   for li in lists:
    if j<len(li):hh.append(li[j])
  es=cc[:512]+hh[:4096]
  for i,e in enumerate(es): e['id']=i;e['rank_score']=-rank(e)[0];assert sum(len(p) for p in e['prefixes'] if p)>=10 and sum(p is not None for p in e['prefixes'])>=2
  menus[str(A)]=es;summaries[str(A)]=dict(corpus_candidates=len(cc),corpus_retained=min(512,len(cc)),persona_candidates={p:len(v) for p,v in handmade.items()},persona_retained=min(4096,len(hh)),entries=len(es),groups=len(group_menu(es)))
 write(G/'MENU_CANDIDATE.json',dict(alphabets=menus));write(R/'MENU_BUILD.json',dict(alphabets=summaries,candidate_sha256=sha(G/'MENU_CANDIDATE.json'),grammar_sha256=sha(R/'GRAMMARS.json'),rule_sha256=sha(R/'MENU_RULE.md')))
 charge('stage2_corpus_finite_menu',time.monotonic()-t);clock('stage2_complete',alphabets=summaries)
if __name__=='__main__':main()
