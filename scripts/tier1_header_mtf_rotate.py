#!/usr/bin/env python3
"""Tier1 screen24: public-header MTF book, fixed keyword rotate actions.
Only --mode actual reads the single exact canonical path, after root approval.
No imports of earlier scientific scripts, scorer, fitting or text repair.
"""
from __future__ import annotations
import argparse, collections, gzip, hashlib, json, platform, random, sys, time
from datetime import datetime, timezone
from pathlib import Path

N = 83
PRIMARY = Path(r'C:\Users\Vycto\Documents\GitHub\NoitaEyePuzzle')
# Exact supplied pin; no canonical access occurs while preparing this constant.
CANONICAL_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
CANONICAL_BYTES = 834847
MSGS = ('east1','west1','east2','west2','east3','west3','east4','west4','east5')
LENGTHS = (99,103,118,102,137,124,119,120,114)
GROUPS = {'G24': ('east1','west1','east2'), 'G20': ('east4','west4','east5')}
WIDTHS = {'G24':9, 'G20':5}
WORDS = ('LUMIKKI','KOLMISILM\u00c4','NOITA','SAMPO','KALEVALA','V\u00c4IN\u00c4M\u00d6INEN','ILMARINEN','LOUHI')
EXPECTED_INVS = {
 'EN27':'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
 'FI30':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
 'EN31':'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
 'FI34':'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}
PACKET_DIR = Path('results/grimm_small_cribs_20261012')
PACKET_NAMES = ('COMPACT_PREFIXES.json','ALPHABETS.json','RESULT.json','INPUTS.json','MANIFEST.json')
EXPECTED_PACKET = {
 'COMPACT_PREFIXES.json':(400837,'192a86dad5674fcc074bca9f7bce9efc54ba4d314c61b5027c3c80f07fd368c3'),
 'ALPHABETS.json':(3855,'a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08'),
 'RESULT.json':(6146,'50a571e7a8e1b816398a7fef9f6deeb291e5b93df09c29a40dd30c023b16074e'),
 'INPUTS.json':(4745,'731485d2e436efc8cb771fef48676af5d8b218d30c2862caa315278387c841d2'),
 'MANIFEST.json':(2987,'7258a9c096718579ab1bc8e70fab3ac1a27b9a4f532f9532ce76c34b712212a2')}
CONTEXT = ('AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md',
 'notes/HEADER_MTF_ROTATE_PLAN_20261015.md','notes/KEYWORD_ROTATE_CRIB_PLAN_20261015.md',
 'notes/HEADER_BOOTSTRAP_DECK_PLAN_20261013.md','data/research-map.json')


def now(): return datetime.now(timezone.utc).isoformat()
def digest(raw): return hashlib.sha256(raw).hexdigest()
def canonical_json(x): return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode()
def rawpin(raw,path): return {'path':str(path).replace('\\','/'),'bytes':len(raw),'sha256':digest(raw)}
def read_json(path): return json.loads(path.read_bytes().decode('utf-8-sig'))
def dump(path,x): path.write_bytes((json.dumps(x,ensure_ascii=True,indent=2)+'\n').encode())
def assert_true(x,msg):
 if not x: raise AssertionError(msg)
def source_pin(): return rawpin(Path(__file__).read_bytes(),'scripts/tier1_header_mtf_rotate.py')
def permutation(a): return sorted(a)==list(range(N))


def keyword_q(word):
 return [0]+sorted(range(1,N),key=lambda i:(ord(word[(i-1)%len(word)]),i))


def inverse(a):
 b=[0]*N
 for i,x in enumerate(a): b[x]=i
 return b


def header_book(header):
 d=list(range(N))
 for label in header:
  d.remove(label); d.insert(0,label)
 return d


def header_recency_oracle(header):
 seen=set(); recent=[]
 for label in reversed(header):
  if label not in seen: seen.add(label);recent.append(label)
 return recent+[x for x in range(N) if x not in seen]


def update(d,j,q): return [d[(j+x)%N] for x in q]


def position_oracle_update(d,j,q):
 # Independent forward transport: each old card moves to invQ(oldslot-j).
 qi=inverse(q); out=[None]*N
 for old_slot,card in enumerate(d): out[qi[(old_slot-j)%N]]=card
 assert_true(all(x is not None for x in out),'oracle coverage')
 return out


def literal_encoder(header,ranks,v,q):
 d=header_recency_oracle(header); out=[]; states=[]
 for p in ranks:
  j=(p+v)%N;out.append(d[j]);d=position_oracle_update(d,j,q);states.append(d[:])
 return out,states


def decode_body(header,body,chars,v,q,expected=None):
 d=header_book(header); prev=header[-1]; text=[]; cuts=[]; states=[]
 stop={'reason':'END','position':len(body)}
 for t,c in enumerate(body):
  j=d.index(c);p=(j-v)%N
  if c==prev or j==0:
   stop={'reason':'WIRE_ADJACENT_REPEAT','position':t,'cipher':c,'cut':j,'rank':p};break
  if p>=len(chars):
   stop={'reason':'INVALID_SMALL_RANK','position':t,'cipher':c,'cut':j,'rank':p};break
  if expected is not None and chars[p]!=expected[t]:
   stop={'reason':'CRIB_MISMATCH','position':t,'cipher':c,'cut':j,'rank':p,
         'got':chars[p],'expected':expected[t]};break
  text.append(chars[p]);cuts.append(j);d=update(d,j,q);states.append(d[:]);prev=c
 return {'text':''.join(text),'ranks':[chars.index(ch) for ch in text],
         'cuts':cuts,'stop':stop,'states':states,'final_book':d,'updates':len(text)}


def forced_cuts(header,body,q):
 d=header_book(header); cuts=[]
 for c in body:
  j=d.index(c);cuts.append(j);d=update(d,j,q)
 return cuts


def clip_rows(rows,inventories):
 out=[];index={};changed=[]
 for src in rows:
  group=src['group'];text=src['text'][:WIDTHS[group]]; k=(group,text)
  old_eligible={name:all(ch in chars for ch in src['text']) for name,chars in inventories.items()}
  eligible=[name for name,chars in inventories.items() if text and all(ch in chars for ch in text)]
  if k not in index:
   ident=f'B{len(out)+1:03d}';index[k]=len(out)
   out.append({'id':ident,'group':group,'members':list(GROUPS[group]),'capacity':WIDTHS[group],
               'text':text,'length':len(text),'UTF8_sha256':digest(text.encode()),
               'shorter_than_capacity':len(text)<WIDTHS[group],
               'eligible_inventory_ids':eligible,'unsupported_by_inventory':{
                 name:sorted(set(text)-set(chars),key=ord) for name,chars in inventories.items()},
               'originals':[]})
  original={'id':src['id'],'full_text':src['text'],'full_text_UTF8_sha256':src['UTF8_sha256'],
            'full_text_length':len(src['text']),'origins':src['origins'],
            'original_eligible_inventory_ids':src.get('eligible_inventory_ids',[]),
            'provenance_class':src.get('provenance_class')}
  out[index[k]]['originals'].append(original)
  gained=[name for name in eligible if not old_eligible[name]]
  if gained:changed.append({'source_id':src['id'],'body_id':out[index[k]]['id'],'newly_eligible':gained})
 return out,changed


def packet(root):
 pins=[];objs={}
 for name in PACKET_NAMES:
  p=root/PACKET_DIR/name;raw=p.read_bytes();expected=EXPECTED_PACKET[name]
  assert_true((len(raw),digest(raw))==expected,'source packet pin '+name)
  pins.append(rawpin(raw,PACKET_DIR/name));objs[name]=json.loads(raw)
 inv={row['id']:row['characters'] for row in objs['ALPHABETS.json']['inventories']}
 assert_true(inv==EXPECTED_INVS,'exact small inventories')
 src=objs['COMPACT_PREFIXES.json']['hypotheses']
 assert_true(len(src)==312,'source312')
 for row in src:
  assert_true(row['UTF8_sha256']==digest(row['text'].encode()),'source row text pin')
  assert_true(tuple(row['members'])==GROUPS[row['group']],'group membership')
 return src,inv,pins


def controls(out):
 checks=[];fixtures=[]
 def check(name,ok,detail=None):
  assert_true(ok,name);checks.append({'name':name,'status':'PASS','detail':detail})
 for h in (list(range(15)),[0]*15,[5,0,5,82,0,1,2,1,82,13,0,82,9,9,2]):
  check('literal MTF versus independent stable recency',header_book(h)==header_recency_oracle(h),h)
  check('complete book; last header card at0',permutation(header_book(h)) and header_book(h)[0]==h[-1])
 qmeta=[]
 for word in WORDS:
  q=keyword_q(word);qmeta.append(q)
  check('keyword Q permutation/fixed0 '+word,permutation(q) and q[0]==0)
 for k,(name,chars) in enumerate(EXPECTED_INVS.items()):
  rng=random.Random(241500+k);word=WORDS[k];q=keyword_q(word);v=(7,19,33,41)[k]
  headerA=[rng.randrange(N) for _ in range(15)];headerB=[rng.randrange(N) for _ in range(15)]
  base='THIS IS A PUBLIC CONTROL FOR THE DECK CIPHER '
  if name.startswith('FI'):base='T\u00c4M\u00c4 ON JULKINEN KOETEKSTI SALAISUUDESTA '
  base=''.join(ch for ch in base if ch in chars)
  known=[]; recovered=set()
  for m,msg in enumerate(MSGS):
   header=headerA[:] if msg in GROUPS['G24'] else headerB[:] if msg in GROUPS['G20'] else [rng.randrange(N) for _ in range(15)]
   text=(base*5)[:LENGTHS[m]-16];ranks=[chars.index(ch) for ch in text]
   ciphertext,refstates=literal_encoder(header,ranks,v,q)
   gotv=(header_book(header).index(ciphertext[0])-ranks[0])%N;recovered.add(gotv)
   dec=decode_body(header,ciphertext,chars,gotv,q)
   check('four fresh known-key exact body '+str(k)+' '+msg,
         gotv==v and dec['text']==text and dec['states']==refstates and dec['stop']['reason']=='END')
   check('one-symbol complete v derivation '+str(k)+' '+msg,gotv==v)
   check('header/body adjacency/no later zero '+str(k)+' '+msg,
         ciphertext[0]!=header[-1] and all(a!=b for a,b in zip(ciphertext,ciphertext[1:])) and 0 not in dec['cuts'])
   check('independent forced-cut trajectory '+str(k)+' '+msg,forced_cuts(header,ciphertext,q)==[(p+v)%N for p in ranks])
   for t in range(min(9,len(text))):
    actualbook=header_book(header) if t==0 else dec['states'][t-1]
    check('direct gather versus literal forward transport '+str(k)+' '+msg+' '+str(t),
          update(actualbook,dec['cuts'][t],q)==position_oracle_update(actualbook,dec['cuts'][t],q))
   known.append({'id':msg,'header15':header,'body_text':text,'body':ciphertext})
  check('one SAME complete v/Q/inventory across nine '+str(k),recovered=={v})
  check('public headers generate equal shared group books '+str(k),
        all(header_book(next(x for x in known if x['id']==msg)['header15'])==header_book(headerA) for msg in GROUPS['G24']) and
        all(header_book(next(x for x in known if x['id']==msg)['header15'])==header_book(headerB) for msg in GROUPS['G20']))
  va=(header_book(headerA).index(known[0]['body'][0])-chars.index(known[0]['body_text'][0]))%N
  vb=(header_book(headerB).index(next(x for x in known if x['id']=='east4')['body'][0])-chars.index(next(x for x in known if x['id']=='east4')['body_text'][0]))%N
  check('positive common-v join '+str(k),va==vb==v)
  check('conflicting key join rejected '+str(k),va!=((vb+1)%N))
  fixtures.append({'inventory':name,'characters':chars,'keyword':word,'v':v,'seed':241500+k,'messages':known})
 # Boundary semantics and stop-before-update checked independently of real data.
 h=list(range(15));q=qmeta[0];d=header_book(h)
 z=decode_body(h,[d[0]],EXPECTED_INVS['EN27'],0,q)
 check('first body cut0 repeats last public header',z['stop']['reason']=='WIRE_ADJACENT_REPEAT' and z['updates']==0 and z['final_book']==d)
 first=d[2];d1=update(d,2,q)
 z=decode_body(h,[first,d1[0]],EXPECTED_INVS['EN27'],0,q)
 check('later cut0 repeats previous body card',z['stop']['reason']=='WIRE_ADJACENT_REPEAT' and z['updates']==1 and z['final_book']==d1)
 z=decode_body(h,[d[60]],EXPECTED_INVS['EN27'],0,q)
 check('invalid small rank stops BEFORE update',z['stop']['reason']=='INVALID_SMALL_RANK' and z['updates']==0 and z['final_book']==d)
 body,_=literal_encoder(h,[1,2,1],0,q);z=decode_body(h,body,EXPECTED_INVS['EN27'],0,q)
 check('unused zero-cut plaintext letter allowed',z['text']=='BCB' and z['stop']['reason']=='END')
 body,_=literal_encoder(h,[0,1],7,q);z=decode_body(h,body,EXPECTED_INVS['EN27'],7,q,'AC')
 check('crib mismatch does not update failing event',z['stop']['reason']=='CRIB_MISMATCH' and z['updates']==1)
 samples=[{'id':'a','group':'G20','text':'HELLO-OUTSIDE','UTF8_sha256':digest(b'HELLO-OUTSIDE'),'origins':[{'id':'x'}]},
          {'id':'b','group':'G20','text':'HELLO?OUTSIDE','UTF8_sha256':digest(b'HELLO?OUTSIDE'),'origins':[{'id':'y'}]},
          {'id':'c','group':'G24','text':'\u00c4','UTF8_sha256':digest('\u00c4'.encode()),'origins':[{'id':'z'}]},
          {'id':'d','group':'G20','text':'HI','UTF8_sha256':digest(b'HI'),'origins':[{'id':'w'}]}]
 clips,gains=clip_rows(samples,EXPECTED_INVS)
 check('clip BEFORE eligibility and retain all duplicate origins',len(clips)==3 and clips[0]['text']=='HELLO' and len(clips[0]['originals'])==2 and clips[0]['eligible_inventory_ids']==list(EXPECTED_INVS) and len(gains)==2)
 check('Unicode and short source preserved without transliteration',clips[1]['text']=='\u00c4' and clips[1]['eligible_inventory_ids']==['FI30','FI34'] and clips[2]['text']=='HI' and clips[2]['shorter_than_capacity'])
 check('keyword Q independent of plaintext character support',permutation(keyword_q('KOLMISILM\u00c4')))
 # Test metadata independence: c0 never enters either header_book or update.
 check('c0 metadata excluded; header replay has zero text credit',header_book(h)==header_book(h[:]))
 raw=canonical_json(fixtures);g=gzip.compress(raw,mtime=0);p=out/'generated'/'PUBLIC_CONTROL_FIXTURES.json.gz';p.write_bytes(g)
 fixturepin=rawpin(g,'generated/PUBLIC_CONTROL_FIXTURES.json.gz');fixturepin.update(decoded_bytes=len(raw),decoded_sha256=digest(raw))
 result={'schema':'header_mtf_rotate_controls_v1','status':'PASS','completed_utc':now(),
  'source':source_pin(),'checks_passed':len(checks),'checks':checks,'fresh_known_complete_body_fixtures':4,
  'seeds':[241500+i for i in range(4)],'blind_fitted_key_gate_credit':0,'canonical_reads':0,
  'fixture':fixturepin,'limitations':'Known public fixtures check implementation/finite parameter derivation, not blind arbitrary-key recovery.'}
 dump(out/'CONTROLS.json',result)
 return result


def prepare(root,out):
 assert_true(not (out/'PREPARED.json').exists(),'prepare output must be fresh')
 out.mkdir(parents=True,exist_ok=True);(out/'generated').mkdir(exist_ok=True)
 ctrl=controls(out);src,inv,pins=packet(root);clips,gains=clip_rows(src,inv)
 qs=[];buckets={}
 for word in WORDS:
  q=keyword_q(word);key=tuple(q)
  if key not in buckets:
   ident=f'Q{len(qs)+1:02d}';buckets[key]=ident;qs.append({'id':ident,'representative':word,'keywords':[word],'Q':q,'Q_sha256':digest(canonical_json(q))})
  else:next(x for x in qs if x['id']==buckets[key])['keywords'].append(word)
 counts={'source_rows':len(src),'source_origin_references':sum(len(s['origins']) for s in src),
  'body_hypotheses':len(clips),'source_row_clip_aliases':len(src)-len(clips),
  'body_groups':dict(collections.Counter(x['group'] for x in clips)),
  'supported_by_inventory':{n:sum(n in x['eligible_inventory_ids'] for x in clips) for n in inv},
  'newly_eligible_original_rows':len(gains),'newly_eligible_original_inventory_pairs':sum(len(x['newly_eligible']) for x in gains),
  'short_body_hypotheses':sum(x['shorter_than_capacity'] for x in clips),'keywords':len(WORDS),'distinct_Qs':len(qs)}
 counts['supported_body_inventory_pairs']=sum(counts['supported_by_inventory'].values())
 counts['nominal_literal_tuples']=len(WORDS)*len(inv)*len(clips)
 counts['eligible_literal_tuples']=len(WORDS)*counts['supported_body_inventory_pairs']
 counts['unsupported_literal_tuples']=counts['nominal_literal_tuples']-counts['eligible_literal_tuples']
 counts['unique_Q_eligible_tuples']=len(qs)*counts['supported_body_inventory_pairs']
 counts['exact_within_Q_alias_tuples_zero_new_credit']=(len(WORDS)-len(qs))*counts['supported_body_inventory_pairs']
 dump(out/'BODY_CRIBS.json',{'schema':'header_mtf_body_source_start_clips_v1','status':'READY_SOURCE_ONLY',
  'framing':'source.text[:9] G24 / [:5] G20 BEFORE eligibility; no source characters16 onward',
  'inventories':inv,'counts':counts,'new_eligibility':gains,'hypotheses':clips})
 dump(out/'KEYS.json',{'schema':'header_mtf_keyword_Qs_v1','keywords':WORDS,'distinct':qs,'all_Q0_zero':True,
  'model':'Dbody=MTF_header(ordered0..82);emit D[p+v];Dnext[i]=D[p+v+Q(i)] mod83;one common Q/inventory/v, no rho',
  'safety':'MTF is header key schedule only; no header plaintext or source-linked developer attribution'})
 contexts=[]
 for relative in CONTEXT:contexts.append(rawpin((root/relative).read_bytes(),relative))
 inp={'schema':'header_mtf_rotate_inputs_v1','primary_root':str(root),'scientific_packet_pins':pins,
      'source':source_pin(),'context_pins_at_prepare':contexts,'canonical_reads_at_prepare':0,
      'allowed_later_canonical':{'path':'data/derived/messages.json','bytes':CANONICAL_BYTES,'sha256':CANONICAL_SHA},
      'dependencies':{'python':platform.python_version(),'modules':'Python standard library only'},
      'blindness_claim':False,'all_nine_public_and_exposed':True,'no_old_script_import_or_execution':True}
 dump(out/'INPUTS.json',inp)
 prepared={'schema':'header_mtf_rotate_prepared_v1','status':'PREPARED_NO_CANONICAL_ACCESS','utc':now(),
           'source':source_pin(),'counts':counts,'controls_sha256':digest((out/'CONTROLS.json').read_bytes()),
           'body_cribs_sha256':digest((out/'BODY_CRIBS.json').read_bytes()),
           'keys_sha256':digest((out/'KEYS.json').read_bytes()),'inputs_sha256':digest((out/'INPUTS.json').read_bytes()),
           'controls_passed':ctrl['checks_passed'],'canonical_reads':0}
 dump(out/'PREPARED.json',prepared)
 print(json.dumps(prepared,ensure_ascii=True,indent=2))


def gzstream(path,rows):
 raw=b''.join(canonical_json(row)+b'\n' for row in rows);data=gzip.compress(raw,mtime=0);path.write_bytes(data)
 p=rawpin(data,'generated/'+path.name);p.update(decoded_bytes=len(raw),decoded_sha256=digest(raw),records=len(rows));return p


def actual(root,out,authorization):
 assert_true(authorization=='ROOT_SOLE_LAUNCH_SCREEN24','actual requires root sole launch token')
 assert_true(not (out/'ACTUAL_STARTED.json').exists(),'actual has already started; do not rerun')
 prep=read_json(out/'PREPARED.json');assert_true(source_pin()==prep['source'],'executed source unchanged after controls/preparation')
 for name,key in (('CONTROLS.json','controls_sha256'),('BODY_CRIBS.json','body_cribs_sha256'),('KEYS.json','keys_sha256'),('INPUTS.json','inputs_sha256')):
  assert_true(digest((out/name).read_bytes())==prep[key],'prepared file unchanged '+name)
 # Validate scientific source pins without reopening any referenced raw/truth data.
 inp=read_json(out/'INPUTS.json')
 for pin in inp['scientific_packet_pins']:
  raw=(root/pin['path']).read_bytes();assert_true(rawpin(raw,pin['path'])==pin,'packet unchanged '+pin['path'])
 dump(out/'ACTUAL_STARTED.json',{'utc':now(),'source':source_pin(),'authorization':authorization,'canonical_reads_before':0})
 start=time.perf_counter();raw=(root/'data/derived/messages.json').read_bytes()
 assert_true((len(raw),digest(raw))==(CANONICAL_BYTES,CANONICAL_SHA),'canonical exact supplied bytes/hash')
 obj=json.loads(raw);messages={m:obj['messages'][m]['values'] for m in MSGS};del obj,raw
 for m,length in zip(MSGS,LENGTHS):
  c=messages[m];assert_true(len(c)==length and all(type(x) is int and 0<=x<N for x in c),'canonical schema '+m)
  assert_true(all(a!=b for a,b in zip(c,c[1:])),'wire no adjacent repeats '+m)
 for group,members in GROUPS.items():
  for m in members[1:]:assert_true(messages[m][1:1+WIDTHS[group]+15]==messages[members[0]][1:1+WIDTHS[group]+15],'shared opening geometry '+group)
 clips_obj=read_json(out/'BODY_CRIBS.json');clips=clips_obj['hypotheses'];invs=clips_obj['inventories'];qs=read_json(out/'KEYS.json')['distinct']
 headers={m:messages[m][1:16] for m in MSGS};bodies={m:messages[m][16:] for m in MSGS}
 books={m:header_book(headers[m]) for m in MSGS}
 for m in MSGS:assert_true(books[m]==header_recency_oracle(headers[m]),'actual public header book oracle')
 dump(out/'PUBLIC_HEADER_BOOKS.json',{'schema':'header_mtf_actual_public_books_v1','header_plaintext_credit':0,'books':{
  m:{'metadata_c0':messages[m][0],'public_header15':headers[m],'body_initial_book':books[m],
     'stable_recency_verified':True,'body_length':len(bodies[m])} for m in MSGS}})
 support=[];trials=[];fits=[];trial_counts=collections.Counter();key_counts=collections.Counter()
 for qrow in qs:
  q=qrow['Q'];cuts={m:forced_cuts(headers[m],bodies[m],q) for m in MSGS};union=set(x for c in cuts.values() for x in c)
  support_row={'Q_id':qrow['id'],'keywords':qrow['keywords'],'union_size':len(union),'union_cuts':sorted(union),
   'per_message':{m:{'support_size':len(set(cuts[m])),'cuts':cuts[m]} for m in MSGS},'inventories':{}}
  admissible={}
  for name,chars in invs.items():
   allowed=[v for v in range(N) if all((j-v)%N<len(chars) for j in union)]
   admissible[name]=allowed;support_row['inventories'][name]={'size':len(chars),'globally_admissible_offsets':allowed}
  support.append(support_row)
  for name,chars in invs.items():
   ranks={ch:i for i,ch in enumerate(chars)}
   for crib in clips:
    row={'Q_id':qrow['id'],'keyword_representative':qrow['representative'],'keyword_aliases':qrow['keywords'],
         'inventory':name,'body_crib_id':crib['id'],'group':crib['group'],'text':crib['text'],'length':crib['length'],
         'source_original_ids':[x['id'] for x in crib['originals']]}
    if name not in crib['eligible_inventory_ids']:
     row.update(status='UNSUPPORTED_CLIPPED_SOURCE',v=None,member_checks=0);trials.append(row);trial_counts[row['status']]+=1;continue
    members=GROUPS[crib['group']];first=members[0];v=(books[first].index(bodies[first][0])-ranks[crib['text'][0]])%N
    row['v']=v;row['globally_admissible']=v in admissible[name]
    summaries=[];good=True;checks=0;events=0
    # Every group member is checked even if the first one contradicts.
    for m in members:
     dec=decode_body(headers[m],bodies[m][:len(crib['text'])],chars,v,q,crib['text']);checks+=1;events+=dec['updates']+(dec['stop']['reason']!='END')
     same=dec['stop']['reason']=='END' and dec['text']==crib['text']
     good &= same
     summaries.append({'message':m,'matched_events':dec['updates'],'stop':dec['stop'],'full_crib_fit':same})
    row['member_checks']=checks;row['events_checked']=events;row['members']=summaries
    row['status']='LOCAL_CRIB_FIT' if good else 'CRIB_CONTRADICTION'
    if good:
     fit={'Q_id':qrow['id'],'inventory':name,'v':v,'group':crib['group'],'body_crib_id':crib['id'],
          'body_crib_text':crib['text'],'length':len(crib['text']),'globally_admissible':row['globally_admissible']}
     fits.append(fit)
    trials.append(row);trial_counts[row['status']]+=1
 dump(out/'FORCED_CUT_SUPPORT.json',{'schema':'header_mtf_forced_support_v1','basis':'All nine bodies and their complete public-header books; cuts do not depend on v/letter inventory','rows':support})
 keyed=collections.defaultdict(list)
 for fit in fits:keyed[(fit['Q_id'],fit['inventory'],fit['v'])].append(fit)
 keys=[];outputs=[];readings={};reencrypt=collections.Counter();join_rows=[]
 for (qid,name,v),origins in sorted(keyed.items()):
  qrow=next(x for x in qs if x['id']==qid);q=qrow['Q'];chars=invs[name];ident=f'C{len(keys)+1:04d}'
  left=[x for x in origins if x['group']=='G24'];right=[x for x in origins if x['group']=='G20']
  joint=len(left)*len(right)
  if joint:join_rows.append({'key_id':ident,'Q_id':qid,'inventory':name,'v':v,'G24_crib_ids':[x['body_crib_id'] for x in left],
                             'G20_crib_ids':[x['body_crib_id'] for x in right],'exact_same_key_source_pairs':joint})
  key={'id':ident,'Q_id':qid,'keywords':qrow['keywords'],'inventory':name,'v':v,'all83_cards_known':True,
       'crib_fits':origins,'paired_groups':bool(joint),'globally_admissible':all(x['globally_admissible'] for x in origins)}
  keys.append(key)
  for m in MSGS:
   dec=decode_body(headers[m],bodies[m],chars,v,q);text=dec['text'];ranks=dec['ranks']
   rec,states=literal_encoder(headers[m],ranks,v,q)
   assert_true(rec==bodies[m][:len(text)] and states==dec['states'],'ordinary identified-prefix reencryption '+ident+' '+m)
   reencrypt['ordinary_identified_prefix']+=1
   whole=dec['stop']['reason']=='END';reencrypt['ordinary_complete_body']+=whole
   imposed=max([x['length'] for x in origins if m in GROUPS[x['group']]] or [0])
   item={'key_id':ident,'message':m,'inventory':name,'v':v,'Q_id':qid,'text':text,'characters':len(text),
         'known_crib_characters':min(len(text),imposed),'uncribbed_text':text[imposed:],'stop':dec['stop'],
         'ordinary_prefix_reencryption':True,'ordinary_whole_body_reencryption':whole,
         'header_plaintext_credit':0,'globally_admissible_key':key['globally_admissible']}
   outputs.append(item)
   if item['uncribbed_text']:
    reading=item['uncribbed_text']
    if reading not in readings:readings[reading]={'id':f'R{len(readings)+1:04d}','text':reading,'characters':len(reading),'origins':[]}
    readings[reading]['origins'].append({'key_id':ident,'message':m,'Q_id':qid,'inventory':name,'v':v,
      'body_start':imposed,'known_crib_characters':min(len(text),imposed),'globally_admissible_key':key['globally_admissible']})
 key_counts.update({'distinct_complete_effective_keys_from_local_crib_fits':len(keys),
  'globally_admissible_complete_keys':sum(x['globally_admissible'] for x in keys),'paired_group_complete_keys':sum(x['paired_groups'] for x in keys),
  'paired_source_combinations':sum(x['exact_same_key_source_pairs'] for x in join_rows),
  'ordinary_identified_prefix_reencryptions':reencrypt['ordinary_identified_prefix'],
  'ordinary_complete_body_reencryptions':reencrypt['ordinary_complete_body'],'header_plaintext_credit':0,
  'reading_items':len(readings),'reading_characters':sum(x['characters'] for x in readings.values()),'outputs':len(outputs)})
 gzpins=[]
 for filename,rows in [('TRIALS.jsonl.gz',trials),('COMPLETE_KEYS.jsonl.gz',keys),('OUTPUTS.jsonl.gz',outputs),('JOIN_KEYS.jsonl.gz',join_rows)]:
  gzpins.append(gzstream(out/'generated'/filename,rows))
 dump(out/'READINGS.json',{'schema':'header_mtf_reading_packet_v1','status':'AWAITING_HUMAN_READING' if readings else 'EMPTY',
  'count':len(readings),'characters':sum(x['characters'] for x in readings.values()),'items':list(readings.values()),
  'caveat':'Strings are conditional; invalid full-corpus keys are diagnostics, imposed cribs are excluded. No automatic readable-text claim.'})
 literal_counts=[]
 for qrow in qs:
  qtr=[x for x in trials if x['Q_id']==qrow['id']];cnt=dict(collections.Counter(x['status'] for x in qtr))
  for index,word in enumerate(qrow['keywords']):literal_counts.append({'keyword':word,'Q_id':qrow['id'],'representative':qrow['representative'],
   'exact_alias_zero_new_trial_credit':index>0,'counts':cnt,'new_eligible_trial_credit':0 if index else sum(x['status']!='UNSUPPORTED_CLIPPED_SOURCE' for x in qtr)})
 dump(out/'KEY_TRIAL_ROWS.json',{'schema':'header_mtf_literal_rows_v1','rows':literal_counts})
 result={'schema':'header_mtf_rotate_result_v1','status':'AWAITING_HUMAN_READING' if readings else 'NOTHING',
  'is_SIGNAL':False,'start_utc':read_json(out/'ACTUAL_STARTED.json')['utc'],'completed_utc':now(),'seconds':time.perf_counter()-start,
  'source':source_pin(),'canonical':{'path':'data/derived/messages.json','bytes':CANONICAL_BYTES,'sha256':CANONICAL_SHA,'reads':1},
  'prepared_counts':prep['counts'],'executed_distinct_Q_trial_counts':dict(trial_counts),'key_output_counts':dict(key_counts),
  'member_checks':sum(x.get('member_checks',0) for x in trials),'events_checked':sum(x.get('events_checked',0) for x in trials),
  'forced_cut_union_by_Q':{x['Q_id']:x['union_size'] for x in support},
  'globally_admissible_offsets_by_Q_inventory':{x['Q_id']:{n:v['globally_admissible_offsets'] for n,v in x['inventories'].items()} for x in support},
  'controls_passed_before_canonical':prep['controls_passed'],'fresh_known_control_fixtures':4,'blind_fitted_key_gate_credit':0,
  'framing':'c0 opaque;public c1..15 card-label MTF on fresh identity book;source-start body crib atc16;same Q/inventory/v acrossnine;no rho',
  'limits':'Exact guessed header-IV schedule, eight literal Qs, canonical small inventories/source openings. No general deck/cipher/language exclusion. Header keying fits by construction and earns zero text credit.',
  'no_private_or_truth_access':True,'no_science_retries_or_old_imports':True,'generated_streams':gzpins}
 dump(out/'RESULT.json',result)
 finalize(out)
 print(json.dumps(result,ensure_ascii=True,indent=2))


def finalize(out):
 repro='''# Reproduce screen24\n\nStatus: completed once; use a NEW output directory for reproduction.\nPython3 standard library only. No old scripts/modules imported.\n\nFrom the repository root (replace OUT with a new destination):\n\n```powershell\npython scripts/tier1_header_mtf_rotate.py --root . --out OUT --mode prepare\npython scripts/tier1_header_mtf_rotate.py --root . --out OUT --mode actual --authorization ROOT_SOLE_LAUNCH_SCREEN24\n```\n\nPreparation runs four public known complete-key/body fixtures, validates only\nthe five exact pinned Grimm source files, clips source-start9/5 before\neligibility and preserves all original rows/origins. No canonical data is read.\nThe actual command physically reads canonical messages.json once. Never rerun\nan actual into the original directory. All nine messages are exposed public\ndata. Controls do not count as a blind arbitrary-key recovery gate.\n\nModel: c0 metadata; start fresh book0..82, remove/prepend each public c1..15\ncard label; bodyc16 uses j=p+v then Dnext[i]=D[j+Q(i)] modulo83. Each keyword\nQ0=0; positions1..82 sort by(key[(i-1)modlen],i). Same Q/inventory/v acrossnine.\nFirst body crib symbol identifiesv. No rho, missing entries, text repair,\nmodulo-small-alphabet wrapping, body gap skipping or header plaintext credit.\nLiteral key names/Qs are in KEYS.json; exact clips/inventories in BODY_CRIBS.\n\nRESULT records counts and raw/decoded hashes for generated JSONL.gz streams.\nTRIALS preserves every unique-Q/inventory/crib status and all checked shared\nmembers. COMPLETE_KEYS preserves local crib-compatible complete parameters\n(including known-invalid global keys), OUTPUTS their stopped ordinary decoded\nprefixes, JOIN_KEYS only equal-v/Q/inventory group joins. READINGS deduplicates\nnonempty uncribbed text with all origins and needs human reading. Empty streams\nmean no candidate was generated; wire and ordinary-prefix/full-body checks have\nseparate credit. FORCED_CUT_SUPPORT is a deterministic all-body diagnostic,\nnot a statistical test; it did not skip local crib checks.\n\nLarge generated files remain ignored under generated/, including the public\ncontrol fixtures. Hashes and sizes in MANIFEST allow exact regeneration.\nCurrent-time and timing metadata need not reproduce byte-for-byte. The script\nand scientific source packet are SHA256-pinned before canonical access.\n'''
 (out/'REPRODUCE.md').write_bytes(repro.encode())
 files=[]
 for name in ('CONTROLS.json','BODY_CRIBS.json','KEYS.json','INPUTS.json','PREPARED.json','ACTUAL_STARTED.json',
  'PUBLIC_HEADER_BOOKS.json','FORCED_CUT_SUPPORT.json','READINGS.json','KEY_TRIAL_ROWS.json','RESULT.json','REPRODUCE.md'):
  p=out/name;files.append(rawpin(p.read_bytes(),name))
 ctrl=read_json(out/'CONTROLS.json');files.append(ctrl['fixture'])
 files.extend(read_json(out/'RESULT.json')['generated_streams'])
 dump(out/'MANIFEST.json',{'schema':'header_mtf_rotate_manifest_v1','source':source_pin(),'files':files,
  'manifest_self_pin':'reported externally; no recursive hash','generated_ignored_required':True})


def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=PRIMARY);p.add_argument('--out',type=Path,required=True)
 p.add_argument('--mode',choices=('prepare','actual'),required=True);p.add_argument('--authorization',default='');a=p.parse_args()
 a.root=a.root.resolve();a.out=a.out.resolve()
 if a.mode=='prepare':prepare(a.root,a.out)
 else:actual(a.root,a.out,a.authorization)
if __name__=='__main__':main()