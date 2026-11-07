"""Independent literal table replay, and compact own-child resource audit."""
from fs1182_common import *
import struct
_ns=dict(globals());defs(ROOT/'scripts/m102_1181_physical.py',{'physical'},_ns);literal_physical=_ns['physical']

def binary_spec(path):
 raw=Path(path).read_bytes();at=0
 def ints(n):
  nonlocal at
  x=struct.unpack_from('<'+'i'*n,raw,at);at+=4*n;return list(x)
 M,A,S,C,K,inj=ints(6);T=[ints(A) for _ in range(S)];N=[ints(A) for _ in range(S)];charts=[ints(M) for _ in range(C)];domains=[]
 for _ in range(M):domains.append(int.from_bytes(raw[at:at+16],'little'));at+=16
 seg=[]
 for _ in range(K):seg.append([ints(3) for _ in range(ints(1)[0])])
 assert at==len(raw)
 return dict(M=M,A=A,T=T,N=N,charts=charts,domains=domains,segments=seg,inject=bool(inj))

def generic(sp,rr):
 if rr.get('status')!='SAT':return 0
 q=rr['q'];assert len(q)==sp['M'];assert not sp.get('inject',True) or len(set(q))==sp['M'];cells=0
 for g,x in enumerate(q):assert 0<=x<sp['M'] and (sp['domains'][g]>>x)&1 if 'domains' in sp else 0<=x<sp['M']
 assert len(sp['segments'])==len(rr['segments'])
 for obs,text in zip(sp['segments'],rr['segments']):
  assert len(obs)==len(text);state=0
  for (g,c,crib),a in zip(obs,text):
   assert 0<=a<sp['A'] and (crib<0 or crib==a);coordinate=sp['T'][state][a];printed_coordinate=sp['charts'][c][coordinate];assert printed_coordinate==q[g];state=sp['N'][state][a];cells+=1
 return cells

def replay_wrapped(ip,op):
 sp=read(ip);rr=read(op);keys=0;cells=0
 for w in rr.get('witnesses',[]):
  assert literal_physical(sp['name'],w['key'],w['plaintext'])==prefix(sp['ct'],w['horizon']);keys+=1;cells+=w['horizon']
 if rr.get('status')=='SAT' and 'q' in rr and 'native_spec' in sp:cells+=generic(sp['native_spec'],rr);keys+=1
 return keys,cells

def replay(eye=False):
 keys=0;cells=0;files=0;pins=[]
 for op in sorted((G/'outputs').glob('*.json')):
  iseye=op.name.startswith('eye_')
  if iseye!=eye:continue
  if op.name.endswith('.native.json'):
   bp=G/'inputs'/op.name.replace('.native.json','.bin');rr=read(op)
   if rr.get('status')=='SAT':cells+=generic(binary_spec(bp),rr);keys+=1
   files+=1;pins.append(pin(op));continue
  ip=G/'inputs'/op.name
  if not ip.exists():continue
  sp=read(ip)
  if not ('native_spec' in sp or ('name' in sp and 'ct' in sp)):continue
  k,c=replay_wrapped(ip,op);keys+=k;cells+=c;files+=1;pins.extend([pin(ip),pin(op)])
 return dict(status='PASS',keys_replayed=keys,characters_replayed=cells,files_checked=files,files=pins,scope='All returned native keys plus all wrapper physical witnesses. Forwarded native prepass objects are duplicate receipts of checked .native.json results. Literal physical83-label replay is extracted from the independent frozen1181checker; generic reduced replay is scalar and separate from all solver implementations.')

def resources():
 rows=[]
 for p in sorted(R.glob('CHILDREN1182*.jsonl')):rows.extend(json.loads(s) for s in p.read_text().splitlines())
 assert all(x['reaped'] for x in rows);assert len({x['tag'] for x in rows})==len(rows)
 production=[x for x in rows if not x['tag'].startswith('preflight')]
 return dict(status='PASS',owned_children=len(rows),all_reaped=True,production_peak_rss_bytes=max(x['peak_rss_bytes'] for x in production),all_production_under6GiB=all(x['peak_rss_bytes']<=6*1024**3 for x in production),reasons=dict(collections.Counter(x['reason'] for x in rows)),production_reasons=dict(collections.Counter(x['reason'] for x in production)),workers=2,library_threads=1,monitor='libproc direct owned PID and wait4; no ps/top, no unrelated process access',logs=[dict(tag=x['tag'],log=x['log'],receipt=x['receipt']) for x in rows])

if __name__=='__main__':
 clock('stage5_replay_start');r=replay();write(G/'outputs/replay_synthetic_full.json',r);write(R/'REPLAY1182.json',{k:v for k,v in r.items() if k!='files'}|dict(manifest=pin(G/'outputs/replay_synthetic_full.json'),Eye_receipt=pin(R/'EYE_REPLAY1182.json') if (R/'EYE_REPLAY1182.json').exists() else None));write(R/'RESOURCES_BEFORE_REPLAY_EXIT1182.json',resources());clock('stage5_replay_complete')
