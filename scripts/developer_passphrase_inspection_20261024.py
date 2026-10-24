"""Select full diagnostics and verify valid source prefixes without repairing text."""
import collections,itertools,json,time
import developer_passphrases_20261024 as t
np,base=t.setup()
import dictionary_extra_families as ex,dictionary_legacy_families as leg,dictionary_crc_recipes as crc,dictionary_purho_families as pur,dictionary_spritz as spr
t.END=time.monotonic()+600;t.guard();models=np.load(base.GEN/'ngrams.npy');messages=t.eye();static=pur.getstatic();Sol,xc,decks=pur.setup();records=[];control_counts=collections.Counter()
sh=spr.helpers()
def literal_spritz(word):
 state=sh['Spritz'](83);state.absorb(ord(c)%83 for c in word);state.stop();return state
for kr in t.load('KEYS.json')['keys']:
 word=kr['key'];tokens=[i%27 for i in range(40)];expected=sh['encode_ids'](tokens,literal_spritz(word),37)[0];observed=spr.crypt(np.array(expected,np.int64),37,np.array(list(map(ord,word)),np.int64),27);assert observed.tolist()==tokens
t.save('SPRITZ_LITERAL_CASE_CONTROLS.json',dict(status='PASS',source_roundtrips=177,rule='Existing setup assertion requires uppercase. Requested case variants instantiate the unchanged Spritz83 core directly, absorb exact ASCII codepoints mod83, then stop. This explicit literal-case extension changes no state transition and is not called a source-native lowercase constructor.',post_target=True,gate_credit=0))
# Recompute only the two affected physical Solitaire rankings on eligible source
# spellings. Initial out-of-domain executions remain discarded and preserved.
repaired=[]
for group in ['core','flagged']:
 keys=[k for k in t._keyset(group) if not k['in_prior_dictionary'] and all(c in pur.old.KEY_ALPHABET for c in k['key'])]
 flat,offs=base.pack([k['key'] for k in keys])
 for op,m,pal,frame in itertools.product((8,9),(27,30),(0,1),('c0_metadata','body16')):
  t.guard();w,l,p,h=t.packet(messages,frame,np);top,_,_,supported,passing=pur.screen(flat,offs,op,m,pal,w,l,p,models,static)
  job=dict(kind='purho',family='purho_'+pur.FAMILIES[op],op=op,m=m,pal=pal,frame=frame)
  for score,ki,valid in top:repaired.append(dict(job=job,key=keys[ki],score=score,valid_slots=int(valid)))
  assert supported==len(keys) and passing==0
 t.save('SOLITAIRE_VALID_SUPPORT_'+group+'.json',dict(eligible_new_keys=len(keys),configurations=16,source_supported_key_settings=len(keys)*16,all_openings_valid=0,correction='Only these corrected rankings supersede the affected initial rankings; unaffected initial results are retained.'))
t.save('generated/SOLITAIRE_VALID_TOP.json',repaired)
for group in ['core','flagged']:
 for stage in ['MAIN','EXTRA']:
  entries=t.load('generated/'+stage+'_TOP_'+group+'.json')
  if stage=='EXTRA':entries=[r for r in entries if not(r['job']['kind']=='purho' and r['job']['op'] in (8,9))]+[r for r in repaired if r['key']['group']==group]
  byfam=collections.defaultdict(list)
  for row in entries:byfam[(row['config'] if stage=='MAIN' else row['job'])['family']].append(row)
  for family,rs in byfam.items():
   # Keep two top settings per family and spelling group; exact output aliases
   # are merged only after all nine complete diagnostic strings are obtained.
   for row in sorted(rs,key=lambda r:-r['score'])[:2]:
    t.guard();key=row['key']['key'];ko=np.array(list(map(ord,key)),np.int64);c=row.get('config');job=row.get('job');frame=(c or job)['frame'];f='body16' if frame=='header16_IV' else 'c0_metadata' if frame=='common_zero' else frame
    wire,lens,previous,headers=t.packet(messages,f,np,full=True)
    if frame=='common_zero':previous=np.zeros(9,np.int64)
    output=[]
    if stage=='MAIN':
     cfg=np.array(c['vector'],np.int64);prepared=base.core.initialize(ko,cfg,max(lens));A=''.join(base.CHARS[i] for i in prepared[1]);reference=base.old.Engine(base.cfgkey(c,key))
    else:A=t.ALP['EN27' if job.get('m',30)==27 else 'FI30']
    for i,n in enumerate(t.NAMES):
     data=wire[i,:lens[i]];prev=int(previous[i]);header=headers[i];kind=job['kind'] if job else 'main';rawchars=None
     if kind=='main':
      tok,ok=base.core.crypt_state(data,prev,cfg,prepared,True,False);assert ok;chars=[A[x] if 0<=x<len(A) else None for x in tok]
     elif kind=='extra':
      raw,ok=ex.extcrypt(data,prev,ko,job['op'],job['m'],job['variant'],True,False);assert ok;chars=[chr(x) if x>=0 else None for x in raw]
     elif kind=='legacy':
      raw,ok=leg.lcrypt(data,prev,ko,job['op'],job['variant'],True,False,header=header);assert ok;chars=[chr(x) if x>=0 else None for x in raw]
     elif kind=='purho':
      tok,ok=pur.crypt(data,prev,ko,job['op'],job['m'],job['pal'],True,False,static);assert ok;chars=[A[x] if 0<=x<len(A) else None for x in tok]
     else:
      tok=spr.crypt(data,prev,ko,job['m']);chars=[A[x] if 0<=x<len(A) else None for x in tok]
     pref=t._prefix(chars,A);check=pref
     if kind=='legacy' and job['op'] in (2,3,4,5):check=check[:len(check)//2*2]
     if kind=='main':encoded=reference.crypt([A.index(c) for c in check],False,prev)
     elif kind=='extra':encoded=ex.reference(job['op'],key,job['m'],check,prev)
     elif kind=='legacy':encoded=crc.reference(job['op'],key,job['variant'],check,prev) if job['op'] in (8,9) else leg.reference(job['op'],key,check,prev,False,header.tolist())
     elif kind=='purho':
      e=pur.old.Engine(pur.config(job['op'],job['m'],job['pal'],f,key),decks,Sol,xc);encoded=e.crypt([A.index(c) for c in check],False,prev)
     else:
      encoded=sh['encode_ids']([A.index(c) for c in check],literal_spritz(key),prev)[0]
     assert list(encoded)==data[:len(check)].tolist(),(stage,family,row['key']['id'],n,check)
     text=''.join(c if c in A else '�' for c in chars if c is not None) if False else ''.join(c if isinstance(c,str) and c in A else '�' for c in chars)
     control_counts['source_prefix_checks']+=1;control_counts['checked_plaintext_symbols']+=len(check)
     output.append(dict(message=n,text=text,valid_prefix=pref,valid_prefix_length=len(pref),source_prefix_reencrypted_symbols=len(check),complete_small_alphabet=len(pref)==len(data)))
    records.append(dict(stage=stage,family=family,group=group,setting=c or job,key=row['key'],score=row['score'],messages=output))
merged={}
for r in records:
 sig=tuple(m['text'] for m in r['messages']);alias=dict(family=r['family'],stage=r['stage'],group=r['group'],key_id=r['key']['id'],setting=r['setting'].get('id',r['setting']))
 if sig not in merged:merged[sig]=dict(r,aliases=[])
 merged[sig]['aliases'].append(alias)
rows=list(merged.values());t.save('generated/LITERAL_DISPLAYS.json',rows)
t.save('LITERAL_INSPECTION.json',dict(status='PREFIX_CHECKS_PASS_READING_PENDING',utc=t.utc(),selected_settings=len(records),complete_diagnostics=len(records)*9,distinct_nine_string_tuples=len(rows),distinct_full_strings=len(set(m['text'] for r in rows for m in r['messages'])),source_prefix_checks=dict(control_counts),selected_complete_messages=sum(m['complete_small_alphabet'] for r in records for m in r['messages']),longest_selected_prefix=max(m['valid_prefix_length'] for r in records for m in r['messages']),selection='Top2 opening scores for every implementation family in each spelling group; source-invalid Solitaire spellings excluded and affected rankings recomputed. Full diagnostic outputs preserve every invalid position.',reading_pending=True,gate_credit=0));print('INSPECTION',len(records),len(rows),dict(control_counts),flush=True)
