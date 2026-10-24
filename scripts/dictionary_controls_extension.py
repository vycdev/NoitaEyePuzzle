"""Additional independent-source comparisons on accented and short keywords."""
import dictionary_key_sweep as main
import dictionary_extra_families as extra
import dictionary_legacy_families as legacy
import dictionary_cipher_core as core
import numpy as np,random,json

def run():
 main.setup();rows=main.load('generated/CONFIGS.json');keys=['NOITA','KOLMISILMÄ','VÄINÄMÖINEN','A','ÖY'];counts={};unsupported={}
 for c in rows:
  v=np.array(c['vector'],np.int64);A=c['alphabet'];text=A+A[:5]
  for key in keys:
   ko=np.array(list(map(ord,key)),np.int64);cfg=main.cfgkey(c,key)
   try:
    e=main.old.Engine(cfg);tokens=[e.A.index(ch) for ch in text];wire=e.crypt(tokens,False,37)
   except (ValueError,AssertionError):
    _,ok=core.crypt(np.array([0],np.int64),37,ko,v,True);assert not ok,(c,key,'port should reject');unsupported[c['family']]=unsupported.get(c['family'],0)+1;continue
   observed,ok=core.crypt(np.array(tokens,np.int64),37,ko,v,False);assert ok and observed.tolist()==wire,(c,key,'encryption')
   found,ok=core.crypt(np.array(wire,np.int64),37,ko,v,True);assert found.tolist()==tokens,(c,key,'decryption');counts[c['family']]=counts.get(c['family'],0)+1
 main.save('EXTENDED_PORT_CONTROLS.json',dict(words=keys,exact_comparisons_by_family=counts,unsupported_by_family=unsupported,controls='Full selected intended alphabets, both predecessors and all inherited configurations; compare named historical pure functions, not a mirrored decoder.',Eye_reads=0))
 extra_counts={};legacy_counts={}
 for r in main.load('EXTRA_PROTOCOL.json')['records']:
  op=r['op'];m=r['m'];text='THE EYES RETURN TO THE WORLD'
  for key in keys:
   ko=np.array(list(map(ord,key)),np.int64);init=extra.extinit(ko,op,m,30,0)
   if not init[-1]:continue
   try:expected=extra.reference(op,key,m,text,37)
   except (ValueError,AssertionError,IndexError):continue
   out,ok=extra.extcrypt(np.array(list(map(ord,text)),np.int64),37,ko,op,m,0,False,False);assert expected==out.tolist(),(r,key,expected,out)
   got,ok=extra.extcrypt(out,37,ko,op,m,0,True,False);assert got.tolist()==list(map(ord,text)),(r,key,got);extra_counts[r['family']]=extra_counts.get(r['family'],0)+1
 for r in main.load('LEGACY_PROTOCOL.json')['records']:
  op=r['op'];variant=r['variant'];text='THE EYES RETURN TO THE WORLD';header=list(range(16))
  for key in keys:
   ko=np.array(list(map(ord,key)),np.int64);expected=legacy.reference(op,key,text,37,False,header);out,ok=legacy.lcrypt(np.array(list(map(ord,text)),np.int64),37,ko,op,variant,False,False,header=np.array(header,np.int64));assert expected==out.tolist(),(r,key,expected,out)
   got,ok=legacy.lcrypt(out,37,ko,op,variant,True,False,header=np.array(header,np.int64));assert got.tolist()==list(map(ord,text)),(r,key,got);legacy_counts[r['family']]=legacy_counts.get(r['family'],0)+1
 main.save('EXTENDED_LEGACY_CONTROLS.json',dict(words=keys,extra_families=extra_counts,legacy_families=legacy_counts,Eye_reads=0))
 print('Extended source comparisons passed',flush=True)
if __name__=='__main__':run()
