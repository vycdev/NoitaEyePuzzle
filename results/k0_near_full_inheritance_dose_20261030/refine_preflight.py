"""Pre-pilot completion of provenance and explicit count-mutant witnesses."""
from pathlib import Path
import json,hashlib,shutil,datetime
P=Path(__file__).resolve().parent;G=P/'generated';S=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/fine_inheritance_dose_forward_20261030')
x=json.loads((P/'AUTHENTICATION.json').read_text());x['endpoint_definitions']={}
for lane,folder,files in [(6,'k0_source_order_equivalence_v2_20261030',['FREEZE.json','generate.cjs','REPRODUCE.md']),(8,'inheritance_dose_curve_20261030',['PROTOCOL.json','generate.cjs','REPRODUCE.md'])]:
 for name in files:
  src=Path(f'/Users/vycdev/code/NoitaEyePuzzle-lane{lane}/results/{folder}/{name}');b=src.read_bytes();x['endpoint_definitions'][str(src)]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()};dst=G/'endpoint_definitions'/f'{lane}_{name}';dst.parent.mkdir(exist_ok=True);dst.write_bytes(b)
manifest=json.loads((S/'GENERATED_MANIFEST.json').read_text())['files'];entry=manifest['generated/main/packets.jsonl'];assert entry=={k:x['controls']['624'][k] for k in ('bytes','sha256')};x['624_packet_manifest_authenticated']=True
(P/'AUTHENTICATION.json').write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
shutil.copyfile(P/'CONTROLS.json',G/'prepilot_controls_version1.json')
f=P/'run.py';s=f.read_text();s=s.replace("generate('endpoint_controls',[tid],True)","generate('endpoint_controls_'+(sys.argv[2] if len(sys.argv)>2 else 'v1'),[tid],True)")
s=s.replace("# Real nine-body 624 low/high pair",'''# Actual one-coordinate count mutant, at a noncoincident selected donor.
 mutant=copy.deepcopy(b);cc=next(c for c in mutant['carriers'] if c['dose']==90);i=0;order=mutant['orders'][i];j=next(j for j in order[:90*len(order)//100] if mutant['nat'][i][j]!=mutant['indep'][i][j]);before=cc['pt'][i][:];cc['pt'][i][j]=mutant['indep'][i][j]
 check('mask_count_numeric_witness',sum(x!=y for x,y in zip(before,cc['pt'][i])),1)
 try:sources.audit(mutant,BOOKS);caught=False
 except AssertionError:caught=True
 check('mask_count_mutant_caught',caught,True)
 # Real nine-body 624 low/high pair''')
s=s.replace("check('canonical_fixture_rebuild',report.render(json.loads(json.dumps(fixtures))),[j,md] if False else (j,md))","check('canonical_fixture_rebuild_sha256',hashlib.sha256(''.join(report.render(json.loads(json.dumps(fixtures)))).encode()).hexdigest(),hashlib.sha256((j+md).encode()).hexdigest())")
s=s.replace("main_plus_validation=r['seconds']*4+rp['seconds']*4", "main_plus_validation=r['seconds']*8+rp['seconds']*4")
s=s.replace("'seconds':time.monotonic()-start}","'key_generation_attempts':[{'trial':b['trial'],'TC':b['carriers'][0]['key']['attempts'],'RA12':b['carriers'][0]['key']['core_attempts']} for b in bs],'source_cap':100000,'TC_cap_per_letter':10000,'RA12_cap_per_letter':100000,'outcome_replacements':0,'seconds':time.monotonic()-start}")
f.write_text(s)
# Authenticate book normalization independently, preserving original raw pins.
import re
books=json.loads((G/'books.json').read_text());spec=json.loads((G/'factory/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books'];counts=[]
for b,defn in zip(books,spec):
 raw=(G/'factory'/defn['path']).read_text();m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',raw,re.I)
 if m:raw=raw[m.end():]
 raw=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',raw,flags=re.I)[0];text=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',raw.upper()).strip();assert text==b['text'];counts.append({'book':defn['book'],'characters':len(text),'language':b['language']})
(P/'BOOK_NORMALIZATION.json').write_text(json.dumps({'status':'PASS','independent_python_normalization':counts},indent=2)+'\n')
(P/'PREFLIGHT_VERSIONS.json').write_text(json.dumps({'version1':'generated/prepilot_controls_version1.json','version2':'CONTROLS.json','reason':'Pre-pilot strengthening: explicit one-coordinate donor-count mutant and independent book normalization; tighten conservative validation forecast; compact full-writer equality witness to hashes. No pilot/main data generated or consulted. No numerical disagreement in version1.','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
