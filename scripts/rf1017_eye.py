"""Admitted relation-form Eye runs, Finnish first; nulls exhaust before eyes."""
from rf1017_common import *
from rf1017_gate import checkfreeze
from rf1017_freeze import effective
from rf1017_relation import run
from rf1017_nulls import null904
from rf1017_physical import replay,decode
import shutil,urllib.request
def v3prepare():
 from rf1017_v3 import features,independent_features
 old=ROOT/'results/small_key_gate_20261102';pins=read(old/'BOOKS.json')
 for bid in [11,84]:
  row=next(z for z in pins['rows']if z['book']==bid);dest=G/'books'/f'text{bid}.txt';src=old/f'generated/text{bid}.txt'
  if not dest.exists():
   if src.exists():shutil.copyfile(src,dest)
   else:
    raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():b.start()].lower()).split()))
  assert sha(dest)==row['normalized_sha256']
 text=(G/'books/text11.txt').read_text();pt=[[ABC[27].index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(OFF,L)];a=features(pt);b=independent_features(pt)
 for k in a:
  if type(a[k])in[int,float]:assert abs(a[k]-b[k])<1e-7
  else:assert a[k]==b[k]
 write(R/'SCORER1017.json',dict(passed=True,equations_sha256=sha(ROOT/'scripts/m74g_1014_v3.py'),owned_sha256=sha(ROOT/'scripts/rf1017_v3.py'),control=a,independent=b,Finnish='same1014 transliterated A27v3 report-only; literal text review required'))
 return features

def inspect(h,ct,A,features):
 assert replay('M61_A4',h['w'],h['q'],h['text'],ct,A)==1027 and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
 texts=[''.join(ABC[A][a]for a in b)for b in h['text']];pt=h['text']if A==27 else[[ABC[27].index(c)for c in b.translate(str.maketrans({'ä':'a','å':'a','ö':'o'}))]for b in texts]
 return dict(w=h['w'],q=h['q'],text=texts,free_positions={str(b):[dict(t=t,letter=texts[b][t])for t in ts]for b,ts in[(0,range(24,28)),(1,range(24,28)),(2,range(24,30))]},reencrypted_characters=1027,v3=features(pt))

def main():
 clock('stage3_before');f=checkfreeze();allowed=read(R/'GATE_RESULT1017.json')['authorized'];arms=[];drafts=[]
 if not allowed:
  arms=[dict(A=A,status='NOT_RUN_GATE_FAILED',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0,complete=False)for A in[30,27]]
  write(R/'EYE_RESULT1017.json',dict(arms=arms,packet_read=False));write(R/'REQUEST_DRAFT_1017.json',dict(unsubmitted=True,arms=[dict(A=A,reason='OWNER_GATE_NOT_PASSED',remaining_null_ranks={str(i):list(range(len(effective(A))))for i in range(4)},remaining_eye_ranks=list(range(len(effective(A)))))for A in[30,27]]));clock('stage3_no_authorization');return
 features=v3prepare();assert not(R/'EYE_ACCESS1017.json').exists();write(R/'EYE_ACCESS1017.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads=1,allowed=allowed,gate_sha256=sha(R/'GATE_RESULT1017.json'),prediction='Does the frozen relation-form union admit a complete legal nine-message puzzle text? All relationships prior all-nine facts; no heldout structural claim.'))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==f['eye_packet_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names];validate_framing(ct)
 assert all(ct[0][t]!=ct[1][t]for t in range(24,28))and ct[0][28]==ct[1][28]
 write(G/'EYE_INPUT1017.json',dict(ciphertext=ct,source_sha256=f['eye_packet_sha256']));write(R/'EYE_INPUT_SEAL1017.json',dict(sha256=sha(G/'EYE_INPUT1017.json'),raw_reads=1))
 for A in[30,27]:
  if A not in allowed:
   arms.append(dict(A=A,status='NOT_RUN_GATE_FAILED',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0,complete=False));continue
  clock('stage3_arm_before',A=A);start=time.monotonic();es=effective(A);rows=[];nulls=[];certs=[];halt=None;candidates=[]
  j=[27,30].index(A)
  for i in range(4):
   nul,cert=null904(ct,1017900000+4*j+i);assert nul is not None,cert
   assert [a==b for a,b in zip(nul[0],nul[1])]==[a==b for a,b in zip(ct[0],ct[1])];certs.append(cert);nulls.append(nul)
  write(R/f'EYE_NULL_CERTIFICATES_A{A}_1017.json',certs)
  def fits():return time.monotonic()-start+f['cap_seconds']<=2400 and elapsed()+f['cap_seconds']<12000 and elapsed()+f['cap_seconds']+1200<13200
  for i,nul in enumerate(nulls):
   for k,e in enumerate(es):
    if not fits():halt='40_MINUTE_OR_STAGE3_BUDGET_DURING_NULLS';break
    s,hs=run(f'EYE_A{A}_n{i}_m{k:03}',nul,e['known'],A,cap=f['cap_seconds']);rows.append(dict(kind='null',null=i,index=k,labels=e['labels'],**s))
    if hs:candidates.extend(dict(call=s['name'],kind='null',**inspect(h,nul,A,features))for h in hs);halt='NULL_KEY';break
    if not s['exhaustive']or s['status']!='EMPTY':halt='NULL_NOT_EXHAUSTIVE_EMPTY';break
   print('null progress',A,i,len(rows),round(time.monotonic()-start,2),flush=True)
   if halt:break
  write(R/f'EYE_NULL_OUTPUT_SEAL_A{A}_1017.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],nulls_before_eye=True))
  if halt is None:
   assert len(rows)==4*len(es)and all(s['status']=='EMPTY'and s['exhaustive']for s in rows)
   for k,e in enumerate(es):
    if not fits():halt='40_MINUTE_OR_STAGE3_BUDGET_DURING_MENU';break
    s,hs=run(f'EYE_A{A}_m{k:03}',ct,e['known'],A,cap=f['cap_seconds']);rows.append(dict(kind='eye',index=k,labels=e['labels'],**s))
    if hs:
     fresh=[dict(call=s['name'],kind='eye',**inspect(h,ct,A,features))for h in hs];candidates.extend(fresh);write(R/f'CANDIDATES_A{A}_1017.json',candidates);print('EYE KEY COMPLETE TEXT',canon(fresh),flush=True)
    if(k+1)%50==0:print('eye progress',A,k+1,flush=True)
  seal=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows];write(R/f'EYE_OUTPUT_SEAL_A{A}_1017.json',dict(outputs=seal,digest=digest(seal)));write(G/f'EYE_A{A}_rows.json',rows)
  if candidates:write(R/f'CANDIDATES_A{A}_1017.json',candidates)
  eye=[s for s in rows if s['kind']=='eye'];nr=[s for s in rows if s['kind']=='null'];arm=dict(A=A,status=halt or('EYE_KEYS'if any(s['hits']for s in eye)else'EYE_EMPTY'if len(eye)==len(es)and all(s['exhaustive']for s in eye)else'EYE_UNKNOWN'),null_calls=len(nr),eye_calls=len(eye),null_keys=sum(s['hits']for s in nr),eye_keys=sum(s['hits']for s in eye),null_caps=sum(not s['exhaustive']for s in nr),eye_caps=sum(not s['exhaustive']for s in eye),complete=len(eye)==len(es)and all(s['exhaustive']for s in eye),wall_seconds=time.monotonic()-start,readable=any(c['v3']['accepted_v3']for c in candidates if c['kind']=='eye'))
  arms.append(arm);write(R/'EYE_RESULT1017.json',dict(arms=arms,packet_read=True));drafts.append(dict(A=A,unsubmitted=True,reason=halt,remaining_null_ranks={str(i):[k for k in range(len(es))if not any(s['null']==i and s['index']==k for s in nr)]for i in range(4)},capped_null_ranks=[dict(null=s['null'],rank=s['index'])for s in nr if not s['exhaustive']],remaining_eye_ranks=list(range(len(eye),len(es))),capped_eye_ranks=[s['index']for s in eye if not s['exhaustive']]))
  write(R/'REQUEST_DRAFT_1017.json',dict(unsubmitted=True,arms=drafts));clock('stage3_arm_done',**arm)
 clock('stage3_checkpoint')
if __name__=='__main__':main()
