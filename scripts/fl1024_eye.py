"""Frozen Finnish Eye sweep; dedicated null builder precedes conditioning read."""
from fl1024_common import *
from fl1024_gate import checkfreeze
from fl1024_pilot import fixed_input
from fl1024_physical import replay,decode
from fl1024_null959 import generate,independent_blocks,native_blocks

def build_nulls():
 clock('stage4_null_builder_before');assert read(R/'GATE_RESULT1024.json')['passed'];checkfreeze();f=read(R/'EYE_RUN1024.json');start=time.monotonic();assert not(R/'EYE_NULL_SEAL1024.json').exists()
 p=OLDROOT/read(OLD/'PINS1017.json')['packet933']['path'];assert sha(p)==f['packet_sha256'];write(R/'EYE_NULL_BUILDER_ACCESS1024.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=str(p),purpose='dedicated959nullbuilder only; no consumerconditioning',sha256=sha(p)))
 parent=read(p)['ciphertext'];write(G/'EYE_BUILDER_PARENT1024.json',dict(ciphertext=parent));validate_framing(parent);hits=independent_blocks(parent);assert native_blocks(parent,'938_943')==hits
 certs=[];nulls=[]
 for seed in f['null_seeds']:
  null,cert=generate(parent,seed,hits=hits);assert cert['label']=='NULL_CERTIFIED',cert;validate_framing(null);certs.append(cert);nulls.append(null)
 write(G/'EYE_NULLS1024.json',nulls);write(R/'EYE_NULL_CERTIFICATES1024.json',certs);write(R/'EYE_NULL_SEAL1024.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),nulls_sha256=sha(G/'EYE_NULLS1024.json'),certificates_sha256=sha(R/'EYE_NULL_CERTIFICATES1024.json'),parent_sha256=digest(parent),consumer_has_not_read_parent=True,seconds=time.monotonic()-start));clock('stage4_null_builder_done')

def v3prepare():
 from fl1024_v3 import features,independent_features
 old=ROOT/'results/small_key_gate_20261102';pins=read(old/'BOOKS.json')
 for bid in[11,84]:
  row=next(z for z in pins['rows']if z['book']==bid);dest=G/'books'/f'text{bid}.txt';src=OG/'books'/f'text{bid}.txt'
  if not dest.exists():
   if src.exists():shutil.copyfile(src,dest)
   else:
    import urllib.request
    raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read().decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);b=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and b;dest.write_text(' '.join(re.sub('[^a-z]+',' ',raw[a.end():b.start()].lower()).split()))
  assert sha(dest)==row['normalized_sha256']
 text=(G/'books/text11.txt').read_text();pt=[[ABC[27].index(c)for c in text[1000+o:1000+o+n]]for o,n in zip(OFF,L)];a=features(pt);b=independent_features(pt)
 for k in a:
  if type(a[k])in[int,float]:assert abs(a[k]-b[k])<1e-7
  else:assert a[k]==b[k]
 write(R/'SCORER1024.json',dict(passed=True,equations_sha256=sha(ROOT/'scripts/m74g_1014_v3.py'),owned_sha256=sha(ROOT/'scripts/fl1024_v3.py'),control=a,independent=b,Finnish='1017 pinned transliteration and A27v3 report-only; literal text review required'))
 return features

def inspect(h,ct):
 assert replay('M61_A4',h['w'],h['q'],h['text'],ct,30)==1027 and decode('M61_A4',h['w'],h['q'],ct,30)==h['text']
 texts=[''.join(ABC[30][a]for a in b)for b in h['text']];pt=[[ABC[27].index(c)for c in b.translate(str.maketrans({'ä':'a','å':'a','ö':'o'}))]for b in texts]
 return dict(w=h['w'],q=h['q'],text=texts,free_positions={str(b):[dict(t=t,letter=texts[b][t])for t in ts]for b,ts in[(0,range(24,28)),(1,range(24,28)),(2,range(24,30))]},reencrypted_characters=1027,v3=v3prepare()(pt),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rule_sha256=sha(R/'EYE_RUN1024.json'))

def draft(reason,rows=(),price=None):
 nr=[s for s in rows if s['kind']=='null'];er=[s for s in rows if s['kind']=='eye']
 write(R/'REQUEST_DRAFT_1024.json',dict(unsubmitted=True,reason=reason,gate_draft=read(R/'GATE1024.json')if(R/'GATE1024.json').exists()else read(OLD/'GATE_FREEZE1017.json'),measured_price=price,remaining_null_ranks={str(i):[k for k in range(408)if not any(s['null']==i and s['index']==k for s in nr)]for i in range(4)},capped_null_ranks=[dict(null=s['null'],rank=s['index'])for s in nr if not s['exhaustive']],remaining_eye_ranks=[k for k in range(408)if not any(s['index']==k for s in er)],capped_eye_ranks=[s['index']for s in er if not s['exhaustive']],scope='exactly408entry A30menu; no unstarted/capped entry counted empty'))

def main():
 clock('stage4_eye_before');gate=read(R/'GATE_RESULT1024.json')
 if not gate['passed']:
  arm=dict(status='NOT_RUN_GATE_FAILED',null_calls=0,eye_calls=0,null_keys=0,eye_keys=0,null_caps=0,eye_caps=0,complete=False,readable=False,packet_read_for_conditioning=False);write(R/'EYE_RESULT1024.json',arm);draft('OWNER_GATE_NOT_PASSED',price=read(R/'PRICE1024.json'));clock('stage4_not_authorized');return
 checkfreeze();f=read(R/'EYE_RUN1024.json');seal=read(R/'EYE_NULL_SEAL1024.json');assert sha(G/'EYE_NULLS1024.json')==seal['nulls_sha256'];assert not(R/'EYE_CONSUMER_ACCESS1024.json').exists();nulls=read(G/'EYE_NULLS1024.json');es=read(G/'EFFECTIVE_A30.json');assert sha(G/'EFFECTIVE_A30.json')==f['menu_sha256'];rows=[];candidates=[];halt=None;start=time.monotonic()-seal['seconds'];parent=None
 def fits():return time.monotonic()-start+f['cap_seconds']<=2400 and elapsed()+f['cap_seconds']+1200<12600
 for i,nul in enumerate(nulls):
  for k,e in enumerate(es):
   if not fits():halt='40_MINUTE_OR_MACHINE_BUDGET_DURING_NULLS';break
   name=f'EYE_n{i}_m{k:03}';j=dict(ct=nul,known=e['known']);ip=fixed_input(j,name,f['cap_seconds']);s,hs=execute(name,ip,variant=f['consumer'],A=30,cap=f['cap_seconds']);rows.append(dict(kind='null',null=i,index=k,**s));write(G/'EYE_ROWS1024.json',rows)
   if hs:candidates.extend(dict(call=name,kind='null',**inspect(h,nul))for h in hs);halt='NULL_KEY';break
   if not s['exhaustive']or s['status']!='EMPTY':halt='NULL_NOT_EXHAUSTIVE_EMPTY';break
  clock('stage4_null_sweep',null=i,calls=len(rows),halt=halt)
  if halt:break
 write(R/'EYE_NULL_OUTPUT_SEAL1024.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],all_before_conditioning=True))
 if halt is None:
  assert len(rows)==1632 and all(s['status']=='EMPTY'and s['exhaustive']for s in rows)
  p=OLDROOT/read(OLD/'PINS1017.json')['packet933']['path'];assert sha(p)==f['packet_sha256'];write(R/'EYE_CONSUMER_ACCESS1024.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source=str(p),purpose='single admitted conditioning read after all1632nullcalls',null_seal_sha256=sha(R/'EYE_NULL_OUTPUT_SEAL1024.json'),prediction=f['prediction']))
  parent=read(p)['ciphertext'];validate_framing(parent);assert digest(parent)==seal['parent_sha256'];write(G/'EYE_CONSUMER_INPUT1024.json',dict(ciphertext=parent))
  for k,e in enumerate(es):
   if not fits():halt='40_MINUTE_OR_MACHINE_BUDGET_DURING_EYES';break
   name=f'EYE_m{k:03}';ip=fixed_input(dict(ct=parent,known=e['known']),name,f['cap_seconds']);s,hs=execute(name,ip,variant=f['consumer'],A=30,cap=f['cap_seconds']);rows.append(dict(kind='eye',index=k,**s));write(G/'EYE_ROWS1024.json',rows)
   if hs:candidates.extend(dict(call=name,kind='eye',**inspect(h,parent))for h in hs);write(R/'CANDIDATES1024.json',candidates);print('COMPLETE EYE TEXT',canon(candidates),flush=True)
   if(k+1)%50==0:clock('stage4_eye_progress',calls=k+1)
 write(R/'EYE_OUTPUT_SEAL1024.json',dict(outputs=[dict(name=s['name'],sha256=s['output_sha256'])for s in rows],digest=digest(rows)))
 if candidates:write(R/'CANDIDATES1024.json',candidates)
 eye=[s for s in rows if s['kind']=='eye'];nr=[s for s in rows if s['kind']=='null'];arm=dict(A=30,status=halt or('EYE_KEYS'if any(s['hits']for s in eye)else'EYE_EMPTY'if len(eye)==408 and all(s['exhaustive']for s in eye)else'EYE_UNKNOWN'),null_calls=len(nr),eye_calls=len(eye),null_keys=sum(s['hits']for s in nr),eye_keys=sum(s['hits']for s in eye),null_caps=sum(not s['exhaustive']for s in nr),eye_caps=sum(not s['exhaustive']for s in eye),complete=len(eye)==408 and all(s['exhaustive']for s in eye),wall_seconds=time.monotonic()-start,readable=any(c['v3']['accepted_v3']for c in candidates if c['kind']=='eye'),packet_read_for_conditioning=parent is not None)
 write(R/'EYE_RESULT1024.json',arm);draft(halt,rows,dict(seconds_per_call=sum(s['wall_seconds']for s in rows)/max(1,len(rows)),calls=len(rows),projected_full_seconds=2040*sum(s['wall_seconds']for s in rows)/max(1,len(rows))));clock('stage4_done',**arm)
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='nulls':build_nulls()
 else:main()
