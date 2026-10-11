#!/usr/bin/env python3
"""Known-coordinate-only add-on to the fixed83 coordinate-crib screen.
No coordinate completion, new cipher/key derivation or ordinary full reencryption.
Only standard-library execution of this newly owned script; prior files are data.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

PARTIAL='results/tier1_crib_coordinate_cycles_20261011/generated/PARTIAL_COMPATIBILITIES.json'
ORIGINAL_RESULT='results/tier1_crib_coordinate_cycles_20261011/RESULT.json'
ORIGINAL_INPUT='results/tier1_crib_coordinate_cycles_20261011/INPUTS.json'
REGISTRY='results/plaintext_alphabets_20261011/ALPHABETS.json'
EYES='data/derived/messages.json'
PINS={PARTIAL:(4860,'732903bc583c689b7680a2ec9e7ecb182aebce13e74e1c3eb76d5c1c1c6df4d3'),
 ORIGINAL_RESULT:(7885,'3ae94be6652790e7a4892b3dc3b2001e8b6432943e54f972e56d5ede2df826e9'),
 REGISTRY:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 EYES:(834847,'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08')}
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/DECRYPTION_ASSUMPTIONS.md','notes/CRIB_ATTACK_PLAN.md']
GROUP_B={'east4','west4','east5'}
CRIB='A MESSAGE FOR YOU'
UNKNOWN='\u25a1'
FRAME={'direction':'canonical forward','metadata_cipher_indices':[0],
 'initial_observed_cipher_index':1,'initial_observed_cipher_rule':'c1 is coordinate state, not plaintext',
 'first_plaintext_cipher_index':2,'header_cipher_indices':'2..15','header_plaintext_slots':14,
 'body_first_cipher_index':16,'body_first_plaintext_slot':14,
 'body_entry_state':'actual observed c15; no reset at c16',
 'reset':'per original message at observed c1, same partial R/B',
 'trailing_rule':'retain one slot per observed edge c[j-1]->c[j] for j>=2',
 'padding':'none','unknown_rule':'null if either endpoint coordinate missing; subsequent known-known edges decode normally'}
RULE='p=(R(c[j])-R(c[j-1])+B)%83 for j>=2, iff both coordinates known'
LIMITS=[
 'This is only an add-on partial-coordinate diagnostic; original source/results remain unchanged.',
 'Four existing maps each leave66 coordinates unidentified; no completion is chosen.',
 'Zero new cipher hypotheses, key derivations, word pairs or full-key decryptions.',
 'Known symbols at consumed groupB c2..c18 are imposed G07, not independently recovered text.',
 'Every other known position is unconsumed, but directed edges reused from east4 G07 replay imposed symbols; neither position alone nor repeated edge supplies independent prediction.',
 'UNKNOWN holes remain literal null/codepoint null, displayed as U+25A1 outside P.',
 'No ordinary full or body reencryption claim: local numerical known-edge arithmetic checks are not complete-key reencryption.',
 'p=B would require equal adjacent labels for injective R, so P[B] cannot occur on the observed nonrepeating edges.',
 'All nine messages already exposed; no blind validation or independent confirmation from shared ciphertext.',
 'No claims for flatness,mod101,actual isomorph explanation,Noita authorship or family exclusion.',
 'No source fetch, old modules, coordinate search, scorer,null,p-value,reviewer,freeze or map node.'
]

def stamp():
 return dt.datetime.now(dt.timezone.utc).isoformat()

def metadata(p,relative=None):
 b=p.read_bytes();lf=b.replace(b'\r\n',b'\n')
 return {'path':relative or str(p),'bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),
 'BOM_preserving_LF_bytes':len(lf),'BOM_preserving_LF_sha256':hashlib.sha256(lf).hexdigest()}

def read(root,rel):
 p=root/rel;b=p.read_bytes()
 if rel in PINS:
  size,h=PINS[rel];assert (len(b),hashlib.sha256(b).hexdigest())==(size,h),rel+' pin mismatch'
 return json.loads(b.decode('utf-8-sig'))

def save(path,obj):
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')

def load(path):
 return json.loads(path.read_text(encoding='utf-8-sig'))

def codes(values,R,B):
 """One edge slot retained even when either coordinate is missing."""
 out=[]
 for j in range(2,len(values)):
  current=R.get(values[j]);previous=R.get(values[j-1])
  out.append(None if current is None or previous is None else (current-previous+B)%83)
 return out

def counts(seq,consumed=None,reused=None):
 consumed=consumed or [False]*len(seq)
 reused=reused or [None]*len(seq)
 assert len(seq)==len(consumed)==len(reused)
 known=sum(p is not None for p in seq)
 return {'slots':len(seq),'known':known,'UNKNOWN':len(seq)-known,
  'consumed_crib_known':sum(p is not None and flag for p,flag in zip(seq,consumed)),
  'unconsumed_known':sum(p is not None and not flag for p,flag in zip(seq,consumed)),
  'reused_crib_directed_edge_known':sum(p is not None and bool(flag) for p,flag in zip(seq,reused)),
  'unconsumed_replayed_crib_edge_known':sum(p is not None and not c and bool(r) for p,c,r in zip(seq,consumed,reused)),
  'unconsumed_new_directed_edge_known':sum(p is not None and not c and r is False for p,c,r in zip(seq,consumed,reused))}

def render(seq,P):
 return ''.join(UNKNOWN if p is None else P[p] for p in seq)

def display(values,R,B,P,message,crib_edges=None):
 seq=codes(values,R,B);indices=list(range(2,len(values)))
 consumed=[message in GROUP_B and 2<=j<=18 for j in indices]
 reused=[None if p is None else ((values[j-1],values[j]) in (crib_edges or set())) for j,p in zip(indices,seq)]
 nheader=min(14,len(seq));known_edges=sum(p is not None for p in seq)
 for j,p in zip(indices,seq):
  if p is not None:
   assert (R[values[j-1]]+p-B)%83==R[values[j]]
 return {'message':message,'observed_label_count':len(values),'c0_metadata':values[0] if values else None,
  'c1_initial_observed_coordinate':values[1] if len(values)>1 else None,
  'cipher_indices':indices,'plaintext_residues':seq,
  'plaintext_codepoints':[None if p is None else ord(P[p]) for p in seq],
  'consumed_G07_mask':consumed,'reused_crib_directed_edge':reused,
  'directed_cipher_edges':[[values[j-1],values[j]] for j in indices],
  'display_full':render(seq,P),
  'display_header':render(seq[:nheader],P),'display_body':render(seq[nheader:],P),
  'full':counts(seq,consumed,reused),'header':counts(seq[:nheader],consumed[:nheader],reused[:nheader]),
  'body':counts(seq[nheader:],consumed[nheader:],reused[nheader:]),
  'local_known_edge_arithmetic_checks':known_edges,
  'ordinary_full_reencryption':None,'ordinary_body_reencryption':None,
  'root_actual_read':False}

def controls():
 # Independent residue oracle: fixed complete coordinates, never taken from Eyes.
 complete={c:(7*c+11)%83 for c in range(83)}
 partial={c:complete[c] for c in [2,3,4,5]}
 seq=[81,2,3,80,4,5]
 expected=[(complete[3]+9-complete[2])%83,None,None,(complete[5]+9-complete[4])%83]
 assert codes(seq,partial,9)==expected==[16,None,None,16]
 assert codes([19]+seq[1:],partial,9)==expected
 assert codes(seq,partial,9)[-1]==16 # Known after unknown; no state poisoning/reset.
 assert codes([9,3,3],partial,9)==[9] # Equal-label control; B symbol possible.
 assert codes([8,82,0],{82:82,0:0},3)==[4] # Negative modular wrap.
 P=''.join(chr(33+i) for i in range(83))
 values=[82]+list(range(19))
 d=display(values,{c:c for c in range(83)},7,P,'synthetic')
 assert d['full']['slots']==18 and d['header']['slots']==14 and d['body']['slots']==4
 assert d['plaintext_residues']==[8]*18 and d['display_body']==P[8]*4
 # c16 uses c15=14 rather than fabricated previous0: 15-14+7=8 vs22.
 assert d['cipher_indices'][14]==16 and (values[16]+7)%83==22
 assert [display(values,{c:c for c in range(83)},7,P,'synthetic')['plaintext_residues'] for _ in range(9)]==[[8]*18]*9
 for v in [[],[2],[3,2]]: assert codes(v,partial,9)==[]
 oracle_cases=0
 for B in [0,38,82]:
  for previous in range(83):
   for current in range(83):
    R={previous:complete[previous],current:complete[current]}
    expected=(complete[current]+B-complete[previous])%83
    assert codes([70,previous,current],R,B)==[expected]
    if current!=previous: assert expected!=B
    oracle_cases+=1
 # Omit either coordinate and preserve exactly one UNKNOWN slot.
 assert codes([70,2,3],{2:complete[2]},9)==[None]
 assert codes([70,2,3],{3:complete[3]},9)==[None]
 assert UNKNOWN not in P and render([0,None,82],P)==P[0]+UNKNOWN+P[82]
 replay=display([71,2,3,80,4,5],partial,9,P,'synthetic',{(2,3)})
 assert replay['reused_crib_directed_edge']==[True,None,None,False]
 assert replay['full']['unconsumed_known']==2
 assert replay['full']['unconsumed_replayed_crib_edge_known']==1
 assert replay['full']['unconsumed_new_directed_edge_known']==1
 return {'status':'PASS','independent_modular_oracle_pairs':oracle_cases,
 'missing_current_previous':'PASS','directed_crib_edge_replay_annotation':'PASS','known_after_UNKNOWN':'PASS','header14_body_carry':'PASS',
 'c0_ignored':'PASS','reset':'PASS','empty_short_frames':'PASS','negative_wrap':'PASS',
 'full_positions_null_codepoints':'PASS','nonrepeat_forbids_B_but_repeat_allows_B':'PASS',
 'scope':'Implementation checks only, no complete-key recovery or ordinary actual reencryption.'}

def source_pin(out):
 src=Path(__file__);snap=out/'generated/EXECUTED_SOURCE.py'
 assert src.read_bytes()==snap.read_bytes(),'source differs from pre-Eye snapshot'
 return metadata(src)

def prepare(root,out):
 assert not out.exists(),'fresh output required'
 # Read only metadata/maps/registry before controls; canonical Eye file not opened.
 original=read(root,ORIGINAL_RESULT);partial=read(root,PARTIAL);registry=read(root,REGISTRY)
 alpha={x['id']:x for x in registry['alphabets']}
 assert len(alpha)==29 and len(partial)==4
 assert [m['alphabet_id'] for m in partial]==['P83-012','P83-014','P83-025','P83-026']
 assert [m['B'] for m in partial]==[38,38,31,61]
 for m in partial:
  P=alpha[m['alphabet_id']]['characters'];R={int(k):v for k,v in m['partial_R'].items()}
  assert len(P)==len(set(P))==83 and UNKNOWN not in P
  assert len(R)==len(set(R.values()))==17 and R[66]==0
  assert sorted(set(range(83))-set(R))==m['missing_R_labels'] and len(m['missing_R_labels'])==66
  assert m['origins']==[m['alphabet_id']+'-B-G07']
 assert original['counts']['complete_coordinate_keys']==0 and original['counts']['unique_partial_compatible_maps']==4
 ctrl=controls()
 (out/'generated').mkdir(parents=True)
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 save(out/'generated/CONTROLS.json',ctrl)
 rels=DOCS+[ORIGINAL_INPUT,ORIGINAL_RESULT,PARTIAL,REGISTRY]
 save(out/'INPUTS.json',{'schema':1,'date':'2026-10-11','prepared_utc':stamp(),
  'owned_paths':['scripts/tier1_coordinate_partial_diagnostics.py','results/tier1_coordinate_partial_diagnostics_20261011/'],
  'input_allowlist':rels+[EYES], 'input_pins':[metadata(root/x,x) for x in rels],
  'expected_Eye_pin':{'path':EYES,'bytes':PINS[EYES][0],'raw_sha256':PINS[EYES][1]},
  'source':metadata(Path(__file__)),'executed_source':'generated/EXECUTED_SOURCE.py',
  'equation':RULE,'frame':FRAME,'unknown_display_codepoint':'U+25A1 outside every selected P',
  'map_ids':[m['id'] for m in partial],'fixed_alphabet_ids':[m['alphabet_id'] for m in partial],
  'crib_annotation':'Only east4/west4/east5 c2..c18 are consumed GENERATED GUESS G07; no other known position is marked consumed. Reused directed crib edges are annotated separately; unconsumed is not independent.',
  'controls':ctrl,'Eye_access_before_controls':0,'limits':LIMITS})
 print(json.dumps({'stage':'prepared','controls':ctrl,'source':metadata(Path(__file__))},ensure_ascii=False))

def run(root,out):
 source_pin(out);inp=load(out/'INPUTS.json');assert inp['controls']['status']=='PASS'
 assert not (out/'generated/DISPLAYS.json').exists(),'no repeated computation'
 partial=read(root,PARTIAL);registry=read(root,REGISTRY);read(root,ORIGINAL_RESULT)
 alpha={x['id']:x for x in registry['alphabets']}
 # This is the first canonical Eye read, after all meaningful synthetic controls.
 eyes=read(root,EYES)
 messages=list(eyes['messages'].items())
 assert [k for k,_ in messages]==['east1','west1','east2','west2','east3','west3','east4','west4','east5']
 assert [len(v['values']) for _,v in messages]==[99,103,118,102,137,124,119,120,114]
 bvalues=eyes['messages']['east4']['values']
 crib_edges={(bvalues[j-1],bvalues[j]) for j in range(2,19)}
 assert len(crib_edges)==17
 displays=[];summaries=[]
 for m in partial:
  P=alpha[m['alphabet_id']]['characters'];R={int(k):v for k,v in m['partial_R'].items()};B=m['B']
  current=[]
  for message,obj in messages:
   v=obj['values'];assert all(type(x)==int and 0<=x<83 for x in v)
   assert all(v[i]!=v[i-1] for i in range(1,len(v))) and v[1]==66
   d=display(v,R,B,P,message,crib_edges);d['map_id']=m['id'];d['alphabet_id']=m['alphabet_id']
   assert all(p!=B for p in d['plaintext_residues'] if p is not None)
   if message in GROUP_B: assert d['display_full'][:17]==CRIB and all(d['consumed_G07_mask'][:17])
   displays.append(d);current.append(d)
  sums={scope:{k:sum(d[scope][k] for d in current) for k in ['slots','known','UNKNOWN','consumed_crib_known','unconsumed_known','reused_crib_directed_edge_known','unconsumed_replayed_crib_edge_known','unconsumed_new_directed_edge_known']} for scope in ['full','header','body']}
  unconsumed_edges={tuple(edge) for d in current for edge,p,c in zip(d['directed_cipher_edges'],d['plaintext_residues'],d['consumed_G07_mask']) if p is not None and not c}
  summaries.append({'distinct_consumed_crib_directed_edges':len(crib_edges),
   'distinct_unconsumed_known_directed_edges':len(unconsumed_edges),
   'distinct_unconsumed_new_directed_edges':len(unconsumed_edges-crib_edges),
   'distinct_unconsumed_replayed_crib_directed_edges':len(unconsumed_edges&crib_edges),
   'map_id':m['id'],'alphabet_id':m['alphabet_id'],'B':B,'B_symbol':P[B],
   'B_symbol_codepoint':f'U+{ord(P[B]):04X}','B_symbol_observed_known_count':0,
   'known_R_entries':17,'missing_R_entries':66,'partial_R':m['partial_R'],
   'ordered_P83':P,'ordered_P83_codepoints':[f'U+{ord(ch):04X}' for ch in P],
   'alphabet_UTF8_sha256':hashlib.sha256(P.encode('utf-8')).hexdigest(),
   'original_origins':m['origins'],'coverage':sums,
   'per_message':[{k:d[k] for k in ['message','observed_label_count','full','header','body','local_known_edge_arithmetic_checks']} for d in current]})
 assert len(displays)==36
 save(out/'generated/DISPLAYS.json',displays)
 save(out/'generated/COVERAGE.json',summaries)
 save(out/'generated/READING.json',{'status':'PENDING_ROOT_CONFIRMATION','root_confirmed_map_ids':[],
  'root_actual_partial_display_reads':0,'ordinary_full_decryption_reads':0,'coherent_uncribbed_passages':None,
  'instruction':'Do not mark actual root reading before explicit confirmation of all9 full/header/body displays per map.'})
 print(json.dumps({'stage':'computed','partial_displays':36,'coverage':summaries},ensure_ascii=False))

def show(out,map_id):
 source_pin(out);ds=load(out/'generated/DISPLAYS.json')
 chosen=[d for d in ds if map_id is None or d['map_id']==map_id]
 assert chosen and len(chosen) in [9,36]
 print('PARTIAL ONLY; c0 metadata; c1 initial coordinate; header14=c2..c15; body=c16 onward; UNKNOWN='+UNKNOWN)
 for d in chosen:
  print('\n'+d['map_id']+' '+d['alphabet_id']+' '+d['message']+' '+json.dumps(d['full']))
  print('FULL '+json.dumps(d['display_full'],ensure_ascii=False))
  print('HEADER14 '+json.dumps(d['display_header'],ensure_ascii=False))
  print('BODY '+json.dumps(d['display_body'],ensure_ascii=False))
  print('CONSUMED G07 '+('c2..c18' if d['message'] in GROUP_B else 'none; known positions unconsumed, directed-edge replays separately annotated'))
 print('END PARTIAL DISPLAYS '+str(len(chosen))+'; read status unchanged, root confirmation required.')

def confirm(out,map_id,confirmation):
 source_pin(out);assert map_id in ['P0001','P0002','P0003','P0004']
 assert confirmation,'explicit root confirmation text required'
 r=load(out/'generated/READING.json');assert map_id not in r['root_confirmed_map_ids']
 r['root_confirmed_map_ids'].append(map_id)
 r.setdefault('root_confirmations',[]).append({'map_id':map_id,'text':confirmation,'recorded_utc':stamp()})
 r['root_actual_partial_display_reads']=9*len(r['root_confirmed_map_ids'])
 r['status']='ALL36_ROOT_CONFIRMED' if len(r['root_confirmed_map_ids'])==4 else 'PARTIAL_ROOT_CONFIRMED'
 save(out/'generated/READING.json',r)


def finalize(out):
 source=source_pin(out);inp=load(out/'INPUTS.json');ds=load(out/'generated/DISPLAYS.json')
 cover=load(out/'generated/COVERAGE.json');reading=load(out/'generated/READING.json')
 names=['EXECUTED_SOURCE.py','CONTROLS.json','DISPLAYS.json','COVERAGE.json','READING.json']
 sums={scope:{k:sum(d[scope][k] for d in ds) for k in ['slots','known','UNKNOWN','consumed_crib_known','unconsumed_known','reused_crib_directed_edge_known','unconsumed_replayed_crib_edge_known','unconsumed_new_directed_edge_known']} for scope in ['full','header','body']}
 compact=[{k:m[k] for k in ['map_id','alphabet_id','B','B_symbol','B_symbol_codepoint','known_R_entries','missing_R_entries','coverage','per_message','distinct_consumed_crib_directed_edges','distinct_unconsumed_known_directed_edges','distinct_unconsumed_new_directed_edges','distinct_unconsumed_replayed_crib_directed_edges']} for m in cover]
 save(out/'RESULT.json',{'schema':1,'date':'2026-10-11','status':'UNCLEAR','reading_status':reading['status'],
  'addon_to_original_result':ORIGINAL_RESULT,'original_result_unchanged_sha256':PINS[ORIGINAL_RESULT][1],
  'source':source,'source_changes_after_Eye':'none; exact pre-Eye source snapshot',
  'Eye_pin':inp['expected_Eye_pin'],'partial_input_pin':PINS[PARTIAL][1],
  'counts':{'existing_partial_maps':4,'new_cipher_hypotheses':0,'new_key_derivations':0,'new_word_pairs':0,
   'complete_R_keys':0,'full_key_decryptions':0,'partial_displays_computed':36,
   'root_actual_partial_display_reads':reading['root_actual_partial_display_reads'],
   'ordinary_full_reencryptions':0,'ordinary_body_reencryptions':0,
   'local_known_edge_arithmetic_checks':sum(d['local_known_edge_arithmetic_checks'] for d in ds)},
  'coverage':sums,'per_map':compact,'equation':RULE,'frame':FRAME,'limits':LIMITS,
  'controls':inp['controls'],'generated_manifest':[metadata(out/'generated'/n,'generated/'+n) for n in names],
  'dependencies':'Python3 standard library only',
  'regeneration':[f'python -X utf8 scripts/tier1_coordinate_partial_diagnostics.py --root . --out results/tier1_coordinate_partial_diagnostics_20261011 --stage {stage}' for stage in ['prepare','run','show','finalize']],
  'reading_rule':'show never marks reading; confirm only after explicit root confirmation, recorded verbatim; root-read status is not regenerated automatically.'})
 lines=['# Existing partial-coordinate diagnostics, October11','',
 'UNCLEAR: incomplete maps. Zero new keys/models or full-key decryptions. Root reading is '+reading['status']+'.',
 'Full is c2 onward (c0 metadata,c1 observed initial coordinate). Header is14 slots c2..c15; body carries c15 into c16.',
 'Only groupB c2..c18 consumes G07. Other known slots are unconsumed; directed crib-edge replays are separately counted. UNKNOWN remains null and U+25A1.',
 '', '| Map | Alphabet | Message | Full known/slots | Header known/14 | Body known/slots | Consumed G07 | Unconsumed known | Crib-edge replay | New-edge known | Root read |',
 '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
 for d in ds:
  k=d['map_id']; lines.append(f"| {k} | {d['alphabet_id']} | {d['message']} | {d['full']['known']}/{d['full']['slots']} | {d['header']['known']}/{d['header']['slots']} | {d['body']['known']}/{d['body']['slots']} | {d['full']['consumed_crib_known']} | {d['full']['unconsumed_known']} | {d['full']['unconsumed_replayed_crib_edge_known']} | {d['full']['unconsumed_new_directed_edge_known']} | {'confirmed' if k in reading['root_confirmed_map_ids'] else 'pending'} |")
 lines+=['','No normal full/body reencryption or readable full-key result is implied by a known-coordinate display.','']
 (out/'PARTIAL_ROWS.md').write_text('\n'.join(lines),encoding='utf-8',newline='\n')
 print(json.dumps({'stage':'finalized','status':'UNCLEAR','reading':reading['status'],'coverage':sums,'source':source},ensure_ascii=False))


def main():
 a=argparse.ArgumentParser();a.add_argument('--root',type=Path,default=Path('.'));a.add_argument('--out',type=Path,required=True)
 a.add_argument('--stage',choices=['prepare','run','show','confirm','finalize'],required=True)
 a.add_argument('--map-id');a.add_argument('--root-confirmation');ns=a.parse_args()
 if ns.stage=='prepare':prepare(ns.root,ns.out)
 elif ns.stage=='run':run(ns.root,ns.out)
 elif ns.stage=='show':show(ns.out,ns.map_id)
 elif ns.stage=='confirm':confirm(ns.out,ns.map_id,ns.root_confirmation)
 else:finalize(ns.out)

if __name__=='__main__':main()
