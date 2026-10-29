#!/usr/bin/env python3
import json,hashlib,itertools,datetime,time
from pathlib import Path
from model235 import *

def dump(name,x):HERE.joinpath(name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def authenticate():
 manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text());pins={x['path']:x for x in manifest['files']};files={}
 for i in IDS:
  path=f'generated/case_{i}.json'; p=SRC/path
  if not p.exists():raise FileNotFoundError(p)
  b=p.read_bytes();pin=pins[path];assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256']
  files[path]={'bytes':len(b),'sha256':sha(p)}
 for name in ['PROTOCOL.json','ACCESS_ALLOWLIST.json','GENERATED_MANIFEST.json','model142.py','model223.py','generator223.cpp']:
  p=SRC/name; files[name]={'bytes':p.stat().st_size,'sha256':sha(p)}
 assert files['PROTOCOL.json']['sha256']==manifest['protocol_sha256']
 note=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/notes/LM_COMPLETE_ALTERNATIVES_V2_20261029.md');files[str(note)]={'bytes':note.stat().st_size,'sha256':sha(note)}
 dump('INPUT_PINS.json',files)
 return files

def tiny():
 # Exhaust physical actions and all possible short texts for a fixed supplied S/read.
 results=[]; sawzero=sawwrong=False
 for n in (3,4,5):
  k={'n':n,'a':2,'m':2,'deck':list(range(n)),'S':list(range(1,n))+[0],'read':[0,1]}
  dom=[actions(n,k['S'],k['read'],i) for i in range(2)]
  groups={}
  for a,b in itertools.product(*dom):
   kk=key_with_pairs(k,[a[1],b[1]])
   for flat in itertools.product(range(2),repeat=4):
    rows=[list(flat[:2]),list(flat[2:])]; ct=replay(kk,rows);key=tuple(map(tuple,ct)); groups.setdefault(key,set()).add(canonical(rows))
  # Include both positive and zero examples where present, plus diverse observations.
  selected=[]
  for mode in ('zero','wrong'):
   selected+= [x for x in sorted(groups) if (len(groups[x])==1)==(mode=='zero')][:2]
  for ct in dict.fromkeys(selected):
   expected=groups[ct]; found=set();block=[]
   while True:
    out,_=solve(k,[list(r) for r in ct],block,seconds=15)
    if out['status']=='INFEASIBLE':break
    assert out['status'] in ('OPTIMAL','FEASIBLE'),out
    sig=canonical(out['plaintext']);assert sig not in found;found.add(sig);block.append(out['plaintext'])
    assert len(found)<=len(expected)
   assert found==expected,(n,ct,found,expected)
   sawzero|=len(found)==1;sawwrong|=len(found)>1
   results.append({'n':n,'ciphertext':ct,'classes':len(found),'physical_keys':len(dom[0])*len(dom[1]),'exhaustion':'CP_INFEASIBLE_UNVERIFIED'})
 assert sawzero and sawwrong
 return results

def full_controls():
 cases={i:json.loads((SRC/f'generated/case_{i}.json').read_text()) for i in IDS};out=[]
 for i in IDS:
  c=cases[i];k=key_with_pairs(c['key'],c['key']['pairs']); assert replay(k,c['truth'])==c['ciphertext']; assert len(c['ciphertext'])==9 and sum(map(len,c['ciphertext']))==137
  t=time.monotonic();r,m=solve(k,c['ciphertext'],pin=k,seconds=30)
  assert r['status'] in ('OPTIMAL','FEASIBLE') and r['plaintext']==c['truth'],(i,r['status'])
  out.append({'id':i,'control':'root pinned','status':r['status'],'seconds':time.monotonic()-t,'model_sha256':r['model_sha256'],'nodes':r['nodes']})
 c=cases[223000000];w=c['raw']['classes'][0];k=key_with_pairs(c['key'],w['representative_pairs']);rows=w['plaintext'];assert canonical(rows)!=canonical(c['truth']) and replay(k,rows)==c['ciphertext']
 t=time.monotonic();r,m=solve(k,c['ciphertext'],[c['truth']],pin=k,seconds=30)
 assert r['status'] in ('OPTIMAL','FEASIBLE') and canonical(r['plaintext'])==canonical(rows)
 out.append({'id':223000000,'control':'wrong witness pinned','status':r['status'],'seconds':time.monotonic()-t,'model_sha256':r['model_sha256'],'independent_reencrypt':True})
 return out

if __name__=='__main__':
 start=time.monotonic();authenticate();dump('CHECKPOINT_AUTH.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,'authenticated':True})
 results=tiny();dump('TINY_CONTROLS.json',results);dump('CHECKPOINT_TINY.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start})
 results=full_controls();dump('FULL_CONTROLS.json',results);dump('CHECKPOINT_FULL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start})
