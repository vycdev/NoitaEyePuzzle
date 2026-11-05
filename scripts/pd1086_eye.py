"""One gated public-puzzle census per recipe; no input access at import."""
from pd1086_campaign import *
from pd1086_census_solver import solve  # Prospective exact census role, same circuit and cap.
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
def load_eye():
 candidates=[ROOT/'generated/fs1076/inputs/EYE_INPUT.json',ROOT/'results/redteam_invariant_1065_20261105/generated/packet1065.json',ROOT/'results/eye_framing_redteam_959_20261103/generated/EYE_INPUT.json']
 for p in candidates:
  if p.exists():assert sha(p)==PACKET_SHA;return read(p)['ciphertext'],pin(p)
 raw=ROOT/'data/derived/messages.json';assert sha(raw)==RAW_SHA;source=read(raw)['messages'];names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];ct=[source[n]['values'][1:]for n in names];p=G/'inputs/canonical933.json';write(p,dict(ciphertext=ct));assert sha(p)==PACKET_SHA;return ct,pin(p)

def eye(name):
 clock('stage3_eye_before',recipe=name);gate=R/f'{name}_gate_GRADE1086.json';assert read(gate)['passed'];access=R/f'{name}_EYE_ACCESS1086.json';assert not access.exists();m=recipe(name)
 write(R/f'{name}_EYE_FREEZE1086.json',dict(recipe=name,gate=pin(gate),recovery=pin(R/'RECOVERY_FREEZE1086.json'),packet_sha256=PACKET_SHA,prediction='At least one legal complete decoding under this fixed freshly gated deck recipe and every injective glyph naming. Published lengths,forks,mask,all83labels and relabelled passages were already exposed. No guessed plaintext or copied-source relation enters legality.',parent_calls=1,cap_seconds=120,request_draft='Notneeded:120secondsbelow30minutes.'));checkpoint(f'{name} freeze sole gated Eye census');write(access,dict(status='STARTED',parent_calls=0));ct,source=load_eye();ip=G/f'inputs/eye_{name}.json';write(ip,dict(ciphertext=ct));nulls=[]
 for i in range(4):
  seed=1086300000+10000*[m['name']for m in MENU].index(name)+i;child,cert=make_null(m,ct,seed);np_=G/f'inputs/eye_{name}_null{i}.json';cp=R/f'{name}_EYE_NULLCERT{i}_1086.json';write(np_,dict(ciphertext=child));write(cp,cert);nulls.append(dict(i=i,seed=seed,input=pin(np_),certificate=pin(cp)))
 write(R/f'{name}_EYE_NULL_INPUT_SEAL1086.json',dict(nulls=nulls,before_calls=True));checkpoint(f'{name} seal four strict Eye parent nulls');calls=[]
 for r in nulls:
  o,c=solve(m,read(ROOT/r['input']['path'])['ciphertext'],f'eye_{name}_null{r["i"]}');calls.append(dict(i=r['i'],call=c,empty=o['status']=='COMPLETE'and not o['witnesses']))
 write(R/f'{name}_EYE_NULL_OUTPUT_SEAL1086.json',dict(calls=calls,before_parent=True));checkpoint(f'{name} seal Eye null results before parent')
 if not all(r['empty']for r in calls):write(R/f'{name}_EYE1086.json',dict(verdict='NULL_NONEMPTY_OR_UNRESOLVED',parent_calls=0));write(access,dict(status='BLOCKED_BY_NULL',parent_calls=0));return
 o,c=solve(m,ct,f'eye_{name}_parent');write(R/f'{name}_EYE_CLASS_SEAL1086.json',dict(call=c,sealed_before_text_readout=True));write(access,dict(status='SEALED',parent_calls=1,source=source));checkpoint(f'{name} seal sole Eye class set before readout')

def readout(name):
 clock('stage3_eye_readout_before',recipe=name);c=read(R/f'{name}_EYE_CLASS_SEAL1086.json')['call'];o=read(ROOT/c['output']['path']);ct=read(G/f'inputs/eye_{name}.json')['ciphertext'];m=recipe(name);texts=[]
 for w in o['witnesses']:
  assert encode(m,w['text'],w['naming'],w['classmap'])==ct;rendered=[''.join(ABC[a]for a in row)for row in w['text']];texts.append(dict(text=rendered,naming=w['naming'],classmap=w['classmap']));print('SEALED LEGAL EYE',name,canon(rendered),flush=True)
 out=G/f'outputs/eye_{name}_readout.json';write(out,dict(classes=texts));write(R/f'{name}_EYE1086.json',dict(recipe=name,verdict='EYE_EMPTY'if o['status']=='COMPLETE'and not texts else'READOUT_REVIEW_REQUIRED'if texts else'UNRESOLVED_EYE',classes=len(texts)if o['status']=='COMPLETE'else None,parent_calls=1,call=c,readout=pin(out),scope='Every legal text printed for direct readability review; any substantive readable text stops all research and is sealed in the report before other work. A27v3 remains reportonly.'));checkpoint(f'{name} sole Eye census readout')
 if texts:raise SystemExit(86)
if __name__=='__main__':globals()[sys.argv[1]](sys.argv[2])
