#!/usr/bin/env python3
"""Source-only PG45046 first-paragraph crib packet. No Eye/cipher access."""
import argparse
from collections import Counter,defaultdict
from datetime import datetime,timezone
import hashlib,json,re,unicodedata
from pathlib import Path
BOOK='results/tier1_fairy_titles_20261010/generated/pg45046.txt'
FETCH='results/tier1_fairy_titles_20261010/generated/FETCH.json'
A14I='results/tier1_fairy_titles_20261010/INPUTS.json'
A14R='results/tier1_fairy_titles_20261010/RESULT.json'
REG='results/plaintext_alphabets_20261011/ALPHABETS.json'
SUP='results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json'
SOC='results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json'
KOC='results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json'
GUESSES='results/sentence_case_opening_cribs_20261011/GUESSES.json'
GUESSR='results/sentence_case_opening_cribs_20261011/RESULT.json'
PLAN='notes/CRIB_ATTACK_PLAN.md'
DOCS=['AGENTS.md','notes/SOLVE_GOAL.md','notes/IDEAS.md',PLAN,'notes/PLAINTEXT_ALPHABETS.md','data/research-map.json']
PINS={BOOK:(539923,'b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'),
 FETCH:(6145,'a57434300c65e8427608671e9f4f2d9f061b60b51adba153192deb32d1a6caab'),
 REG:(78202,'1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0'),
 SUP:(3352,'ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027'),
 SOC:(266225,'ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298'),
 KOC:(255952,'2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34'),
 GUESSES:(171810,'1258e6a528797aba9629163e95d14141d1c76363d71c966170efd85151804d10'),
 GUESSR:(1974,'1dee68b5379882d25145123b9c89d1f5b6fd967bd45f36e84b7732b4e856002d')}
GEN=[('G01','TERVETULOA MATKAAJA'),('G02','HYV\u00c4\u00c4 P\u00c4IV\u00c4\u00c4, ETSIJ\u00c4'),
 ('G03','NOIDAN SALAINEN VIESTI'),('G04','KOLMISILM\u00c4N SALAISUUS'),('G05','WELCOME TO THE WORLD'),
 ('G06','GREETINGS, TRAVELLER'),('G07','A MESSAGE FOR YOU'),('G08','THE SONG OF KALEVALA')]
ASSUMPTIONS={'selection':'All50 A14/FETCH numbered story titles in their original order, not title/paragraph choice by cipher outcomes.',
 'source':'Pinned cached Finnish PG45046 Koti-satuja Lapsille ja Nuorisolle, Hahnsson translation, Helsinki1876.',
 'paragraph':'First prose paragraph under each numbered body heading after TOC; blank physical lines delimit paragraphs.',
 'wrapping':'Replace each physical paragraph line ending between content lines by exactly one ASCII SPACE; no stripping,collapse,punctuation/markup/accents repair.',
 'unicode':'Original paragraph normalized NFC; separate NFC(original_NFC.upper()) variant before prefix extraction.',
 'prefix':'First min(24,length) Unicode codepoints for groupA; first min(20,length) for groupB. No padding,word-boundary selection or invented shorter source.',
 'heading32':'Number32 exactly identifies body Leino Ja Lemmikki. versus TOC Leino ja Lemmikki; case difference logged, paragraph unchanged.',
 'heading40':'TOC aggregates I. II. III after title; numbered body top heading followed by explicit I./II./III. Select first paragraph after I. once, not3 extra stories.',
 'alignment':'Exact numbered order plus literal heading checks; unknown mismatch is UNRESOLVED, never fuzzy matched.',
 'dedup':'Exact(group,text) against existing SOC/KOC/GEN8/new16 literal guesses and within this packet, keeping every source alias.',
 'support':'Fixed30 ordered inventories, no unsupported replacement/removal.',
 'Noita_link':'UNKNOWN; historical lumikki/source choice is exploratory, no authorship or community-novelty claim.',
 'historical_scope':'A14 hashes50titles only; earlier story-first/cessation work is context, not novelty or source-opening decryption evidence.',
 'execution':'Source-only;0 Eye accesses,cipher trials,key derivations,plaintext outputs,nulls,scores,reviews,map edits.'}

def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes(); return {'bytes':len(b),'raw_SHA256':sha(b)}
def source_pin():
 b=Path(__file__).read_bytes(); lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_SHA256':sha(b),'canonical_LF_bytes':len(lf),'canonical_LF_SHA256':sha(lf)}
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(x,ensure_ascii=True,indent=2)+'\n',encoding='utf-8',newline='\n')
def pinned(root,rel):
 b=(root/rel).read_bytes(); assert (len(b),sha(b))==PINS[rel],('pin mismatch',rel); return b

def source_lines(raw):
 rr=raw.splitlines(keepends=True); lines=[]; offsets=[0]
 for i,b in enumerate(rr):
  x=b[:-2] if b.endswith(b'\r\n') else b[:-1] if b.endswith((b'\n',b'\r')) else b
  lines.append(x.decode('utf-8-sig' if i==0 else 'utf-8',errors='strict')); offsets.append(offsets[-1]+len(b))
 assert offsets[-1]==len(raw) and '\ufffd' not in ''.join(lines)
 return rr,lines,offsets

def block(lines,start,stop):
 j=start
 while j<stop and not lines[j].strip(' \t'):j+=1
 k=j
 while k<stop and lines[k].strip(' \t'):k+=1
 if j==k:raise ValueError('missing nonempty block')
 return j,k

def span(raw,offsets,j,k):
 data=raw[offsets[j]:offsets[k]]
 return {'lines_1based_inclusive':[j+1,k],'byte_start_0based':offsets[j],'byte_end_exclusive':offsets[k],
  'raw_bytes_including_terminal_EOL':len(data),'raw_SHA256':sha(data)}

def toc(lines,start,end):
 markers=[i for i in range(start,end) if lines[i]=='SIS\u00c4LLYS:']
 if len(markers)!=1:raise ValueError('missing or ambiguous TOC')
 j,k=block(lines,markers[0]+1,end); rows=[]
 for line in lines[j:k]:
  m=re.fullmatch(r'[ \t]*(\d+)\.[ \t]+(.+)',line)
  if m:rows.append({'ordinal':int(m.group(1)),'parts':[m.group(2)]})
  elif rows and line.startswith((' ','\t')):rows[-1]['parts'].append(line.lstrip(' \t'))
  else:raise ValueError('ambiguous TOC continuation')
 for x in rows:
  s=unicodedata.normalize('NFC',' '.join(x.pop('parts'))); x['title']=s[:-1] if s.endswith('.') else s
 return rows,k

def extract(raw,titles):
 rr,lines,offsets=source_lines(raw)
 starts=[i for i,s in enumerate(lines) if s.startswith('*** START OF THE PROJECT GUTENBERG')]
 ends=[i for i,s in enumerate(lines) if s.startswith('*** END OF THE PROJECT GUTENBERG')]
 if len(starts)!=1 or len(ends)!=1 or starts[0]>=ends[0]:raise ValueError('Gutenberg bounds ambiguous')
 entries,toc_end=toc(lines,starts[0]+1,ends[0]); assert entries==titles,'TOC/FETCH title mismatch'
 heads=[(i,int(s[:-1])) for i,s in enumerate(lines[toc_end+1:ends[0]],toc_end+1) if re.fullmatch(r'[0-9]+\.',s)]
 if [n for _,n in heads]!=[x['ordinal'] for x in titles]:raise ValueError('ambiguous numbered body sequence')
 origins=[]; paragraphs=[]; unresolved=[]
 for z,(i,n) in enumerate(heads):
  stop=heads[z+1][0] if z+1<len(heads) else ends[0]; expected=titles[z]['title']; record={'id':'GRI%03d'%n,'ordinal':n,'A14_title':expected,'number':span(raw,offsets,i,i+1)}
  try:
   j,k=block(lines,i+1,stop); heading=' '.join(lines[j:k]); norm=unicodedata.normalize('NFC',heading)
   expected_heading=expected+'.'
   if n==32:expected_heading='Leino Ja Lemmikki.'; record['heading_presentation_difference']='source Ja versus TOC ja'
   if n==40:
    if not expected.endswith(' I. II. III'):raise ValueError('story40 TOC subsection summary changed')
    expected_heading=expected.removesuffix(' I. II. III')+'.'; record['heading_presentation_difference']='TOC appends I. II. III; body uses subheadings'
   if norm!=expected_heading:raise ValueError('literal body heading mismatch')
   record.update(body_heading=heading,heading=span(raw,offsets,j,k))
   p0,p1=block(lines,k,stop)
   if n==40:
    romans=[(t,s) for t,s in enumerate(lines[k:stop],k) if re.fullmatch(r'I{1,3}\.',s)]
    if [s for _,s in romans]!=['I.','II.','III.'] or lines[p0:p1]!=['I.']:raise ValueError('story40 subheading structure ambiguous')
    record['subheading_I']=span(raw,offsets,p0,p1); record['subheadings']=[{'text':s,**span(raw,offsets,t,t+1)} for t,s in romans]
    p0,p1=block(lines,p1,stop)
   if p1>=stop or any(re.fullmatch(r'(?:[0-9]+|I{1,3})\.',s) for s in lines[p0:p1]):raise ValueError('paragraph crosses heading or marker')
   if lines[p0].startswith(('    ','\t')):raise ValueError('first block is not unambiguous prose')
   raw_text=' '.join(lines[p0:p1]); text=unicodedata.normalize('NFC',raw_text)
   if not text:raise ValueError('empty paragraph')
   record.update(status='RESOLVED',paragraph=span(raw,offsets,p0,p1),paragraph_codepoints=len(text),
    paragraph_NFC_UTF8_SHA256=sha(text.encode()),physical_line_breaks_replaced=p1-p0-1,
    paragraph_boundaries={'before_blank':not lines[p0-1].strip(' \t'),'after_blank':not lines[p1].strip(' \t')})
   assert all(record['paragraph_boundaries'].values())
   # Exact raw-span oracle, including source CRLF/LF but no content normalization.
   oracle=b''.join(rr[p0:p1]); assert oracle==raw[record['paragraph']['byte_start_0based']:record['paragraph']['byte_end_exclusive']]
   assert raw_text==re.sub(r'\r\n|\n|\r',' ',oracle.decode('utf-8').removesuffix('\r\n').removesuffix('\n').removesuffix('\r'))
   paragraphs.append({'origin_id':record['id'],'ordinal':n,'title':expected,'body_heading':heading,'raw_unwrapped':raw_text,'NFC_original':text,
    'NFC_uppercase':unicodedata.normalize('NFC',text.upper())})
  except ValueError as exc:record.update(status='UNRESOLVED',reason=str(exc),invented_examples=0); unresolved.append(record['id'])
  origins.append(record)
 return origins,paragraphs,{'body_start_line':starts[0]+1,'body_end_marker_line':ends[0]+1,'TOC_end_line':toc_end,'numbered_headings':len(heads),'unresolved_ids':unresolved}

def controls():
 rr,ls,offsets=source_lines('A\u0308  B\r\n C!\r\n\r\n'.encode()); assert ls[:2]==['A\u0308  B',' C!']
 assert ' '.join(ls[:2])=='A\u0308  B  C!' and unicodedata.normalize('NFC',' '.join(ls[:2]))=='\u00c4  B  C!'
 assert unicodedata.normalize('NFC','Stra\u00dfe'.upper())=='STRASSE'
 assert 'abc'[:min(24,len('abc'))]=='abc' and '\u00c4\u00f6'[0]=='\u00c4'
 raw=('*** START OF THE PROJECT GUTENBERG X ***\n\nSIS\u00c4LLYS:\n\n 1. Title.\n\n1.\n\nTitle.\n\nFirst  prose\nnext line!\n\n*** END OF THE PROJECT GUTENBERG X ***\n').encode()
 oo,pp,_=extract(raw,[{'ordinal':1,'title':'Title'}]); assert pp[0]['NFC_original']=='First  prose next line!' and len(oo)==1 and oo[0]['paragraph']['lines_1based_inclusive']==[11,12]
 bad=raw.replace(b'\n1.\n',b'\n1.\n\n1.\n')
 try:extract(bad,[{'ordinal':1,'title':'Title'}]); raise AssertionError('duplicate ordinal accepted')
 except ValueError:pass
 assert not set('A B')<=set('AB')
 return {'status':'PASS','unicode_strict_UTF8_and_NFC':True,'case_expansion_before_prefix':True,'only_physical_breaks_unwrapped':True,
  'internal_and_boundary_spaces_preserved':True,'TOC_excluded':True,'blank_paragraph_bounds':True,'duplicate_heading_not_guessed':True,
  'short_prefix_not_padded':True,'unsupported_not_repaired':True,'Eye_accesses':0,'cipher_trials':0}

def prior_index(soc,koc,guesses):
 index=defaultdict(list)
 def add(source,x,group):
  index[(group,x['text'])].append({'source':source,'id':x['id'],'source_instance_ids':x.get('source_instance_ids',[])})
 for x in soc['cribs']:
  for group in ['A','B']:add('SOC',x,group)
 for x in koc['cribs']:add('KOC',x,x['group_name'])
 for ident,text in GEN:
  for group in ['A','B']:add('GEN',{'id':ident,'text':text},group)
 assert len(guesses['guesses'])==16
 for x in guesses['guesses']:
  for group in ['A','B']:add('NEW_LITERAL_GUESS',x,group)
 return index

def prepare(root,out):
 assert not out.exists(),'Fresh output directory required'
 source_before=source_pin(); checks=controls()
 raw={rel:pinned(root,rel) for rel in PINS}; data={rel:json.loads(b) for rel,b in raw.items() if rel!=BOOK}
 a14i=json.loads((root/A14I).read_bytes()); a14r=json.loads((root/A14R).read_bytes())
 titles=data[FETCH]['titles']; assert len(titles)==50 and [x['ordinal'] for x in titles]==list(range(1,51))
 assert titles==a14r['source_preflight']['complete_title_list'] and a14r['source_preflight']['source_sha256']==PINS[BOOK][1]
 assert a14i['inputs']['primary_source']['sha256']==PINS[BOOK][1]
 plan=(root/PLAN).read_text(encoding='utf-8-sig'); assert all(text in plan for _,text in GEN)
 alphas=data[REG]['alphabets']+data[SUP]['alphabets']; assert len(alphas)==30
 assert [a['id'] for a in alphas]==['P83-%03d'%i for i in range(1,31)]
 for a in alphas:assert len(a['characters'])==len(set(a['characters']))==83 and sha(a['characters'].encode())==a['UTF8_sha256']
 origin_records,paragraphs,bounds=extract(raw[BOOK],titles)
 prior=prior_index(data[SOC],data[KOC],data[GUESSES]); prefix_map={}; source_instances=[]
 for p in paragraphs:
  for case in ['NFC_original','NFC_uppercase']:
   variant=p[case]
   for group,N in [('A',24),('B',20)]:
    text=variant[:min(N,len(variant))]; instance_id='GSO%03d'%(len(source_instances)+1)
    instance={'id':instance_id,'origin_id':p['origin_id'],'story_ordinal':p['ordinal'],'case':case,'group':group,'N':N,
     'prefix_length_codepoints':len(text),'prefix_UTF8_SHA256':sha(text.encode()),'paragraph_variant_codepoints':len(variant),
     'paragraph_variant_UTF8_SHA256':sha(variant.encode()),'whole_paragraph_retained':len(variant)<=N}
    source_instances.append(instance)
    key=(group,text)
    if key not in prefix_map:prefix_map[key]={'id':'GRM%03d'%(len(prefix_map)+1),'group_name':group,'group':'G24' if group=='A' else 'G20',
     'capacity':N,'text':text,'length_codepoints':len(text),'UTF8_sha256':sha(text.encode()),'source_instance_ids':[],
     'prior_exact_group_text_aliases':prior.get(key,[]),'duplicate_prior_hypothesis':bool(prior.get(key,[]))}
    prefix_map[key]['source_instance_ids'].append(instance_id)
 # Membership groups are exact set equality; ordered models are never merged.
 member_map={}; memberships=[]
 for a in alphas:
  inventory=''.join(sorted(a['characters']))
  if inventory not in member_map:
   mid='GM%02d'%(len(member_map)+1); member_map[inventory]=mid; memberships.append({'id':mid,'inventory':inventory,'ordered_ids':[],'UTF8_SHA256':sha(inventory.encode())})
  mid=member_map[inventory]; next(x for x in memberships if x['id']==mid)['ordered_ids'].append(a['id'])
 rows=list(prefix_map.values()); diagnostics=[]; support=Counter(); new_support=Counter()
 for x in rows:
  text=x['text']; eligible=[]; unsupported={}
  for member in memberships:
   missing=[{'position_zero_based':j,'character':ch,'codepoint':'U+%04X'%ord(ch)} for j,ch in enumerate(text) if ch not in member['inventory']]
   if missing:unsupported[member['id']]=missing
  for a in alphas:
   P=a['characters']; okay=set(text)<=set(P)
   support[a['id']]+=okay
   if okay:
    eligible.append(a['id']); new_support[a['id']]+=not x['duplicate_prior_hypothesis']
   diagnostics.append({'crib':x['id'],'alphabet':a['id'],'supported':okay,
    'positions':[P.index(ch) if ch in P else None for ch in text]})
  x.update(eligible_alphabet_ids=eligible,unsupported_by_membership=unsupported,
   codepoints=['U+%04X'%ord(ch) for ch in text])
 assert support['P83-030']==0
 counts={'stories_selected_before_outcome':50,'resolved_first_paragraphs':len(paragraphs),'unresolved_stories':len(bounds['unresolved_ids']),
  'paragraph_case_variants':2*len(paragraphs),'source_group_instances':len(source_instances),'distinct_group_text_hypotheses':len(rows),
  'within_packet_alias_instances':len(source_instances)-len(rows),
  'prior_exact_distinct_group_text_aliases':sum(x['duplicate_prior_hypothesis'] for x in rows),
  'new_distinct_group_text_hypotheses':sum(not x['duplicate_prior_hypothesis'] for x in rows),
  'ordered_alphabets':30,'membership_sets':len(memberships),'prefix_alphabet_support_checks':30*len(rows),
  'eligible_distinct_prefix_alphabet_pairs':sum(support.values()),'new_eligible_distinct_prefix_alphabet_pairs':sum(new_support.values()),
  'unsupported_not_repaired':30*len(rows)-sum(support.values()),'Eye_accesses':0,'cipher_trials':0,'key_derivations':0,'decoded_outputs':0,
  'historical_supplied_word_credit':0,'scores':0,'nulls':0}
 checks.update(actual_source_UTF8_strict=True,actual_TOC_body_ordinal_alignment=True,actual_raw_spans_verified=True,
  source_line_EOLS={'CRLF':raw[BOOK].count(b'\r\n'),'LF_total':raw[BOOK].count(b'\n')},
  resolved_story_count=len(paragraphs),actual_prefixes_membership_checked=30*len(rows),source_pin_before_writing=True)
 assert source_pin()==source_before
 status='READY_SOURCE_PACKET_NOT_SIGNAL' if len(paragraphs)==50 else 'UNCLEAR_SOURCE_ALIGNMENT'
 out.mkdir(parents=True); g=out/'generated';g.mkdir()
 (g/'pg45046.txt').write_bytes(raw[BOOK]);(g/'FETCH.json').write_bytes(raw[FETCH]);(g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
 write(g/'PARAGRAPHS.json',{'full_source_paragraphs':paragraphs,'normalization':ASSUMPTIONS})
 write(g/'SOURCE_INSTANCES.json',{'instances':source_instances,'assumptions':ASSUMPTIONS})
 write(g/'ORDERED_SUPPORT.json',{'fixed_ordered_support':diagnostics})
 packet={'schema':'grimm_opening_crib_packet_v1','status':status,'assumptions':ASSUMPTIONS,'source_pin':{'path':BOOK,**pin(root/BOOK)},
  'source_URLs':data[FETCH]['source'],'counts':counts,'alphabet_registry_pins':{REG:pin(root/REG),SUP:pin(root/SUP)},
  'fixed_alphabets':[{'id':a['id'],'characters':a['characters'],'UTF8_sha256':a['UTF8_sha256'],'ordering':a.get('ordering')} for a in alphas],
  'membership_sets':memberships,'source_origins_file':'SOURCE_ORIGINS.json','source_instances_file':'generated/SOURCE_INSTANCES.json',
  'cribs':rows}
 write(out/'COMPACT_PREFIXES.json',packet)
 write(out/'SOURCE_ORIGINS.json',{'schema':'grimm_exact_raw_origins_v1','assumptions':ASSUMPTIONS,
  'byte_convention':'0-based start,end-exclusive in original pinned UTF8 bytes; spans include terminal source EOL; lines1-based inclusive.',
  'source_pin':{'path':BOOK,**pin(root/BOOK)},'source_bounds':bounds,'origins':origin_records})
 manifest={n:pin(g/n) for n in ['pg45046.txt','FETCH.json','EXECUTED_SOURCE.py','PARAGRAPHS.json','SOURCE_INSTANCES.json','ORDERED_SUPPORT.json']}
 regen='python -X utf8 scripts/prepare_grimm_opening_cribs.py --root . --out results/FRESH_GRIMM_OPENING_CRIBS_20261011'
 inputs={'schema':'grimm_source_only_inputs_v1','read_allowlist':list(dict.fromkeys(DOCS+list(PINS)+[A14I,A14R])),
  'owned_paths':['scripts/prepare_grimm_opening_cribs.py','results/grimm_opening_cribs_20261011/**'],
  'input_pins':{rel:pin(root/rel) for rel in list(dict.fromkeys(DOCS+list(PINS)+[A14I,A14R]))},'script_preparation_pin':source_before,
  'canonical_LF_compatibility':'Raw and canonical-LF source pins recorded; no source or game code execution.',
  'dependencies':'Python3 standard library only; no PRNG/network/download/old module execution.',
  'regeneration':regen,'fresh_output_required':True,'generated_manifest':manifest}
 write(out/'INPUTS.json',inputs)
 result={'schema':'grimm_source_only_result_v1','status':status,'date':'2026-10-11','counts':counts,'source_metadata':data[FETCH]['source'],
  'Noita_authoring_link':'UNKNOWN','scope':'Complete50 fixed prior title order; exact first prose paragraph only; source-only not crib compatibility or cipher result.',
  'known_context':'Historical lumikki theme; A14 title hash-only; earlier PG45046 story-first/cessation family work was negative. No new SnowWhite/community-novelty claim.',
  'source_bounds':bounds,'heading_presentation_differences':[{'ordinal':x['ordinal'],'A14_title':x['A14_title'],'body_heading':x.get('body_heading'),
   'difference':x.get('heading_presentation_difference')} for x in origin_records if x.get('heading_presentation_difference')],
  'eligibility_by_order':{a['id']:{'all_distinct':support[a['id']],'new_distinct':new_support[a['id']]} for a in alphas},
  'checks':checks,'assumptions':ASSUMPTIONS,'source_before':source_before,'source_final':source_pin(),
  'generated_manifest':manifest,'compact_pins':{n:pin(out/n) for n in ['INPUTS.json','COMPACT_PREFIXES.json','SOURCE_ORIGINS.json']},
  'regeneration':regen,'dependencies':inputs['dependencies'],'no_cipher_inputs_or_execution':True}
 write(out/'RESULT.json',result)
 assert all((out/n).stat().st_size<1048576 for n in ['INPUTS.json','COMPACT_PREFIXES.json','SOURCE_ORIGINS.json','RESULT.json'])
 print(json.dumps({'status':status,'counts':counts,'script':source_pin(),'compact_pins':{n:pin(out/n) for n in ['INPUTS.json','COMPACT_PREFIXES.json','SOURCE_ORIGINS.json','RESULT.json']},'generated_manifest':manifest}))

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,default=Path('.'));ap.add_argument('--out',type=Path,required=True)
 args=ap.parse_args();prepare(args.root.resolve(),args.out.resolve())
if __name__=='__main__':main()