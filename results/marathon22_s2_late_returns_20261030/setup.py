from common import *
clock('Stage2 before implementation controls')
# The inherited exact dependency inventory is data, not an executable driver.
prior=json.loads((ROOT/'results/marathon21_source_law_13run_20261029/INPUT_CLOSURE.json').read_text())
paths=[]
for x in prior['files']:
 p=Path(x['path'])
 if 'generated/sources/' in str(p) or '/data/reference_texts/' in str(p) or p.name=='gutenberg_45046_finnish.txt':p=Path('/Users/vycdev/code/NoitaEyePuzzle')/p.relative_to(ROOT)
 # Restrict inherited executable imports to scripts and the two baseline key files.
 if '/scripts/' in str(p) or p.suffix=='.txt' or p==ROOT/'results/marathon18_late_resync_20261029/encoders.cjs' or p==ROOT/'results/canonical_saved_card_census_20261029/counters.py' or p.name=='PROTOCOL.json':paths.append(p)
paths += [ROOT/'results/marathon19_covariant_forgetting_20261029/encoders.cjs',ROOT/'results/sparse_delay_chart_20261029/encoders.cjs',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD_V2.json',ROOT/'results/marathon8b_20261029/FINGERPRINT_CARD.json']
paths=[p for p in paths if p.exists()]
save('INPUT_CLOSURE.json',dict(files=[pin(p) for p in sorted(set(paths))]))
books=[pin(p) for p in paths if p.suffix=='.txt'];assert len(books)==9
save('BOOK_PINS.json',dict(data_root='/Users/vycdev/code/NoitaEyePuzzle',books=books))
# Six scalar v3 card plus four return-shape v5 additions; auxiliary C6/S2/E8 separate.
C=load('counters370',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
save('REFERENCES.json',dict(v3_scalars=C.SCALARS,v5_additions=dict(zip(C.MARGINAL_NAMES,C.PUBLISHED)),auxiliary=dict(C6=32.50913242009129,S2=66,E8=.227),structure_floors=FLOORS,source='Published canonical scalar definitions; fixed reference constants only. No Eye array, map or actual-key fitting.'))
save('TOY_PROTOCOL.json',dict(namespace=370000000,arms=ARMS,random_small_cases_per_arm=120,cells=[[6,2],[7,3],[9,4]],length=80,conditional_covariance='Every N5/A2 face permutation, every 3-input history and every 6-input common word from complete sigma-related states with mapped previous faces: exact expected isomorph rate1.',reachable_passages='Fixed N6/A2 key, every ordered length2 prefix pair and every common length8 word; compare live partial injection with equality kernel and independent physical oracle. No universal burn3 premise.',mismatch='drop arm on mechanical or predicted conditional covariance mismatch; arbitrary-prefix rates are descriptive, not a promised1.'))
