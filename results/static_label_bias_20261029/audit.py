from pathlib import Path
import json,hashlib,sys
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
def pin(path):
 p=Path(path).resolve();b=p.read_bytes();return {'path':str(p),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
def record(path):
 z=pin(path);p=OUT/'PROVENANCE.json';a=json.loads(p.read_text()) if p.exists() else {'inputs':[]}
 if not any(x['path']==z['path'] and x['sha256']==z['sha256'] for x in a['inputs']):a['inputs'].append(z);p.write_text(json.dumps(a,indent=2)+'\n')
 return z
def read(path):
 record(path);return Path(path).read_text()
if __name__=='__main__':
 for f in sys.argv[1:]:print('\nFILE '+f+'\n'+read(f))
