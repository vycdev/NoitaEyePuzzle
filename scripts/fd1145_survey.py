"""Evidence-backed class inventory; literal mentions are not executed tests."""
from fd1145_common import *
# Names scope the mathematical classes, not every conceivable adaptation.
CATALOGUE=[
 ('BIFID25','Bifid on a 5 by 5 square','fractionation','BARELY_TOUCHED',25,'bifid','Old mixed-radix82 block adapter explicitly says it is not historical Bifid; no direct historical square test found.','notes/IDEAS.md:16263'),
 ('TRIFID27','Trifid on a 3 by 3 by 3 cube','fractionation','BARELY_TOUCHED',27,'trifid','No executed standard Trifid member found.',''),
 ('QTRIFID125','Quinary Trifid-style coordinate regrouping','fractionation','BARELY_TOUCHED',125,'fractionation','Base5 orientation/naming tests are not block coordinate regrouping; no direct member found.','notes/IDEAS.md:16273'),
 ('DIGIT_TRANS','Arbitrary base5 digit transposition, A27 ranks0..26','digit transposition','BARELY_TOUCHED',125,'base-5 digits','998 permutes direction/position orders to name a deck; not arbitrary digit-stream transposition.','notes/GLYPH_GEOMETRY_ORDERS_20261104.md'),
 ('DIGIT_ADD','Digitwise additive quinary tape, then retrigram','digit additive','BARELY_TOUCHED',125,'base-5 digits','Old orientation and finite masks do not exhaust an independent digit tape.','notes/IDEAS.md:16273'),
 ('PLAYFAIR25','Unpacked Playfair on a 5 by 5 square','polygraphic substitution','BARELY_TOUCHED',25,'playfair','Eight supplied-key82 rectangle adapters executed;958 PAIR is a9x9 adaptation;958 PF is a deck rectangle action. None excludes standard square or all enlarged versions.','notes/IDEAS.md:16253;notes/MARATHON64_20261103.md'),
 ('HILL83','Invertible Hill blocks over Z/83 with A27 input embedding','linear polygraphic','BARELY_TOUCHED',83,'hill','Eight determinant1 matrix-pair adapters over Z/82 executed; no full unknown Z/83 Hill test found.','notes/IDEAS.md:16249'),
 ('HILL5','Invertible Hill blocks over F5 digits','linear polygraphic','BARELY_TOUCHED',125,'hill','The Z/82 shear adapters are not F5 digit matrices.','notes/IDEAS.md:16282'),
 ('TRANS_SUB','Columnar/route/rail plus one A27 monoalphabetic substitution, no packing','transposition','TOUCHED',27,'transposition','Many actual transposition and substitution screens; broader fractionated transport is outside this row.','notes/IDEAS.md:15530'),
 ('GRILLE','Turning grille on A27 cells plus one fixed glyph substitution','grille','BARELY_TOUCHED',27,'grille','No executed turning-grille member found; ordinary route transposition is prior.',''),
 ('RUNKEY27','Running-key addition modulo27, one output glyph per residue','running key','BARELY_TOUCHED',27,'running key','Ten fixed first-word Kalevala anchors actually executed; six missing anchors not tests. This does not test larger alphabets.','notes/IDEAS.md:16182'),
 ('BOOK','Book address / public-text keystream with an explicit but unrestricted numeric address vocabulary','book cipher','BARELY_TOUCHED',None,'book cipher','Kalevala running-key10 is not an address cipher; OPENBOOK1054 dropped as duplicate, not tested.','notes/MARATHON81_20261105.md'),
 ('HOMOPHONE','Disjoint stochastic homophonic substitution A27 to83','homophonic','TOUCHED',83,'homophonic','Homophonic menus repeatedly tested;1131 clocked frequency allocations are deterministic subfamilies.','notes/MARATHON94_20261106.md'),
 ('NOMENCLATOR','Word nomenclator plus character fallback / homophones','nomenclator','BARELY_TOUCHED',None,'nomenclator','IM7 N01/N02 execute character homophones under nomenclator names,192/64 roundtrips. A nonempty word dictionary plus fallback is not established by those proxies. Classification corrected in Stage6; every row already received six reduced controls.','notes/IDEAS.md:9428'),
 ('ALBERTI26','26-output Alberti substitution devices, no packing','progressive alphabet','BARELY_TOUCHED',26,'alberti','958 AL executes a rank-selected deck row action; it is an adaptation, not a literal historical disk.','notes/MARATHON64_20261103.md'),
 ('TRITHEMIUS83','83-symbol progressive alphabets with unspecified schedule','progressive alphabet','BARELY_TOUCHED',83,'trithemius','958 TR executes a rank-selected deck-prefix action; scalar progressive tables also prior, no general83 schedule exclusion.','notes/MARATHON64_20261103.md'),
 ('CYLINDER26','26-letter Jefferson/Bazeries cylinder, no packing','cylinder','BARELY_TOUCHED',26,'jefferson','958 JE uses rectangular deck-ring shifts; not the entire cylinder keyspace.','notes/MARATHON64_20261103.md'),
 ('M209','26-letter pin-and-lug M-209 output, no packing','pin and lug','BARELY_TOUCHED',26,'m-209','No executed literal pin-and-lug member found. Wheel/deck names do not count.',''),
 ('ENIGMA26','26-letter reflector rotor, no packing','reflector rotor','BARELY_TOUCHED',26,'enigma','958 EN executes conjugated reversal on separate deck rings; not a full26-letter machine census.','notes/MARATHON64_20261103.md'),
 ('ENIGMA83','Fixed-point-free involutory reflector on exactly83 sites','reflector rotor','BARELY_TOUCHED',83,'enigma','958 EN reversal on odd rings has fixed points; it is not a fixed-point-free83-site reflector.','notes/MARATHON64_20261103.md'),
 ('HUFFMAN','Huffman compression followed by unspecified invertible encryption/framing','compression before encryption','BARELY_TOUCHED',None,'huffman','A31 tests quinary prefix decoding,960 readings;705 freezes a source Huffman tree into a deck pilot. Neither is a general compress-then-encrypt test.','notes/IDEAS.md:17296;notes/IDEAS.md:21257'),
 ('LZ','LZ phrase compression followed by unspecified invertible encryption/framing','compression before encryption','BARELY_TOUCHED',None,'lz78','IM7 H02 phrase-trie encoder192 roundtrips, structural failures; not a generic LZ-plus-encryption exclusion.','notes/IDEAS.md:9427'),
 ('OTP83','One-time additive pads on F83, independent packet positions','one time pad','BARELY_TOUCHED',83,'one-time pad','Ideal tape versus finite PRNG recognized at829; no identifiability claim follows from a small seed menu.','notes/IDEAS.md:3059'),
 ('FEISTEL83','Invertible format-preserving Feistel / block permutation on83-ary blocks','block encryption','BARELY_TOUCHED',83,'feistel','IM7 R02 tests a cycle-walked7bit Feistel wheel,64 roundtrips, flatness fails; block family barely tested.','notes/IDEAS.md:9423'),
 ('CA_STREAM','Cellular-automaton generated additive stream','cellular automaton stream','BARELY_TOUCHED',83,'cellular autom','A71 tests a geometric nearest-parent prediction,12 settings; it is not stream-cipher recovery.','notes/IDEAS.md:17246'),
 ('ARITHMETIC','Arithmetic/range coding before an unspecified invertible encryption','arithmetic coding','BARELY_TOUCHED',None,'arithmetic coding','No executed range-coder plus encryption member found.',''),
 ('ADFGVX','Unpacked ADFGX/ADFGVX coordinate letters plus transposition','coordinate substitution','BARELY_TOUCHED',6,'polybius','A53 directly decodes Polybius pairs128 readings; not a full ADFGVX transposition recovery.','notes/IDEAS.md:17290')]

def main():
 clock('stage1_before')
 # Explicit regular notes allowlist; never enumerate scratch/results or other pending files.
 paths=[p for p in (ROOT/'notes').glob('*.md') if not re.search(r'1139|1143|CRIBNAME2|PHASEDRIVE|LONG.?JOB|FAMDIV',p.name,re.I)]
 terms=['trifid','grille','bifid','running key','book cipher','polybius','playfair','enigma','polygraph','Huffman','nomenclator','fractionation','base-5 digits','transposition','homophonic','codebook','Chaocipher','Solitaire']
 counts={t:dict(occurrences=0,notes=0,examples=[]) for t in terms}
 for p in sorted(paths):
  txt=p.read_text(errors='replace')
  for t,v in counts.items():
   hits=list(re.finditer(re.escape(t),txt,re.I))
   if hits:
    v['notes']+=1;v['occurrences']+=len(hits)
    if len(v['examples'])<8:v['examples'].append(dict(path=str(p.relative_to(ROOT)),count=len(hits)))
 # Read the requested map once and retain only matched node IDs/titles, never dump its large inline JSON.
 html=(ROOT/'research-map.html').read_text();m=re.search(r'<script id="research-data" type="application/json">(.*?)</script>',html,re.S);mp=json.loads(m[1]);mh=[]
 def visit(x):
  if isinstance(x,dict):
   if 'id' in x and 'title' in x and any(re.search(t,str(x.get('title',''))+' '+str(x.get('description','')),re.I) for t in ['trifid','grille','bifid','running.key','book.cipher','polybius','playfair','enigma','huffman','nomenclator','fractionation','transposition','homophonic','feistel']):mh.append(dict(id=x['id'],title=x['title']))
   for v in x.values():visit(v)
  elif isinstance(x,list):
   for v in x:visit(v)
 visit(mp)
 rows=[dict(id=id,name=name,parent=parent,prior_status=status,output_alphabet_bound=bound,term=term,actual_prior_review=review,evidence=ev.split(';') if ev else [],prior_test_count='See stated executed members; lexical count is not a test count.') for id,name,parent,status,bound,term,review,ev in CATALOGUE]
 write(R/'FAMILY_SURVEY1145.json',dict(classes=rows,classes_surveyed=len(rows),parent_categories=len({x['parent'] for x in rows}),barely_touched=sum(x['prior_status']=='BARELY_TOUCHED' for x in rows),touched=sum(x['prior_status']=='TOUCHED' for x in rows),counts=counts,count_scope=dict(regular_note_files=len(paths),excluded='Other pending files and filenames containing1139/1143/CRIBNAME2/PHASEDRIVE/LONGJOB and own report. Explicit literal, case-insensitive occurrence AND note counts. Not grep counts over result folders.',notes_allowlist_sha256=hashlib.sha256('\n'.join(str(p.relative_to(ROOT)) for p in sorted(paths)).encode()).hexdigest()),map_nodes=mh,scope='27 scoped rows; repeated alphabet variants are separate rows, not claims of27 unrelated mechanisms. No deck/dial/naming law counted as a new class.',own_additions=['one-time pad','format-preserving block permutation','cellular-automaton stream','arithmetic coding before encryption','ADFGVX']))
 with (ROOT/'notes/FAMDIV_20261106.md').open('a') as f:
  f.write(f'\nStage1 surveys27 scoped classes,{sum(x[3]=="BARELY_TOUCHED" for x in CATALOGUE)} BARELY_TOUCHED. Names borrowed for deck actions are marked as such; lexical occurrences are reported separately from executed members.\n')
 clock('stage1_complete',classes=len(rows),barely_touched=sum(x[3]=='BARELY_TOUCHED' for x in CATALOGUE));checkpoint('stage1 evidence-backed27class survey and lexical recount')
if __name__=='__main__':main()
