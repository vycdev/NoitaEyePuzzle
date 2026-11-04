"""One gated tolerant form menu on published puzzle text, certified nulls first."""
from tf1016_common import *
from tf1016_gate import checkfreeze
from tf1016_freeze import entries
from tf1016_nulls import null904
from tf1016_search import call
from tf1016_certificate import construct,legal
from tf1016_physical import replay,decode,physical_key,encrypt
import shutil,urllib.request

def v3prepare():
 from tf1016_v3 import features,independent_features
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
 write(R/'SCORER1016.json',dict(passed=True,equations_sha256=sha(ROOT/'scripts/m74g_1014_v3.py'),owned_sha256=sha(ROOT/'scripts/tf1016_v3.py'),control=a,independent=b,Finnish='same1014 transliterated A27v3 report-only; literal text review required'))
 return features

def inspect(h,ct,known,A,features):
 assert legal(h,A)and replay('M61_A4',h['w'],h['q'],h['text'],ct,A)==1027 and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
 texts=[''.join(ABC[A][a]for a in b)for b in h['text']];pt=h['text']if A==27 else[[ABC[27].index(c)for c in b.translate(str.maketrans({'ä':'a','å':'a','ö':'o'}))]for b in texts]
 f=features(pt);rs,_,moves=physical_key('M61_A4',h['w'],h['q'],A);choices=[]
 if len({b[0]for b in h['text']})==1:
  a=h['text'][0][0]
  for beta in range(A):
   if moves[beta][rs[beta]]!=moves[a][rs[a]]:continue
   built,proof=construct(h,beta,A);assert encrypt('M61_A4',built['w'],built['q'],built['text'],A)==ct
   choices.append(dict(beta=beta,letter=ABC[A][beta],key=built['q'],proof=proof))
 return dict(w=h['w'],q=h['q'],text=texts,corrections=h['corrections'],paid_path_totals=h['errors'],reencrypted_characters=1027,v3=f,leading_class=choices)

def main():
 clock('stage3_before');f=checkfreeze();allowed=read(R/'GATE_RESULT1016.json')['authorized'];arms=[];drafts=[]
 if not allowed:
  write(R/'EYE_RESULT1016.json',dict(arms=[dict(A=A,status='NOT_RUN_GATE_FAILED',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0)for A in [27,30]],packet_read=False));clock('stage3_no_authorization');return
 features=v3prepare();assert not(R/'EYE_ACCESS1016.json').exists()
 write(R/'EYE_ACCESS1016.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_reads=1,allowed=allowed,gate_sha256=sha(R/'GATE_RESULT1016.json'),prediction='Does the frozen one-error form union admit a complete legal puzzle text? No heldout structural claim.'))
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==f['eye_packet_sha256'];data=json.loads(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[data[n]['values'][1:]for n in names];validate_framing(ct)
 write(G/'EYE_INPUT1016.json',dict(ciphertext=ct,source_sha256=f['eye_packet_sha256']));write(R/'EYE_INPUT_SEAL1016.json',dict(sha256=sha(G/'EYE_INPUT1016.json'),raw_reads=1))
 for j,A in enumerate([27,30]):
  if A not in allowed:
   arms.append(dict(A=A,status='NOT_RUN_GATE_FAILED',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0));continue
  clock('stage3_arm_before',A=A);start=time.monotonic();es=entries(A);rows=[];certs=[];nulls=[];halt=None;candidates=[]
  for i in range(4):
   nul,cert=null904(ct,1016900000+4*j+i);assert nul is not None,cert
   certs.append(cert);nulls.append(nul)
  write(R/f'EYE_NULL_CERTIFICATES_A{A}_1016.json',certs)
  def fits():return time.monotonic()-start+60<=2400 and elapsed()+60<9600 and elapsed()+60+1200<13200
  for i,nul in enumerate(nulls):
   for k,e in enumerate(es):
    if not fits():halt='40_MINUTE_OR_STAGE3_BUDGET_DURING_NULLS';break
    known=[[ABC[A].index(c)for c in s]for s in e['prefixes']];s,hs=call(f'EYE_A{A}_n{i}_m{k:03}',A,nul,known,e=1,orth=True,cap=60);rows.append(dict(kind='null',null=i,index=k,entry=e['id'],**s))
    if hs:
     candidates.extend(dict(call=s['name'],kind='null',**inspect(h,nul,known,A,features))for h in hs);halt='NULL_KEY';break
    if not s['exhaustive']or s['status']!='EMPTY':halt='NULL_NOT_EXHAUSTIVE_EMPTY';break
   print('null progress',A,i,sum(s['kind']=='null'for s in rows),round(time.monotonic()-start,2),flush=True)
   if halt:break
  write(R/f'EYE_NULL_OUTPUT_SEAL_A{A}_1016.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],nulls_before_eye=True))
  if halt is None:
   assert len(rows)==1632 and all(s['exhaustive']and s['status']=='EMPTY'for s in rows)
   for k,e in enumerate(es):
    if not fits():halt='40_MINUTE_OR_STAGE3_BUDGET_DURING_MENU';break
    known=[[ABC[A].index(c)for c in s]for s in e['prefixes']];s,hs=call(f'EYE_A{A}_m{k:03}',A,ct,known,e=1,orth=True,cap=60);rows.append(dict(kind='eye',index=k,entry=e['id'],family=e['family'],menu_kind=e['kind'],**s))
    if hs:
     candidates.extend(dict(call=s['name'],kind='eye',**inspect(h,ct,known,A,features))for h in hs);halt='EYE_KEY_FULL_BODY_REVIEW';break
    if(k+1)%51==0:print('eye progress',A,k+1,flush=True)
  write(R/f'EYE_OUTPUT_SEAL_A{A}_1016.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows]));write(G/f'EYE_A{A}_rows.json',rows)
  if candidates:write(R/f'CANDIDATES_A{A}_1016.json',candidates)
  eye=[s for s in rows if s['kind']=='eye'];nr=[s for s in rows if s['kind']=='null'];arm=dict(A=A,status=halt or'EYE_EMPTY',null_calls=len(nr),eye_calls=len(eye),null_keys=sum(s['hits']for s in nr),eye_keys=sum(s['hits']for s in eye),null_caps=sum(not s['exhaustive']for s in nr),eye_caps=sum(not s['exhaustive']for s in eye),complete=len(eye)==408,wall_seconds=time.monotonic()-start,readable=any(c['v3']['accepted_v3']for c in candidates if c['kind']=='eye'))
  arms.append(arm);write(R/'EYE_RESULT1016.json',dict(arms=arms,packet_read=True));drafts.append(dict(A=A,unsubmitted=True,reason=halt,remaining_null_calls=1632-len(nr),remaining_exact_menu_ranks=[dict(rank=k+1,entry=es[k]['id'])for k in range(len(eye),408)],capped_menu_ranks=[s['index']+1 for s in eye if not s['exhaustive']]))
  write(R/'REQUEST_DRAFT_1016.json',dict(unsubmitted=True,arms=drafts));clock('stage3_arm_done',**arm)
  if candidates:break
 clock('stage3_checkpoint')
if __name__=='__main__':main()
