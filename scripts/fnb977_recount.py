"""Independent physical-position decoder and saved-witness recount; no Eye IO."""
from fnb977_common import *
from fnc972_reference import maps
from collections import Counter

def physical(h,ct,rule,A,N=83):
 """Track each initial card's current position, opposite to C++ backwards paths."""
 q=h['q'];assert sorted(q)==list(range(N));word=h['word'];assert len(word)==6 and all(0<=a<A for a in word)
 acts=maps(rule,A,word,N);inverses=[[p.index(i)for i in range(N)]for p in acts]
 bank={N*a//A:a for a in range(A)};labels=[q.index(p)for p in range(N)];decoded=[];emitted=[]
 for row in ct:
  where=list(range(N));text=[];body=[]
  for t,c in enumerate(row):
   site=where[q[c]];assert site in bank,('ILLEGAL_READER',rule,A,t,site)
   a=(bank[site]-sum(x+1 for x in text[-3:]))%A;text.append(a)
   # Explicit last-three-before-current calculation avoids slice ambiguity at
   # short prefixes and never uses the saved plaintext to drive this decoder.
   reader=N*((a+sum(x+1 for x in text[max(0,len(text)-4):-1]))%A)//A
   body.append(labels[where.index(reader)])
   inv=inverses[text[t-3]]if t>=3 else[(p-1)%N for p in range(N)]
   where=[inv[p]for p in where]
  decoded.append(text);emitted.append(body)
 assert decoded==h['plaintext'],'SAVED_TEXT_DIFFERS_FROM_POSITION_DECODE'
 assert emitted==ct,'POSITION_REENCRYPT_DIFFERS'
 # Recount every label, both aggregate and body by body, from regenerated text.
 assert Counter(sum(emitted,[]))==Counter(sum(ct,[]))
 assert all(Counter(x)==Counter(y)for x,y in zip(emitted,ct))
 return dict(characters=sum(map(len,ct)),labels=len(set(sum(ct,[]))),body_histograms=True,exact_reencrypt=True)

def main():
 checkpoint('stage5_recount_before');t=time.monotonic();rows=[];witnesses=0;characters=0;seen=[]
 # All frozen972 bytes, including every original witness, remain unchanged.
 pins=read(R/'PINS.json')['files']
 for rel,item in pins.items():assert sha(ROOT/rel)==item['sha256'],('HISTORICAL_PIN_CHANGED',rel)
 for p in sorted((OG/'outputs').glob('*.json')):
  z=read(p);parts=p.stem.split('_');rule,aa,pi=parts[:3];A=int(aa[1:]);ident='_'.join(parts[:3]);suffix='_'.join(parts[3:]);inp=ident+('_'+suffix if suffix.startswith('null')else'')
  if not z.get('hits'):continue
  ct=read(OG/f'inputs/{inp}.json')['ciphertext']
  for h in z['hits']:
   cert=physical(h,ct,rule,A);witnesses+=1;characters+=cert['characters']
  rows.append(dict(path=str(p.relative_to(ROOT)),kind='preserved972_witnesses',witnesses=len(z['hits']),exact=True))
 # Fresh977 reduced comparisons include both output sets; recount all saved
 # beam and972-reference witnesses, including alias duplicates as saved.
 for p in sorted((G/'controls').glob('*.json')):
  x=read(p)
  if 'ciphertext'in x:
   hs=x['beam']['hits']+x['exact972'];ct=x['ciphertext'];rule=x['rule'];A=x['A'];N=x['N']
  else:
   ident=p.stem.removesuffix('_retention');rule,aa,pi=ident.split('_');A=int(aa[1:]);N=83;ct=read(OG/f'inputs/{ident}.json')['ciphertext'];hs=x['hits']
  for h in hs:
   cert=physical(h,ct,rule,A,N);witnesses+=1;characters+=cert['characters']
  rows.append(dict(path=str(p.relative_to(ROOT)),kind='977_control',witnesses=len(hs),exact=True))
 for p in sorted(G.glob('controls_rank_A*.json')):
  x=read(p);hs=x['without_diagnostics']['hits']+x['with_diagnostics']['hits']
  for h in hs:
   cert=physical(h,x['ciphertext'],x['rule'],x['A'],x['N']);witnesses+=1;characters+=cert['characters']
  rows.append(dict(path=str(p.relative_to(ROOT)),kind='977_language_rank_control',witnesses=len(hs),exact=True))
 # Original plants are independent full-size legality witnesses, not recoveries.
 for rule in RULES:
  for A in [27,30]:
   for pi in range(2):
    ident=f'{rule}_A{A}_{pi}';ans=read(OG/f'answers/{ident}.json');ct=read(OG/f'inputs/{ident}.json')['ciphertext'];h=dict(word=ans['word'],q=ans['q'],plaintext=ans['source']['plaintext']);cert=physical(h,ct,rule,A);witnesses+=1;characters+=cert['characters']
    seen.append(dict(plant=ident,labels=cert['labels'],all1027_characters=True))
 calls=read(R/'PILOT_ROWS.json');f=read(R/'PILOT_FREEZE.json');menus=read(OG/'MENU.json')['alphabets']
 for r in calls:
  name=f"{r['plant']}_B{r['B']}_{r['kind']}_{r['rung']}";p=G/f'outputs/{name}.json';assert sha(p)==r['output_sha256'];z=read(p);assert len(z['hits'])==r['leaves']
  inp=r['plant']+('_'+r['kind']if r['kind'].startswith('null')else'');ct=read(OG/f'inputs/{inp}.json')['ciphertext'];ans=read(OG/f"answers/{r['plant']}.json");truth=ans['source']['plaintext'];correct=[]
  for h in z['hits']:
   cert=physical(h,ct,r['rule'],r['A']);witnesses+=1;characters+=cert['characters'];correct.append(sum(a==b for x,y in zip(h['plaintext'],truth)for a,b in zip(x,y)))
  assert r['selected_correct']==(correct[0]if correct else None)and r['best_correct']==(max(correct)if correct else None)
  rows.append(dict(path=str(p.relative_to(ROOT)),kind='977_pilot',witnesses=len(z['hits']),exact=True))
 # Independently rebuild every label from saved row-level outcomes.
 cells=[]
 for rule in RULES:
  for A in [27,30]:
   rs=[r for r in calls if r['rule']==rule and r['A']==A and r['B']==max(f['widths'])]
   bad=any(r['leaves']for r in rs if r['kind']!='plant')
   counts={g:sum(r['selected_correct']is not None and r['selected_correct']*100>=98*1027 for r in rs if r['kind']=='plant'and r['rung']==g)for g in ['0x','1x']}
   label='BEAM_LOOSE'if bad else'BEAM_0X'if counts['0x']==2 else'BEAM_1X'if counts['1x']==2 else'BEAM_WEAK';cells.append(dict(rule=rule,A=A,label=label))
 original=read(R/'CELL_TABLE.json')['cells'];assert[(c['rule'],c['A'],c['label'])for c in cells]==[(c['rule'],c['A'],c['label'])for c in original]
 for m in read(R/'MODELS.json')['models']:assert sha(ROOT/m['path'])==m['sha256']
 for rel,h in f['source_files'].items():assert sha(ROOT/rel)==h,('FROZEN_SOURCE_CHANGED',rel)
 assert sha(G/'beam.dylib')==f['binary_sha256']
 write(R/'RECOUNT.json',dict(label='RECOUNT_PASS',historical_pins=len(pins),all_historical_pins_unchanged=True,saved_witnesses=witnesses,independent_characters=characters,all_body_and_global_label_histograms=True,all_exact_reencryptions=True,plant_labels=seen,cells=cells,calls=len(calls),rows=rows,method='Independent initial-card position updates through inverse physical pulls; no C++ beam or972decoder called. Python short-rule permutation specification reused, separately authored from C++ ordering.',frozen_sources_models_binary_unchanged=True))
 charge('independent_recount',time.monotonic()-t);checkpoint('stage5_recount_checkpoint',witnesses=witnesses,characters=characters,calls=len(calls))
if __name__=='__main__':main()
