"""Independent saved-key recount and compact closeout; never reads Eye input."""
from fnob979_common import *
from fnob979_controls import physical
from collections import Counter

def recount():
 checkpoint('stage5_recount_before');start=time.monotonic();pins=read(R/'PINS.json')['files'];certs=[];witnesses=characters=0
 for rel,v in pins.items():assert sha(ROOT/rel)==v['sha256'],('HISTORICAL_PIN_CHANGED',rel)
 for rel,v in read(R/'TRANSITIVE_INPUT_PINS.json')['files'].items():assert sha(ROOT/rel)==v['sha256'],('MENU_OR_SELECTOR_CHANGED',rel)
 def replay(path,hs,ct,rule,A,N=83):
  nonlocal witnesses,characters
  for h in hs:
   z=physical(h,ct,rule,A,N);witnesses+=1;characters+=z['characters']
  certs.append(dict(path=str(path.relative_to(ROOT)),witnesses=len(hs),characters=sum(map(len,ct))*len(hs),exact=True))
 # Recount every original972 saved witness, not only the selected plant keys.
 for rel in pins:
  if not rel.startswith(str((OG/'outputs').relative_to(ROOT))+'/'):continue
  p=ROOT/rel;z=read(p)
  if not z.get('hits'):continue
  rule,aa,pi,*suffix=p.stem.split('_');A=int(aa[1:]);ident='_'.join([rule,aa,pi]);tail='_'.join(suffix);inp=ident+('_'+tail if tail.startswith('null')else'');ct=read(OG/f'inputs/{inp}.json')['ciphertext'];replay(p,z['hits'],ct,rule,A)
 # Reuse977's receipt's exact saved-file allowlist, without running its scripts.
 for item in read(B977/'RECOUNT.json')['rows']:
  if item['kind']=='preserved972_witnesses':continue
  p=ROOT/item['path'];x=read(p)
  if item['kind']=='977_control':
   if 'ciphertext'in x:hs=x['beam']['hits']+x['exact972'];ct=x['ciphertext'];rule=x['rule'];A=x['A'];N=x['N']
   else:
    ident=p.stem.removesuffix('_retention').removesuffix('_phaseb');rule,aa,_=ident.split('_');A=int(aa[1:]);N=83;ct=read(OG/f'inputs/{ident}.json')['ciphertext'];hs=x['hits']
  elif item['kind']=='977_language_rank_control':hs=x['without_diagnostics']['hits']+x['with_diagnostics']['hits'];ct=x['ciphertext'];rule=x['rule'];A=x['A'];N=x['N']
  else:
   if not x['hits']:continue
   rule,aa,pi,*tail=p.stem.split('_');A=int(aa[1:]);N=83;ident='_'.join([rule,aa,pi]);kind=tail[-2];inp=ident+('_'+kind if kind.startswith('null')else'');ct=read(OG/f'inputs/{inp}.json')['ciphertext'];hs=x['hits']
  replay(p,hs,ct,rule,A,N)
 for p in sorted((G/'controls').glob('*.json')):
  x=read(p)
  if 'ciphertext'in x:hs=x['beam']['hits']+x['exact972'];ct=x['ciphertext'];rule=x['rule'];A=x['A'];N=x['N']
  else:
   ident=p.stem.removesuffix('_retention').removesuffix('_phaseb');rule,aa,_=ident.split('_');A=int(aa[1:]);N=83;ct=read(OG/f'inputs/{ident}.json')['ciphertext'];hs=x['hits']
  replay(p,hs,ct,rule,A,N)
 rows=read(R/'PILOT_ROWS.json');f=read(R/'PILOT_FREEZE.json')
 for r in rows:
  p=G/f"outputs/{r['plant']}_B{r['B']}_{r['kind']}_{r['rung']}.json";assert sha(p)==r['output_sha256'];z=read(p);assert len(z['hits'])==r['leaves'];inp=r['plant']+('_'+r['kind']if r['kind'].startswith('null')else'');ct=read(OG/f'inputs/{inp}.json')['ciphertext'];truth=read(OG/f"answers/{r['plant']}.json")['source']['plaintext'];correct=[sum(a==b for x,y in zip(h['plaintext'],truth)for a,b in zip(x,y))for h in z['hits']];assert r['selected_correct']==(correct[0]if correct else None);assert r['best_correct']==(max(correct)if correct else None);replay(p,z['hits'],ct,r['rule'],r['A'])
 cells=[]
 for rule in RULES:
  for A in [27,30]:
   rr=[r for r in rows if r['rule']==rule and r['A']==A];ww={g:max(r['B']for r in rr if r['rung']==g)for g in ['0x','1x']};rr=[r for r in rr if r['B']==ww[r['rung']]];counts={g:sum(r['selected_correct']is not None and r['selected_correct']*100>=98*1027 for r in rr if r['kind']=='plant'and r['rung']==g)for g in ['0x','1x']};complete={g:sum(r['rung']==g for r in rr)==6 for g in ['0x','1x']};bad=any(r['leaves']for r in rr if r['kind']!='plant');label='BEAM_LOOSE'if bad else'BEAM_0X'if counts['0x']==2 and complete['0x']else'BEAM_1X'if counts['1x']==2 and complete['1x']else'BEAM_WEAK';cells.append(dict(rule=rule,A=A,label=label,widths=ww))
 assert cells==[{k:c[k]for k in ['rule','A','label','widths']}for c in read(R/'CELL_TABLE.json')['cells']]
 for rel,h in f['source_files'].items():assert sha(ROOT/rel)==h,('FROZEN_SOURCE_CHANGED',rel)
 for rel,h in f['model_files'].items():assert sha(ROOT/rel)==h
 assert sha(G/'ordered.dylib')==f['binary_sha256']
 write(R/'RECOUNT.json',dict(label='RECOUNT_PASS',historical_pins=len(pins),all_historical_pins_unchanged=True,saved_witnesses=witnesses,independent_characters=characters,all_global_and_body_label_histograms=True,all_exact_reencryptions=True,cells=cells,calls=len(rows),rows=certs,frozen_decoder_models_unchanged=True,method='Pinned977 independent inverse-pull initial-card-position replayer, loaded as pure functions without predecessor common modules; independent Python short-rule specification. Every saved972/977/979 leaf/witness is included; zero-leaf pilot calls are explicitly counted as zero.'))
 charge('independent_recount',time.monotonic()-start);checkpoint('stage5_recount_checkpoint',witnesses=witnesses,characters=characters,calls=len(rows))
def manifest():
 paths=sorted(p for p in G.rglob('*')if p.is_file());write(R/'GENERATED_MANIFEST.json',dict(files={str(p.relative_to(ROOT)):dict(sha256=sha(p),bytes=p.stat().st_size)for p in paths},policy='Owned979 ignored generated files only; no cross-clone writes; no private or Eye inputs.'))
def folds():
 import posixpath
 prior=read(R/'FOLD_CLOSE.json')if(R/'FOLD_CLOSE.json').exists()else[]
 rows=prior+fold();ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
 for row in rows:
  original=row['text'].rstrip()
  def link(m):
   target=m[2]
   if target.startswith('../'):target=posixpath.normpath(posixpath.join('pending',target))
   return '['+m[1]+']('+target+')'
  normalized=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,original)
  if original!=normalized:
   if original in text:text=text.replace(original,normalized,1)
   else:assert normalized in text,('FOLD_CONTENT_MISSING',row['path'])
  row['folded_text']=normalized;row['link_rebasing']='notes/pending-relative links rebased to notes; original text/hash retained'
 ledger.write_text(text);write(R/'FOLD_CLOSE.json',rows);checkpoint('stage5_fold_checkpoint',handoffs=len(rows))
if __name__=='__main__':{'recount':recount,'manifest':manifest,'fold':folds}[sys.argv[1]]()
