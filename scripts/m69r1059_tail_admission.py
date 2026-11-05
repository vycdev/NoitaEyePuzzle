"""Frozen exact-crib A4/A27 Kalevala tail admission; no tolerant/BLK4 layer."""
from m69r1059_audit import ROOT,R,G,read,sha,digest
import os,json,importlib.util
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113];SHAPE=[30,30,30,6,11,6,25,25,25]

def require(ok,reason):
 if not ok:raise ValueError('REFUSED1059: '+reason)
def mapped(row):return row[:]
def physical_module():
 path=G/'tail_package/physical.py';pkg=read(R/'TAIL_PACKAGE1059.json');require(sha(path)==pkg['payload_hashes'][str(path.relative_to(ROOT))],'physical hash')
 spec=importlib.util.spec_from_file_location('tail_physical1059',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def validate_packet(raw,A,unused=None):
 w=raw.split();require(len(w)>=9,'short packet');N,A0,B,WA=map(int,w[:4]);cap=float(w[4]);limit,mode,fault,skip=map(int,w[5:9]);i=9;domains=[]
 for _ in range(4):
  n=int(w[i]);i+=1;domains.append(list(map(int,w[i:i+n])));i+=n
 fixed=list(map(int,w[i:i+83]));i+=83;ct=[];crib=[]
 for _ in range(B):
  n,m=map(int,w[i:i+2]);i+=2;ct.append(list(map(int,w[i:i+n])));i+=n;crib.append(list(map(int,w[i:i+m])));i+=m
 require(i==len(w),'trailing data');require(A==A0==WA==27 and N==83 and B==9,'framing/alphabet')
 require(cap==60 and limit==1000 and mode==0 and fault==0 and skip==-1,'cap/limit/exact mode')
 require(domains==[list(range(27)),list(range(27)),[0],[0]]and fixed==[-1]*83,'keyword/naming')
 require(list(map(len,ct))==L and list(map(len,crib))==SHAPE,'body/crib lengths')
 require(all(0<=v<83 for b in ct for v in b)and all(0<=v<27 for b in crib for v in b),'symbols')
 return dict(N=N,A=A,B=B,WA=WA,cap=cap,limit=limit,mode=mode,fault=fault,skip=skip,domains=domains,fixed=fixed,ct=ct,crib=crib)

def check_witness(h,p,physical):
 require(sorted(h.get('q',[]))==list(range(83))and len(h.get('w',[]))==4 and all(h['w'][i]in p['domains'][i]for i in range(4)),'legal key')
 require(list(map(len,h.get('text',[])))==L and all(0<=v<27 for b in h['text']for v in b),'text shape')
 require(physical.encrypt('M61_A4',h['w'],h['q'],h['text'],27)==p['ct'],'independent nine-body re-encryption')
 require(physical.decode('M61_A4',h['w'],h['q'],p['ct'],27)==h['text'],'independent nine-body decode')
 require(all(b[:len(c)]==c for b,c in zip(h['text'],p['crib'])),'exact crib')
 return dict(w=h['w'],q=h['q'],text=h['text'],full_bodies=[''.join(ABC[v]for v in b)for b in h['text']],reencrypted_all_nine=True,characters=1027)

def preflight():
 pkg=read(R/'TAIL_PACKAGE1059.json');require(pkg['status']=='FROZEN','package status')
 for p,h in pkg['metadata'].items():require(sha(ROOT/p)==h,'metadata hash '+p)
 for p,h in pkg['payload_hashes'].items():require(sha(ROOT/p)==h,'payload/menu hash '+p)
 gate=read(ROOT/'results/marathon72_1002_20261104/GATE_RESULT1002.json');require(gate['arms']==[dict(A=27,passed=True,recoveries=4,total=4)],'gate admission')
 manifest=read(G/'tail_package/SHARDS.json');require(len(manifest['shards'])==972 and manifest['real']==485718,'tail domain')
 return pkg,manifest

def replay_plan(path,validate):
 pkg,_=preflight();spec=read(path);require(spec['mode']=='COMPLETED1002_REPLAY','historical only');jobs=[]
 for i,item in enumerate(spec['calls']):
  require(sha(ROOT/item['input_path'])==item['input_sha256']and sha(ROOT/item['output_path'])==item['output_sha256'],'historical call pin')
  raw=(ROOT/item['input_path']).read_text();validate(raw,27)
  jobs.append(dict(name=f'replay_{i:06d}_{item["source_name"]}',source_name=item['source_name'],A=27,kind='replay',arm='A4_A27_R0',raw_input=raw,reference_output_path=item['output_path'],reference_output_sha256=item['output_sha256']))
 return jobs

def production_plan(packet):
 pkg,manifest=preflight();controls=read(R/'TAIL_CONTROLS1059.json');require(controls['status']=='PASS','FAILED_CONTROL')
 for p,h in controls['execution_hashes'].items():require(sha(ROOT/p)==h,'untested execution code '+p)
 for p,h in controls['receipts'].items():require(sha(ROOT/p)==h,'changed control receipt '+p)
 shard=int(os.environ['M69R1059_SHARD']);phase=os.environ['M69R1059_PHASE'];require(phase in ['null0','null1','null2','null3','parent'],'phase')
 item=manifest['shards'][shard];path=ROOT/item['path'];require(sha(path)==item['sha256'],'shard menu hash');es=read(path)
 ct=read(G/'tail_package/PACKETS.json')[phase]['ciphertext'];jobs=[]
 for i,e in enumerate(es):
  jobs.append(dict(name=f'{phase}_s{shard:04d}_{i:05d}_{e["kind"]}',A=27,arm='A4_A27_R0',kind='null'if phase!='parent'else e['kind'],rank=e['rank'],entry_id=e['id'],raw_input=packet(27,ct,[[ABC.index(c)for c in b]for b in e['prefixes']])))
 return jobs
