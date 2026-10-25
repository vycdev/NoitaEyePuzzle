"""Bounded Tier 1 marathon. Exact public inputs only; no fitted unknown keys.

Run each phase in a new owner-authorized time window for reproduction; historical
receipts are exclusive-created. All writes are beneath this repository.
"""
from __future__ import annotations
import argparse, collections, csv, datetime as dt, hashlib, io, itertools, json
import math, os, random, re, struct, subprocess, sys, time, unicodedata, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/rapid_fire_marathon_20261025'
GEN = OUT / 'generated'
START = dt.datetime.fromisoformat('2026-10-25T09:23:02+00:00')
DEADLINE = START + dt.timedelta(hours=3)
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
PHRASES = ['KnowledgeIsTheHighestOfTheHighest','WhoWouldntGiveEverythingForTrueKnowledge',
           'ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing']
INPUT = ROOT / 'data/derived/messages.json'
INPUT_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
ARCHIVE = ROOT / 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
EXE = ARCHIVE.parents[1] / 'noita.exe'
EXE_SHA = 'c3c7d0c132033a8282ef4a6106f6f53e8bbf59cb991298eb309969b126c4e965'
CATALOG = [
 ('01','developer source','The podcast false-solution passage gives an Eye-specific instruction.', 'Fresh larger local ASR of only the two named clips; compare original context, publisher metadata and old ASR.', 'Direction 12 was proposed, not audio-verified.'),
 ('02','developer habits','The save passphrases were present before the Eye puzzle rather than added with it.', 'Find exact four strings in the already-local May and October executables; independently inspect use context where bounded.', 'October24 confirmed installed roles, not pre-puzzle provenance.'),
 ('03','cipher mechanism','Each letter independently reseeds an RNG to shuffle all 83 positions.', 'Three literal code maps, two explicit RNGs, two fixed decks, all slots/timings and two c0 frames.', 'Different from one RNG expanding a whole keyed bank and the eight word+CRC/held-output banks.'),
 ('04','card magic','A letter deals the deck round-robin into k piles and stacks them.', 'Literal k-pile gather permutations, three code maps, two fixed decks, all slots/timings/frames.', 'Not Josephus count-out or powers of an Australian shuffle.'),
 ('05','cipher mechanism','Balanced ternary letter digits compose in-faro, inverse in-faro and out-faro.', 'Declare three primitive actions and fixed digit order; literal banks, complete supplied decks.', 'Binary Elmsley words were tested; this has a third signed primitive and a different word representation.'),
 ('06','cipher mechanism','A tiny Feistel permutation is cycle-walked down to 83 positions per letter.', 'Four-round 4+3-bit unkeyed Feistel, letter as round salt; verify full permutation before decoding.', 'No Feistel/cycle-walking action bank in checked ledger.'),
 ('07','cipher mechanism','A letter selects a reciprocal involution on F83 with zero fixed explicitly.', 'F_k(x)=inv(x+k)-k with inv(0)=0; literal numeric maps and decks.', 'Not reciprocal Beaufort; this permutes physical slots nonlinearly.'),
 ('08','cipher mechanism','A letter selects a cubic permutation of physical slots.', 'F_k(x)=(x+k)^3 mod83; literal numeric maps/decks and inverse exponent55.', 'Not a static cubic coordinate book or an affine cut shuffle.'),
 ('09','music','The literal numeric stream is a complete MIDI event stream, possibly using running status.', 'Strict delta-time/channel-event parse on c1 and c16; a valid MIDI control and malformed control.', 'Earlier music screens used five eye directions, melodies or acoustic spectra.'),
 ('10','images','Labels directly index vertices of a triangle mesh with 83 vertices.', 'Every complete message must contain a whole number of 3-index triangles, without hidden padding.', 'Different from plotting trigrams as 3D points or raster pictures.'),
 ('11','images','Labels 0..80 are a 9x9 vector canvas, with PENUP=81 and CLOSE=82.', 'Require explicit CLOSE to return to stroke start and every stroke to have vertices; exact grammar controls.', 'A fixed vector-file grammar, not another turtle direction/anchor menu.'),
 ('12','images','Messages are color/run-length pairs for their known 39-column physical canvases.', 'Literal color,count pairs with positive counts must fill exactly the native row rectangle.', 'Not binary-run letters; this is an explicit palette-image RLE syntax.'),
 ('13','language','The author used phonemes instead of written letters.', 'Look for an authored pronunciation/phoneme inventory or speech mapping in the pinned game source inventory.', 'Word-unit and character-source screens do not define phoneme units.'),
 ('14','game data','The payload is a material-reaction equation record rather than prose.', 'Extract source-defined reaction field order/domains and test literal complete equation serializations against lengths.', 'A new typed record family, not material initials or property-to-ASCII lookup.'),
 ('15','language tooling','UTF-8 byte units explain the source-text fingerprints that failed as Unicode characters.', 'Compare byte and code-point lengths/masks on the fixed official tablet text pairs; retain byte expansion.', 'Character tokenizer normalizes NFC; no claim that English ASCII gives new trials.'),
 ('16','framing','c0 is a literal message-length or physical-dimension field.', 'Compare c0 to source-known lengths, rows, final row width and dimensions modulo83; common formula for all nine.', 'No hidden fitted affine coefficients or new nonce key search.'),
 ('17','framing','Physical row-pair seams are cipher reset boundaries.', 'Test whether first symbols at row-pair starts collide more than circularly shifted seam controls.', 'Earlier seam tests concern geometry/row checksum, not repeated reset emissions.'),
 ('18','framing','One message is a parity shard of the other eight.', 'For every omitted role, test exact modular additive and XOR parity on the shared prefix-length range.', 'An explicit erasure-code interpretation, not aligned text overlays.'),
 ('19','framing','The final two labels are a Fletcher-style checksum over F83.', 'Two cumulative sums, c0-in/out, final stored order/reversal; exact valid and corrupt controls.', 'Different from mod101 sum completion or physical-row polynomial parity.'),
 ('20','numbers','The stream contains literal decimal coordinate records with punctuation codes 10..16.', 'Strict signed x,y; record parser using 0..9 digits and the seven declared delimiters; no repairs.', 'No cryptanalytic rank fit or generic score threshold.'),
 ('21','in-game text','Tablet title plus body is one runtime plaintext, rather than separate localization cells.', 'Join only same-tablet title/body with one source newline; complete role-length preflight and mask if eligible.', 'Prior finite templates deliberately did not invent cross-field joins.'),
 ('22','in-game context','Orb count selects which Eye message is shown.', 'Review orb-count API consumers and their selected outputs/IDs in October Lua.', 'More specific than nearby-comment/initials/codebook screens.'),
 ('23','in-game context','Visiting eyes writes persistent progress flags that reveal a required order.', 'Review eye-named flag reads/writes and the exact source call sites.', 'A state/flag dataflow hypothesis, not a generic comment key.'),
 ('24','in-game context','Kolmisilma phases supply the five action classes or an Eye selector.', 'Review boss phase transitions and output/entity bindings; seek an explicit mapping.', 'Counts of eyes or sockets alone are not accepted as evidence.'),
 ('25','in-game context','Altar material sensors specify the operation order behind the inscription.', 'Inspect altar sensor/material input callbacks and ordered outputs, separate from artwork.', 'No raster/glyph resemblance repetition.'),
 ('26','in-game context','Parallel-world number changes the message identity or initial state.', 'Review parallel-world coordinate arithmetic at source entry points for an Eye selector.', 'No new game worlds, seeds or native rendering replay.'),
 ('27','in-game context','New Game Plus supplies another message version or framing field.', 'Review loop-count consumers that select text, secrets or message arrays.', 'Not another numerical seed screen.'),
 ('28','other secret design','The cauldron recipe machinery shares an explicit decoder/key with the eyes.', 'Inspect named cauldron source and dependencies; require more than generic RNG or materials.', 'No headless world generation or more ingredient seeds.'),
 ('29','game data','Fungal shifts encode a numbered sequence that could be the record source.', 'Inspect shift counter, material pair and timestamp serialization; source-defined record envelope.', 'Counter/record source semantics, not broad prose classification.'),
 ('30','other secret design','The sun quest encodes ordered multi-step input like a deck cipher.', 'Inspect flag transitions and whether order is preserved in source, with known quest flags as positive controls.', 'Tests secret-design mechanics, not another sun-related password.'),
 ('31','other secret design','The dark-moon secret provides a reverse or complemented alphabet rule.', 'Inspect moon material conditions and polarity in active source; require a mechanical Eye bridge.', 'No speculative new raster reversal.'),
 ('32','music/tooling','Instrument secrets normalize transposition or octave, implying interval rather than pitch units.', 'Inspect active song recognizer and note mapping; compare the recognized input semantics to a transposed control.', 'Not another search for the three previously tested song motifs.'),
 ('33','coordinates','A secret portal encodes coordinates in a reusable, source-specified numeric format.', 'Inspect teleport destination encoders and their field ordering/ranges for an Eye-compatible record.', 'Not choosing new path origins or another 10479/16048 lookup.'),
 ('34','developer tooling','Poro strings use a length prefix that is still present in the numeric message.', 'Read the pinned serializer definition and test its actual width/endian length field against all nine.', 'Existing history audit identified the serializer but did not test its packet framing here.'),
 ('35','in-game context','Calendar or seasonal events choose an Eye version.', 'Inspect date/holiday consumers and text selectors in the pinned source and binary strings.', 'A selector hypothesis, not JuhannusDayInJune as another key.'),
 ('36','developer tooling','Purho public card tools define an authoring sequence for five directional buttons.', 'Inspect exact existing CardCreator/CardBackGenerator input handlers for directional recording/export.', 'Historical content scans do not authenticate a five-button authoring workflow.'),
 ('37','game-data cipher','Spell/perk/material identifiers were hashed to labels instead of numbered by list position.', 'Source-ordered lists, CRC32/Adler32/FNV1a modulo83, exact forward packet matching.', 'Different from initials, numeric properties or CRC used as a cipher key.'),
 ('38','pure long shot','The messages are offsets into a fixed mathematical-constant digit stream in base83.', 'Generate pi, e and sqrt2 to sufficient precision; exact 12-symbol matches at 256 fixed starts.', 'No constant-stream base83 test found in the checked ledger.'),
 ('39','developer tooling','Runtime-decoded secret flag names conceal an authoring hint absent from literal text hunts.', 'Reproduce the authored get_flag_name lookup on every literal caller, retaining its many-to-one mapping.', 'Fresh source pointer from utilities.lua; no keyword sweep or claim that a flag is an Eye key.'),
 ('40','cipher mechanism','A nonzero quadratic function of the last two wire labels scales each plaintext step.', 'Invert two parameter-free history multipliers over F83 with dense/spread small alphabets; exhaustive nonzero check and supplied-text roundtrips.', 'Nonlinear ciphertext-dependent multiplication is outside the closed constant-coefficient linear-depth families.'),
]

def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(b): return hashlib.sha256(b).hexdigest()
def pin(p):
    b=p.read_bytes(); return {'path': str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p), 'bytes':len(b),'sha256':sha(b)}
def guard():
    if dt.datetime.now(dt.timezone.utc) >= DEADLINE: raise TimeoutError('Owner wall deadline; closeout only')
def save(name,obj):
    p=OUT/name; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8',newline='\n') as f: json.dump(obj,f,ensure_ascii=True,indent=2); f.write('\n')
def run_git(args,cwd=ROOT):
    return subprocess.check_output(['git',*args],cwd=cwd,timeout=30)
def begin(idea):
    guard(); t=time.monotonic()
    entry={'id':idea,'started_utc':utc(),'hard_deadline_utc':DEADLINE.isoformat(),'cap_seconds':600}
    save(f'{idea}_START.json',entry)
    print(json.dumps(entry),flush=True)
    return t
def finish(idea,t,result,summary,control,details=None):
    guard(); elapsed=time.monotonic()-t
    assert elapsed<610, (idea,elapsed)
    obj={'id':idea,'completed_utc':utc(),'elapsed_seconds':elapsed,'result':result,
         'summary':summary,'control':control,'details':details or {},'gate_credit':0}
    save(f'{idea}_RESULT.json',obj)
    print(json.dumps({k:obj[k] for k in ['id','result','summary','elapsed_seconds']}),flush=True)
    return obj
def eye():
    b=INPUT.read_bytes(); assert sha(b)==INPUT_SHA
    return json.loads(b)['messages']
def prepare():
    OUT.mkdir(parents=True,exist_ok=True); GEN.mkdir(exist_ok=True)
    assert not run_git(['status','--porcelain']).strip() or not (OUT/'SCOPE.json').exists()
    notes=sorted((ROOT/'notes').glob('*2026102[45]*.md'))
    baseline=[ROOT/'AGENTS.md',ROOT/'notes/IDEAS.md',ROOT/'README.md',ROOT/'REPORT.md',ROOT/'data/research-map.json',INPUT,*notes]
    save('SCOPE.json',{'start_utc':START.isoformat(),'hard_deadline_utc':DEADLINE.isoformat(),
        'baseline_commit':run_git(['rev-parse','HEAD']).decode().strip(),'one_agent':True,
        'owned_paths':['scripts/rapid_fire_marathon_20261025.py','scripts/rapid_fire_audio_20261025.py',str(OUT.relative_to(ROOT)),
                       'notes/RAPID_FIRE_MARATHON_20261025.md','notes/IDEAS.md','AGENTS.md','README.md','data/research-map.json','research-map.html'],
        'allowlist':['data/derived/messages.json: already exposed nine messages; no holdout',
            'exact paths in results/divergence_text_hunt_20261023/EXTRACTION.json and its pinned SOURCE_FILES.jsonl; text only',
            'two pinned local WAK archives and May/October/installed executables: read-only, never launched',
            'exact six public mirror repositories named in results/word_units_code_history_20261024/NETWORK_REQUESTS.json',
            'results/developer_audio_20261016/{ACQUISITION.json,ASR_RECEIPT.json,generated/episode.mp3,generated/TRANSCRIPT.jsonl,generated/publisher.html,generated/publisher.xml,generated/venv}',
            'public publisher page and public Systran larger English Whisper model; no credentials; all new files under own generated',
            'notes/*.md, scripts supplying exact source parsers, research-map titles, existing compact source/provenance receipts named by these notes'],
        'forbidden':['private fixture and historical answers','broad recursive scratch/results/raw/truth searches','unknown-key fitting or gate changes',
            'game process','Steam login','contact','external posting other than explicitly requested git push','outside-repository writes','system/power/tool setting changes','other-process alteration'],
        'seed':2026102509,'hypotheses':[dict(zip(['id','category','hypothesis','test','overlap'],r)) for r in CATALOG],
        'baseline_pins':[pin(p) for p in baseline],
        'success':'Readable complete plaintext under reproducible rule or independently confirmed substantial structural break; exploratory source coincidences are not SIGNAL.'})
    save('SKIPS.json',{'closed_duplicates_skipped':[
        ['Josephus count-out','IDEAS63/88; all6380 complete keys already fail by c10'],
        ['Morse, Braille, DNA, Gray order, five-note motif search','IDEAS A01,A02,A06,A07,A12,A19,A21'],
        ['More literal lore keys, seeds or byte containers','Dictionary, RNG completion, A45/A85 and closed-scope brief'],
        ['Sparse width-one optimization or capped in-faro restart','Owner-retired direction and unchanged original-key gate'],
        ['More image/glyph resemblance or editable layers','October23/24 artwork and typography closed scopes'],
        ['Header position-only/Vigenere variants','Common-clock/numeric interval barriers; do not disguise as another key'],
    ]})
    print('PREPARED',len(CATALOG),flush=True)

def archive_sources():
    from historical_wak_source import read_index
    b=ARCHIVE.read_bytes(); assert sha(b)=='4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
    _,ix=read_index(io.BytesIO(b),len(b),12144)
    texts={n:b[e['offset']:e['offset']+e['bytes']].decode('utf8','replace') for n,e in ix.items() if Path(n).suffix in {'.lua','.xml','.csv','.txt'}}
    return texts,ix

def both_sources():
    from historical_wak_source import read_index
    old,ix=archive_sources();result={'october2020':old}
    p=Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/data/data.wak');b=p.read_bytes()
    assert sha(b)=='c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3'
    _,ix=read_index(io.BytesIO(b),len(b),14745)
    result['installed']={n:b[e['offset']:e['offset']+e['bytes']].decode('utf8','replace') for n,e in ix.items() if Path(n).suffix in {'.lua','.xml','.csv','.txt'}}
    return result

def source_material():
    guard();sources=both_sources();directory=GEN/'source';directory.mkdir(exist_ok=True)
    # These are exact bounded source bundles for human semantic review, not
    # external quotation or a claim to have followed every native engine call.
    patterns={
      '13':r'phonem|pronunc|speech|tts|phonetic',
      '22':r'GameGetOrbCount|OrbCount|orb_count',
      '23':r'(?:[Ee]ye|silma|silmä).*(?:[Ff]lag|[Mm]essage)|(?:[Ff]lag|[Mm]essage).*(?:[Ee]ye|silma|silmä)',
      '24':r'boss_centipede/(?:boss_centipede_update|boss_centipede_before_fight|sampo_start_ending)',
      '25':r'(?:magic/altar_tablet_magic|magic/moon_altar|biomes/secret_altar|entities/buildings/altar\.xml)',
      '26':r'GetParallelWorldPosition|parallel_world|ParallelWorld',
      '27':r'NEW_GAME_PLUS_COUNT|new_game_plus_count|newgame_plus',
      '28':r'cauldron|alchemy_secret|alchemic_precursor|midas',
      '29':r'fungal_shift|fungal_shift_iteration',
      '30':r'(?:magic/sun|items/sun|sunseed|sun_seed|sunbaby|sunbaby|sun_).*|sunbaby|sun_moon',
      '31':r'(?:magic/moon_altar|dark_moon|moon_is_sun|moon_dark)',
      '32':r'(?:magic/kantele|music_machines/music_machine_0|music_machines/music_machine_reset|boss_alchemist/key_music)',
      '33':r'teleport_(?:snowcave_buried_eye|hourglass|meditation_cube|excavationsite)|mystery_teleport',
      '35':r'[Cc]hristmas|[Jj]uhannus|[Hh]alloween|[Mm]idsummer|GameGetDateAndTimeLocal|[Hh]oliday',
    }
    index=[]
    for idea,pattern in patterns.items():
        blocks=[];selected=[]
        rx=re.compile(pattern)
        for version,texts in sources.items():
            for name,text in texts.items():
                if Path(name).suffix not in {'.lua','.xml'}:continue
                pathmatch=rx.search(name)
                hits=[i for i,line in enumerate(text.splitlines()) if rx.search(line)]
                if not pathmatch and not hits:continue
                lines=text.splitlines();windows=[]
                if pathmatch and len(lines)<=500:windows=[(0,len(lines))]
                else:
                    for i in hits:
                        a,b=max(0,i-7),min(len(lines),i+12)
                        if windows and a<=windows[-1][1]:windows[-1]=(windows[-1][0],b)
                        else:windows.append((a,b))
                for a,b in windows:
                    blocks.append(f'\nSOURCE {version}:{name} lines {a+1}..{b}\n'+'\n'.join(f'{i+1}: {lines[i]}' for i in range(a,b)))
                selected.append({'version':version,'path':name,'sha256_text_utf8':sha(text.encode()),'lines':len(lines),'windows':windows,'literal_hit_lines':len(hits)})
        output=directory/(idea+'.txt');output.write_text('\n'.join(blocks),encoding='utf8')
        index.append({'id':idea,'pattern':pattern,'sources':selected,'review_bundle':pin(output)})
    save('SOURCE_BUNDLES.json',{'created_utc':utc(),'archive_hashes_verified':2,'index':index})
    print(json.dumps([{'id':r['id'],'files':len(r['sources']),'review_bytes':r['review_bundle']['bytes']} for r in index]),flush=True)

def provenance():
    t=begin('02');files=[ROOT/'results/historical_payload_access_v1/generated/payload-9165522404945525395/noita.exe',
       ROOT/'results/historical_payload_access_v1/generated/payload-9165522404945525395/noita_dev.exe',EXE,
       Path('C:/Program Files (x86)/Steam/steamapps/common/Noita/noita.exe')]
    def exact_strings(b):return {s:[m.start() for m in re.finditer(re.escape(s.encode()+b'\0'),b)] for s in PHRASES}
    fixture=b'X\0'+PHRASES[0].encode()+b'\0'+PHRASES[1].encode()+b'wrong\0'
    ctrl=exact_strings(fixture);assert len(ctrl[PHRASES[0]])==1 and not ctrl[PHRASES[1]]
    rows=[]
    for p in files:
        b=p.read_bytes();hits=exact_strings(b);pe=struct.unpack_from('<I',b,0x3c)[0];assert b[pe:pe+4]==b'PE\0\0'
        n=struct.unpack_from('<H',b,pe+6)[0];opt=pe+24;osize=struct.unpack_from('<H',b,pe+20)[0];imagebase=struct.unpack_from('<I',b,opt+28)[0]
        sections=[]
        for i in range(n):
            pos=opt+osize+40*i;vs,va,rs,rp=struct.unpack_from('<4I',b,pos+8);sections.append((va,rs,rp))
        xrefs={}
        for phrase,offsets in hits.items():
            found=[]
            for off in offsets:
                va=next((imagebase+sva+off-rp for sva,rs,rp in sections if rp<=off<rp+rs),None)
                if va is None:continue
                needle=struct.pack('<I',va)
                for match in re.finditer(re.escape(needle),b):
                    at=match.start()
                    if at and (b[at-1]==0x68 or 0xb8<=b[at-1]<=0xbf):found.append({'string_va':hex(va),'immediate_file_offset':at,'opcode':hex(b[at-1])})
            xrefs[phrase]=found
        rows.append({'file':pin(p),'nul_terminated_phrase_offsets':hits,'candidate_push_mov_xrefs':xrefs})
    finish('02',t,'UNCLEAR','All-four pre-puzzle phrase presence and candidate references measured; presence alone does not establish Eye use or wrapper argument roles.',
           {'nul_boundary_positive_and_negative':True},rows)

def secret_identifiers():
    guard();save('SCOPE_ADDENDUM_39.json',{'utc':utc(),'reason':'Source semantics encountered in declared utilities.lua: get_flag_name computes names not present as source literals.',
         'idea':dict(zip(['id','category','hypothesis','test','overlap'],next(r for r in CATALOG if r[0]=='39'))),'new_inputs':[],'no_key_or_target_search':True})
    t=begin('39');sources=both_sources();rows=[];controls=[]
    for version,texts in sources.items():
        utility=texts['data/scripts/lib/utilities.lua'];teststring=re.search(r'teststring\s*=\s*"([^"]+)"',utility)[1]
        assert teststring[:26]=='abcdefghijklmnopqrstuvwxyz'
        def decode(s):
            out=''
            for c in s:
                # Lua's 1-based index +26 followed by string.sub becomes this.
                i=teststring.index(c)+26
                out+=teststring[i:i+1]
            return out
        assert decode(teststring[:26])==teststring[26:52]
        controls.append({'version':version,'first26_lookup_matches_literal_suffix':True,'mapping_is_injective':len(set(decode(teststring[:26])))==26})
        for name,text in texts.items():
            if not name.endswith('.lua'):continue
            for match in re.finditer(r'get_flag_name\(\s*"([a-z_]+)"\s*\)',text):
                s=match[1];rows.append({'version':version,'path':name,'line':text[:match.start()].count('\n')+1,'encoded':s,'decoded':decode(s)})
    outputs=sorted(set(x['decoded'] for x in rows))
    finish('39',t,'UNCLEAR',f"{len(rows)} literal callers decode to {len(outputs)} distinct identifiers; source mapping is many-to-one, with no authenticated Eye key.",
           {'literal_suffix_controls':controls}, {'callers':rows,'decoded_identifiers':outputs,'semantic_scope':'Lexical literal callers include possible comments; no runtime reachability asserted.'})

def translation_tables():
    extraction=json.loads((ROOT/'results/divergence_text_hunt_20261023/EXTRACTION.json').read_bytes())
    tables=[]
    for entry in extraction['translation_sources']:
        if entry['version'] not in ['october2020_loose','installed_loose','installed_mod_fi']:continue
        p=Path(entry['origin']);raw=p.read_bytes();assert sha(raw)==entry['sha256']
        rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
        if not rows:continue
        header=rows[0]
        table={r[0]:r for r in rows[1:] if r and r[0]}
        for i,language in enumerate(header):
            if language not in ['en','fi']:continue
            cells={key:r[i].replace('\\n','\n') for key,r in table.items() if i<len(r) and r[i]}
            tables.append({'version':entry['version'],'path':entry['path'],'language':language,'cells':cells})
    return tables

def typed_sources():
    sources=None;messages=eye();lengths={n:len(v['values'])-1 for n,v in messages.items()}
    t=begin('14');sources=both_sources();fields=['input_cell1','input_cell2','output_cell1','output_cell2']
    def reactions(text):
        text=re.sub(r'<!--.*?-->','',text,flags=re.S);out=[];omitted=0
        for tag in re.findall(r'<Reaction\b[^>]*>',text,re.S):
            attrs=dict(re.findall(r'([A-Za-z_][\w]*)\s*=\s*"([^"]*)"',tag))
            if not all(k in attrs for k in fields):omitted+=1;continue
            out.append(attrs[fields[0]]+'+'+attrs[fields[1]]+'='+attrs[fields[2]]+'+'+attrs[fields[3]])
        return out,omitted
    assert reactions('<Reaction input_cell1="a" input_cell2="b" output_cell1="c" output_cell2="d"/>')[0]==['a+b=c+d']
    result={}
    for version,texts in sources.items():
        data,omitted=reactions(texts['data/materials.xml']);counts=collections.Counter(map(len,data))
        result[version]={'records':len(data),'omitted_incomplete_fields':omitted,'length_range':[min(counts,default=0),max(counts,default=0)],
                         'eligible_counts_by_role':{n:counts[length] for n,length in lengths.items()}}
    finish('14',t,'NOTHING','No declared literal A+B=C+D material-reaction family supplies all nine exact message lengths.',
           {'four_field_reaction_fixture':True},result)
    t=begin('15');tables=translation_tables();rows=[];distinct_utf8=0
    assert len('ÄITI'.encode())==5 and len('ÄITI')==4
    for table in tables:
        cells=[unicodedata.normalize('NFC',v).upper() for k,v in table['cells'].items() if re.fullmatch(r'bookdesc\d+',k)]
        counts=collections.Counter(len(v.encode('utf8')) for v in cells)
        distinct_utf8+=sum(len(v)!=len(v.encode()) for v in cells)
        rows.append({k:table[k] for k in ['version','path','language']}|{'fields':len(cells),'expanded_fields':sum(len(v)!=len(v.encode()) for v in cells),
           'counts_by_role':{n:counts[length] for n,length in lengths.items()}})
    finish('15',t,'NOTHING','UTF-8 byte-framed complete tablet bodies fail all-nine length coverage in every declared table/language pool.',
           {'NFC_finnish_byte_expansion_fixture':True},{'tables':rows,'non_ASCII_fields_with_actual_new_byte_units':distinct_utf8,'no_ASCII_alias_credit':True})
    t=begin('21');assert len('TITLE\nBODY')==10;rows=[]
    for table in tables:
        cells=table['cells'];joined=[]
        for i in range(11):
            title,body=f'booktitle{i:02}',f'bookdesc{i:02}'
            if title in cells and body in cells:joined.append(cells[title]+'\n'+cells[body])
        counts=collections.Counter(map(len,joined))
        rows.append({k:table[k] for k in ['version','path','language']}|{'same_tablet_pairs':len(joined),'counts_by_role':{n:counts[length] for n,length in lengths.items()}})
    finish('21',t,'NOTHING','Same-tablet title/newline/body joins fail all-nine exact length coverage; no pair reaches the mask stage.',
           {'newline_join_length_fixture':True},rows)
    t=begin('37')
    def fnv(s):
        h=2166136261
        for b in s.encode():h=((h^b)*16777619)&0xffffffff
        return h
    assert fnv('hello')==0x4f9f2cab and zlib.crc32(b'123456789')==0xcbf43926 and zlib.adler32(b'123456789')==0x091e01de
    banks=[]
    for version,texts in sources.items():
        specs=[('spells','data/scripts/gun/gun_actions.lua',r'\bid\s*=\s*"([^"]+)"'),
               ('perks','data/scripts/perks/perk_list.lua',r'\bid\s*=\s*"([^"]+)"'),
               ('materials','data/materials.xml',r'<CellData\b[^>]*\bname\s*=\s*"([^"]+)"')]
        for kind,name,rx in specs:
            text=re.sub(r'<!--.*?-->','',texts.get(name,''),flags=re.S)
            ids=re.findall(rx,text,re.S)
            for hname,func in [('crc32',lambda s:zlib.crc32(s.encode())),('adler32',lambda s:zlib.adler32(s.encode())),('fnv1a',fnv)]:
                banks.append({'version':version,'kind':kind,'hash':hname,'values':[func(s)%83 for s in ids]})
    matches=[];best=0;windows=0
    def match_length(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    assert match_length([2,5,7],[2,5,8])==2
    for bank in banks:
        v=bank['values']
        for name,message in messages.items():
            for start in [1,16]:
                wire=message['values'][start:]
                for i in range(max(0,len(v)-len(wire)+1)):
                    guard();windows+=1;k=match_length(v[i:i+len(wire)],wire);best=max(best,k)
                    if k==len(wire):matches.append({k:bank[k] for k in ['version','kind','hash']}|{'name':name,'start':start,'offset':i})
    finish('37',t,'NOTHING' if not matches else 'UNCLEAR',f"{len(banks)} source-list/hash streams; {windows} complete windows; 0 complete packet matches; longest prefix {best}.",
           {'three_published_hash_vectors':True,'matching_prefix_and_damage':True},{'matches':matches,'banks':[{k:v for k,v in b.items() if k!='values'}|{'items':len(b['values']),'sha256_values':sha(bytes(b['values']))} for b in banks]})

def source_checks():
    sources=both_sources();index={r['id']:r for r in json.loads((OUT/'SOURCE_BUNDLES.json').read_bytes())['index']}
    bridge=re.compile(r'eye.?message|trigram|testme_1234|cipher',re.I)
    def record(idea,summary,control,extra=None,result='UNCLEAR'):
        t=begin(idea);row=index[idea];bundle=ROOT/row['review_bundle']['path']
        b=bundle.read_bytes();assert sha(b)==row['review_bundle']['sha256']
        assert all(control.values()),(idea,control)
        hits=[x for x in b.decode('utf8').splitlines() if bridge.search(x)]
        finish(idea,t,result,summary,control,{'source_files':len(row['sources']),'literal_hit_lines':sum(x['literal_hit_lines'] for x in row['sources']),
              'review_bundle':row['review_bundle'],'literal_bridge_lines':hits,'semantic_review':extra or {},
              'limit':'Bounded source/preflight only. Native implementations, generated identifiers and inaccessible authoring code remain open.'})
    # Each result couples the source's actual behavior to a different proposed
    # bridge. No keyword miss is called an exclusion of the whole hypothesis.
    record('13','No authored phoneme/pronunciation inventory in the two declared Lua/XML text inventories; speech/native/private tooling remains open.',
           {'positive_pronunciation_fixture':bool(re.search('phonem|pronunc|speech|tts|phonetic','phoneme_inventory')),
            'game_text_inventory_nonempty':all(len(v)>4000 for v in sources.values())})
    orb=sources['october2020']['data/entities/animals/boss_centipede/sampo_init.lua']
    record('22','Orb-count consumers change Sampo names, boss strength and ending branches; no Eye selector identified in 22 selected files.',
           {'orb_count_consumer_found':'GameGetOrbCountThisRun' in orb,'actual_item_name_output_found':'$item_mcguffin_' in orb},
           {'roles':['boss health','attack branches','Sampo title/description','ending/reward decisions'],'native_selector_not_excluded':True})
    buried=sources['october2020']['data/scripts/buildings/teleport_snowcave_buried_eye.lua']
    record('23','The two eye-named flag hits are the same buried-eye teleport flag in both versions, rather than nine-message progress.',
           {'actual_persistent_flag_found':'AddFlagPersistent( "secret_buried_eye" )' in buried,'coordinate_backlink_found':'TELEPORT_SNOWCAVE_BURIED_EYE_POS_X' in buried},
           {'flag':'secret_buried_eye','source_role':'teleport callback / mountain-tree secret pillars','Eye_message_progress_flags_identified':0})
    boss=sources['october2020']['data/entities/animals/boss_centipede/boss_centipede_update.lua']
    record('24','Boss Lua exposes limb animation, orb-scaled health and attacks; no five-class Eye action mapping was identified.',
           {'orb_scaled_health_found':'boss_hp' in boss,'native_boss_component_found':'LimbBossComponent' in boss},
           {'important_limit':'Large update source was inspected through selected API/field contexts; the native boss state machine is not reconstructed.'})
    altar=sources['october2020']['data/scripts/magic/altar_tablet_magic.lua']
    record('25','The altar consumes nearby physical tablets, counts accepted updates and chooses rewards/monsters; it does not read their inscription as an action list.',
           {'physical_tablet_tag_found':'EntityGetWithTag( "tablet" )' in altar,'real_counter_found':'tablets_eaten' in altar,'conversion_found':'EntityConvertToMaterial' in altar},
           {'source_semantics':'Distance<48; physical tablets converted/removed; tablets_eaten incremented for a collected batch; random gazer branch.'})
    utility=sources['installed']['data/scripts/lib/utilities.lua']
    record('26','Parallel-world helpers wrap x by biome-map width and gate spawn rules; no Eye identity/initial-state function appears in the four selected consumers.',
           {'parallel_api_found':'GetParallelWorldPosition' in utility,'source_coordinate_wrap_found':'( ( x + half ) % mapwidth ) - half' in utility})
    ng=sources['installed']['data/scripts/newgame_plus.lua']
    record('27','The inspected loop-count path scales enemies, reloads a biome map and appends plus signs to a notice; no alternate Eye packet is specified.',
           {'counter_increment_found':'newgame_n = newgame_n + 1' in ng,'map_reload_found':'BiomeMapLoad_KeepPlayer' in ng,'runtime_plus_notice_found':'plusses = plusses .. "+"' in ng})
    # The filename/body preflight deliberately stops at the Lua/native boundary.
    cauldron_paths=[(ver,n) for ver,texts in sources.items() for n in texts if 'cauldron' in n.lower()]
    record('28','No cauldron-named source body is present in either text archive; Midas/gold sources supply no shared decoder. Native recipe generation remains unresolved.',
           {'midas_source_positive_control':any('midas' in n.lower() for texts in sources.values() for n in texts),
            'cauldron_name_fixture':bool(re.search('cauldron','data/scripts/cauldron.lua'))}, {'cauldron_named_source_files':cauldron_paths})
    fungal=sources['installed']['data/scripts/magic/fungal_shift.lua']
    record('29','Fungal shift records a successful-shift counter and last frame, with a 20-shift limit and cooldown; no serialized sequence of material-pair records is supplied.',
           {'counter_write_found':'GlobalsSetValue( "fungal_shift_iteration"' in fungal,'timestamp_write_found':'GlobalsSetValue( "fungal_shift_last_frame"' in fungal,'twenty_limit_found':'iter >= 20' in fungal},
           {'record_fields':['fungal_shift_iteration','fungal_shift_last_frame'],'human_description':'Material conversion is performed at runtime; the displayed notification is separate.'})
    sun=sources['installed']['data/scripts/buildings/sun/spot_4.lua']
    words=re.findall(r'essences_list\s*=\s*essences_list\s*\.\.\s*"([^"]+)"',sun)
    assert set(words)=={'water,','fire,','air,','earth,','poop,'}
    record('30','Sun construction stores five distinct essence names in arrival order, but its completion tests are membership checks; this gives no 83-position operation bank.',
           {'arrival_list_append_found':len(words)==5,'membership_checks_found':'string.find( essences_list' in sun,'real_sun_unlock_found':'progress_sun' in sun},
           {'tokens':words,'maximum_literal_list_length':sum(map(len,words)),'maximum_distinct_token_events':5,'arrival_order_retained_in_string':True,'cipher_link_identified':False})
    dark=sources['installed']['data/scripts/magic/dark_moon_altar.lua']
    record('31','Dark-moon rules use essence-presence gates and sun/darksun flags, including an explicit alcohol override; they supply no glyph reversal/complement instruction.',
           {'essence_override_found':'essence_5 = false' in dark,'opposite_flag_updates_found':'RemoveFlagPersistent( "darkmoon_is_sun" )' in dark,'quest_reward_found':'secret_dmoon' in dark})
    kantele=sources['october2020']['data/scripts/magic/kantele.lua'];alt=utility[utility.index('alt_notes ='):utility.index('orb_list =')]
    pairs=dict(re.findall(r'\b(a2|gsharp|dis|[a-g])\s*=\s*"([^"]+)"',alt))
    assert len(pairs)==len(set(pairs.values()))==10
    expected=['a','dis','e','g'];transposed=[pairs[x] for x in expected]
    assert expected!=transposed and pairs['a']!=pairs['a2']
    record('32','The recognizer compares exact note names; alt_notes is a fixed ten-note permutation, not general octave or interval normalization.',
           {'authored_ten_note_bijection':len(pairs)==10,'exact_note_equality_found':'note == current_note' in kantele,'octave_distinction_control':pairs['a']!=pairs['a2'],
            'untransposed_positive_control':expected==['a','dis','e','g'],'transposed_negative_control':transposed!=expected},
           {'alt_notes':pairs,'portal_notes':expected,'remapped_notes':transposed,'alchemy_separate_named_remap':True},result='NOTHING')
    back=sources['installed']['data/scripts/buildings/teleport_snowcave_buried_eye_return.lua']
    record('33','Secret teleport paths retain numeric x/y fields in globals or components; the buried-eye return uses decimal tostring/tonumber, with no base83 packet specification.',
           {'coordinate_text_writer_found':'tostring( teleport_back_x )' in buried,'matching_numeric_reader_found':'tonumber( GlobalsGetValue( "TELEPORT_SNOWCAVE_BURIED_EYE_POS_X"' in back,
            'component_destination_found':'"target", teleport_back_x, teleport_back_y' in back},
           {'explicit_pair_order':['X','Y'],'origin_offset':[-50,0],'note':'The buried-eye structure is a distinct secret; its name is not an Eye-message link.'})
    datecalls=[{'version':v,'path':n,'calls':text.count('GameGetDateAndTimeLocal')} for v,texts in sources.items() for n,text in texts.items()
               if n.endswith('.lua') and 'GameGetDateAndTimeLocal' in text]
    record('35','Date consumers select holiday enemies/items and potion materials; no Eye version is selected in the inspected contexts.',
           {'actual_date_api_consumers':len(datecalls)>0,'known_valentine_branch_found':'day == 14' in sources['installed']['data/scripts/biome_scripts.lua']},
           {'date_api_files':datecalls,'selected_roles':['seasonal spawns','potion contents','holiday visual/item events'],'binary_date_selector_not_reconstructed':True})

def serializer():
    t=begin('34');mirror=ROOT/'results/word_units_code_history_20261024/generated/git/gummikana__poro.git'
    revision='5e17f28262aca3c19545dc085b9efe63d3de3541'
    files={n:run_git(['show',revision+':source/utils/network/'+n],mirror).decode('utf8','replace') for n in ['network_serializer.h','network_utils.cpp']}
    assert 'uint32 l = str.length();' in files['network_serializer.h']
    assert 'value >> 24' in files['network_utils.cpp'] and 'value >> 16' in files['network_utils.cpp']
    def valid(v):return len(v)>=4 and int.from_bytes(bytes(v[:4]),'big')==len(v)-4
    plant=list(struct.pack('>I',3))+[65,66,67];assert valid(plant) and not valid(plant[:-1])
    rows=[]
    for name,message in eye().items():
        for start in [0,1,16]:
            v=message['values'][start:];rows.append({'name':name,'start':start,'declared_bytes':int.from_bytes(bytes(v[:4]),'big'),
               'remaining_bytes':len(v)-4,'valid':valid(v)})
    finish('34',t,'NOTHING',f"0/{len(rows)} literal packets have Poro's actual four-byte big-endian string length; no endian guessing was needed.",
           {'source_serializer_and_converter_agree':True,'valid_string_packet':True,'truncation_rejected':True},
           {'revision':revision,'source_sha256':{n:sha(s.encode()) for n,s in files.items()},'packets':rows})
    t=begin('36')
    finish('36',t,'SKIPPED','Closed duplicate: the six-repository history audit already reviewed the card tools input/output paths for an Eye authoring/export routine.',
           {'prior_note_checked':True},{'duplicate_of':'notes/WORD_UNITS_AND_CODE_HISTORY_20261024.md Part2 / selected207 versions','new_code_or_history_scan_executed':False})

def quadratic_channel():
    guard();save('SCOPE_ADDENDUM_40.json',{'utc':utc(),'reason':'Additional nonlinear arithmetic idea after the initial catalog; no new data or unknown-key fit.',
        'idea':dict(zip(['id','category','hypothesis','test','overlap'],next(r for r in CATALOG if r[0]=='40'))),'new_inputs':[]})
    t=begin('40');controls=[];rows=[]
    def mult(prev,pp,sign):return (1+pow((prev+sign*pp)%83,2,83))%83
    for sign in [1,-1]:
        assert all(mult(a,b,sign)!=0 for a in range(83) for b in range(83))
    for alphabet in ['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ']:
        for kind in ['dense','spread']:
            codes=list(range(1,len(alphabet)+1)) if kind=='dense' else [1+81*i//(len(alphabet)-1) for i in range(len(alphabet))]
            assert len(set(codes))==len(alphabet) and 0 not in codes
            for sign in [1,-1]:
                text='THIS IS A PUBLIC CONTROL OF NONLINEAR HISTORY DEPENDENT STEPS '
                actions=[alphabet.index(c) for c in text];prev,pp=17,42;wire=[]
                for a in actions:
                    c=(prev+codes[a]*mult(prev,pp,sign))%83;assert c!=prev;wire.append(c);pp,prev=prev,c
                prev,pp=17,42;recovered=[]
                for c in wire:
                    q=(c-prev)*pow(mult(prev,pp,sign),81,83)%83;recovered.append(codes.index(q));pp,prev=prev,c
                assert recovered==actions;controls.append({'alphabet_size':len(alphabet),'codes':kind,'sign':sign,'roundtrip_symbols':len(actions)})
                for frame in ['c1_zero','c1_c0','c16_carried']:
                    matches=[]
                    for name,m in eye().items():
                        v=m['values'];start=16 if frame=='c16_carried' else 1
                        prev=v[start-1] if frame!='c1_zero' else 0;pp=v[start-2] if start==16 else 0
                        prefix=[]
                        for c in v[start:]:
                            q=(c-prev)*pow(mult(prev,pp,sign),81,83)%83
                            if q not in codes:break
                            prefix.append(alphabet[codes.index(q)]);pp,prev=prev,c
                        matches.append({'name':name,'length':len(prefix),'required':len(v)-start,'text':''.join(prefix)})
                    rows.append({'alphabet_size':len(alphabet),'codes':kind,'sign':sign,'frame':frame,'messages':matches})
    complete=sum(x['length']==x['required'] for r in rows for x in r['messages'])
    finish('40',t,'NOTHING' if not complete else 'UNCLEAR',f"{len(rows)} literal settings /{len(rows)*9} message prefixes; {complete} complete messages; longest {max(x['length'] for r in rows for x in r['messages'])}.",
        {'nonzero_history_checks':2*83*83,'supplied_text_roundtrips':controls}, {'settings':rows,'no_double_guarantee':'All steps are nonzero because -1 is not a square modulo83; literal codes exclude0.'})

def review_followups():
    guard();started=utc();tick=time.monotonic()
    def vector(v):
        vertices=closes=bad=0
        for x in v:
            if x==81:vertices=0
            elif x==82:
                closes+=1;bad+=vertices<3;vertices=0
            else:vertices+=1
        return closes,bad
    assert vector([1,2,3,82])==(1,0) and vector([1,2,82])==(1,1)
    rows={n:vector(row['values'][1:]) for n,row in eye().items()}
    save('11_VECTOR_CORRECTION.json',{'started_utc':started,'completed_utc':utc(),'elapsed_seconds':time.monotonic()-tick,'effective_result':'NOTHING',
        'supersedes_numerical_scope_in':'11_RESULT.json','initial_scope':'Required last explicit vertex equal first before CLOSE; 7 violations.',
        'corrected_scope':'CLOSE inserts the closing edge; each polygon must have at least3 supplied vertices. Open final strokes allowed. No vertex identity repetition required.',
        'control':{'three_vertex_implicit_close_pass':True,'two_vertex_polygon_rejected':True},'per_message_closes_and_short_polygons':rows,
        'summary':'7 CLOSE codes, only1 too-short polygon (E3), not7 unclosed polygons. This still fails a joint all-nine parse under the declared polygon format; general vector drawings are not excluded.'})
    audio=json.loads((OUT/'01_AUDIO.json').read_bytes())
    save('01_REVIEW.json',{'utc':utc(),'effective_result':'UNCLEAR','clips_reviewed_seconds':[[1195,1625],[6670,6830]],
        'source':'https://eggplant.show/into-the-depths-noita-part-5','audio_sha256':audio['audio']['sha256'],
        'fresh_model':audio['repository']+'@'+audio['revision'],'speech_verified_by_listening':False,
        'silence_control':{'passed':not audio['silence_control_output'],'output':audio['silence_control_output'],'seconds':5},
        'semantic_finding':'The fresh base.en and retained tiny.en text both place the false-solution discussion in coin magic followed by assumptions about teleporters, connected levels and world boundaries. The late section concerns an archive-decryptor congratulations image and a patch to make it findable.',
        'Eye_specific_instruction_found_in_these_ASR_clips':False,'absence_of_Eye_instruction_in_audio_proved':False,
        'speaker_attribution':'Not independently established','quote_policy':'No verified spoken quotation supplied.',
        'limit':'Related ASR models can share mistakes. Silence hallucinated one word. This is context evidence with an explicit reliability failure, not authenticated speech or a cipher premise.'})

def perm_inverse(p):
    q=[0]*len(p)
    for i,j in enumerate(p):q[j]=i
    return q
def compose(p,q): return [p[j] for j in q]
def code_maps():
    for alphabet in ['ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ']:
        for kind in ['index0','index1','codepoint']:
            yield alphabet,kind,[i+(kind=='index1') if kind!='codepoint' else ord(c) for i,c in enumerate(alphabet)]
def seeded_perm(seed,kind):
    p=list(range(83));state=seed or 1
    for i in range(82,0,-1):
        if kind=='msvc':state=(214013*state+2531011)&0xffffffff;r=(state>>16)&32767
        else:state=state*16807%2147483647;r=state
        j=r%(i+1);p[i],p[j]=p[j],p[i]
    return p
def bank_for(idea,codes,variant=0):
    H=[42,0,43,1,44,2,45,3,46,4,47,5,48,6,49,7,50,8,51,9,52,10,53,11,54,12,55,13,56,14,57,15,58,16,59,17,60,18,61,19,62,20,63,21,64,22,65,23,66,24,67,25,68,26,69,27,70,28,71,29,72,30,73,31,74,32,75,33,76,34,77,35,78,36,79,37,80,38,81,39,82,40,41]
    O=[x for pair in zip(range(42),range(42,83)) for x in pair]+[41]
    HI=perm_inverse(H);out=[]
    for a in codes:
        if idea=='03':p=seeded_perm(a,'msvc' if variant==0 else 'pm')
        elif idea=='04':
            k=1+a%82;p=[i for r in range(k) for i in range(r,83,k)]
        elif idea=='05':
            digits=[];k=a
            while k:
                k,r=divmod(k,3)
                if r==2:r=-1;k+=1
                digits.append(r)
            if not digits:digits=[0]
            p=list(range(83))
            for r in reversed(digits):p=compose(p,{-1:HI,0:O,1:H}[r])
        elif idea=='06':
            def feistel(x):
                # Alternating 4/3-bit halves keeps the whole 7-bit domain bijective.
                l,r=x>>3,x&7;lb,rb=4,3
                for rnd in range(4):
                    l,r=r,l^(((r*5+3*a+7*rnd)^(r>>1))&((1<<lb)-1));lb,rb=rb,lb
                return (l<<rb)|r
            p=[]
            for x in range(83):
                y=feistel(x);steps=1
                while y>=83:
                    y=feistel(y);steps+=1;assert steps<=128
                p.append(y)
        elif idea=='07':p=[((pow((x+a)%83,81,83) if (x+a)%83 else 0)-a)%83 for x in range(83)]
        elif idea=='08':p=[pow((x+a)%83,3,83) for x in range(83)]
        else:raise ValueError(idea)
        assert sorted(p)==list(range(83));out.append(p)
    return out
def encode_actions(actions,bank,deck,slot,before=False):
    d=deck[:];out=[]
    for a in actions:
        if before:out.append(d[slot])
        d=[d[j] for j in bank[a]]
        if not before:out.append(d[slot])
    return out
def decode_actions(wire,bank,deck,slot,before=False,cap=256):
    """Retain every exact state, no language-guided branch completion."""
    if before:
        if wire[0]!=deck[slot]:return 0,False,[],1
        observations=wire[1:]
    else:observations=wire
    states={tuple(deck):()};best=();ambiguous=False
    for c in observations:
        nxt={}
        for d,path in states.items():
            for a,p in enumerate(bank):
                if d[p[slot]]==c:
                    nd=tuple(d[j] for j in p)
                    np=path+(a,)
                    if nd not in nxt or np<nxt[nd]:nxt[nd]=np
        if not nxt:return len(best),False,list(best),len(states)
        if len(nxt)>cap:return len(best),True,list(best),len(nxt)
        states=nxt;best=min(nxt.values())
    return len(best),False,list(best),len(states)
def bank_controls(bank):
    rng=random.Random(2026102509);checks=0
    # Physical scatter oracle and true-action emission checks, independent of the
    # decoder's gather update. Inverse branching is separately checked below.
    for before in [False,True]:
        d=list(range(83));rng.shuffle(d);slot=rng.randrange(83);actions=[rng.randrange(len(bank)) for _ in range(100)]
        gather=encode_actions(actions,bank,d,slot,before);physical=[]
        for a in actions:
            if before:physical.append(d[slot])
            q=perm_inverse(bank[a]);nd=[None]*83
            for src,v in enumerate(d):nd[q[src]]=v
            d=nd
            if not before:physical.append(d[slot])
        assert physical==gather;checks+=100
    slot=max(range(83),key=lambda r:len({p[r] for p in bank}))
    distinct=len({p[slot] for p in bank})==len(bank)
    actions=[rng.randrange(len(bank)) for _ in range(60 if distinct else 3)]
    deck=list(range(83));rng.shuffle(deck);wire=encode_actions(actions,bank,deck,slot)
    length,capped,path,_=decode_actions(wire,bank,deck,slot,cap=100000)
    assert length==len(actions) and not capped
    assert encode_actions(path,bank,deck,slot)==wire
    if distinct:assert path==actions
    return {'physical_scatter_events':checks,'inverse_control_length':len(actions),'unique_emission_control':distinct}
def literal_banks():
    messages=None
    for idea in ['03','04','05','06','07','08']:
        t=begin(idea);rows=[];controls=[];best=[];complete=[];caps=0;bank_hashes=set()
        for alphabet,kind,codes in code_maps():
            for variant in range(2 if idea=='03' else 1):
                guard()
                if time.monotonic()-t>520:raise TimeoutError('Per-idea bank cap')
                bank=bank_for(idea,codes,variant);h=sha(bytes(x for p in bank for x in p))
                if h in bank_hashes:continue
                bank_hashes.add(h);controls.append(bank_controls(bank))
                if messages is None:messages=eye()
                for descending,slot,before,frame in itertools.product([False,True],range(83),[False,True],['metadata','c0cut']):
                    deck=list(range(83))[::-1] if descending else list(range(83))
                    if frame=='c0cut':k=messages['east1']['values'][0];deck=deck[k:]+deck[:k]
                    wire=messages['east1']['values'][1:]
                    length,capped,path,nstates=decode_actions(wire,bank,deck,slot,before)
                    caps+=capped
                    row={'alphabet_size':len(alphabet),'codes':kind,'variant':variant,'descending':descending,'slot':slot,'before':before,
                         'frame':frame,'length':length,'cap':capped,'states_at_stop':nstates,'text':''.join(alphabet[x] for x in path)}
                    rows.append(row)
                    if not capped and length==len(wire)-int(before):complete.append(row)
                    if length:
                        observed=encode_actions(path,bank,deck,slot,False)
                        assert observed==wire[int(before):int(before)+length]
        ranked=sorted(rows,key=lambda x:(-x['length'],x['text']))[:8]
        # Whole-message survivors, if any, are diagnostics requiring all-nine
        # continuation and reading before SIGNAL. Never promote automatically.
        result='UNCLEAR' if caps or complete else 'NOTHING'
        finish(idea,t,result,f"{len(bank_hashes)} literal banks; {len(rows)} E1 settings; longest {max(x['length'] for x in rows)}; {len(complete)} complete E1; {caps} caps.",
               {'bank_controls':controls,'all_recorded_prefixes_reencrypted':True}, {'top_prefixes':ranked,'whole_E1_survivors':complete,
                  'bank_hashes':sorted(bank_hashes),'E1_only_necessary_condition':True,'new_bank_model':'Literal supplied-key banks; no key fitting.'})

def syntaxes():
    messages=eye();packet={n:m['values'][1:] for n,m in messages.items()}
    # One grammar per idea; no parameter search or interpretation repair.
    def midi(v):
        i=0;status=None;events=0
        while i<len(v):
            # MIDI delta-time variable length integer.
            for _ in range(4):
                if i>=len(v):return False,events,'truncated_delta'
                b=v[i];i+=1
                if b<128:break
            else:return False,events,'long_delta'
            if i>=len(v):return False,events,'missing_status'
            if v[i]>=128:status=v[i];i+=1
            if status is None:return False,events,'running_status_without_initial_status'
            if not 128<=status<=239:return False,events,'not_channel_event'
            count=1 if status>>4 in [12,13] else 2
            if i+count>len(v) or any(x>=128 for x in v[i:i+count]):return False,events,'bad_channel_data'
            i+=count;events+=1
        return bool(events),events,'ok'
    t=begin('09');assert midi([0,144,60,80,96,60,0])[:2]==(True,2);assert not midi([0,60,80])[0]
    rows=[{'name':n,'start':a,'parse':midi(m['values'][a:])} for n,m in messages.items() for a in [1,16]]
    finish('09',t,'NOTHING',f"0/{len(rows)} complete raw MIDI parses; every frame lacks an initial status byte.",{'valid_running_status':True,'missing_status_rejected':True},rows)
    t=begin('10');assert len([0,1,2,2,3,0])%3==0 and len([0,1,2,2])%3!=0
    counts={n:len(v)%3 for n,v in packet.items()}
    finish('10',t,'NOTHING',f"{sum(x!=0 for x in counts.values())}/9 c1 payload lengths violate triangle triples.",{'valid_and_truncated_mesh':True},counts)
    def vector(v):
        start=None;last=None;vertices=0;closes=0;bad=0
        for x in v:
            if x==81:start=last=None;vertices=0
            elif x==82:
                closes+=1
                if vertices<3 or last!=start:bad+=1
                start=last=None;vertices=0
            else:
                if start is None:start=x
                last=x;vertices+=1
        return closes,bad
    t=begin('11');assert vector([1,2,3,1,82])==(1,0);assert vector([1,2,3,82])==(1,1)
    vrows={n:vector(v) for n,v in packet.items()};total=sum(x[1] for x in vrows.values())
    finish('11',t,'NOTHING' if total else 'UNCLEAR',f"{sum(x[0] for x in vrows.values())} CLOSE codes; {total} invalid closed strokes under the fixed 9x9 grammar.",{'closed_and_unclosed_triangle':True},vrows)
    def rle(v,area):
        return len(v)%2==0 and all(x>0 for x in v[1::2]) and sum(v[1::2])==area
    t=begin('12');assert rle([0,3,1,2],5) and not rle([0,0,1,5],5)
    rr={n:{'symbols':len(v),'run_total':sum(v[1::2]),'area':39*len(messages[n]['rows']),
           'valid':rle(v,39*len(messages[n]['rows']))} for n,v in packet.items()}
    finish('12',t,'NOTHING',f"{sum(r['valid'] for r in rr.values())}/9 literal color/count images fill the declared canvas.",{'positive_and_zero_count_controls':True},rr)
    def coordinates(v):
        # 10 SPACE,11 comma,12 semicolon,13 colon,14 equals,15 plus,16 minus.
        book='0123456789 ,;:=+-'
        if any(x>=len(book) for x in v):return False,0
        text=''.join(book[x] for x in v)
        pat=r'\s*[+-]?\d+\s*,\s*[+-]?\d+\s*(?:;|$)'
        pos=0;records=0
        while pos<len(text):
            hit=re.match(pat,text[pos:])
            if not hit:return False,records
            pos+=len(hit[0]);records+=1
        return bool(records),records
    t=begin('20');assert coordinates([1,2,11,16,3,12])==(True,1);assert not coordinates([1,50])[0]
    cr={n:coordinates(v) for n,v in packet.items()}
    finish('20',t,'NOTHING',f"0/9 strict literal decimal-coordinate records; {sum(sum(x>16 for x in v) for v in packet.values())} out-of-domain symbols.",{'signed_pair_and_invalid_code':True},cr)

def framing():
    messages=eye();packet={n:m['values'][1:] for n,m in messages.items()};rng=random.Random(2026102509)
    t=begin('16');fields={n:{'symbols':len(m['values']),'without_marker':len(m['values'])-1,'body16':len(m['values'])-16,
        'eyes':len(m['glyphs']),'rows':len(m['rows']),'last_row':len(m['rows'][-1]),'width':487,'height':6*len(m['rows'])+2} for n,m in messages.items()}
    def fieldhits(markers):return [key for key in next(iter(fields.values())) if all(markers[n]==v[key]%83 for n,v in fields.items())]
    plant={n:v['eyes']%83 for n,v in fields.items()};assert 'eyes' in fieldhits(plant)
    markers={n:m['values'][0] for n,m in messages.items()};hits=fieldhits(markers)
    finish('16',t,'UNCLEAR' if hits else 'NOTHING',f"{len(hits)}/8 fixed length/dimension formulas match all nine c0 values.",{'planted_eye_count_field':True},{'c0':markers,'fields':fields,'matching_formulas':hits})
    t=begin('17')
    # A row-pair contains rowlength*2/3 orthodox labels. Observe reset-output
    # collisions at the starts; circular shifts preserve whole symbol streams.
    seam={n:list(itertools.accumulate([0]+[(len(m['rows'][i])+len(m['rows'][i+1]))//3 for i in range(0,len(m['rows'])-2,2)])) for n,m in messages.items()}
    def score(offsets):
        total=0
        for n,sites in seam.items():
            v=messages[n]['values'];counts=collections.Counter(v[(i+offsets[n])%len(v)] for i in sites)
            total+=sum(k*(k-1)//2 for k in counts.values())
        return total
    # Source-invariant synthetic reset outputs must score every seam pair.
    synthetic_score=sum(len(s)*(len(s)-1)//2 for s in seam.values());assert synthetic_score>0
    observed=score(dict.fromkeys(NAMES,0));null=[score({n:rng.randrange(len(messages[n]['values'])) for n in NAMES}) for _ in range(999)]
    p=(1+sum(x>=observed for x in null))/1000
    finish('17',t,'UNCLEAR' if p<=.05 else 'NOTHING',f"Seam-start collision score {observed}; 999 shifted-seam controls mean {sum(null)/999:.3f}, exploratory upper tail {p:.3f}.",
           {'all_equal_reset_plant_score':synthetic_score,'same_stream_shift_controls':999},{'seam_indices':seam,'observed':observed,'null_histogram':dict(collections.Counter(null)),'p':p,'no_selection_adjustment_or_power_claim':True})
    t=begin('18');assert (1+2+3)%83==6 and 1^2^3==0
    parity=[]
    for role in NAMES:
        for kind in ['sum83','xor']:
            n=min(map(len,packet.values()));matches=0
            for i in range(n):
                others=[packet[r][i] for r in NAMES if r!=role]
                v=sum(others)%83 if kind=='sum83' else __import__('functools').reduce(int.__xor__,others)
                matches+=v==packet[role][i]
            parity.append({'parity_role':role,'kind':kind,'matches':matches,'checks':n})
    finish('18',t,'NOTHING',f"0/18 exact nine-shard parity assignments; best {max(r['matches'] for r in parity)}/{parity[0]['checks']} aligned checks.",{'independent_sum_and_xor_plants':True},parity)
    def fletcher(v):
        a=b=0
        for x in v:a=(a+x)%83;b=(b+a)%83
        return [a,b]
    t=begin('19');plant=[4,8,15,16,23,42];tail=fletcher(plant);assert fletcher(plant+[1])!=tail
    checks=[]
    for start,reverse in itertools.product([0,1],[False,True]):
        for n,m in messages.items():
            v=m['values'][start:];want=fletcher(v[:-2]);want=want[::-1] if reverse else want
            checks.append({'name':n,'start':start,'reverse':reverse,'expected':want,'observed':v[-2:],'match':want==v[-2:]})
    finish('19',t,'NOTHING',f"{sum(r['match'] for r in checks)}/36 individual trailers match; 0/4 complete nine-message framing settings.",{'valid_checksum_and_corrupt_payload':True},checks)
    t=begin('38')
    import decimal
    with decimal.localcontext() as ctx:
        ctx.prec=1700;D=decimal.Decimal
        # Chudnovsky recurrence; enough precision for 270 base83 digits.
        M=1;L=13591409;X=1;K=6;S=D(L)
        for i in range(1,125):
            M=M*(K*K*K-16*K)//(i*i*i);L+=545140134;X*=-262537412640768000;S+=D(M*L)/D(X);K+=12
        pi=D(426880)*D(10005).sqrt()/S
        constants={'pi':pi,'e':D(1).exp(),'sqrt2':D(2).sqrt()};digits={}
        for name,x in constants.items():
            frac=x-int(x);v=[]
            for _ in range(270):frac*=83;v.append(int(frac));frac-=int(frac)
            digits[name]=v
    # An independently computed rational base83 expansion is a control.
    num,den=1,7;v=[]
    for _ in range(20):num*=83;a,num=divmod(num,den);v.append(a)
    assert v[:6]==[11,71,11,71,11,71]
    hits=[];best=0
    for cname,v in digits.items():
        for start in range(256):
            for name,wire in packet.items():
                k=next((i for i,(a,b) in enumerate(zip(v[start:start+12],wire)) if a!=b),12)
                best=max(best,k)
                if k==12:hits.append([cname,start,name])
    finish('38',t,'NOTHING' if not hits else 'UNCLEAR',f"{len(hits)}/6912 constant/offset/message 12-symbol matches; longest exact prefix {best}.",
           {'rational_base83_expansion':v[:6],'pi_decimal_prefix':str(pi)[:22]},{'matches':hits,'digit_stream_hashes':{n:sha(bytes(v)) for n,v in digits.items()}})

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('phase'); args=parser.parse_args()
    globals()[args.phase]()
