#!/usr/bin/env python3
"""Primer-independent bodies of the unchanged fixed83 ciphertext-autokey menu.
An add-on, not a new cipher/key derivation. Headers remain unclaimed.
"""
import argparse
from collections import deque
import datetime as dt
import hashlib
import json
from pathlib import Path

REGISTRY='results/plaintext_alphabets_20261011/ALPHABETS.json'
EYES='data/derived/messages.json'
PINS={REGISTRY:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 EYES:(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')}
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json']
ORIGINAL_SOURCE='scripts/tier1_sourced_crib_ciphertext_autokey.py'
ORIGINAL_RESULT='results/tier1_sourced_crib_ciphertext_autokey_20261011/RESULT.json'
ORIGINAL_PINS={ORIGINAL_SOURCE:'0510860cca6f54061eaf73880519a9cff8248834a5736c8a2a89ed7769eb32d3',
 ORIGINAL_RESULT:'e738c61f7d3ed78f6cc77d1fa5a2b34d0ef6ea432eec904cf1375e73a812619d'}
FRAME={'direction':'canonical forward','cipher_coordinates':'identity labels0..82',
 'c0':'ignored metadata','first_text_cipher_index':1,'first_text_phase':0,
 'header_cipher_indices':'1..15','header_text_slots':15,'header_plaintext_claim':'none; not derived/rendered in this body-only add-on',
 'body_first_cipher_index':16,'body_first_text_phase':15,
 'body_context':'actual observed full y=c[1:], including c1..c15 header ciphertext; no reset',
 'message_reset':'hypothetical common primer at c1 per original message, but no primer supplied/derived here',
 'body_end_rule':'every c16..last retained, one character per label, no padding/drop',
 'ordinary_positions':'all83 residues are ordinary; case/punctuation/space unchanged'}
EQUATION='p[t]=(y[t]-y[t-L])%83 for every t>=15, L=1..10; y[t]=c[t+1]'
LIMITS=[
 'Separate primer-independent body add-on to the exact fixed83 ciphertext-autokey screen; original source/result stay unchanged.',
 'The first15 ciphertext events are context, not a claimed plaintext header or recovered primer.',
 'No complete primer/key/full-message decryption or ordinary full-message reencryption is claimed.',
 'Context-body reencryption starts from actual observed prior header ciphertext, not invented plaintext/header/key.',
 'All83 positions are ordinary, so imposed character validity is not SIGNAL. Sustained readable uncribbed FI/EN is required.',
 'The family permits adjacent repeats and explains neither universal no-repeat,flatness,mod101 nor actual isomorphs.',
 'The same10 numerical body vectors are rendered under29 fixed alphabets; this is290 fixed interpretations, not2610 independent cipher hypotheses.',
 'Zero new cipher hypotheses,key derivations,supplied-word pairs or historical-word credit; no arbitrary coordinates,extra lag/alphabet/frame/key menu.',
 'Allnine already exposed. Synthetic controls are implementation checks, not blind recovery or an independent review.',
 'No scorer/null/p-value,sourcefetch,old-module execution,private fixture,run_all,native code,freeze,reviewer or map node.',
 'Only actually emitted/read labelled bodies may receive reading credit; computed/unread displays remain UNCLEAR.'
]

def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def meta(p,rel=None):
 b=p.read_bytes();lf=b.replace(b'\r\n',b'\n')
 return {'path':rel or str(p),'bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),
 'BOM_preserving_LF_bytes':len(lf),'BOM_preserving_LF_sha256':hashlib.sha256(lf).hexdigest()}
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def read(root,rel):
 b=(root/rel).read_bytes()
 if rel in PINS:assert (len(b),hashlib.sha256(b).hexdigest())==PINS[rel],rel+' pin mismatch'
 return json.loads(b.decode('utf-8-sig'))

def body_codes(c,L):
 assert 1<=L<=10
 y=c[1:]
 return [(y[t]-y[t-L])%83 for t in range(15,len(y))]

def oracle_body_codes(c,L):
 # Cipher-index formulation independent of y[] phase indexing.
 return [(c[j]+83-c[j-L])%83 for j in range(16,len(c))]

def full_encrypt_fifo(p,primer):
 q=deque(primer);out=[]
 for x in p:
  y=(x+q.popleft())%83;q.append(y);out.append(y)
 return out

def context_body_encrypt(p,header_y,L):
 assert len(header_y)==15 and 1<=L<=10
 y=list(header_y)
 for i,x in enumerate(p):
  t=15+i;y.append((x+y[t-L])%83)
 return y[15:]

def oracle_context_fifo(p,header_y,L):
 q=deque(header_y[-L:]);out=[]
 for x in p:
  y=(x+q.popleft())%83;q.append(y);out.append(y)
 return out

def controls(alpha):
 P=next(a['characters'] for a in alpha if a['id']=='P83-015')
 texts=[
  'Welcome, traveller. These known bytes retain their supplied-key body context.',
  'TERVETULOA ETSIJA. TAMA ON ENNALTA KIRJOITETTU NUMEERINEN TESTI.',
  'Hyv\u00e4\u00e4 p\u00e4iv\u00e4\u00e4! T\u00e4m\u00e4 teksti tarkistaa otsikon ja rungon rajaa.',
  'A BODY FOR THE READER: punctuation, SPACE and 0123456789 remain literal.']
 receipt=[]
 for i,(L,text) in enumerate(zip([1,4,7,10],texts),1):
  assert all(ch in P for ch in text)
  primer=[(11*i+19*j)%83 for j in range(L)]
  other=[(x+17)%83 for x in primer];p=[P.index(ch) for ch in text]
  y=full_encrypt_fifo(p,primer);c=[73]+y
  got=body_codes(c,L);assert got==oracle_body_codes(c,L)==p[15:]
  assert ''.join(P[x] for x in got)==text[15:]
  assert context_body_encrypt(got,y[:15],L)==oracle_context_fifo(got,y[:15],L)==y[15:]
  # Wrong hypothetical primer changes initial plaintext, while the same observed body's subtraction is unchanged.
  wrong_header=[(y[t]-other[t])%83 for t in range(L)]
  assert wrong_header!=p[:L]
  assert [(y[t]-(other[t] if t<L else y[t-L]))%83 for t in range(15,len(y))]==got
  assert full_encrypt_fifo(got,primer)!=y[15:] # Prohibits a body reset.
  assert body_codes([0]+y,L)==body_codes([82]+y,L)==got
  assert [body_codes(c,L) for _ in range(9)]==[got]*9
  receipt.append({'id':i,'L':L,'primer':primer,'alternate_primer':other,'known_text':text,
   'full_ciphertext_y':y,'body_residues':got,'body_plaintext_exact':True,
   'independent_direct_subtraction':True,'context_body_reencryption':True,
   'wrong_primer_header_differs_but_observed_body_identical':True,'body_reset_differs':True})
 cases=0
 for L in range(1,11):
  primer=[(5*L+13*j)%83 for j in range(L)]
  for n in [0,1,14,15,16,17,29,83]:
   p=[(31*j+9)%83 for j in range(n)]
   y=full_encrypt_fifo(p,primer);c=[81]+y
   assert body_codes(c,L)==oracle_body_codes(c,L)==p[15:]
   if n>=15:
    assert context_body_encrypt(p[15:],y[:15],L)==oracle_context_fifo(p[15:],y[:15],L)==y[15:]
   assert len(body_codes(c,L))==max(0,n-15)
   cases+=1
 # Boundary: c16 must use actual c6 when L10, not c0 or a newly reset primer.
 c=[82]+list(range(30));assert body_codes(c,10)[0]==(c[16]-c[6])%83==10
 assert body_codes([0]+c[1:],10)==body_codes(c,10)
 # Negative wrap; explicit end retention.
 c=[0]+[82]*15+[0,1];assert body_codes(c,1)==[1,1]
 return {'status':'PASS','four_fresh_differing_primer_controls':4,'cases':receipt,
  'boundary_empty_end_cases':cases,'independent_direct_subtraction_and_context_FIFO':'PASS',
  'c0_ignored_reset_no_body_reset_negative_wrap_end_retained':'PASS',
  'limitations':'Known synthetic body controls only; no primer recovery,blindness or solver gate.'}

def assert_source(out):
 assert Path(__file__).read_bytes()==(out/'generated/EXECUTED_SOURCE.py').read_bytes(),'source changed after controls'
 return meta(Path(__file__))

def original_preservation(workspace):
 pins=[]
 for rel,h in ORIGINAL_PINS.items():
  m=meta(workspace/rel,rel);assert m['raw_sha256']==h,rel+' original changed';pins.append(m)
 return pins

def prepare(root,out):
 assert not out.exists(),'fresh output required'
 registry=read(root,REGISTRY);alpha=registry['alphabets'];assert len(alpha)==29
 assert all(len(a['characters'])==len(set(a['characters']))==83 for a in alpha)
 original=original_preservation(Path(__file__).resolve().parent.parent)
 ctrl=controls(alpha) # Canonical messages are not read before these controls.
 (out/'generated').mkdir(parents=True)
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 save(out/'generated/CONTROLS.json',ctrl)
 save(out/'INPUTS.json',{'schema':1,'date':'2026-10-11','prepared_utc':stamp(),
  'owned_paths':['scripts/tier1_ciphertext_autokey_bodies.py','results/tier1_ciphertext_autokey_bodies_20261011/'],
  'input_allowlist':DOCS+[REGISTRY,EYES]+[ORIGINAL_SOURCE,ORIGINAL_RESULT],
  'input_pins':[meta(root/rel,rel) for rel in DOCS+[REGISTRY]],'original_preserved_pins':original,
  'expected_Eye_pin':{'path':EYES,'bytes':PINS[EYES][0],'raw_sha256':PINS[EYES][1]},
  'source':meta(Path(__file__)),'executed_source':'generated/EXECUTED_SOURCE.py',
  'equation':EQUATION,'frame':FRAME,'lags':list(range(1,11)),
  'alphabet_ids':[a['id'] for a in alpha],'menu':'29 fixed P83 x10 fixed lags x9 labelled bodies',
  'new_cipher_hypotheses':0,'new_key_derivations':0,'new_word_pairs':0,
  'controls':'PASS','fresh_differing_primer_controls':4,'Eye_access_before_body_controls':0,
  'known_prior_access':'Original sourced screen used allnine; this add-on is not fresh/blind input.',
  'limits':LIMITS})
 print(json.dumps({'stage':'prepared','controls':'PASS','source':meta(Path(__file__))}))

def run(root,out):
 assert_source(out);inp=load(out/'INPUTS.json');assert inp['controls']=='PASS'
 assert not (out/'generated/BODIES.json').exists(),'body packet already exists'
 original_preservation(Path(__file__).resolve().parent.parent)
 reg=read(root,REGISTRY);eyes=read(root,EYES);messages=list(eyes['messages'].items())
 assert [k for k,_ in messages]==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 assert [len(x['values']) for _,x in messages]==[99,103,118,102,137,124,119,120,114]
 packet=[];total=0
 for a in reg['alphabets']:
  P=a['characters']
  for L in range(1,11):
   bodies=[]
   for msg,obj in messages:
    c=obj['values'];assert all(type(x)==int and 0<=x<83 for x in c)
    p=body_codes(c,L);assert p==oracle_body_codes(c,L);text=''.join(P[x] for x in p)
    parsed=[P.index(ch) for ch in text]
    assert parsed==p and context_body_encrypt(parsed,c[1:16],L)==c[16:]
    assert oracle_context_fifo(parsed,c[1:16],L)==c[16:]
    total+=len(text)
    bodies.append({'message':msg,'c0_metadata':c[0],'observed_cipher_label_count':len(c),
     'header_cipher_context_c1_to_c15':c[1:16],'header_plaintext_not_claimed':True,
     'body_cipher_indices':list(range(16,len(c))),'body_text_phases':list(range(15,len(c)-1)),
     'body_residues':p,'body_codepoints':[ord(ch) for ch in text],'body_text':text,'body_slots':len(text),
     'UNKNOWN_body_slots':0,'ordinary_from_body_text_context_reencryption':True,
     'checked_cipher_body_slots':len(c)-16,'ordinary_full_reencryption':None,'complete_primer':None})
   packet.append({'ordinal_zero_based':len(packet),'id':a['id']+f'-L{L:02d}',
    'alphabet_id':a['id'],'ordered_P83':P,'ordered_codepoints':[f'U+{ord(ch):04X}' for ch in P],
    'alphabet_UTF8_sha256':hashlib.sha256(P.encode('utf-8')).hexdigest(),
    'alphabet_ordering':a['ordering'],'membership_id':a['membership_id'],
    'L':L,'equation':EQUATION,'frame':FRAME,'complete_key':'UNIDENTIFIED primer; not needed for t>=15',
    'bodies':bodies})
 assert len(packet)==290 and sum(len(p['bodies']) for p in packet)==2610 and total==258680
 save(out/'generated/BODIES.json',packet)
 save(out/'generated/COUNTS.json',{'fixed_interpretations':290,'body_displays':2610,'retained_body_characters':total,
  'body_slots_per_interpretation':892,'ordinary_context_body_reencryptions':2610,
  'ordinary_context_body_checked_slots':total,'ordinary_full_reencryptions':0,
  'complete_keys':0,'full_message_decryptions':0,'new_cipher_hypotheses':0,'new_key_derivations':0,
  'new_word_pairs':0,'historical_supplied_word_credit':0,'computed_body_UNKNOWN':0})
 save(out/'generated/READING.json',{'status':'COMPUTED_UNREAD','actually_read_interpretation_ids':[],
  'actually_read_body_displays':0,'actually_read_body_characters':0,'confirmations':[],
  'rule':'Reading labor, not review; mark only after all9 exact labelled bodies in each listed interpretation have reached reader context. UNKNOWN headers/full primers are not claimed.'})
 print(json.dumps({'stage':'ready_for_reading',**load(out/'generated/COUNTS.json')}))

def show(out,start,stop):
 assert_source(out);packet=load(out/'generated/BODIES.json');assert 0<=start<stop<=290
 for model in packet[start:stop]:
  print('\nBODY INTERPRETATION '+str(model['ordinal_zero_based'])+' '+model['id']+' fixed alphabet and lag; no header/full-key claim')
  for m in model['bodies']:print(m['message']+' BODY '+json.dumps(m['body_text'],ensure_ascii=False)+' SLOTS '+str(m['body_slots']))
 print('END BODY READING RANGE '+str(start)+'..'+str(stop)+' DISPLAYS '+str((stop-start)*9)+'; no automatic reading mark.')

def mark(out,start,stop,confirmation):
 assert_source(out);assert confirmation and 0<=start<stop<=290
 packet=load(out/'generated/BODIES.json');r=load(out/'generated/READING.json')
 ids=[x['id'] for x in packet[start:stop]];assert not(set(ids)&set(r['actually_read_interpretation_ids'])),'already marked'
 r['actually_read_interpretation_ids']+=ids;r['actually_read_body_displays']=9*len(r['actually_read_interpretation_ids'])
 r['actually_read_body_characters']=892*len(r['actually_read_interpretation_ids'])
 r['confirmations'].append({'start':start,'stop':stop,'text':confirmation,'recorded_utc':stamp()})
 r['status']='ALL_READ' if len(r['actually_read_interpretation_ids'])==290 else 'PARTLY_READ'
 save(out/'generated/READING.json',r)

def finalize(out):
 source=assert_source(out);inp=load(out/'INPUTS.json');counts=load(out/'generated/COUNTS.json');reading=load(out/'generated/READING.json')
 names=['EXECUTED_SOURCE.py','CONTROLS.json','BODIES.json','COUNTS.json','READING.json']
 save(out/'RESULT.json',{'schema':1,'date':'2026-10-11','status':'UNCLEAR: computed body packet, reading status separate',
  'source':source,'source_changes_after_Eye':'none; pre-body snapshot exact',
  'original_preserved_pins':inp['original_preserved_pins'],'Eye_pin':inp['expected_Eye_pin'],
  'counts':counts,'reading':reading,'equation':EQUATION,'frame':FRAME,'limits':LIMITS,
  'controls':'PASS:four fresh differing-primer controls,direct subtraction/context FIFO,framing/boundary/end',
  'generated_manifest':[meta(out/'generated'/n,'generated/'+n) for n in names],
  'dependencies':'Python3 standard library only',
  'regeneration':[f'python -X utf8 scripts/tier1_ciphertext_autokey_bodies.py --root . --out results/tier1_ciphertext_autokey_bodies_20261011 --stage {s}' for s in ['prepare','run','finalize']],
  'reading_commands':'python -X utf8 scripts/tier1_ciphertext_autokey_bodies.py --out <OUT> --stage show --start <0..289> --stop <start+1..290>',
  'reading_scope':'Half-open interpretation ordinals; each has all9 labelled exact bodies. Show is read-only. External reader labor receipts can preserve their own read ranges/pins; do not infer reading from computed counts.'})
 print(json.dumps({'stage':'finalized','status':'ready, computed unread' if not reading['actually_read_interpretation_ids'] else reading['status'],'source':source,'counts':counts}))

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('.'));p.add_argument('--out',type=Path,required=True)
 p.add_argument('--stage',choices=['prepare','run','show','mark','finalize'],required=True)
 p.add_argument('--start',type=int);p.add_argument('--stop',type=int);p.add_argument('--confirmation');a=p.parse_args()
 if a.stage=='prepare':prepare(a.root,a.out)
 elif a.stage=='run':run(a.root,a.out)
 elif a.stage=='show':show(a.out,a.start,a.stop)
 elif a.stage=='mark':mark(a.out,a.start,a.stop,a.confirmation)
 else:finalize(a.out)

if __name__=='__main__':main()
