#!/Users/vycdev/eyeloop/venv/bin/python
"""Fresh anchor and empty output; reproduce main against compact retained pins."""
import datetime as dt, json, hashlib
import pipeline509 as p
from controls509 import prose
from preflight509 import normalize
from collections import Counter

def verify_books():
 inputs=json.loads((p.D/'INPUTS.json').read_text());rows=[]
 for b in inputs['books']:
  raw=__import__('pathlib').Path(b['pin']['path']).read_bytes();assert len(raw)==b['pin']['bytes'] and hashlib.sha256(raw).hexdigest()==b['pin']['sha256']
  alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if b['language']=='fi' else '')+' ';text=normalize(raw.decode('utf8'),b['language']);c=Counter(text);counts=[c[x] for x in alphabet];assert counts==b['counts'] and len(text)==b['normalized_length'];rows.append((b['language'],[x/len(text) for x in counts]))
 for language in ('en','fi'):
  vv=[v for l,v in rows if l==language];mean=[sum(v[i] for v in vv)/len(vv) for i in range(len(vv[0]))];assert mean==inputs['equal_book_probabilities'][language]
 return len(rows)

def main():
 p.START=dt.datetime.now(dt.timezone.utc);assert verify_books()==9;f=json.loads((p.D/'FREEZE.json').read_text())
 for n,h in f['pins'].items():assert p.sha(p.D/n)==h,n
 for n,h in f['inherited'].items():assert p.sha(p.OLD/n)==h,n
 dst=p.G/'reproduction/main';assert not dst.exists()
 rows=p.produce('main',f['main_ids'],f['main_languages'],'reproduction');report=p.compare(rows);expected=json.loads((p.D/'MAIN_REPORT.json').read_text());assert p.canon(report)==p.canon(expected)
 receipt=json.loads((p.D/'REBUILD.json').read_text());assert hashlib.sha256(prose(report).encode()).hexdigest()==receipt['prose_sha256']
 manifest=json.loads((p.D/'GENERATED_MANIFEST.json').read_text());pins={x['path']:x for x in manifest['files']};names=sorted(x.name for x in dst.iterdir());assert len(names)==receipt['scientific_files_compared']
 for n in names:
  ref=pins['generated/run/main/'+n];b=(dst/n).read_bytes();assert len(b)==ref['bytes'] and hashlib.sha256(b).hexdigest()==ref['sha256'],n
 print('PASS: reconstructed',len(names),'scientific files, report and prose')
if __name__=='__main__':main()
