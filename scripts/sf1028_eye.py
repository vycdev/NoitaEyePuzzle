"""One alphabet-specific admitted Eye sweep; four959null menus precede Eye."""
from sf1028_common import *
from sf1028_gate import checkfreeze
from sf1028_menu import input_file
from sf1028_controls import verify,parse
from sf1028_physical import encrypt,decode
from sf1028_null959 import generate,independent_blocks,native_blocks

def parent_for_builder(A):
 assert next(a for a in read(R/'GATE1028.json')['arms']if a['A']==A)['passed'];pins=read(ROOT/'results/relation_forms_1017_20261104/PINS1017.json');record=pins['packet933'];p=ROOT/record['path']
 if not p.exists():p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2')/record['path']
 write(R/f'EYE_BUILDER_ACCESS_A{A}_1028.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_sha256=sha(R/'GATE1028.json'),purpose='dedicated959nullbuilder after gate pass only',path=str(p),conditioning=False))
 if p.exists():
  assert sha(p)==record['sha256'];parent=read(p)['ciphertext']
 else:
  raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==pins['packet_sha256'];data=json.loads(raw)['messages'];parent=[data[n]['values'][1:]for n in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
 validate_framing(parent);write(G/f'EYE_BUILDER_PARENT_A{A}_1028.json',dict(ciphertext=parent));return parent

def inspect(h,ct,A,name,kind):
 assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text'];assert list(map(len,h['text']))==L
 text=[''.join(ABC[A][a]for a in b)for b in h['text']];latin=[b.translate(str.maketrans({'ä':'a','å':'a','ö':'o'}))for b in text]
 return dict(call=name,kind=kind,A=A,w=h['w'],q=h['q'],text=text,transliterated=latin,characters=1027,all9bodies_reencrypted=True,candidate_only=True)

def run(A):
 clock('stage3_eye_start',A=A);f=checkfreeze();assert next(a for a in read(R/'GATE1028.json')['arms']if a['A']==A)['passed'];rung=f['rungs'][str(A)];menu=read(G/f'MENU_A{A}_{rung}.json');start=time.monotonic();rows=[];candidates=[];halt=None;parent=parent_for_builder(A);hits=independent_blocks(parent);assert native_blocks(parent,'938_943')==hits;nulls=[];certs=[];j=[27,30].index(A)
 for i in range(4):
  nul,cert=generate(parent,1028900000+4*j+i,hits=hits);assert cert['label']=='NULL_CERTIFIED',cert;validate_framing(nul);nulls.append(nul);certs.append(cert)
 write(G/f'EYE_NULLS_A{A}_1028.json',nulls);write(R/f'EYE_NULL_CERTIFICATES_A{A}_1028.json',certs);write(R/f'EYE_NULL_INPUT_SEAL_A{A}_1028.json',dict(nulls_sha256=sha(G/f'EYE_NULLS_A{A}_1028.json'),parent_sha256=digest(parent),no_conditioning_read=True))
 def fits():return time.monotonic()-start+620<2400 and elapsed()+620<10200
 def call(cipher,e,name,kind,ni=-1):
  ip=input_file(name,cipher,e,A,cap=600);s,hs=execute(name,ip,A,cap=600);verify(hs,parse(ip));row=dict(kind=kind,null=ni,index=e['rank'],**s);rows.append(row);write(G/f'EYE_A{A}_ROWS1028.json',rows)
  if hs:
   fresh=[inspect(h,cipher,A,name,kind)for h in hs];candidates.extend(fresh);write(G/f'EYE_A{A}_CANDIDATES1028.json',candidates)
   for c in fresh:print('PUZZLE CANDIDATE ONLY',canon(c),flush=True)
  return s,hs
 for i,nul in enumerate(nulls):
  for e in menu:
   if not fits():halt='40_MINUTE_OR_MACHINE_BUDGET_DURING_NULLS';break
   name=f'EYE_A{A}_n{i}_m{e["rank"]:03}';clock('stage3_eye_before_call',name=name);s,hs=call(nul,e,name,'null',i)
   if hs:halt='NULL_KEY';break
   if not s['exhaustive']:halt='NULL_NOT_EXHAUSTIVE_EMPTY';break
  if halt:break
 write(R/f'EYE_NULL_OUTPUT_SEAL_A{A}_1028.json',dict(outputs=[dict(name=r['name'],sha256=r['output_sha256'])for r in rows],before_conditioning=True))
 if halt is None:
  assert len(rows)==4*len(menu)and all(r['exhaustive']and not r['hits']for r in rows)
  # First consumer conditioning read occurs only after the full null menu seal.
  write(R/f'EYE_CONSUMER_ACCESS_A{A}_1028.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_sha256=sha(R/'GATE1028.json'),null_seal_sha256=sha(R/f'EYE_NULL_OUTPUT_SEAL_A{A}_1028.json'),prediction='Does this frozen blank-field form union admit any complete legal nine-body puzzle text? All-nine facts were exposed; no heldout structural claim.'))
  ct=read(G/f'EYE_BUILDER_PARENT_A{A}_1028.json')['ciphertext'];assert digest(ct)==digest(parent)
  for e in menu:
   if not fits():halt='40_MINUTE_OR_MACHINE_BUDGET_DURING_EYE_MENU';break
   name=f'EYE_A{A}_m{e["rank"]:03}';clock('stage3_eye_before_call',name=name);call(ct,e,name,'eye')
 write(R/f'EYE_OUTPUT_SEAL_A{A}_1028.json',dict(outputs=[dict(name=r['name'],sha256=r['output_sha256'])for r in rows],all_outputs_sealed=True));nr=[r for r in rows if r['kind']=='null'];er=[r for r in rows if r['kind']=='eye'];arm=dict(A=A,rung=rung,status=halt or'COMPLETED',null_calls=len(nr),null_keys=sum(r['hits']for r in nr),null_caps=sum(not r['exhaustive']for r in nr),eye_calls=len(er),eye_keys=sum(r['hits']for r in er),eye_caps=sum(not r['exhaustive']for r in er),complete=len(er)==len(menu)and all(r['exhaustive']for r in er),conditioning=(R/f'EYE_CONSUMER_ACCESS_A{A}_1028.json').exists(),readable='CANDIDATE_LITERAL_REVIEW_REQUIRED'if any(c['kind']=='eye'for c in candidates)else False,seconds=time.monotonic()-start)
 old=read(R/'EYE_RUN1028.json')if(R/'EYE_RUN1028.json').exists()else dict(arms=[]);assert all(a['A']!=A for a in old['arms']);old['arms'].append(arm);write(R/'EYE_RUN1028.json',old);clock('stage3_eye_done',**arm);return arm
if __name__=='__main__':run(int(sys.argv[1]))
