from ct1085_measure import *

def deck_join(seed,corpus):
 (pt,prov),copies=base_source(seed,corpus);rng=random.Random(seed+5000);joins=[]
 pt[1][29:32]=pt[0][29:32];pt[1][37:49]=pt[0][37:49]
 for start,end in [(24,29),(32,37)]:
  ref=pt[0][start:end]
  for attempt in range(100000):
   off=rng.randrange(len(corpus)-4);part=[ABC.index(c)for c in corpus[off:off+5]]
   if part[-1]==ref[-1]and all(a!=b and a%2==b%2 for a,b in zip(part[:4],ref[:4]))and(start!=24 or part[0]!=pt[2][24]):
    pt[1][start:end]=part;joins.append(dict(start=start,offset=off,attempts=attempt+1));break
  else:raise RuntimeError('Frozen100000parity bridge attempts exhausted')
 ct=encode('TOPDECK',0,pt);assert structural(ct)['mask49']and structural(ct)['forks']==36
 return pt,dict(base_windows=prov,bridges=joins),copies

def main():
 clock('stage2_before')
 proposal=[]
 for m in DESIGNS:
  proposal.append(dict(model=m,novelty='EXTENSION'if m=='TOPDECK'else'SCOPED_NEW_RECIPE',relation='TC-style bank/deck primitive; parity-port specialization, no claim to invent decks'if m=='TOPDECK'else'UnderlyingSUM83/RINGSTEP duplicated, but fixed body/time chart register changes complete legality under one global free naming. Not a new abstract group.',recipe='TOPDECK bank3a, outputD(bank[a]), D<-D composed C or(1 4)C by rank parity'if m=='TOPDECK'else f'{m}: z<-z+a+1mod83, common resetq; output sigma(z)before49, sigma(phi_body(z))afterward. Exact chart is frozen in ct1085_models.py.',comparison1058='1058paid finite affine/dihedral/block/deck recipes share reset and have no free naming/public body-chart register. Small-group conditional obstructions do not apply toS83/A83; all-copy premise is never enforced. Existing TC primitive retained only for comparison.'if m!='SLEEVE'else'Conjugated translations with sparse nonlinear body charts; S83 envelope rather than1058small groups. Test actual noncommuting coverage.'))
 write(R/'NOVELTY1085.json',dict(proposals=proposal,reviewed_notes=['MARATHON85_20261105.md','STEPTABLE_20261105.md','MARATHON86_20261105.md','NONABELIAN_20261105.md','COPY_PREMISE_20261105.md','COPY_CORES_20261105.md','REDTEAM_INVARIANT_20261105.md','BESTFIRST_20261105.md'],no1083implementation_or_outputs=True))
 write(R/'DESIGN_FREEZE1085.json',dict(before_design_plants=True,proposals=proposal,models=pin(ROOT/'scripts/ct1085_models.py'),source=pin(ROOT/'scripts/ct1085_measure.py'),deck_source=pin(Path(__file__)),seeds={m:[1085020000+100*i+k for k in range(4)]for i,m in enumerate(DESIGNS)},books='Four exposed diagnosis books, new seeds; development only. Recovery uses fresh disjoint books.',source_law='One source/key draw,1079verbatim five-character bridges for register designs; parity-preserving verbatim bridges for deck. No source/key/seed redraw from design-screen outcomes.',criteria=dict(copies_found=12,detected=18,non_identity=18,merged=12,closures=7,noncommuting=119,pearson_ceiling=180,labels=83,doubles=0,mask49=True,forks=36),admission='At least3/4 developmental packets meet every criterion. Keep at most top2 among BRAID/TRIAD/SLEEVE by number passing then total noncommuting then name. TOPDECK is a duplicate primitive control and remains a design/identifiability comparison, not a fresh Eye family. Screen failure ranks or defers; never excludes Eye legality.',transport_weak='Stage1 positive power failure preserved; use914algebra, not failed Stage1 machine comparisons, as theoretical design input.'))
 checkpoint('freeze four copy transporting designs and invariant source screen')
 books=read(R/'BRAID_diagnosis_SOURCE1085.json')['books'];rows=[]
 for mi,m in enumerate(DESIGNS):
  cases=[]
  for k,b in enumerate(books):
   seed=1085020000+100*mi+k;corpus=(ROOT/b['normalized']['path']).read_text()
   try:
    if m=='TOPDECK':pt,prov,copies=deck_join(seed,corpus);q=0
    else:(pt,prov),copies=ring_join(seed,corpus);q=random.Random(seed).randrange(83)
    sig=list(range(83));random.Random(seed+3000).shuffle(sig);ct=encode(m,q,pt,sig);ms,h=measures(ct,copies);checks=dict(copies_found=ms['copies_found']>=12,detected=ms['detected']>=18,non_identity=ms['non_identity']>=18,merged=ms['merged']>=12,closures=ms['closures']>=7,noncommuting=ms['noncommuting']>=119,flat=ms['pearson']<=180,labels=ms['labels']==83,doubles=ms['doubles']==0,mask=ms['mask49'],forks=ms['forks']==36,lengths=ms['lengths']);ap=G/f'design/{m}{k}.json';write(ap,dict(seed=seed,book=b['book'],model=m,q=q,naming=sig,plaintext=pt,provenance=prov,ciphertext=ct,copies=copies,hits=h));cases.append(dict(seed=seed,book=b['book'],metrics=ms,checks=checks,pass_=all(checks.values()),artifact=pin(ap)))
   except RuntimeError as e:cases.append(dict(seed=seed,book=b['book'],pass_=False,error=str(e)))
  rows.append(dict(model=m,passes=sum(z['pass_']for z in cases),cases=cases));print('DESIGN',m,rows[-1]['passes'],[(c.get('metrics',{}).get('copies_found'),c.get('metrics',{}).get('noncommuting'))for c in cases],flush=True)
 eligible=sorted([r for r in rows if r['model']!='TOPDECK'and r['passes']>=3],key=lambda r:(-r['passes'],-sum(c.get('metrics',{}).get('noncommuting',0)for c in r['cases']),r['model']));kept=[r['model']for r in eligible[:2]]
 write(R/'PROPOSALS1085.json',dict(before_recovery_plants=True,kept=kept,rows=rows,freeze=pin(R/'DESIGN_FREEZE1085.json'),verdicts={r['model']:'KEEP'if r['model']in kept else'DUPLICATE_CONTROL'if r['model']=='TOPDECK'else'DESIGN_SCREEN_WEAK'for r in rows},no_eye_exclusion=True));clock('stage2_complete',kept=kept);checkpoint('record invariant screen and keep only prospectively qualified designs')
if __name__=='__main__':main()
