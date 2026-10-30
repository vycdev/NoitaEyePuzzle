#!/Users/vycdev/eyeloop/venv/bin/python
"""Exclusive one-read target measurement after sealed synthetic references."""
import pathlib,json,datetime,hashlib,os,collections
from instrument714 import dense,literal
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1]
seal=json.loads((P/'REFERENCE_SEAL.json').read_text());assert seal['status']=='PASS'
for rel,record in seal['files'].items():
 p=P/rel;assert p.stat().st_size==record['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==record['sha256'],rel
names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];lengths=[98,102,117,101,136,123,118,119,113]
started={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'one loader; nine c1 bodies; remove first marker; no raw hash or fitting','status':'STARTED','reference_seal_sha256':hashlib.sha256((P/'REFERENCE_SEAL.json').read_bytes()).hexdigest()}
with (P/'EYE_STARTED.json').open('x') as f:json.dump(started,f,sort_keys=True);f.write('\n');f.flush();os.fsync(f.fileno())
try:
 with (ROOT/'data/derived/messages.json').open() as f:raw=json.load(f)
 assert all(name in raw['messages'] for name in names)
 bodies=[raw['messages'][name]['values'][1:] for name in names];del raw
 assert [len(b) for b in bodies]==lengths and all(type(x)==int and 0<=x<83 for b in bodies for x in b)
 a=dense(bodies);b=literal(bodies);assert a==b
 tables=[]
 for name,body in zip(names,bodies):
  counter=collections.Counter(zip(body,body[1:]));tables.append({'name':name,'length':len(body),'directed_counts':[[u,v,n] for (u,v),n in sorted(counter.items())]})
 with (P/'TARGET_COUNTS.json').open('x') as f:json.dump({'bodies':tables},f,separators=(',',':'));f.write('\n');f.flush();os.fsync(f.fileno())
 del bodies,tables
 receipt={'status':'PASS','raw_reads':1,'raw_hashes':0,'names':names,'lengths':lengths,'scalar':a,'counter_agreement':True,'counts_saved':True,'fit':False}
 with (P/'TARGET_RECEIPT.json').open('x') as f:json.dump(receipt,f,indent=2,sort_keys=True);f.write('\n')
except BaseException as e:
 with (P/'TARGET_INCOMPLETE.json').open('x') as f:json.dump({'status':'INCOMPLETE','error_type':type(e).__name__,'message':str(e),'no_reread':True},f,indent=2);f.write('\n')
 raise
