"""Keyed initial decks with unchanged magician and classic action banks.
Exports a compact native necessary-condition screen; selected outputs replay in
historical exact Python decoder. No unknown-key search or historical mutation.
"""
import argparse,collections,hashlib,json,pickle,struct,time
from pathlib import Path
import developer_passphrases_20261024 as task
import magician_procedures_20261024 as mag
import elmsley_and_classic_20261024 as elm
ROOT=task.ROOT;OUT=task.OUT;GEN=task.GEN
mag.DEADLINE=elm.DEADLINE=task.DEADLINE

def prepare(group):
 task.guard();banks,aliases,_,raw=mag.material();eb,ea,_,eraw=elm.material();rows=[]
 for family,banklist in [('magician',banks),('classic',eb)]:
  for b in banklist:rows.append(dict(b,family=family))
 keys=task._keyset(group);decks={};derivations=[]
 for k in keys:
  word=k['key']
  for mode in ['numericmix','columnar']:
   if mode=='numericmix':head=list(dict.fromkeys(ord(c)%83 for c in word));deck=bytes(head+[i for i in range(83) if i not in head])
   else:deck=bytes(sorted(range(83),key=lambda i:(word[i%len(word)],i)))
   if deck not in decks:decks[deck]=dict(id=len(decks),deck=deck,origins=[])
   decks[deck]['origins'].append(dict(key_id=k['id'],mode=mode))
   derivations.append(dict(key_id=k['id'],mode=mode,deck=decks[deck]['id']))
 dlist=list(decks.values())
 path=GEN/('PROCEDURE_MATERIAL_'+group+'.bin')
 with path.open('wb') as f:
  f.write(struct.pack('<III',len(rows),len(dlist),9))
  for b in rows:
   # Exact action aliases are grouped. Letter labels affect displayed text,
   # but neither their spelling nor their order affects ciphertext feasibility.
   qs=list(dict.fromkeys(b['qs']));f.write(struct.pack('<I',len(qs)));f.write(b''.join(qs))
  for d in dlist:f.write(d['deck'])
  messages=task.eye()
  for n in task.NAMES:f.write(struct.pack('<I',len(messages[n])));f.write(bytes(messages[n]))
 with (GEN/('PROCEDURE_MATERIAL_'+group+'.pkl')).open('wb') as f:pickle.dump((rows,dlist,derivations),f)
 # Each deck is also read with the standard and phrase-mixed letter assignment.
 # These are exact feasibility aliases; replay displays both for every selection.
 task.save('PROCEDURE_PROTOCOL_'+group+'.json',dict(created_utc=task.utc(),keys=len(keys),core=group,action_banks=len(rows),by_family=dict(collections.Counter(b['family'] for b in rows)),raw_declarations=raw+eraw,distinct_initial_decks=len(dlist),key_deck_declarations=len(derivations),exact_key_deck_aliases=len(derivations)-len(dlist),slots=list(range(83)),timings=['after','before'],frames=['c0_metadata','c0_initial_left_cut'],alphabets=task.ALP,alphabet_usages=['standard','keyword_mixed'],keyed_alphabet_alias='Relabel the same set of per-letter permutations by keyword-mixed alphabet position. Feasibility is invariant; selected texts replay both labels. No new action permutation is inferred.',scope='Every surviving historical magician/classic bank; two declared literal keyed-deck constructions replace historical unkeyed deck menu. All83 read slots, both timings and both inherited frames. Full c1..end consumed; c0 is metadata or observed initial-left-cut. Native screen uses E1 as an exact necessary condition; any complete E1 survivor is checked against all nine. Selected halted E1 prefixes are replayed on all nine.',binary=dict(path=path.relative_to(ROOT).as_posix(),bytes=path.stat().st_size,sha256=task.sha(path.read_bytes())),nominal_configurations=len(rows)*len(derivations)*83*4*2,unique_feasibility_configurations=len(rows)*len(dlist)*83*4,message_timeout_seconds=.25,frontier_cap=10000,node_cap=100000,stage_timeout_seconds=3300,gate_credit=0))
 print('PROCEDURE MATERIAL',group,len(rows),len(dlist),'configs',len(rows)*len(dlist)*83*4,flush=True)

def inspect(group):
 task.guard();rows,decks,derivs=pickle.loads((GEN/('PROCEDURE_MATERIAL_'+group+'.pkl')).read_bytes());lines=(GEN/('PROCEDURE_TOP_'+group+'.tsv')).read_text().splitlines();selected=[];seen=set()
 for line in lines:
  bi,di,r,timing,frame,depth=map(int,line.split())
  sig=(bi,di,r,timing,frame)
  if sig in seen:continue
  seen.add(sig);selected.append(sig+(depth,))
 messages=task.eye();results=[]
 for bi,di,r,timing,frame,depth in selected:
  task.guard();b=rows[bi];d=decks[di];a=b['chars'];mixed_maps=[]
  for origin in d['origins']:
   key=next(k['key'] for k in task.load('KEYS.json')['keys'] if k['id']==origin['key_id']);mixed=''.join(dict.fromkeys(c for c in key if c in a))+''.join(c for c in a if c not in key)
   if mixed not in [m for _,m in mixed_maps]:mixed_maps.append((origin['key_id'],mixed))
  texts=[]
  for ni,n in enumerate(task.NAMES):
   deck=d['deck'];c=messages[n]
   if frame:deck=deck[c[0]:]+deck[:c[0]]
   result=mag.decode_core(mag.inverse(deck),c[1:],mag.bank_groups(b,r),a,r,'before' if timing else 'after',seconds=.25)
   assert result['status']!='UNKNOWN_CAP',(bi,di,r)
   if ni==0:assert result['matched']==depth,(result,depth)
   txt=result['text'];wire=mag.encrypt_prefix(b,deck,txt,r,'before' if timing else 'after')
   assert wire[:result['matched']]==c[1:1+result['matched']]
   texts.append(dict(message=n,**result,standard=txt,mixed=[dict(key_id=k,text=''.join(m[a.index(ch)] for ch in txt)) for k,m in mixed_maps]))
  results.append(dict(bank=bi,deck=di,slot=r,timing=timing,frame=frame,recipe=b['recipe'],numeric_map=b['map'],family=b['family'],origins=d['origins'],messages=texts))
 task.save('generated/PROCEDURE_DISPLAYS_'+group+'.json',results)
 task.save('PROCEDURE_INSPECTION_'+group+'.json',dict(selected=len(results),messages=len(results)*9,all_exact_prefix_reencryptions=True,full_matches=sum(x['status']=='COMPLETE' for row in results for x in row['messages']),longest_matched=max((x['matched'] for row in results for x in row['messages']),default=0),reading_pending=True,gate_credit=0))
 print('PROCEDURE INSPECT',group,len(results),flush=True)


def controls(group):
 import random,subprocess
 task.guard();rng=random.Random(2026102451);identity=bytes(range(83));banks=[]
 for family in ['cuts','random','aliased','fixed']:
  qs=[]
  for j in range(4):
   if family=='cuts':q=identity[j+1:]+identity[:j+1]
   elif family=='random':q=list(identity);rng.shuffle(q);q=bytes(q)
   elif family=='aliased':q=identity[1:]+identity[:1]
   else:q=bytearray(identity);q[j+1],q[j+2]=q[j+2],q[j+1];q=bytes(q)
   qs.append(q)
  banks.append(dict(chars='ABCD',qs=qs))
 randomdeck=list(identity);rng.shuffle(randomdeck);decks=[identity,bytes(randomdeck)];comparisons=0;positive=0
 for case in range(4):
  selected=banks[case];r=[0,17,42,82][case];timing=['after','before'][case%2];text='ABCDABCDABCD';wire=[7]+mag.encrypt_prefix(selected,decks[case%2],text,r,timing);wires=[wire]*9
  path=GEN/f'PROCEDURE_CONTROL_{case}.bin'
  with path.open('wb') as f:
   f.write(struct.pack('<III',len(banks),len(decks),9))
   for b in banks:
    uq=list(dict.fromkeys(b['qs']));f.write(struct.pack('<I',len(uq)));f.write(b''.join(uq))
   for d in decks:f.write(d)
   for w in wires:f.write(struct.pack('<I',len(w)));f.write(bytes(w))
  top=GEN/f'PROCEDURE_CONTROL_{case}_top.tsv';receipt=GEN/f'PROCEDURE_CONTROL_{case}.json';audit=GEN/f'PROCEDURE_CONTROL_{case}_audit.tsv'
  subprocess.run([str(GEN/'procedures.exe'),str(path),str(top),str(receipt),'30',str(audit)],check=True,timeout=35,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  native=json.loads(receipt.read_bytes());expected_complete=0
  for line in audit.read_text().splitlines():
   bi,di,slot,before,frame,depth,cap=map(int,line.split());b=banks[bi];d=decks[di]
   if frame:d=d[wire[0]:]+d[:wire[0]]
   py=mag.decode_core(mag.inverse(d),wire[1:],mag.bank_groups(b,slot),b['chars'],slot,'before' if before else 'after',seconds=1)
   assert cap==0 and py['status']!='UNKNOWN_CAP' and py['matched']==depth,(case,line,py)
   expected_complete+=depth==len(wire)-1;comparisons+=1
  assert expected_complete==native['complete_E1']==native['complete_all_nine']
  positive+=expected_complete
 task.save('PROCEDURE_CONTROLS.json',dict(status='PASS',seed=2026102451,independent_scalar_comparisons=comparisons,positive_complete_configurations=positive,controls='Four public83-position banks: cyclic, random, aliased and fixed-site; two decks, all83 read slots, both read timings, both marker frames. Every native longest compatible prefix and complete count agrees with unchanged Python exhaustive/merging decoder.',native_source_sha256=task.sha((ROOT/'scripts/developer_passphrase_procedures_20261024.cpp').read_bytes()),native_binary_sha256=task.sha((GEN/'procedures.exe').read_bytes()),Eye_reads=0,gate_credit=0))
 print('PROCEDURE CONTROLS',comparisons,positive,flush=True)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['controls','prepare','inspect']);p.add_argument('--group',default='core');p.add_argument('--timeout',type=int,default=600);a=p.parse_args();task.END=time.monotonic()+a.timeout;task.guard();globals()[a.stage](a.group)
