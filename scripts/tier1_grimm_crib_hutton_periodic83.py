#!/usr/bin/env python3
"""New Grimm cribs only: fixed-P Hutton-style83 periodic complete-key attack.
Own independent implementation. Never imports/executes the old project source.
"""
import argparse
import gzip
import hashlib
import json
import pathlib
from collections import Counter
from datetime import datetime, timezone

N=83
FRAME='c0_metadata_c1_event0_header15_body_clock15_carry_reset_P'
META=[
 'AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md','data/research-map.json',
 'notes/CRIB_ATTACK_PLAN.md','notes/DECRYPTION_ASSUMPTIONS.md',
 'notes/PLAINTEXT_ALPHABETS.md','notes/SOURCED_OPENING_CRIBS.md',
 'results/plaintext_alphabets_20261011/ALPHABETS.json',
 'results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json',
 'results/grimm_opening_cribs_20261011/COMPACT_PREFIXES.json',
 'results/grimm_opening_cribs_20261011/SOURCE_ORIGINS.json',
 'results/grimm_opening_cribs_20261011/INPUTS.json',
 'results/grimm_opening_cribs_20261011/RESULT.json',
 'scripts/tier1_sourced_crib_hutton_periodic.py',
 'results/tier1_sourced_crib_hutton_periodic_20261011/INPUTS.json',
 'results/tier1_sourced_crib_hutton_periodic_20261011/RESULT.json']
PINS={
 META[8]:'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0',
 META[10]:'fea09228e4d78db81b652f5981ddb9aa3403247b786fcf17d2dfbc4d11b66820',
 META[11]:'2b66ece1fac86b239fb2c7574bd81e109fe3701b281bb558cff57415508b2606',
 META[12]:'bb00672beddc7c7572c16730365f37d0435e91ae178cc35c5481afb3e18ed34a',
 META[13]:'47feabbdf0f2f3d0555901a69300423fa45bed4a92ea841efea7fa5263470ee1'}
EYE='data/derived/messages.json'
EYE_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[99,103,118,102,137,124,119,120,114]
GROUPS={'G24':(['east1','west1','east2'],24),'G20':(['east4','west4','east5'],20)}
RULE={
 'family':'same earlier fixed-P Hutton-style83 shift-and-swap adaptation; new source cribs only',
 'versions':{'1':'s=(1+k[t modL])mod83','2':'s=(2+k[t modL]+P.index(current first tile))mod83'},
 'initial_book':'exact fixed P83 identity order, no keyword mixing',
 'encoder':'x=current book position of plaintext; y=x+s mod83; emit book[y]; swap x,y',
 'decoder':'y=current book position of observed canonical label; x=y-s mod83; emit book[x]; swap x,y',
 'key_derivation':'known crib swaps determine book independently of key; derive residual y-x-1 or y-x-2-book[0] before swap; firstL gives complete key',
 'periods':'L1..10; every phase observed identifies it even when fewer than two cycles; missing phases UNIDENTIFIED, no guesses',
 'verification':'same complete first-member key across all3 group members; every remaining residual compared, no early censoring',
 'dedup':'same version,P,framing and true primitive DIVISOR period of complete key; no shortest finite-prefix period or cross-P aliases',
 'frame':FRAME,
 'reset':'same P/key/phase0 per original message; c0 ignored metadata, c1 plaintext0',
 'header_body':'15 decoded header characters; body begins c16 at clock15, book and key phase carry',
 'ordinary_body':'reencrypt actual text header15 to obtain book/clock15; encode actual body from that state',
 'source':'only186 unchanged group-specific GRM prefixes; preserve original case/spacing/punctuation; no SOC/GEN/KOC reruns',
 'alphabets':'30 fixed exact83 inventories/orders; unsupported/overlength explicit, no repair/trim',
 'evidence':'identical shared openings repeat constraints, not independent plaintext confirmation',
 'success':'whole-crib complete key is only compatibility; sustained coherent uncribbed FI/EN plus ordinary reencryption is SIGNAL',
 'limits':'no universal no-repeat/isomorph/flatness/mod101 or Noita authorship; all9 exposed; no scorer/null/p-value/free deck/fitted optimizer;0 supplied-word credit'}


def sha(raw): return hashlib.sha256(raw).hexdigest()


def pin(path,rel=None):
 raw=path.read_bytes(); p={'path':rel or str(path),'bytes':len(raw),'sha256':sha(raw)}
 if path.suffix!='.gz':p['canonical_LF_sha256']=sha(raw.replace(b'\r\n',b'\n'))
 return p


def load(path): return json.loads(path.read_text(encoding='utf-8-sig'))


def dump(path,value):
 path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')


def gzip_dump(path,value):
 with path.open('wb') as raw:
  with gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0) as z:
   z.write((json.dumps(value,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))


def gzip_load(path):
 with gzip.open(path,'rt',encoding='utf-8') as f:return json.load(f)


def validate(values,key,version,book,clock):
 if version not in (1,2) or not key or type(clock) is not int or clock<0:
  raise ValueError('invalid key/version/clock')
 if sorted(book)!=list(range(83)) or not all(type(v) is int and 0<=v<83 for v in values+key):
  raise ValueError('invalid symbols/book')


def encode(values,key,version,start=None,clock=0):
 book=list(range(83)) if start is None else list(start)
 validate(values,key,version,book,clock); result=[]
 for i,p in enumerate(values):
  k=key[(clock+i)%len(key)]; shift=(1+k if version==1 else 2+k+book[0])%83
  x=book.index(p); y=(x+shift)%83
  result.append(book[y]); book[x],book[y]=book[y],book[x]
 return result,book,clock+len(values)


def decode(values,key,version,start=None,clock=0):
 book=list(range(83)) if start is None else list(start)
 validate(values,key,version,book,clock); result=[]
 for i,c in enumerate(values):
  k=key[(clock+i)%len(key)]; shift=(1+k if version==1 else 2+k+book[0])%83
  y=book.index(c); x=(y-shift)%83
  result.append(book[x]); book[x],book[y]=book[y],book[x]
 return result,book,clock+len(values)


def trajectory(p,c):
 assert len(p)==len(c)
 book=list(range(83)); events=[]
 for t,(plain,cipher) in enumerate(zip(p,c)):
  x,y=book.index(plain),book.index(cipher)
  events.append({'t':t,'raw_cipher_index':t+1,'plain':plain,'cipher':cipher,
                 'x':x,'y':y,'top_before':book[0]})
  book[x],book[y]=book[y],book[x]
 return events


def residual(events,version):
 return [(e['y']-e['x']-1 if version==1 else e['y']-e['x']-2-e['top_before'])%83 for e in events]


def identify(sequences,period):
 first=next(iter(sequences.values()))
 if len(first)<period:
  return {'status':'UNIDENTIFIED','key':None,'missing_phases':list(range(len(first),period)),
          'comparisons_available':0,'comparisons_evaluated':0,'post_key_constraints_available':0,
          'post_key_constraints_evaluated':0}
 key=first[:period]; witnesses=[]; comparisons=0; post=0
 for mi,(name,values) in enumerate(sequences.items()):
  for t,value in enumerate(values):
   if mi==0 and t<period:continue
   comparisons+=1; post+=t>=period
   if value!=key[t%period]:
    witnesses.append({'message':name,'t':t,'raw_cipher_index':t+1,
                       'expected_key_residue':key[t%period],'actual_residual':value})
 return {'status':'PERIOD_CONTRADICTION' if witnesses else 'COMPLETE_CRIB_HIT',
  'key':key,'missing_phases':[],'comparisons_available':3*len(first)-period,
  'comparisons_evaluated':comparisons,'post_key_constraints_available':3*(len(first)-period),
  'post_key_constraints_evaluated':post,'contradiction_count':len(witnesses),
  'first_contradiction':witnesses[0] if witnesses else None,
  'all_contradiction_positions':[[w['message'],w['t']] for w in witnesses]}


def primitive(key):
 if not key:raise ValueError('empty key')
 return next(key[:d] for d in range(1,len(key)+1) if len(key)%d==0 and key==key[:d]*(len(key)//d))


def character_oracle(text,chars,key,version,inverse=False,start=None,clock=0):
 # Independent83-entry character lookup table, not production inverse arithmetic.
 book=list(chars) if start is None else list(start); out=[]; events=[]
 for i,ch in enumerate(text):
  top=chars.index(book[0]); s=(key[(clock+i)%len(key)]+(1 if version==1 else 2+top))%83
  table={book[(r+s)%83]:book[r] for r in range(83)}
  if inverse:
   cipher=ch; plain=table[cipher]
  else:
   plain=ch; cipher=next(c for c,p in table.items() if p==plain)
  x=book.index(plain); y=book.index(cipher)
  events.append({'x':x,'y':y,'top_before':top})
  out.append(plain if inverse else cipher); book[x],book[y]=book[y],book[x]
 return ''.join(out),book,clock+len(text),events


def ordinary_checks(text,chars,cipher,key,version):
 p=[chars.index(ch) for ch in text]
 full,_,_=encode(p,key,version)
 h,state,clock=encode(p[:15],key,version)
 body,_,_=encode(p[15:],key,version,state,clock)
 return {'ordinary_full_from_text':full==cipher,
         'ordinary_header_from_text':h==cipher[:15],
         'ordinary_carried_body_from_text':body==cipher[15:],
         'body_clock':clock}


def controls(alphabets):
 chars=next(a['characters'] for a in alphabets if a['id']=='P83-015')
 keys={1:[[65],[7,42,82],[33,0,71,2,12,54,8],[8,21,0,82,6,32,44,5,69,10]],
       2:[[17],[4,31,79],[0,81,12,17,8,29,3],[3,18,1,80,9,30,46,4,72,12]]}
 texts=['THIS IS A KNOWN MESSAGE. ','TÄMÄ ON TUNNETTU VIESTI. ',
        'HYVÄÄ PÄIVÄÄ, ETSIJÄ! ','WELCOME TO THE WORLD. ']
 crib_lengths=[13,17,19,20]; fixtures=[]; totals=Counter(); per_version={}
 for version in (1,2):
  q=Counter()
  for ci,key in enumerate(keys[version]):
   assert primitive(key)==key
   ptext=texts[ci]+chars+texts[(ci+1)%4]
   p=[chars.index(ch) for ch in ptext]
   oracle_cipher,oracle_end,oracle_clock,oracle_events=character_oracle(ptext,chars,key,version)
   cipher=[chars.index(c) for c in oracle_cipher]
   enc,eb,ec=encode(p,key,version); dec,db,dc=decode(cipher,key,version)
   assert enc==cipher and dec==p
   assert [chars[x] for x in eb]==oracle_end and db==eb and ec==dc==oracle_clock
   inverse,ib,ic,_=character_oracle(oracle_cipher,chars,key,version,True)
   assert inverse==ptext and ib==oracle_end and ic==oracle_clock
   events=trajectory(p,cipher)
   assert [dict((k,e[k]) for k in ('x','y','top_before')) for e in events]==oracle_events
   seq=residual(events,version)
   assert seq==[key[t%len(key)] for t in range(len(p))]
   m=crib_lengths[ci]; packet={name:seq[:m] for name in ('a','b','c')}
   got=identify(packet,len(key))
   assert got['status']=='COMPLETE_CRIB_HIT' and got['key']==key
   recovered,_,_=decode(cipher,got['key'],version)
   assert ''.join(chars[v] for v in recovered)==ptext
   chk=ordinary_checks(ptext,chars,cipher,key,version)
   assert all(chk[k] for k in ('ordinary_full_from_text','ordinary_header_from_text','ordinary_carried_body_from_text'))
   header,hb,hclock=decode(cipher[:15],key,version)
   body,bb,bclock=decode(cipher[15:],key,version,hb,hclock)
   assert header+body==p and bb==db and bclock==dc
   assert encode(p,key,version)[0]==cipher  # Separate reset invocation.
   bad=cipher[:m]; bad[-1]=(bad[-1]+1)%83
   seq_bad=residual(trajectory(p[:m],bad),version)
   assert identify({'a':seq_bad,'b':seq[:m],'c':seq[:m]},len(key))['status']=='PERIOD_CONTRADICTION'
   assert identify({'a':seq[:len(key)-1],'b':seq[:len(key)-1],'c':seq[:len(key)-1]},len(key))['status']=='UNIDENTIFIED'
   fixtures.append({'version':version,'control':ci+1,'alphabet':'P83-015','key':key,
    'crib_length':m,'crib':ptext[:m],'full_plaintext':ptext,'plaintext_indices':p,
    'cipher_values':cipher,'metadata_c0':(11+7*ci+version)%83,'checks':chk,
    'exact_complete_key_recovered':True,'exact_fulltext_recovered':True})
   q['fresh_exact_complete_keys']+=1; q['fresh_exact_fulltexts']+=1
   q['ordinary_full_from_text']+=1; q['ordinary_carried_body_from_text']+=1
   q['known_residual_oracle_events']+=len(p)
   for values in ([],[0],[82],[1,2],[82,0,41],list(range(83))):
    e,b,c=encode(values,key,version); d,bd,cd=decode(e,key,version)
    assert d==values and b==bd and c==cd==len(values)
    small=''.join(chars[v] for v in values)
    expected,_,_,_=character_oracle(small,chars,key,version)
    assert e==[chars.index(ch) for ch in expected]
    q['empty_singleton_odd_even_all83_boundaries']+=1
   for rank in range(83):
    value,_,_=encode([rank],key,version)
    assert decode(value,key,version)[0]==[rank]
    q['independent_one_event_all83_inverse_choices']+=1
  assert q['fresh_exact_complete_keys']==4
  per_version[str(version)]=dict(q); totals.update(q)
 assert primitive([1,2,1,2,1,2])==[1,2]
 assert primitive([1,2,1])==[1,2,1]  # Finite prefix period2 is not an infinite-key divisor.
 for fn,args in ((primitive,([],)),(encode,([] ,[],1)),(decode,([],[],2))):
  try:fn(*args)
  except ValueError:pass
  else:raise AssertionError('empty key menu accepted')
 for version in (1,2):
  key=[82] if version==1 else [81]
  assert encode([0,0],key,version)[0]==[0,0]  # No structural no-repeat claim.
 totals['primitive_divisor_and_nondivisor_examples']=2
 totals['empty_key_rejections']=3
 totals['intentional_adjacent_repeat_witnesses']=2
 return {'status':'PASS','counts':dict(totals),'by_version':per_version,
  'fixed_known_keys':keys,'control_crib_lengths':crib_lengths,'four_per_version':True,
  'fulltexts_contain_all83_characters':True,'independent_oracle':'character-book full substitution table; no old modules',
  'controls_are_not_actual_source_cribs':True,'no_published_testvector_claim':True},fixtures


def metadata(root):
 raw_data={}; pins=[]
 for rel in META:
  path=root/rel; raw=path.read_bytes()
  if rel in PINS:assert sha(raw)==PINS[rel],rel
  raw_data[rel]=raw; pins.append(pin(path,rel))
 initial=json.loads(raw_data[META[8]].decode('utf-8-sig'))['alphabets']
 supplement=json.loads(raw_data[META[9]].decode('utf-8-sig'))['alphabets']
 assert len(initial)==29 and len(supplement)==1
 alphabets=initial+supplement
 assert [a['id'] for a in alphabets]==['P83-%03d'%i for i in range(1,31)]
 for a in alphabets:
  p=a['characters']; assert len(p)==len(set(p))==83
  assert a['codepoints']==['U+%04X'%ord(ch) for ch in p]
  assert a['UTF8_sha256']==sha(p.encode('utf-8'))
 packet=json.loads(raw_data[META[10]].decode('utf-8-sig')); cribs=packet['cribs']
 assert len(cribs)==186 and len({c['id'] for c in cribs})==186
 assert packet['counts']['eligible_distinct_prefix_alphabet_pairs']==1924
 assert packet['counts']['prior_exact_distinct_group_text_aliases']==0
 supports=0; planned=Counter(); origins=json.loads(raw_data[META[11]].decode('utf-8-sig'))
 for c in cribs:
  assert c['group'] in GROUPS and c['capacity']==GROUPS[c['group']][1]
  assert c['length_codepoints']==len(c['text']) and c['UTF8_sha256']==sha(c['text'].encode('utf-8'))
  assert c['codepoints']==['U+%04X'%ord(ch) for ch in c['text']]
  assert c['prior_exact_group_text_aliases']==[] and not c['duplicate_prior_hypothesis']
  for a in alphabets:
   supported=all(ch in a['characters'] for ch in c['text'])
   assert supported==(a['id'] in c['eligible_alphabet_ids'])
   supports+=supported
   for version in (1,2):
    for period in range(1,11):
     planned['nominal_tuples']+=1
     if not supported:planned['unsupported_tuples']+=1
     elif len(c['text'])>c['capacity']:planned['overlength_tuples']+=1
     elif len(c['text'])<period:planned['unidentified_phase_capacity']+=1
     else:planned['planned_complete_key_derivations']+=1
 assert supports==1924 and planned['nominal_tuples']==111600
 assert planned['planned_complete_key_derivations']>0
 previous=json.loads(raw_data[META[16]].decode('utf-8-sig'))
 previous_inputs=json.loads(raw_data[META[15]].decode('utf-8-sig'))
 assert previous['status']=='NOTHING' and previous['counts']['crib_hits']==0
 assert previous['counts']['whole_crib_contradictions']==24680
 source=previous.get('source_pin',previous.get('source'))
 if source is not None:
  actual=pin(root/META[14],META[14]); assert source['sha256'] in (actual['sha256'],actual['canonical_LF_sha256'])
 assert previous_inputs['assumptions']['initial_book']=='exact fixed registry P83 order, unrotated, no keyword mixing'
 return raw_data,pins,alphabets,cribs,packet,origins,dict(planned)


def source_pin(): return pin(pathlib.Path(__file__).resolve(),'scripts/tier1_grimm_crib_hutton_periodic83.py')


def prepare(root,out):
 if out.exists() and any(out.iterdir()):raise ValueError('fresh empty output required')
 data,pins,alphabets,cribs,packet,origins,planned=metadata(root)
 control,fixtures=controls(alphabets)
 out.mkdir(parents=True,exist_ok=True); (out/'generated').mkdir()
 for i,rel in enumerate(META):
  target='generated/INPUT_%02d_%s'%(i,pathlib.Path(rel).name)
  (out/target).write_bytes(data[rel]); pins[i]['snapshot']=target
 (out/'generated/EXECUTED_SOURCE.py').write_bytes(pathlib.Path(__file__).read_bytes())
 gzip_dump(out/'generated/CONTROL_FIXTURES.json.gz',fixtures)
 dump(out/'CONTROLS.json',control)
 dump(out/'INPUTS.json',{'schema':'grimm_hutton_periodic83_inputs_v1',
  'prepared_utc':datetime.now(timezone.utc).isoformat(),'status':'CONTROLS_PASS_BEFORE_EYE',
  'rule':RULE,'source_pin':source_pin(),'input_metadata':pins,'planned_counts':planned,
  'source_counts':packet['counts'],'GRM_crib_length_range':[min(len(c['text']) for c in cribs),max(len(c['text']) for c in cribs)],
  'source_scope':'Finnish Grimm source packet unchanged; no Noita authorship link; first paragraph openings/case hypotheses',
  'prior_overlap':{'source':META[14],'result':META[16],'same_model':True,
   'old_crib_scope':'SOC38+GEN8 only','old_crib_reruns':0,'new_GRM_prior_exact_aliases':0},
  'conditional_eye_input':{'path':EYE,'sha256':EYE_SHA},
  'canonical_schema':'ordered dict.messages, each record.values integers0..82; exact names/lengths asserted',
  'controls':control['counts'],'old_code_execution':False,'source_changes_after_eye_permitted':False,
  'all9_previously_exposed':True,'historical_supplied_word_credit':0})
 print(json.dumps({'milestone':'PREPARED_CONTROLS_PASS','source':source_pin(),
  'planned_counts':planned,'control_counts':control['counts']},ensure_ascii=False))


def verify_source(out):
 inputs=load(out/'INPUTS.json')
 assert source_pin()['sha256']==inputs['source_pin']['sha256']
 assert pin(out/'generated/EXECUTED_SOURCE.py')['sha256']==inputs['source_pin']['sha256']
 return inputs


def messages(root):
 path=root/EYE; raw=path.read_bytes(); assert sha(raw)==EYE_SHA
 d=json.loads(raw.decode('utf-8-sig'))
 assert isinstance(d['messages'],dict) and list(d['messages'])==NAMES
 values={}
 for name,length in zip(NAMES,LENGTHS):
  v=d['messages'][name]['values']
  assert len(v)==length and all(type(x) is int and 0<=x<83 for x in v)
  values[name]=v
 assert set(sum(values.values(),[]))==set(range(83))
 return values,pin(path,EYE)


def make_transcripts(cid,alphabet,key,version,raw):
 chars=alphabet['characters']; outputs=[]
 for name,values in raw.items():
  cipher=values[1:]; p,book,clock=decode(cipher,key,version)
  text=''.join(chars[v] for v in p); checks=ordinary_checks(text,chars,cipher,key,version)
  assert all(checks[k] for k in ('ordinary_full_from_text','ordinary_header_from_text','ordinary_carried_body_from_text'))
  assert len(p)==len(cipher) and clock==len(p)
  outputs.append({'candidate':cid,'message':name,'metadata_c0':values[0],
   'plaintext':text,'header15':text[:15],'body':text[15:],'plaintext_indices':p,
   'raw_values':values,'decoded_characters':len(p),'UNKNOWN_slots':0,
   'ordinary_checks':checks,'numerical_wire_replay':encode(p,key,version)[0]==cipher})
 return outputs


def run(root,out):
 inputs=verify_source(out)
 if (out/'generated/ATTEMPTS.jsonl.gz').exists():raise ValueError('single-use run; choose fresh out')
 _,pins,alphabets,cribs,packet,origins,planned=metadata(root)
 old={p['path']:p['sha256'] for p in inputs['input_metadata']}
 assert all(p['sha256']==old[p['path']] for p in pins)
 assert load(out/'CONTROLS.json')['status']=='PASS'
 raw,eye_pin=messages(root)  # First canonical numeric access occurs here, after controls.
 dump(out/'generated/ACTUAL_ACCESS.json',{'accessed_utc':datetime.now(timezone.utc).isoformat(),
  'canonical_pin':eye_pin,'source_before':source_pin(),'all_controls_pass_before_access':True,
  'all9_already_exposed':True})
 for g,(names,cap) in GROUPS.items():
  starts=[raw[name][1:cap+1] for name in names]
  assert starts[0]==starts[1]==starts[2],g
 totals=Counter(); by_version={str(v):Counter() for v in (1,2)}
 by_group={g:Counter() for g in GROUPS}; by_alphabet={a['id']:Counter() for a in alphabets}
 candidates=[]; seen={}; transcripts=[]; index=[]
 with (out/'generated/ATTEMPTS.jsonl.gz').open('wb') as binary:
  with gzip.GzipFile(filename='',mode='wb',fileobj=binary,mtime=0) as stream:
   for alphabet in alphabets:
    chars=alphabet['characters']; aid=alphabet['id']
    for crib in cribs:
     text=crib['text']; group=crib['group']; names,cap=GROUPS[group]
     missing=[{'position':i,'character':ch,'codepoint':'U+%04X'%ord(ch)} for i,ch in enumerate(text) if ch not in chars]
     p=None; events=None; sequences=None
     if not missing and len(text)<=cap:
      p=[chars.index(ch) for ch in text]
      events={name:trajectory(p,raw[name][1:len(p)+1]) for name in names}
      sequences={v:{name:residual(e,v) for name,e in events.items()} for v in (1,2)}
      totals['known_swap_trajectories_constructed']+=3
      totals['known_swap_events_constructed']+=3*len(p)
     for version in (1,2):
      for period in range(1,11):
       tid='GRMH-%06d'%(totals['nominal_tuples']+1)
       totals['nominal_tuples']+=1
       row={'id':tid,'source_family':'GRM_ONLY','alphabet':aid,
        'alphabet_UTF8_sha256':alphabet['UTF8_sha256'],'crib_id':crib['id'],
        'crib_text':text,'crib_length':len(text),'crib_UTF8_sha256':crib['UTF8_sha256'],
        'source_instance_ids':crib['source_instance_ids'],
        'origin_receipt':META[11],'source_packet_sha256':PINS[META[10]],
        'group':group,'group_members':names,'shared_c1_capacity':cap,
        'version':version,'version_shift':RULE['versions'][str(version)],'L':period,
        'initial_book':'exactP identity','frame':FRAME,'reset':'sameP/key/phase0',
        'missing_characters':missing,'overlength':len(text)>cap,
        'key_identification':'all phases, firstL residues of first group member',
        'comparisons_available':0,'comparisons_evaluated':0,
        'post_key_constraints_available':0,'post_key_constraints_evaluated':0,
        'prior_exact_crib_aliases':crib['prior_exact_group_text_aliases']}
       if missing:
        row['status']='UNSUPPORTED'
       elif len(text)>cap:
        row['status']='OVERLENGTH'
       else:
        result=identify(sequences[version],period); row.update(result)
        row['plaintext_indices']=p; row['swap_events_by_member']=events
        row['residuals_by_member']=sequences[version]
        if result['key'] is not None:
         row['key_characters']=''.join(chars[v] for v in result['key'])
         row['primitive_key']=primitive(result['key'])
         row['fewer_than_two_cycles']=len(text)<2*period
         totals['complete_key_derivations']+=1
         totals['derived_key_residues']+=period
         totals['fewer_than_two_cycles']+=row['fewer_than_two_cycles']
         totals['common_first_cycle_comparisons']+=2*period
        if row['status']=='COMPLETE_CRIB_HIT':
         key=row['primitive_key']
         for name in names:
          observed=raw[name][1:len(text)+1]
          assert encode(p,key,version)[0]==observed
          assert decode(observed,key,version)[0]==p
         signature=json.dumps([version,chars,key,FRAME],ensure_ascii=False,separators=(',',':'))
         if signature in seen:
          candidate=seen[signature]; candidate['origins'].append(tid)
          row['candidate_alias']=True
         else:
          cid='GRMHC-%03d'%(len(candidates)+1)
          candidate={'id':cid,'version':version,'alphabet':aid,'primitive_key':key,
                     'key_characters':' '.join('U+%04X'%ord(chars[k]) for k in key),
                     'literal_key_text':''.join(chars[k] for k in key),'origins':[tid],'frame':FRAME}
          seen[signature]=candidate; candidates.append(candidate)
          transcripts.extend(make_transcripts(cid,alphabet,key,version,raw))
          row['candidate_alias']=False
         row['candidate_id']=candidate['id']
       status=row['status']; totals[status]+=1
       for bucket in (by_version[str(version)],by_group[group],by_alphabet[aid]):
        bucket['nominal_tuples']+=1; bucket[status]+=1
        if row.get('key') is not None:bucket['complete_key_derivations']+=1
       for field in ('comparisons_available','comparisons_evaluated','post_key_constraints_available','post_key_constraints_evaluated'):
        totals[field]+=row[field]; by_version[str(version)][field]+=row[field]
       index.append({'id':tid,'alphabet':aid,'crib':crib['id'],'group':group,'version':version,'L':period,
                     'status':status,'candidate_id':row.get('candidate_id')})
       stream.write((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode('utf-8'))
 assert totals['nominal_tuples']==planned['nominal_tuples']==111600
 assert totals['complete_key_derivations']==planned['planned_complete_key_derivations']
 assert totals['comparisons_available']==totals['comparisons_evaluated']
 assert totals['post_key_constraints_available']==totals['post_key_constraints_evaluated']
 assert source_pin()['sha256']==inputs['source_pin']['sha256']
 gzip_dump(out/'generated/CANDIDATES.json.gz',candidates)
 gzip_dump(out/'generated/TRANSCRIPTS.json.gz',transcripts)
 gzip_dump(out/'generated/ROW_INDEX.json.gz',index)
 dump(out/'generated/INSPECTION.json',{'read_candidate_ids':[],
  'full_outputs_actually_read':0,'header_outputs_actually_read':0,'body_outputs_actually_read':0,
  'coherent_candidate_ids':[]})
 dump(out/'generated/RUN_COUNTS.json',{'counts':dict(totals),
  'by_version':{k:dict(v) for k,v in by_version.items()},'by_group':{k:dict(v) for k,v in by_group.items()},
  'by_alphabet':{k:dict(v) for k,v in by_alphabet.items()},'deduplicated_complete_keys':len(candidates),
  'candidate_alias_origins':sum(len(c['origins'])-1 for c in candidates),
  'full_message_decodings':len(transcripts),'decoded_characters':sum(t['decoded_characters'] for t in transcripts),
  'ordinary_full_text_reencryptions':sum(t['ordinary_checks']['ordinary_full_from_text'] for t in transcripts),
  'ordinary_carried_body_reencryptions':sum(t['ordinary_checks']['ordinary_carried_body_from_text'] for t in transcripts),
  'numerical_wire_replays':sum(t['numerical_wire_replay'] for t in transcripts),
  'UNKNOWN_slots':sum(t['UNKNOWN_slots'] for t in transcripts),
  'canonical_pin':eye_pin,'source_after_run':source_pin(),'source_unchanged_after_actual_access':True,
  'old_SOC_GEN_KOC_reruns':0,'historical_supplied_word_credit':0})
 print(json.dumps({'milestone':'RUN_COMPLETE','counts':dict(totals),
  'deduplicated_complete_keys':len(candidates),'full_message_decodings':len(transcripts),
  'candidate_outputs_unread':len(transcripts)},ensure_ascii=False))


def show(out,start,stop):
 verify_source(out); candidates=gzip_load(out/'generated/CANDIDATES.json.gz')
 ts=gzip_load(out/'generated/TRANSCRIPTS.json.gz')
 for c in candidates[start:stop]:
  print('CANDIDATE',json.dumps(c,ensure_ascii=False))
  for t in ts:
   if t['candidate']!=c['id']:continue
   print(t['message'],'FULL',json.dumps(t['plaintext'],ensure_ascii=False))
   print('HEADER15',json.dumps(t['header15'],ensure_ascii=False),'BODY',json.dumps(t['body'],ensure_ascii=False))
   print('ORDINARY_CHECKS',json.dumps(t['ordinary_checks']),'WIRE',t['numerical_wire_replay'])


def mark(out,ids,signal):
 verify_source(out); candidates=gzip_load(out/'generated/CANDIDATES.json.gz')
 reading=load(out/'generated/INSPECTION.json'); values=ids.split(',') if ids else []
 assert set(values)<={c['id'] for c in candidates}
 reading['read_candidate_ids']=sorted(set(reading['read_candidate_ids'])|set(values))
 count=len(reading['read_candidate_ids'])*9
 for field in ('full_outputs_actually_read','header_outputs_actually_read','body_outputs_actually_read'):reading[field]=count
 if signal:reading['coherent_candidate_ids']=sorted(set(reading['coherent_candidate_ids'])|set(values))
 reading['manual_mark_after_actual_reading']=True; dump(out/'generated/INSPECTION.json',reading)


def finalize(out):
 inputs=verify_source(out); r=load(out/'generated/RUN_COUNTS.json'); reading=load(out/'generated/INSPECTION.json')
 control=load(out/'CONTROLS.json'); unread=r['deduplicated_complete_keys']-len(reading['read_candidate_ids'])
 status='SIGNAL' if reading['coherent_candidate_ids'] else ('UNCLEAR' if unread or r['counts'].get('UNIDENTIFIED',0) else 'NOTHING')
 names=['EXECUTED_SOURCE.py','CONTROL_FIXTURES.json.gz','ACTUAL_ACCESS.json','ATTEMPTS.jsonl.gz',
        'CANDIDATES.json.gz','TRANSCRIPTS.json.gz','ROW_INDEX.json.gz','INSPECTION.json','RUN_COUNTS.json']
 names+=['INPUT_%02d_%s'%(i,pathlib.Path(rel).name) for i,rel in enumerate(META)]
 manifest=[pin(out/'generated'/name,'generated/'+name) for name in names]
 result={'schema':'grimm_hutton_periodic83_result_v1','date':datetime.now(timezone.utc).isoformat(),
  'status':status,'is_SIGNAL':status=='SIGNAL','rule':RULE,**r,'controls':control['counts'],
  'reading':reading,'unread_complete_keys':unread,'source_pin':source_pin(),
  'generated_manifest':manifest,'compact_note':'only new186GRM packet; same fixed prior model, zero old crib reruns',
  'metadata_inputs_outside_allowlist':[],'source_mutations_after_eye':False,
  'scope':'exact30P/186GRM/two versions/L1..10/c0meta/fullforward/commonreset; not entire-family exclusion',
  'editing_stopped_on_handoff':True,'fresh_regeneration':'SCOPE_REGEN.md; Python standard library only; no random seed'}
 dump(out/'RESULT.json',result)
 dump(out/'READING.json',{'status':'ALL_COMPLETE_CANDIDATES_READ' if not unread else 'COMPUTED_UNREAD',
                         **reading,'unread_complete_keys':unread})
 lines=['# Grimm Hutton periodic83 complete-key literal rows','',
  'All source/group/L/key/contradiction/swap-state tuples are in generated/ATTEMPTS.jsonl.gz.',
  'Only GRM source hypotheses are used; exact origins are linked by SOURCE_ORIGINS input snapshot.','',
  '| Alphabet | Version | Nominal | Unsupported | Overlength | Unidentified | Complete keys derived | Contradictions | Crib hits |',
  '|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 index=gzip_load(out/'generated/ROW_INDEX.json.gz')
 for aid in ['P83-%03d'%i for i in range(1,31)]:
  for version in (1,2):
   rows=[x for x in index if x['alphabet']==aid and x['version']==version]; q=Counter(x['status'] for x in rows)
   derived=q['PERIOD_CONTRADICTION']+q['COMPLETE_CRIB_HIT']
   lines.append('| %s | %d | %d | %d | %d | %d | %d | %d | %d |'%(aid,version,len(rows),
    q['UNSUPPORTED'],q['OVERLENGTH'],q['UNIDENTIFIED'],derived,q['PERIOD_CONTRADICTION'],q['COMPLETE_CRIB_HIT']))
 (out/'KEY_TRIAL_ROWS.md').write_text('\n'.join(lines)+'\n',encoding='utf-8',newline='\n')
 regen='''# Scope and fresh regeneration

Dependencies: Python standard library. No random seed or network/source retrieval.
Run with exact metadata/input pins restored, including original mutable ledger/instruction snapshots.
FRESH_OUTPUT must be a NEW empty directory; historical run overwriting is rejected.

```powershell
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage prepare
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage run
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage show --start 0 --stop 9999
# Mark only candidate IDs actually read in full/header/body, retaining every character:
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage mark --ids GRMHC-001
python scripts/tier1_grimm_crib_hutton_periodic83.py --root . --out results/FRESH_OUTPUT --stage finalize
```

If no complete key survives, omit show/mark. Surviving uninspected transcripts remain UNCLEAR.
INPUTS lists exact metadata dependencies; conditional canonical input is data/derived/messages.json.
No old CLI/module is executed. The earlier Hutton source was read only to confirm model and SOC/GEN scope.
All generated manifest paths are package-relative; gzip hashes concern raw compressed bytes, not LF.
Executed source is immutable after canonical access, preserved at generated/EXECUTED_SOURCE.py.

One fixed P identity book, two declared Hutton-style83 versions, L1..10, only unchanged GRM prefixes.
No keyword book/offset/normalization/alphabet change, null/scorer/fitted optimizer or source search.
All three member residual streams are checked against the first-member complete periodic key.
Comparisons include the other two members' firstL positions; post-key constraints count only t>=L.
Every available comparison is evaluated; first contradiction and all contradictory positions retained.
Common identical ciphertext openings duplicate constraints rather than independent evidence.
Primitive key aliases require actual divisor repetition of the full key; finite-prefix period is insufficient.
c0 metadata excluded; c1 text clock0, header15 carries evolving book and clock15 into body c16.
Ordinary full/from-header body text reencryption is distinct from numerical wire replay.
No Noita authorship or universal no-repeat/isomorphism/flatness/mod101 claim; zero historical word credit.
'''
 (out/'SCOPE_REGEN.md').write_text(regen,encoding='utf-8',newline='\n')
 print(json.dumps({'status':status,'source':source_pin(),'manifest_entries':len(manifest),
  'compact_files':[pin(out/name,name) for name in ('INPUTS.json','RESULT.json','CONTROLS.json','KEY_TRIAL_ROWS.md','READING.json','SCOPE_REGEN.md')],
  'unread_complete_keys':unread},ensure_ascii=False))


def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--root',type=pathlib.Path,required=True);ap.add_argument('--out',type=pathlib.Path,required=True)
 ap.add_argument('--stage',choices=['prepare','run','show','mark','finalize'],required=True)
 ap.add_argument('--start',type=int,default=0);ap.add_argument('--stop',type=int,default=10)
 ap.add_argument('--ids',default='');ap.add_argument('--signal',action='store_true')
 a=ap.parse_args();root=a.root.resolve();out=a.out.resolve()
 if a.stage=='prepare':prepare(root,out)
 elif a.stage=='run':run(root,out)
 elif a.stage=='show':show(out,a.start,a.stop)
 elif a.stage=='mark':mark(out,a.ids,a.signal)
 else:finalize(out)


if __name__=='__main__':
 main()
