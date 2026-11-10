"""Frozen four-book owner gate; answers stay unread until all outputs are pushed."""
from ag1244_runtime import *

def normalize(s):return ' '.join(re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).split())

def paragraph_trees(book):
 # Byte-identical 1241 selection enumeration, followed by one seeded choice.
 raw=(ROOT/book['body']['path']).read_text();pool={}
 for m in re.finditer(r'\n[ \t]*\n[ \t\n]*',raw):
  text=normalize(raw[m.end():m.end()+200])[:12]
  if len(text)==12:pool.setdefault(text,dict(book=book['book'],offset=m.end(),kind='paragraph'))
 by2=collections.defaultdict(list);by5=collections.defaultdict(list);by9=collections.defaultdict(list)
 for s in sorted(pool):by2[s[:2]].append(s);by5[s[:5]].append(s);by9[s[:9]].append(s)
 out=[]
 for p9,ce in sorted(by9.items()):
  for c,e in itertools.permutations(ce,2):
   if c[9]==e[9]:continue
   bb=[s for s in by5[p9[:5]]if s[5]!=c[5]]
   for b in bb:
    for d in bb:
     if d[5]in(c[5],b[5]):continue
     for a in by2[p9[:2]]:
      if a[2]==c[2]:continue
      texts=[a,a,a,b,c,d,e,e,e]
      if all(texts[x][:min(12,f)]==texts[y][:min(12,f)]and(f>=12 or texts[x][f]!=texts[y][f])for(x,y),f in geometry().items()):
       out.append(dict(letters=texts,provenance=[pool[t]for t in texts]))
       if len(out)>=256:return out,len(pool)
 return out,len(pool)

def binding(letters):
 # Distinct initial card positions touched by the crib under identity naming.
 aa=actions();seen=set()
 for row in letters:
  h=list(range(83))
  for ch in row:
   z=ABC.index(ch)if isinstance(ch,str)else ch;seen.add(h[aa[z][0]]);h=[h[aa[z][1][x]]for x in range(83)]
 return len(seen)

def freeze():
 clock('stage1_freeze');pushed('RESERVATIONS1244');pushed('TAILFAST_CONTROLS1244');readability_prepare()
 banks=read(G/'pins/BANK1236_SP.json')['entries'];ranges={}
 for lang in ('EN','FI'):
  counts=[binding(e['letters'])for e in banks if e['language']==lang];ranges[lang]=dict(min=min(counts),max=max(counts),entries=len(counts))
 trees=[]
 for book in read(R/'SOURCES1244.json')['books']:
  pool,n=paragraph_trees(book);assert pool,('NO_NATURAL_TREE',book['book'])
  path=G/'books'/(hashlib.sha256(book['book'].encode()).hexdigest()[:12]+'.trees.json');write(path,pool)
  trees.append(dict(book=book['book'],trees=len(pool),paragraphs=n,pool=pin(path)))
 spec=dict(utc=utc(),plants=[dict(label='gateFI0',book='WS:Rautatie',language='FI',book_index=0,seed=1244001000000),dict(label='gateEN0',book='PG:75729',language='EN',book_index=0,seed=1244001000001),dict(label='gateFI1',book='WS:Hanna',language='FI',book_index=1,seed=1244001000002),dict(label='gateEN1',book='PG:75730',language='EN',book_index=1,seed=1244001000003)],nulls=[dict(label='nullFI',paired='gateFI0',seed=1244001000100),dict(label='nullEN',paired='gateEN0',seed=1244001000101)],model='LATE_S3_KLEIN0_ENDING1; pinned378tie S3contract plus anchor equality and full prefix product bridge;27letter latent alphabet,83card initial naming, nine reset bodies totaling1027cells',rung='OT12',variant='amortized_matching',budget=2460,workers=2,stage_cap_seconds=7800,widths=[8192,32768,131072],restart_fractions=[.15,.30,.55],tree_rule='Same1241 paragraph_trees lexical enumeration of at most256 valid whole-opening trees per book; random.Random(str(seed)+:opening).choice(pool) once, no retry. Same1241 plant() construction with that opening, natural paragraph provenance, copy/palindrome/neutral-word edits. One plant per book, no outcome filtering.',null_rule='For each first-language plant, preserve its exactOT12 and use1241 shuffle() with reserved null seed: reverse only unprotected tail segments, preserve body histograms, no doubles, first49cells, all selected isomorph windows plus boundary cells and bridge entrance neighborhoods. No extra source draw.',owner_rule='At least3of4 plants return legal complete keys and >=1007/1027 correct surface characters (>=98percent), every difference certified by exact independent1027cell replay to identical ciphertext; both nulls must produce no readable complete text. No partial credit. Any cap or elapsed time above2460 fails that plant. Strict globalxyzKlein with>=1007 is reported separately.',null_readability='Any complete legal SAT text is displayed for inspection whatever A27v3 says. Frozen A27v3 accepted_v3 OR manual recognition of substantive readable uncribbed prose in a null means gate failure; caps/UNSAT have no complete readable text. No scorer change.',strict_rule='Recovered latent text is related to plant by one global permutation of x,y,z;>=1007correct; all owner legality/replay/budget checks apply.',sealing='Solver packets contain onlyciphertext, fixednumericmodel, same1241development-only language table, andOT12; no remaining plaintext or key. All6outputs plus sidecars hashsealed and gitpushed before evaluator opens any answer. Procedural/serialization separation, no OS isolation claimed.',ordering=[['gateFI0','gateEN0'],['gateFI1','gateEN1'],['nullFI','nullEN']],trees=trees,bank_binding_ranges=ranges,pins=pin(R/'PINS1244.json'),solver=pin(G/'fast_solver'),sources=pin(R/'SOURCES1244.json'),tables=[pin(G/f'lm_{lang}.bin')for lang in('EN','FI')],readability=pin(R/'A27V3_1244.json'),code=[pin(ROOT/'scripts'/p)for p in('ag1244_common.py','ag1244_model.py','ag1244_runtime.py','ag1244_gate.py','ag1244_solver.cpp')],no_Eye_calls_before_gate=True)
 dump('GATE_FREEZE1244',spec);checkpoint('stage1 freeze owner gate before any gate plant')

def guard():
 pushed('GATE_FREEZE1244');f=read(R/'GATE_FREEZE1244.json')
 for p in f['code']+f['tables']+[f['solver'],f['sources'],f['pins']]:assert pin(ROOT/p['path'])==p,('FROZEN_HASH_CHANGED',p['path'])
 return f

def make_case(spec,role='held_back_gate',single=False):
 seed=spec['seed'];lang=spec['language'];book=next(b for b in read(R/'SOURCES1244.json')['books']if b['book']==spec['book']);pool,n=paragraph_trees(book)
 op=random.Random(str(seed)+':opening').choice(pool)
 a=plant(seed,lang,role,book_index=spec['book_index'],opening=op['letters'],single_card=single)
 if a is None:return None
 a['opening_provenance']=op;ct=encode(a['sigma'],a['latent'])
 ap=G/'evaluator'/(spec['label']+'.json');ip=G/'inputs'/(spec['label']+'.json');write(ap,a);write(ip,dict(ct=ct,language=lang,OT12=[row[:12]for row in a['latent']]))
 return dict(spec,kind='plant',answer=pin(ap),input=pin(ip),bound_card_names=binding(op['letters']))

def main():
 f=guard();stage_start=clock('stage2_gate_start');disk('stage2_gate_start');cases=[make_case(s)for s in f['plants']]
 for ns in f['nulls']:
  pair=next(c for c in cases if c['label']==ns['paired']);x=read(ROOT/pair['input']['path']);ct,cert=shuffle(x['ct'],ns['seed']);ip=G/'inputs'/(ns['label']+'.json');write(ip,dict(ct=ct,language=x['language'],OT12=x['OT12']))
  # Independent verification of every protected selected isomorph cell.
  for w in windows():
   for b,s in ((w['i'],w['start']),(w['j'],w['other_start'])):assert ct[b][s:s+w['length']]==x['ct'][b][s:s+w['length']]
  assert all(ct[b][:49]==x['ct'][b][:49]for b in range(9))
  cases.append(dict(ns,language=pair['language'],book=pair['book'],kind='null',input=pin(ip),null_certificate=cert,bound_card_names=pair['bound_card_names']))
 write(G/'gate_cases.json',cases);dump('GATE_INPUT_SEAL1244',dict(utc=utc(),cases=cases,source_answers_not_evaluated=True));checkpoint('stage2 gate inputs before solver launches')
 outputs=[]
 for group in f['ordering']:
  clock('before_gate_pair');assert clock('stage2_budget_check')-stage_start+f['budget']+60<f['stage_cap_seconds'],'STAGE2_TIME_LIMIT'
  selected=[next(c for c in cases if c['label']==name)for name in group];entries=[]
  for c in selected:
   x=read(ROOT/c['input']['path']);entries.append(dict(ct=x['ct'],language=c['language'],prefix=x['OT12'],label='gate_'+c['label']))
  rr=batch(entries,f['budget'])
  for c,r in zip(selected,rr):
   path=G/'outputs'/(c['label']+'.json');write(path,r);outputs.append(dict(c,rung='OT12',budget=f['budget'],output=pin(path)))
  dump('GATE_PROGRESS1244',dict(utc=utc(),outputs=outputs,answer_reveal=False));checkpoint('stage2 checkpoint sealed pair '+','.join(group)+' answers unrevealed')
  print('PAIR_COMPLETE',group,[r['status']for r in rr],flush=True)
 dump('GATE_OUTPUT_SEAL1244',dict(utc=utc(),outputs=outputs,all6=True,answer_reveal_only_after_push=True));checkpoint('stage2 seal all6 outputs before evaluator answers')
 clock('stage2_outputs_sealed');print('ALL_OUTPUTS_PUSHED_READY_FOR_EVALUATOR',flush=True)

def evaluate():
 clock('stage2_evaluate');guard();pushed('GATE_OUTPUT_SEAL1244');seal=read(R/'GATE_OUTPUT_SEAL1244.json');readability_prepare();rows=[]
 for c in seal['outputs']:
  assert pin(ROOT/c['output']['path'])==c['output'];g=grade(c)
  if g['native_seconds']>c['budget']:
   g.update(over_budget=True,owner_success=False,strict_Klein=False)
  else:g['over_budget']=False
  g.update(book=c['book'],bound_card_names=c['bound_card_names'],beam_pruned=read(ROOT/c['output']['path'])['beam_pruned'],partial_positions=read(ROOT/c['output']['path']).get('partial_positions'))
  rows.append(g)
 pp=[r for r in rows if r['kind']=='plant'];nn=[r for r in rows if r['kind']=='null'];owner=sum(r['owner_success']for r in pp);strict=sum(r['strict_Klein']for r in pp)
 # Any SAT null requires explicit text inspection before a pass can be recorded.
 null_texts=[]
 for c in seal['outputs']:
  if c['kind']=='null':
   r=read(ROOT/c['output']['path'])
   if r['status']=='SAT':null_texts.append(dict(case=c['label'],plaintext=[''.join(ABC[x]for x in row)for row in r['plaintext']]))
 review=read(R/'NULL_TEXT_REVIEW1244.json')if(R/'NULL_TEXT_REVIEW1244.json').exists()else None
 reviewed=not null_texts or (review is not None and review['output_seal_sha256']==pin(R/'GATE_OUTPUT_SEAL1244.json')['sha256']and set(review['cases'])=={x['case']for x in null_texts})
 human_readable=bool(review and review.get('readable_nulls',[]))
 verdict=('GATE_PASS'if reviewed else'GATE_PENDING_NULL_REVIEW')if owner>=3 and not any(r['readable']for r in nn)and not human_readable else'GATE_FAIL'
 dump('GATE1244',dict(utc=utc(),rows=rows,owner_tally=owner,strict_tally=strict,plants=4,nulls=2,readable_nulls=sum(r['readable']for r in nn),null_SAT_inspection=null_texts,verdict=verdict,elapsed=clock('stage2_complete'),anatomy=[dict(case=r['case'],status=r['status'],max_depth=r['max_depth'],first_partial_wrong=r.get('partial_first_wrong'),partial_assigned=r.get('partial_assigned'),partial_correct=r.get('partial_latent_correct'),beam_pruned=r['beam_pruned'],partial_positions=r.get('partial_positions'),nodes=r['nodes'],restarts=r['restarts'])for r in pp if not r['owner_success']]))
 checkpoint('stage2 frozen owner gate '+verdict);print(verdict,owner,strict,[(r['case'],r['correct'],r['status'],r['max_depth'])for r in rows],flush=True)
if __name__=='__main__':globals()[sys.argv[1]]()
