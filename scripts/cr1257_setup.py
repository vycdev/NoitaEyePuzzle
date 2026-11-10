from cr1257_common import *
(G/'.gitignore').write_text('*\n')
clock('stage0_before')
paths=['results/overlap_1251_20261110/'+n+'.json'for n in ('REBUILT_CONTRACT','WINDOWS','CENSUS_S3','CENSUS_U')]+['results/commute_backbone_1252_20261110/'+n+'.json'for n in ('SURVIVORS','SOURCES','PINS')]+['scripts/'+n for n in ('oc1251_common.py','oc1251_closure.py','oc1251_fast.cpp','cb1252_common.py','cb1252_exact.py','cb1252_controls.py')]
pins=[pin(ROOT/p)for p in paths]
for p in pins[:4]:assert p['source_commit'].startswith('e993ae0e5')
for p in pins[4:7]:assert p['source_commit'].startswith('8e4609554')
sources=read(ROOT/'results/commute_backbone_1252_20261110/SOURCES.json')
for b in sources['books']:
 p=ROOT/b['normalized']['path'];assert pin(p,False)['sha256']==b['normalized']['sha256'];shutil.copyfile(p,G/(b['language']+'.normalized.txt'))
dump('PINS',dict(start_utc=START.isoformat(),pins=pins,sources=sources,prior_exposure='All-nine public ciphertext and earlier copy measurements exposed; no held-out Eye prediction or key fitting.',input_allowlist=paths+['data/derived/messages.json','generated/cb1252/en.normalized.txt','generated/cb1252/fi.normalized.txt'],owned=['scripts/cr1257_*','generated/cr1257','results/commute_release_1257_20261110','notes/COMMUTEREL_20261110.md','notes/EYE_FACTS.md','notes/pending/step1257_IDEAS_ROWS.md']))
clock('stage0_complete')
