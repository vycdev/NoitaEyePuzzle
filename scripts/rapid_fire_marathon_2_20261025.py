"""Persona marathon 2: bounded Tier 1 screens, no fitted unknown keys.

All writes, including interpreter temporary/cache paths, are repository-local.
Reproduce in a newly authorized window with --start UTC; never replace receipts.
"""
from __future__ import annotations
import argparse, collections, datetime as dt, hashlib, importlib.util, io
import itertools, json, math, os, random, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/rapid_fire_marathon_2_20261025'
GEN = OUT / 'generated'
START = dt.datetime.fromisoformat('2026-10-25T12:50:01+00:00')
DEADLINE = START + dt.timedelta(hours=3)
SEED = 202610251250
INPUT = ROOT / 'data/derived/messages.json'
INPUT_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
ARCHIVE = ROOT / 'results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak'
ARCHIVE_SHA = '4afafaa1598444488132e9fe80b76ba6ec999496728fef454404e11b6fed3a4f'
EXE = ARCHIVE.parents[1] / 'noita.exe'
EXE_SHA = 'c3c7d0c132033a8282ef4a6106f6f53e8bbf59cb991298eb309969b126c4e965'
NAMES = ['east1','west1','east2','west2','east3','west3','east4','west4','east5']
ALPHABETS = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ']

# id, persona, first-person hypothesis, targeted ledger pattern, prior context,
# duplicate, why-83, false-solution, bounded test/control.
CATALOG = [
 ('G01','game designer',"I'd give each of 27 characters three faces and reserve two controls: 3×27+2=83.",r'triple homophone|A51','A51; literal eight-book triple-homophone screen',True,True,False,'Drop before execution; the exact proposed unmixed books were tested.'),
 ('G02','game designer',"I'd make 81 board squares and two gates; players should notice that the numbered squares form a local walk.",r'9x9|9×9|polygon|canvas','Marathon 1 idea 11 tests polygon syntax, not nearest-neighbour board walks.',False,True,False,'Row-major 9×9 torus, labels81/82 break the walk; require eight-neighbour moves. Valid/corrupt walk controls.'),
 ('G03','game designer',"I'd use 41 paired destinations and one hub, so 83 labels describe a route through a central room.",r'star graph|hub|41.*pair|stay.stack','Stay-stack pairs are known; this is a literal hub-and-leaf adjacency grammar.',False,True,False,'Every ordinary edge must touch hub41 or82, in both frames. Star-route positive and leaf-to-leaf negative.'),
 ('G04','game designer',"I'd let the archive's congratulations picture be the false solution people remember, rather than an Eye translation.",r'podcast|archive.image|false.solution','Marathon 1 idea01; prior audio/source context already audited, speech unverified.',True,False,True,'Drop the exact podcast/archive-context re-audit.'),
 ('G05','game designer',"I'd label a decoy or wrong-answer response in the shipped text, leaving a second-stage instruction for attentive players.",r'decoy|false.solution|wrong.answer|computed secret','Marathon1 idea39 computes quest flags; this new check targets explicit decoy/answer wording.',False,False,True,'Pinned October Lua/XML/CSV/TXT members, exact semantic tags only; tagged and ordinary false-boolean fixtures.'),
 ('G06','game designer',"I'd stop repeated outputs with one tiny rule: if the chosen code equals the previous glyph, bump it once.",r'collision|bump|repeat.*reject|A81','A81 retries game RNG; this is a deterministic fixed character book with one conditional increment.',False,False,False,'Prove output support ≤2A for any fixed A-character book; exhaustive tiny and tight spaced-book controls.'),
 ('G07','game designer',"I'd restart the cipher at each visible row pair so the layout itself teaches the reset.",r'seam.start|row.pair.*reset|Seam','Marathon1 idea17; identical seam-reset collision test.',True,False,False,'Drop the exact seam-reset screen.'),
 ('G08','game designer',"I'd make the east and west sheets mirror both position and gaze, with the plausible wrong orientation as a false solution.",r'A82|overlay reflection|East/west sheets mirror','A82 fixed physical reflection and gaze swap already tested.',True,False,True,'Drop the exact mirrored-overlay screen.'),
 ('C01','classical cryptographer',"I'd exploit 83 being prime: take discrete logs of successive nonzero states and see whether multiplication hides a small alphabet.",r'discrete.log|primitive.root|multiplicative','Earlier multiplicative-autokey models do not test this literal numeric-state multiplicative walk.',False,True,False,'All40 primitive roots, EN27/FI30 steps, two frames/directions; exact supplied-text roundtrip and forbidden-step control.'),
 ('C02','classical cryptographer',"I'd invert the field coordinates first; differences of reciprocals might reveal the small plaintext steps.",r'reciprocal|inv\(0\)|nonlinear','Marathon1 idea07 permutes physical deck slots; this is reciprocal conjugation of observed numeric states.',False,True,False,'inv(0)=0 overF83, positive steps1..A, two frames/directions. Supplied-text inverse/forward control.'),
 ('C03','classical cryptographer',"I'd split the 82 nonzero field elements into two 41-member residue classes and look for a hidden binary channel.",r'quadratic.resid|safe.prime|Legendre','No exact Legendre-sign channel located; numerical Fourier tests are different.',False,True,False,'Absolute adjacent Legendre-sign correlation, body16,999 common-label controls; same-sign plant before target.'),
 ('C04','classical cryptographer',"I'd read 83 as the 82 directed edges of a 42-node path plus a reset symbol.",r'directed.edge|path.graph|edge.code','Existing fixed-directed-edges map and BREADTH_SCREEN three-adjacency certificate already exclude this; late overlap correction retained.',True,True,False,'Drop; one already-executed tiny redundant preflight is preserved with zero new coverage.'),
 ('C05','classical cryptographer',"I'd see whether the passage maps preserve a hidden circular order under affine coordinates.",r'affine.*contradict|coordinate.*exclu|out.faro','Conditional arbitrary-F83 affine-coordinate contradiction already includes this relaxation.',True,False,False,'Drop closed affine-coordinate recovery/exclusion work; no hidden coordinate fit.'),
 ('C06','classical cryptographer',"I'd first ask whether any one label could be SPACE often enough in every message, before assuming ordinary words.",r'fixed.SPACE|SPACE.*mask|word.length','Fixed transported SPACE-register proof is different; this only screens a literal single delimiter rate.',False,False,False,'Require one common delimiter at least floor(L/12) times in every c1/body16 record; source-like frequent-space positive and sparse negative.'),
 ('C07','classical cryptographer',"I'd test a two-sided state machine: every emission crosses between two disjoint faces, with 41 states on one face and42 on the other.",r'bipartite|two.colou|two.sided|parity','Permutation parity completions do not test bipartiteness of the observed transition graph.',False,True,False,'BFS two-colouring of c1/body16 transition graph; odd-cycle witness. Alternating83-label and triangle controls.'),
 ('C08','classical cryptographer',"I'd assume the letter moves commute and use the known passage commutators to break that model.",r'commut|abelian','October24 sigma audit already verifies the five supplied commutation failures.',True,False,False,'Drop the exact commutation-witness replay as new coverage.'),
 ('M01','card magician',"I'd count a letter's number around the pack, Josephus-style, and rebuild the whole order.",r'Josephus|6380','IDEAS63/88; all6380 complete count-out keys already fail.',True,False,False,'Drop the exact Josephus count-out menu.'),
 ('M02','card magician',"I'd reverse one half and interlace it perfectly; a Gilbreath construction would disguise the order.",r'Gilbreath|960 banks','October24 classic principles:960 new banks already tested.',True,False,False,'Drop the exact perfect Gilbreath conventions.'),
 ('M03','card magician',"I'd peel equal-sized packets, reverse the packet order, and keep each packet internally intact.",r'overhand|packet.order|block.revers|deal k to bottom','Prior top-k deal reverses one packet; prior k-pile gather deals round-robin. Neither is this whole-deck packet reversal.',False,False,False,'Packet size1+code%82; ordinal1/ASCII maps, two alphabets/decks, all83 slots/timings/c0 frames; physical scatter and inverse controls.'),
 ('M04','card magician',"I'd turn over the old top card, then let its face decide which way the next letter cuts the pack.",r'face.*depend|CATO|orientations','Prior CATO forgets faces because they never affect later actions; this rule depends on each card face.',False,False,False,'Old top face chooses ±letter cut; toggle that card; read new top. Four given text plants, two decks/maps/face starts/c0 frames.'),
 ('M05','card magician',"I'd riffle in little runs of k cards from each hand, not one card at a time.",r'chunk.riffle|variable.riffle|k.pile|riffle','Variable tail riffle holds a selected card; this interleaves k-card runs from fixed41/42 halves.',False,False,False,'Whole-deck k-run interleave, both odd splits; ordinal1/ASCII maps and full literal-bank controls.'),
 ('M06','card magician',"I'd use the two decimal digits of a letter's ASCII code as alternating overhand packet sizes.",r'overhand|decimal.*packet|spelling.deal','Spelling cuts and constant packet sizes differ from alternating decimal-digit packets.',False,False,False,'Nonzero decimal digits repeated until83 cards exhausted; reverse collected packet order. Independent packet/scatter and inverse controls.'),
 ('M07','card magician',"I'd extend my memorized Mnemonica stack to83 and use it as the starting book.",r'Mnemonica|32.*factory|memorized.deck','October23 Purho finite32-deck/key menu already completed.',True,True,False,'Drop the exact memorized-stack menu and red/black helper.'),
 ('M08','card magician',"I'd use a false shuffle that always protects a top stock; perhaps that protection is the false solution's tell.",r'fixed.*card|held.read|capacity|orbit','Related fixed-read proofs exist; this is the common protected-stock support bound, with no literal decoder rerun.',False,False,True,'Every action fixes position0: any other read slot has orbit≤82; top is constant. Tail-shuffle and full-rotation controls.'),
 ('P01','Finnish C++ programmer',"I'd just call next_permutation a character-number of times on a sorted vector of83 integers.",r'next_permutation|lexicographic.*permutation','No such permutation-enumerator support preflight located.',False,False,False,'Bound lexicographic tail support for the entire longest record and max Latin1 code214; tiny literal enumerator controls.'),
 ('P02','Finnish C++ programmer',"I'd type stable_partition with the parity of position AND character, turning the character bits into a deterministic shuffle.",r'stable.partition|radix|bit.plane|partition','Prior numeric pile gathers/Feistel banks differ from stable binary partition by ASCII bitmask.',False,False,False,'Gather positions with even popcount(i&code), then odd; ordinal1/ASCII maps, fixed literal banks; independent scatter and inverse plants.'),
 ('P03','Finnish C++ programmer',"I'd write an82-character C string and accidentally count its NUL with sizeof, giving83.",r'NUL|terminat|82.character|sizeof','PE metadata/font preflights did not inventory exact82-distinct-printable-byte NUL strings.',False,True,False,'Pinned October exe: maximal printable NUL strings of length82 with82 distinct bytes; exact82/83/NUL-boundary fixtures.'),
 ('P04','Finnish C++ programmer',"I'd use abs(last-step) to dodge negative C++ remainders and never notice the lost endpoint.",r'abs\(|absolute.*difference|negative.*remainder','No exact absolute-difference state-update bound located.',False,False,False,'For states0..82 and positive small steps1..34 enumerate all2822 state-step pairs against an independent abs oracle.'),
 ('P05','Finnish C++ programmer',"I'd store the state in a byte, add the character, then take percent83; the overflow would happen first.",r'overflow|uint8|signed.char|byte.*add','Prior ordinary modular differences do not implement wrap128/256 before reduction83.',False,False,False,'y=((x+Latin1(c))&mask)%83, mask127/255; two alphabets/frames and all83 common primers or observed c0; supplied plaintext controls.'),
 ('P06','Finnish C++ programmer',"I'd type XOR with the character and percent83, because it is a quick reversible-looking bit trick.",r'XOR|xor.*character|operator','Existing bitwise overlays/feedback differ from literal y=(x XOR Latin1(c))%83.',False,False,False,'Exact known-state inverse of one literal update; two alphabets/frames and83 primers/c0; full forward replay controls.'),
 ('P07','Finnish C++ programmer',"I'd shuffle with the standard RNG seeded at zero and see if the default build gives the right deck.",r'RNG.seeded|seed.*zero|2268','Completed frozen RNG menu includes zero and fixed standard streams.',True,False,False,'Drop completed RNG literal ranges; no rerun or seed-menu repair.'),
 ('P08','Finnish C++ programmer',"I'd reverse the entire vector and rotate by the character number; that is five lines of C++.",r'rotate.full.flip|full.flip|involutive','October15 rotate/full-flip source and literal work already covered this recipe.',True,False,False,'Drop existing rotate/full-flip recipe.'),
 ('H01','puzzle-hunt writer',"I'd make the apparent text a false solution: the distances between east/west disagreements spell the real instruction.",r'mismatch|disagree|equality.*run|edit.*gap','Earlier equality-mask constraints and overlays do not read disagreement gaps as A1Z26.',False,False,True,'All36 aligned pairs, body16, matching/mismatching event gaps and reversal; A1Z26 with invalid gaps retained; trie-matched null and planted gap text.'),
 ('H02','puzzle-hunt writer',"I'd read the minimum number of swaps needed by each passage map as letters, rather than solve the cipher again.",r'minimum.swap|swap.minima|27/27/28/21/25','Reuse October24 known minima, no independent structural coverage; A1Z26 extraction is new.',False,False,False,'Recompute five partial-map minimum-transposition counts; direct A1Z26 without wrap. Tiny permutation controls; missing/invalid numbers remain visible.'),
 ('H03','puzzle-hunt writer',"I'd make the numeric labels the false solution; the four east/west equality bits at each column are the actual nibbles.",r'nibble|four.*pair|equality.*bit|overlay','A18 subtracts numerical overlays; this reads four Boolean pair equalities in native order.',False,False,True,'Body16, native/reverse pair order, bit complement, two-column nibble pack phases/orders/directions; byte control and trie-matched null.'),
 ('H04','puzzle-hunt writer',"I'd hide letters in the waiting time before each new symbol first appears, a trail of discoveries instead of a substitution.",r'first.occurr|new.symbol|arrival|introduction','MTF/rank and recurrence statistics do not read first-arrival gaps as A1Z26.',False,False,False,'First-arrival gaps in two frames/directions; invalid gaps retained; controlled arrival-text construction and trie null.'),
 ('H05','puzzle-hunt writer',"I'd put an acrostic at the bookends of every physical row pair: subtract its first label from its last.",r'bookend|row.*first.*last|row.parity|A84','A84 sums raw orientation rows; this extracts numeric triangle-row bookend differences.',False,False,False,'26-trigram physical row-pair chunks, both bookend signs, space-first/last mod27, whole/correctly untouched body rows; label null and arithmetic plant.'),
 ('H06','puzzle-hunt writer',"I'd let the83 symbols be83 characters of a second message: seven message-membership bits give ASCII and the other two check parity.",r'membership|presence.*matrix|parity.shard','Marathon1 idea18 tests aligned additive/XOR erasure shards, not per-symbol presence across sheets.',False,True,False,'Body16 presence matrix,18 cyclic/reversed message-role orders;7 data bits, total/alternating parity;83-character code plant/corruption and independent-row-label null.'),
 ('H07','puzzle-hunt writer',"I'd append two checksum glyphs so a nonsense decoding can look like a convincing false solution.",r'two.*checksum|two.*trailer|checksum.wrapper','October23 nine-branch memory/checksum wrapper proves two-symbol completion and tests endings.',True,False,True,'Drop exact two-trailer completion/checksum mechanism.'),
 ('H08','puzzle-hunt writer',"I'd read the lengths of compressed shared-opening tree edges as A1Z26, in the native message order.",r'trie|branch.*length|prefix.tree','Existing trie sums and shared starts do not read compact edge lengths as letters.',False,False,False,'Post-marker and body16 compact prefix trees, preorder children by native first occurrence; all edges must be1..26. KEY edge-length plant.'),
]

def utc(): return dt.datetime.now(dt.timezone.utc)
def sha(b): return hashlib.sha256(b).hexdigest()
def guard():
    if utc() >= DEADLINE: raise TimeoutError('Owner hard deadline: research stops')
def write(name, obj, exclusive=True):
    p=OUT/name; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x' if exclusive else 'w',encoding='utf8',newline='\n') as f:
        json.dump(obj,f,ensure_ascii=True,indent=2); f.write('\n')
def pin(p):
    b=p.read_bytes(); return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':sha(b)}
def module(name):
    p=ROOT/'scripts'/name
    spec=importlib.util.spec_from_file_location('m2_'+p.stem,p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def eye():
    b=INPUT.read_bytes();assert sha(b)==INPUT_SHA
    m=json.loads(b)['messages'];return [m[n]['values'] for n in NAMES]
def begin(identifier):
    guard(); row=next(r for r in CATALOG if r[0]==identifier);assert not row[5]
    assert not (OUT/f'{identifier}_RESULT.json').exists()
    path=OUT/f'{identifier}_START.json'
    if path.exists(): start=dt.datetime.fromisoformat(json.loads(path.read_text())['started_utc'])
    else:
        start=utc();write(path.name,{'id':identifier,'started_utc':start.isoformat(),'hard_deadline_utc':DEADLINE.isoformat(),'cap_seconds':600})
    if (utc()-start).total_seconds()>600:raise TimeoutError('Idea wall cap exhausted')
    print(identifier,'START',utc().isoformat(),flush=True);return start
def finish(identifier,start,status,line,control,details=None):
    guard(); elapsed=(utc()-start).total_seconds();assert elapsed<=605
    result={'id':identifier,'finished_utc':utc().isoformat(),'elapsed_seconds':elapsed,'result':status,
            'numerical_line':line,'control':control,'details':details or {},'original_key_gate_credit':0}
    write(f'{identifier}_RESULT.json',result);print(identifier,status,line,flush=True)
    return result
def prepare():
    OUT.mkdir(parents=True,exist_ok=True);GEN.mkdir(exist_ok=True)
    ledger=(ROOT/'notes/IDEAS.md').read_text(encoding='utf8').splitlines()
    mapdata=json.loads((ROOT/'data/research-map.json').read_text(encoding='utf8'))
    rows=[]
    for ident,persona,idea,pattern,overlap,drop,why,false,test in CATALOG:
        guard()
        hits=[{'line':i+1,'text':s} for i,s in enumerate(ledger) if re.search(pattern,s,re.I)]
        map_hits=[{'id':n['id'],'title':n['title']} for n in mapdata['nodes'] if re.search(pattern,' '.join(str(n.get(k,'')) for k in ['title','rule','observed']),re.I)]
        rows.append({'id':ident,'checked_utc':utc().isoformat(),'persona':persona,'idea':idea,'pattern':pattern,
                     'overlap':overlap,'dropped_duplicate':drop,'why83':why,'false_solution':false,
                     'test':test,'ledger_hits':hits[:8],'ledger_hit_count':len(hits),'map_hits':map_hits[:6]})
    write('CATALOG.json',rows)
    baseline=[ROOT/'AGENTS.md',ROOT/'notes/IDEAS.md',ROOT/'notes/RAPID_FIRE_MARATHON_20261025.md',ROOT/'data/research-map.json',INPUT,
              ROOT/'notes/MAGICIAN_PROCEDURES_20261024.md',ROOT/'notes/ELMSLEY_AND_CLASSIC_PRINCIPLES_20261024.md',ROOT/'notes/ISOMORPH_SIGMA_DECK_MOVES_20261024.md']
    write('SCOPE.json',{'start_utc':START.isoformat(),'hard_deadline_utc':DEADLINE.isoformat(),'baseline_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'personas':5,'ideas':len(rows),'duplicates':sum(r['dropped_duplicate'] for r in rows),'why83_ideas':sum(r['why83'] for r in rows),'false_solution_ideas':sum(r['false_solution'] for r in rows),
        'one_agent_no_delegation':True,'seed':SEED,'baseline': [pin(p) for p in baseline],
        'owned_paths':['scripts/rapid_fire_marathon_2_20261025.py','results/rapid_fire_marathon_2_20261025/','notes/RAPID_FIRE_MARATHON_2_20261025.md','notes/IDEAS.md','AGENTS.md','README.md','research-map.html'],
        'allowlist':['data/derived/messages.json; all nine previously exposed, no holdout',
            'data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt',
            str(ARCHIVE.relative_to(ROOT))+'; Lua/XML/CSV/TXT members only',str(EXE.relative_to(ROOT))+'; static strings only',
            'results/isomorph_sigma_deck_moves_20261024/NETWORK.json',
            'notes/*.md, exact helper scripts and data/research-map.json for overlap/controls'],
        'forbidden':['private fixture or historical answers','broad recursive scratch/results/raw/truth access','unknown-key fitting/gate changes','game/saves/login/contact/external posts','outside-root writes','other-process alterations','power/event-log access or persistent settings changes'],
        'success':'Self-evident readable complete text or independently confirmed structural break. A numerical coincidence, bounded negative, source fact or model support is not success.',
        'statistics':'Whole declared menu within each screen; common-label or corrected prefix-trie nulls as specified. Exploratory p is multiplied by28 (the original conservative planned count, including one subsequently discarded duplicate); a lead requires fresh control before any SIGNAL.',
        'regenerate':'python -B scripts/rapid_fire_marathon_2_20261025.py --phase prepare|simple|numeric|banks|face|operators|extract|finalize (new authorized time window and empty output required)'})
    print('PREPARED',len(rows),'DUPLICATES',sum(r['dropped_duplicate'] for r in rows),flush=True)

def simple():
    t=begin('G02')
    def grid(v):
        edges=[(a,b) for a,b in zip(v,v[1:]) if a<81 and b<81]
        bad=[(a,b) for a,b in edges if max(min(abs(a//9-b//9),9-abs(a//9-b//9)),min(abs(a%9-b%9),9-abs(a%9-b%9)))>1]
        return len(edges),bad
    assert not grid([0,1,10,9,0,81,80,72])[1] and grid([0,40])[1]
    rows=[{'frame':f,'edges':sum(grid(v[f:])[0] for v in eye()),'bad':sum(len(grid(v[f:])[1]) for v in eye())} for f in [1,16]]
    finish('G02',t,'NOTHING',f"2 frames; violations {rows[0]['bad']}/{rows[0]['edges']} and {rows[1]['bad']}/{rows[1]['edges']};0 joint walks.",{'valid_and_corrupt_grid':True},rows)
    t=begin('G03')
    assert all(41 in p for p in zip([41,0,41,82,41],[0,41,82,41,7]))
    rows=[{'hub':h,'frame':f,'bad':sum(h not in (a,b) for v in eye() for a,b in zip(v[f:],v[f+1:]))} for h,f in itertools.product([41,82],[1,16])]
    assert all(r['bad'] for r in rows)
    finish('G03',t,'NOTHING',f"4 hub/frame grammars; minimum {min(r['bad'] for r in rows)} edges bypass the hub;0 joint star routes.",{'star_positive_leaf_negative':True},rows)
    t=begin('G05')
    rx=re.compile(r'decoy|false[ _-]*solution|wrong[ _-]*answer|red[ _-]*herring|not[ _-]*(?:the[ _-]*)?solution|congratulat',re.I)
    assert rx.search('wrong_answer') and rx.search('congratulations') and not rx.search('if value == false then')
    from historical_wak_source import read_index
    b=ARCHIVE.read_bytes();assert sha(b)==ARCHIVE_SHA
    _,index=read_index(io.BytesIO(b),len(b),12144);members=0;hits=[]
    for n,e in index.items():
        if Path(n).suffix not in {'.lua','.xml','.csv','.txt'}:continue
        members+=1;raw=b[e['offset']:e['offset']+e['bytes']];text=raw.decode('utf8','replace');lines=text.splitlines()
        for i,line in enumerate(lines):
            if rx.search(line):hits.append({'member':n,'line':i+1,'member_sha256':sha(raw),'context':'\n'.join(lines[max(0,i-2):i+3])})
    write('G05_SOURCE_CONTEXTS.json',hits)
    finish('G05',t,'UNCLEAR',f"{members} text members;{len(hits)} semantic-tag hit lines in{len(set(r['member'] for r in hits))} members;private/offline authoring unobserved.",{'semantic_positive_boolean_negative':True},{'hit_receipt':'G05_SOURCE_CONTEXTS.json','source_hash':ARCHIVE_SHA})
    t=begin('G06');checks=0
    for n in range(3,9):
        for size in range(1,min(4,n)+1):
            for book in itertools.combinations(range(n),size):
                outputs={((c+1)%n if c==x else c) for c in book for x in range(n)}
                assert outputs<=set(book)|{(c+1)%n for c in book} and len(outputs)<=2*size;checks+=1
    book=list(range(0,54,2));x=82;output=[]
    for c in book:
        for _ in range(2):x=(c+1)%83 if c==x else c;output.append(x)
    assert len(set(output))==54
    finish('G06',t,'NOTHING',f"{checks} exhaustive tiny books;2A≤68 forA≤34<83 labels;27-character tight control reaches54.",{'tiny_exhaustive':checks,'tight_support54':True},{'proof':'Every emitted label is in B union (B+1), regardless of primer or text; ≤2|B|.'})
    t=begin('C06');rows=[]
    def delimiters(vectors):return [s for s in range(83) if all(v.count(s)>=len(v)//12 for v in vectors)]
    assert 26 in delimiters([[26 if i%5==0 else i%26 for i in range(120)] for _ in range(9)])
    assert not delimiters([[i%83 for i in range(120)] for _ in range(9)])
    for f in [1,16]:
        vectors=[v[f:] for v in eye()];candidates=delimiters(vectors)
        rows.append({'frame':f,'candidates':candidates,'lengths':[len(v) for v in vectors],
                     'best_total_frequency':max(sum(v.count(s) for v in vectors) for s in range(83))})
    count=sum(len(r['candidates']) for r in rows)
    finish('C06',t,'UNCLEAR' if count else 'NOTHING',f"2 frames;{count} delimiter/frame candidates meet ≥floor(L/12) in every record;max pooled counts {[r['best_total_frequency'] for r in rows]}.",{'frequent_space_positive_sparse_negative':True},{'rows':rows,'limit':'This declared rate is not a universal property of prose. Multiple homophones/omitted spaces remain open.'})
    t=begin('C07')
    def bipartite(vectors):
        g=collections.defaultdict(set)
        for v in vectors:
            for a,b in zip(v,v[1:]):g[a].add(b);g[b].add(a)
        color={};parent={}
        for s in g:
            if s in color:continue
            color[s]=0;parent[s]=None;q=collections.deque([s])
            while q:
                a=q.popleft()
                for b in sorted(g[a]):
                    if b not in color:color[b]=1-color[a];parent[b]=a;q.append(b)
                    elif color[b]==color[a]:
                        pa=[];x=a
                        while x is not None:pa.append(x);x=parent[x]
                        pb=[];x=b
                        while x not in pa:pb.append(x);x=parent[x]
                        cycle=pa[:pa.index(x)+1]+list(reversed(pb))+[a]
                        assert (len(cycle)-1)%2==1 and all(y in g[x] for x,y in zip(cycle,cycle[1:]));return False,cycle
        return True,[]
    assert bipartite([[0,42,1,43,2,44]])[0] and not bipartite([[0,1,2,0]])[0]
    rows=[{'frame':f,'bipartite':bipartite([v[f:] for v in eye()])[0],'odd_cycle':bipartite([v[f:] for v in eye()])[1]} for f in [1,16]]
    finish('C07',t,'NOTHING',f"2 frames;0 bipartite graphs;odd-cycle lengths {[len(r['odd_cycle'])-1 for r in rows]}.",{'alternating_positive_triangle_negative':True},rows)
    t=begin('M08');rng=random.Random(SEED);banks=[]
    for _ in range(30):
        p=list(range(1,83));rng.shuffle(p);banks.append([0]+p)
    def orbit(bank,r):
        reached={r};pending=[r]
        while pending:
            x=pending.pop()
            for p in bank:
                if p[x] not in reached:reached.add(p[x]);pending.append(p[x])
        return reached
    sizes=[len(orbit(banks,r)) for r in range(83)]
    assert sizes[0]==1 and max(sizes)<=82 and len(orbit([list(range(1,83))+[0]],0))==83
    finish('M08',t,'NOTHING',f"30 protected-stock actions/83 slots;orbit sizes1 or≤82;full-rotation positive reaches83;0 full-support protected-stock reads.",{'tail_shuffle_and_full_rotation':True},{'proof':'Fixing a common physical position also fixes its label, which every other read orbit omits, for any starting deck.'})
    t=begin('P01');max_events=max(len(v)-1 for v in eye());steps=max_events*214;m=1
    while math.factorial(m)<=steps:m+=1
    def advance(p):
        p=p[:];i=len(p)-2
        while i>=0 and p[i]>=p[i+1]:i-=1
        if i<0:return p[::-1]
        j=len(p)-1
        while p[j]<=p[i]:j-=1
        p[i],p[j]=p[j],p[i];p[i+1:]=reversed(p[i+1:]);return p
    p=list(range(7))
    for k in range(math.factorial(4)):
        assert tuple(p)==next(itertools.islice(itertools.permutations(range(7)),k,k+1))
        assert p[:3]==[0,1,2];p=advance(p)
    assert p[:2]==[0,1] and p[2]!=2
    assert m+1<83
    finish('P01',t,'NOTHING',f"{max_events} maximum events×214={steps} advances;tail size≤{m},or≤{m+1} with descending reset;0 full83-support fixed reads.",{'24_tiny_lexicographic_advances':True},{'proof':'Before m! advances from sorted order only the last m positions vary. Descending resets on first next_permutation, adding at most one old label. This covers ascending/descending starts, not arbitrary initial vectors.'})
    t=begin('P03')
    def strings(b):
        return [(m.start(),m.group()[:-1]) for m in re.finditer(rb'(?<![\x20-\x7e])[\x20-\x7e]{82}\x00',b) if len(set(m.group()[:-1]))==82]
    good=bytes(range(33,115));assert len(strings(good+b'\0'))==1
    assert not strings(good+b'Z\0') and not strings(good+b'\1')
    b=EXE.read_bytes();assert sha(b)==EXE_SHA;hits=strings(b)
    finish('P03',t,'UNCLEAR',f"1 pinned executable/{len(b)} bytes;{len(hits)} exact82-distinct-printable-byte NUL alphabets;offline source unobserved.",{'exact82_positive_83_and_missing_NUL_negative':True},{'hits':[{'offset':a,'alphabet':s.decode('ascii')} for a,s in hits],'exe_hash':EXE_SHA})
    t=begin('P04');outputs=[]
    for x,k in itertools.product(range(83),range(1,35)):
        y=abs(x-k);assert y==(x-k if x>=k else k-x);outputs.append(y)
    assert max(outputs)==81 and 82 not in outputs
    occurrences=sum(v[1:].count(82) for v in eye())
    finish('P04',t,'NOTHING',f"{len(outputs)} state/step pairs produce0..81;label82 appears{occurrences} times in c1 records;0 valid encoders under steps1..34.",{'exhaustive_independent_absolute_value':True},{'scope':'Actual numeric state=wire label, prior state0..82, positive small step1..34; signed/other coordinate books are not covered.'})

def numeric():
    t=begin('C01');roots=[g for g in range(1,83) if len({pow(g,k,83) for k in range(82)})==82];assert len(roots)==40
    tables={g:{pow(g,k,83):k for k in range(82)} for g in roots}
    text='THE KEY IS HIDDEN';g=roots[0];x=1;wire=[x]
    for c in text:x=x*pow(g,ALPHABETS[0].index(c)+1,83)%83;wire.append(x)
    decoded=''.join(ALPHABETS[0][tables[g][b*pow(a,81,83)%83]-1] for a,b in zip(wire,wire[1:]))
    assert decoded==text
    assert tables[g][pow(g,50,83)]==50
    rows=[]
    for g,alphabet,f,reverse in itertools.product(roots,ALPHABETS,[1,16],[False,True]):
        v=eye()[0][f:];v=v[::-1] if reverse else v
        steps=[tables[g][b*pow(a,81,83)%83] if a and b else None for a,b in zip(v,v[1:])]
        bad=[i for i,k in enumerate(steps) if k is not None and not 1<=k<=len(alphabet)]
        rows.append({'g':g,'A':len(alphabet),'frame':f,'reverse':reverse,'bad':len(bad),'first_bad':bad[0] if bad else None,'reset_adjacent_pairs':steps.count(None),'distinct_steps':len(set(steps)-{None})})
    complete=sum(r['bad']==0 for r in rows)
    finish('C01',t,'UNCLEAR' if complete else 'NOTHING',f"{len(rows)} E1 derivative settings/40 primitive roots;{complete} complete;max prefix{max(r['first_bad'] or 0 for r in rows)};step support{min(r['distinct_steps'] for r in rows)}..{max(r['distinct_steps'] for r in rows)}.",{'exact_text_roundtrip':decoded,'forbidden_step50_rejected':True},{'rows':rows,'limit':'Zero denotes a reset; adjacent zero pairs are unscored, not deleted to join text. This is a necessary derivative screen, not recovery of initial state or zero events.'})
    t=begin('C02')
    def inv(x):return pow(x,81,83) if x else 0
    assert all(inv(inv(x))==x for x in range(83))
    x=0;wire=[x]
    for c in text:x=inv((inv(x)+ALPHABETS[0].index(c)+1)%83);wire.append(x)
    assert ''.join(ALPHABETS[0][(inv(b)-inv(a))%83-1] for a,b in zip(wire,wire[1:]))==text
    rows=[]
    for alphabet,f,reverse in itertools.product(ALPHABETS,[1,16],[False,True]):
        v=eye()[0][f:];v=v[::-1] if reverse else v;steps=[(inv(b)-inv(a))%83 for a,b in zip(v,v[1:])]
        bad=[i for i,k in enumerate(steps) if not 1<=k<=len(alphabet)]
        rows.append({'A':len(alphabet),'frame':f,'reverse':reverse,'bad':len(bad),'first_bad':bad[0] if bad else None,'distinct_steps':len(set(steps))})
    complete=sum(r['bad']==0 for r in rows)
    finish('C02',t,'UNCLEAR' if complete else 'NOTHING',f"{len(rows)} E1 reciprocal derivative settings;{complete} complete;distinct steps{min(r['distinct_steps'] for r in rows)}..{max(r['distinct_steps'] for r in rows)}.",{'involution_checks':83,'supplied_text_roundtrip':True},rows)
    t=begin('C03');sign=[0]+[1 if pow(v,41,83)==1 else -1 for v in range(1,83)]
    assert sign.count(1)==sign.count(-1)==41
    edges=collections.Counter((a,b) for v in eye() for a,b in zip(v[16:],v[17:]))
    def stat(order):
        num=sum(n*sign[order[a]]*sign[order[b]] for (a,b),n in edges.items())
        den=sum(n for (a,b),n in edges.items() if sign[order[a]] and sign[order[b]])
        return abs(num/den)
    residues=[x for x in range(1,83) if sign[x]==1]
    plant=[residues[i%2] for i in range(100)]
    assert sum(sign[a]*sign[b] for a,b in zip(plant,plant[1:]))/99==1
    observed=stat(list(range(83)));rng=random.Random(SEED+3);null=[]
    for _ in range(999):
        p=list(range(83));rng.shuffle(p);null.append(stat(p))
    p=(1+sum(x>=observed-1e-12 for x in null))/1000
    status='UNCLEAR' if p<=.01 else 'NOTHING'
    finish('C03',t,status,f"1 Legendre-sign statistic={observed:.6f};999 common-label controls,p={p:.4f},28-screen bound={min(1,28*p):.4f}.",{'41_positive_41_negative':True,'no_double_same_sign_plant':1.0},{'null_mean':sum(null)/len(null),'p':p,'p_28':min(1,28*p),'null_sha256':sha(json.dumps(null).encode()),'limit':'Label-dependent binary screen; no alphabet or key recovered.'})
    # C04 is a documented late duplicate; its old receipt is preserved but this
    # final reproduction source omits that redundant computation entirely.

def make_bank(identifier,codes,variant=0):
    bank=[]
    for code in codes:
        k=1+code%82
        if identifier=='M03':
            blocks=[list(range(i,min(83,i+k))) for i in range(0,83,k)];p=sum(blocks[::-1],[])
        elif identifier=='M05':
            split=41+variant;top=list(range(split));bottom=list(range(split,83));p=[]
            for i in range(0,max(len(top),len(bottom)),k):p+=top[i:i+k]+bottom[i:i+k]
        elif identifier=='M06':
            digits=[int(x) for x in str(code) if x!='0'] or [1];blocks=[];i=j=0
            while i<83:
                size=digits[j%len(digits)];blocks.append(list(range(i,min(83,i+size))));i+=size;j+=1
            p=sum(blocks[::-1],[])
        elif identifier=='P02':
            p=[i for parity in [0,1] for i in range(83) if (i&code).bit_count()%2==parity]
        else:raise ValueError(identifier)
        assert sorted(p)==list(range(83));bank.append(p)
    return bank

def banks():
    h=module('rapid_fire_marathon_20261025.py');all_hashes={}
    # Prior bank receipts contain hashes only; do not rerun any historical model.
    for ident in ['03','04','05','06','07','08']:
        prior=json.loads((ROOT/f'results/rapid_fire_marathon_20261025/{ident}_RESULT.json').read_text())
        for digest in prior['details']['bank_hashes']:all_hashes[digest]='marathon1_'+ident
    for identifier in ['M03','M05','M06','P02']:
        if (OUT/f'{identifier}_RESULT.json').exists():continue
        t=begin(identifier);controls=[];rows=[];skips=[];hashes=[];caps=0;survivors=[]
        for alphabet,kind in itertools.product(ALPHABETS,['ordinal1','ASCII']):
            codes=[i+1 if kind=='ordinal1' else ord(c) for i,c in enumerate(alphabet)]
            for variant in range(2 if identifier=='M05' else 1):
                if (utc()-t).total_seconds()>540:raise TimeoutError('Bank preparation cap')
                bank=make_bank(identifier,codes,variant);digest=sha(bytes(x for p in bank for x in p))
                if digest in all_hashes:
                    skips.append({'hash':digest,'previous':all_hashes[digest]});continue
                all_hashes[digest]=identifier;hashes.append(digest);controls.append(h.bank_controls(bank))
                wire=eye()[0][1:];marker=eye()[0][0]
                for descending,slot,before,frame in itertools.product([False,True],range(83),[False,True],['metadata','c0cut']):
                    guard()
                    if (utc()-t).total_seconds()>570:raise TimeoutError('Bank screen cap')
                    deck=list(range(83))[::-1] if descending else list(range(83))
                    if frame=='c0cut':deck=deck[marker:]+deck[:marker]
                    length,capped,path,nstates=h.decode_actions(wire,bank,deck,slot,before,cap=256)
                    caps+=capped
                    assert h.encode_actions(path,bank,deck,slot,False)==wire[int(before):int(before)+length]
                    row={'A':len(alphabet),'codes':kind,'variant':variant,'descending':descending,'slot':slot,'before':before,'frame':frame,
                         'length':length,'cap':capped,'states':nstates,'text':''.join(alphabet[a] for a in path)}
                    rows.append(row)
                    if not capped and length==len(wire)-int(before):survivors.append(row)
        ranked=sorted(rows,key=lambda r:(-r['length'],r['text']))[:10]
        raw=json.dumps(rows,separators=(',',':')).encode();p=GEN/f'{identifier}_trials.json';p.write_bytes(raw)
        finish(identifier,t,'UNCLEAR' if caps or survivors else 'NOTHING',f"{len(hashes)} new literal banks/{len(rows)} E1 settings;complete={len(survivors)},caps={caps};longest{max(r['length'] for r in rows)}.",
               {'bank_controls':controls,'all_prefixes_reencrypted':True},{'top_prefixes':ranked,'bank_hashes':hashes,'exact_bank_skips':skips,'survivors':survivors,'generated_trials':pin(p),'E1_necessary_only':True})

def face():
    t=begin('M04');rng=random.Random(SEED)
    def update(deck,faces,k):
        old=deck[0];direction=-1 if faces[old] else 1
        nf=faces[:];nf[old]^=1;j=direction*k%83
        nd=deck[j:]+deck[:j];return nd,nf,nd[0]
    def physical(deck,faces,k):
        old=deck[0];r=k if not faces[old] else -k
        d=collections.deque(deck);d.rotate(-r);f=faces[:];f[old]=1-f[old];return list(d),f,d[0]
    checks=0
    for _ in range(4):
        d=list(range(83));rng.shuffle(d);f=[rng.randrange(2) for _ in d]
        for _ in range(100):
            k=rng.randrange(1,83);a=update(d,f,k);b=physical(d,f,k);assert a==b;d,f,_=a;checks+=1
    rows=[];caps=0
    for alphabet,kind,descending,initial_face,frame in itertools.product(ALPHABETS,['ordinal1','ASCII'],[False,True],[0,1],['metadata','c0cut']):
        codes=[i+1 if kind=='ordinal1' else 1+ord(c)%82 for i,c in enumerate(alphabet)]
        deck=list(range(83))[::-1] if descending else list(range(83));faces=[initial_face]*83
        if frame=='c0cut':j=eye()[0][0];deck=deck[j:]+deck[:j]
        states={(tuple(deck),tuple(faces)):()};best=();cap=False
        for observed in eye()[0][1:]:
            nxt={}
            for (d,f),path in states.items():
                for a,k in enumerate(codes):
                    nd,nf,c=update(list(d),list(f),k)
                    if c==observed:
                        key=(tuple(nd),tuple(nf));new=path+(a,)
                        if key not in nxt or new<nxt[key]:nxt[key]=new
            if not nxt:break
            if len(nxt)>256:cap=True;caps+=1;break
            states=nxt;best=min(nxt.values())
        d=deck;f=faces;replay=[]
        for a in best:d,f,c=physical(d,f,codes[a]);replay.append(c)
        assert replay==eye()[0][1:1+len(best)]
        rows.append({'A':len(alphabet),'codes':kind,'descending':descending,'face':initial_face,'frame':frame,'length':len(best),'cap':cap,'text':''.join(alphabet[a] for a in best)})
    complete=sum(r['length']==len(eye()[0])-1 and not r['cap'] for r in rows)
    finish('M04',t,'UNCLEAR' if caps or complete else 'NOTHING',f"{len(rows)} face-dependent E1 settings;{complete} complete;{caps} caps;longest{max(r['length'] for r in rows)}.",{'400_independent_deque_events':checks,'all_prefixes_physically_replayed':True},{'rows':rows,'scope':'Uniform initial face states only; each card retains its own face during updates.'})

def operators():
    for identifier in ['P05','P06']:
        t=begin(identifier);rows=[];control_events=0
        for alphabet,mask in itertools.product(ALPHABETS,[127,255] if identifier=='P05' else [None]):
            codes=[ord(c) for c in alphabet]
            def step(x,k):return ((x+k)&mask)%83 if mask is not None else (x^k)%83
            text='THE KEY IS HIDDEN';x=7;wire=[]
            for c in text:x=step(x,ord(c));wire.append(x)
            x=7
            for c,observed in zip(text,wire):
                matching=[a for a,k in enumerate(codes) if step(x,k)==observed];assert alphabet.index(c) in matching;x=observed;control_events+=1
            for frame,primer in itertools.product([1,16],list(range(83))+['c0']):
                lengths=[];texts=[]
                for v in eye():
                    x=v[0] if primer=='c0' else primer;display=[]
                    for observed in v[frame:]:
                        matching=[a for a,k in enumerate(codes) if step(x,k)==observed]
                        if not matching:break
                        display.append(''.join(alphabet[a] for a in matching));x=observed
                    lengths.append(len(display));texts.append(display)
                complete=all(l==len(v)-frame for l,v in zip(lengths,eye()))
                rows.append({'A':len(alphabet),'mask':mask,'frame':frame,'primer':primer,'lengths':lengths,'complete_joint':complete,'E1_prefix':texts[0]})
        complete=sum(r['complete_joint'] for r in rows);top=sorted(rows,key=lambda r:(-min(r['lengths']),-sum(r['lengths'])))[:8]
        finish(identifier,t,'UNCLEAR' if complete else 'NOTHING',f"{len(rows)} complete scalar settings/{len(rows)*9} record-prefix trials;{complete} joint survivors;longest E1 prefix{max(r['lengths'][0] for r in rows)}.",{'supplied_text_membership_events':control_events,'wire_known_state_inverse':True},{'top':top,'complete_joint':[r for r in rows if r['complete_joint']],'literal_operators_no_unknown_bank':True})

def models():
    h=module('tier1_themes.py');return [h.model(ROOT/'data/reference_texts'/n) for n in ['kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt']]
def textscore(texts,mods):
    pairs=[(a,b) for s in texts for a,b in zip(s,s[1:])]
    if not pairs:return -100.0
    return max(sum(scores.get((a,b),floor) for a,b in pairs)/len(pairs) for scores,floor in mods)
def a1z(gaps):return [chr(64+k) if 1<=k<=26 else None for k in gaps]
def display(s):return ''.join(c if c is not None else '?' for c in s)
def gap_candidates(vectors):
    out=[]
    for a,b in itertools.combinations(range(len(vectors)),2):
        for equal,rev in itertools.product([False,True],[False,True]):
            events=[i for i,(x,y) in enumerate(zip(vectors[a][16:],vectors[b][16:])) if (x==y)==equal]
            gaps=[y-x for x,y in zip(events,events[1:])];s=a1z(gaps[::-1] if rev else gaps)
            if len(s)>=8:out.append(({'pair':[NAMES[a],NAMES[b]],'equal':equal,'reverse':rev},[s]))
    return out
def arrival_candidates(vectors):
    out=[]
    for frame,rev in itertools.product([1,16],[False,True]):
        texts=[]
        for v in vectors:
            v=v[frame:][::-1] if rev else v[frame:];seen=set();events=[]
            for i,x in enumerate(v):
                if x not in seen:events.append(i);seen.add(x)
            texts.append(a1z([y-x for x,y in zip(events,events[1:])]))
        out.append(({'frame':frame,'reverse':rev},texts))
    return out
def nibble_candidates(vectors):
    out=[];n=min(min(len(vectors[2*j]),len(vectors[2*j+1])) for j in range(4))-16
    bits=[[int(vectors[2*j][i+16]==vectors[2*j+1][i+16]) for j in range(4)] for i in range(n)]
    for reverse_pairs,complement,phase,swap,rev in itertools.product([False,True],[0,1],[0,1],[False,True],[False,True]):
        ns=[sum((b^complement)<<k for k,b in enumerate(bs[::-1] if reverse_pairs else bs)) for bs in bits]
        values=[(ns[i+1]*16+ns[i] if swap else ns[i]*16+ns[i+1]) for i in range(phase,len(ns)-1,2)]
        if rev:values.reverse()
        s=[chr(x).upper() if 32<=x<=126 else None for x in values]
        out.append(({'reverse_pairs':reverse_pairs,'complement':complement,'phase':phase,'swap_nibbles':swap,'reverse_bytes':rev},[s]))
    return out
def bookend_candidates(vectors):
    out=[]
    for body,sign,spacefirst in itertools.product([False,True],[-1,1],[False,True]):
        alphabet=' ABCDEFGHIJKLMNOPQRSTUVWXYZ' if spacefirst else ALPHABETS[0];texts=[]
        for v in vectors:
            # Physical row-pair boundary every26 trigrams. Body mode omits the
            # entire first physical pair touched by the fixed0..15 header.
            chunks=[v[i:i+26] for i in range(26 if body else 0,len(v),26)]
            texts.append([alphabet[sign*(chunk[-1]-chunk[0])%27] for chunk in chunks])
        out.append(({'body_rows_only':body,'sign':sign,'space_first':spacefirst},texts))
    return out
def language_screen(identifier,candidate_func,null_kind,control):
    t=begin(identifier);assert control();mods=models();vectors=eye()
    candidates=candidate_func(vectors)
    def best(v):
        cc=candidate_func(v)
        if not cc:return -100.,None,[]
        return max(((textscore(ss,mods),meta,ss) for meta,ss in cc),key=lambda r:r[0])
    observed,meta,texts=best(vectors);rng=random.Random(SEED+int(identifier[1:]));null=[]
    if null_kind=='trie':
        h=module('tier1_tablet_acrostics.py');trie=h.build_trie(vectors)
    for _ in range(199):
        guard()
        if null_kind=='trie':v,_=h.random_messages(trie,rng)
        else:
            p=list(range(83));rng.shuffle(p);v=[[p[x] for x in s] for s in vectors]
        null.append(best(v)[0])
    p=(1+sum(x>=observed-1e-12 for x in null))/200
    status='UNCLEAR' if p<=.01 else 'NOTHING'
    finish(identifier,t,status,f"{len(candidates)} declared readings/2 bigram models;score{observed:.6f};199 {null_kind} controls,p={p:.3f},28-screen bound={min(1,28*p):.3f}.",
           {'positive_and_negative_extraction_fixture':True,'null':null_kind,'header16_and_exact_prefix_tree_preserved':null_kind=='trie'},
           {'winning_rule':meta,'readout':[display(s) for s in texts],'unknowns':sum(c is None for s in texts for c in s),'scored_characters':sum(len(s) for s in texts),'p':p,'p_28':min(1,28*p),'null_mean':sum(null)/len(null),'null_sha256':sha(json.dumps(null).encode()),'limit':'Bigram screen can favour repetitive nonsense; no complete encoder or plaintext is inferred. Null changes nonprefix counts/repeats when trie-based.'})

def extract():
    def gapcontrol():
        text='THEKEYISHIDDEN';events=[0]
        for c in text:events.append(events[-1]+ord(c)-64)
        assert display(a1z([b-a for a,b in zip(events,events[1:])]))==text
        assert a1z([0,27])==[None,None];return True
    language_screen('H01',gap_candidates,'trie',gapcontrol)
    t=begin('H02');raw=json.loads((ROOT/'results/isomorph_sigma_deck_moves_20261024/NETWORK.json').read_text())
    # Exact published map intervals; reconstruct arrows directly from known data.
    spans=[('A',6,68,7,71,34),('B',7,34,8,33,33),('C',7,68,8,66,33),('D',1,29,2,34,28),('E',6,68,8,69,30)]
    def minima(mapping):
        cycles=0;done=set()
        for a in mapping:
            if a in done:continue
            path=[];x=a
            while x in mapping and x not in done and x not in path:path.append(x);x=mapping[x]
            if x in path:cycles+=1
            done.update(path)
        return len(mapping)-cycles
    assert minima({0:1,1:0})==1 and minima({0:1,1:2})==2 and minima({0:0})==0
    rows=[];vectors=eye()
    for name,a,ai,b,bi,length in spans:
        mapping=dict(zip(vectors[a][ai:ai+length],vectors[b][bi:bi+length]));assert len(set(mapping.values()))==len(mapping)
        value=minima(mapping);rows.append({'map':name,'arrows':len(mapping),'minimum_swaps':value,'A1Z26':display(a1z([value]))})
    finish('H02',t,'NOTHING',f"5 inherited maps;swap minima{[r['minimum_swaps'] for r in rows]};{sum(r['minimum_swaps']>26 for r in rows)} invalid A1Z26 slots;0 new structural coverage.",{'2cycle_path_fixedpoint_controls':True},{'rows':rows,'readout':''.join(r['A1Z26'] for r in rows),'historical_network_pin':pin(ROOT/'results/isomorph_sigma_deck_moves_20261024/NETWORK.json')})
    def nibblecontrol():
        text='FOLLOWTHEEYES';ns=[z for c in text for z in [ord(c)//16,ord(c)%16]]
        assert ''.join(chr(16*a+b) for a,b in zip(ns[::2],ns[1::2]))==text
        # Equality bits reconstruct each original nibble independently.
        assert all(sum(((n>>k)&1)<<k for k in range(4))==n for n in range(16));return True
    language_screen('H03',nibble_candidates,'trie',nibblecontrol)
    def arrivalcontrol():
        text='HELLO';v=[0,1];new=2
        for c in text:
            gap=ord(c)-64
            for _ in range(gap-1):v.append(1 if v[-1]==0 else 0)
            v.append(new);new+=1
        seen=set();events=[]
        for i,x in enumerate(v):
            if x not in seen:seen.add(x);events.append(i)
        assert display(a1z([b-a for a,b in zip(events[1:],events[2:])]))==text
        return True
    language_screen('H04',arrival_candidates,'trie',arrivalcontrol)
    def bookcontrol():
        text='KEY';chunks=[[0]+[1]*24+[ALPHABETS[0].index(c)] for c in text]
        assert ''.join(ALPHABETS[0][(c[-1]-c[0])%27] for c in chunks)==text;return True
    language_screen('H05',bookend_candidates,'label',bookcontrol)
    membership()
    t=begin('H08')
    def edge_lengths(vectors):
        root={}
        for v in vectors:
            p=root
            for x in v:p=p.setdefault(x,{})
            p[None]={}
        lengths=[]
        def walk(node):
            for c,child in node.items():
                if c is None:continue
                length=1
                while len(child)==1 and None not in child:child=next(iter(child.values()));length+=1
                lengths.append(length);walk(child)
        walk(root);return lengths
    plant=[[j]+[10*j+i for i in range(n-1)] for j,n in enumerate([11,5,25],1)]
    assert display(a1z(edge_lengths(plant)))=='KEY'
    rows=[]
    for frame in [1,16]:
        lengths=edge_lengths([v[frame:] for v in eye()]);rows.append({'frame':frame,'lengths':lengths,'readout':display(a1z(lengths)),'invalid':sum(not 1<=n<=26 for n in lengths)})
    finish('H08',t,'NOTHING',f"2 compact prefix trees;{[len(r['lengths']) for r in rows]} edges;invalid A1Z26 edges{[r['invalid'] for r in rows]};0 complete extracts.",{'KEY_edge_length_plant':True},rows)

def membership():
    t=begin('H06')
    def code_rows(text):
        rows=[set() for _ in range(9)]
        for j,c in enumerate(text):
            bits=[(ord(c)>>i)&1 for i in range(7)];bits+=[sum(bits)%2,sum(bits[::2])%2]
            for i,b in enumerate(bits):
                if b:rows[i].add(j)
        return rows
    def analyze(sets,order):
        text=[];valid=0
        for v in range(83):
            b=[int(v in sets[i]) for i in order];value=sum(b[i]<<i for i in range(7))
            okay=b[7]==sum(b[:7])%2 and b[8]==sum(b[:7:2])%2 and 32<=value<=126
            valid+=okay;text.append(chr(value) if 32<=value<=126 else '?')
        return valid,''.join(text)
    plant=('FOLLOW THE EYES TO THE NEXT CLUE '*4)[:83];assert len(plant)==83
    sets=code_rows(plant);assert analyze(sets,list(range(9)))==(83,plant)
    sets[7].symmetric_difference_update({0});assert analyze(sets,list(range(9)))[0]==82
    sets=[set(v[16:]) for v in eye()]
    orders=[[(start+sign*j)%9 for j in range(9)] for start,sign in itertools.product(range(9),[-1,1])]
    def best(sets):return max(((*analyze(sets,order),order) for order in orders),key=lambda x:x[0])
    observed,text,order=best(sets);rng=random.Random(SEED+6);null=[]
    for _ in range(999):
        sample=[]
        for row in sets:
            p=list(range(83));rng.shuffle(p);sample.append({p[x] for x in row})
        null.append(best(sample)[0])
    p=(1+sum(x>=observed for x in null))/1000
    finish('H06',t,'UNCLEAR' if p<=.01 or observed==83 else 'NOTHING',f"18 role orders;best{observed}/83 parity-valid printable columns;999 independent-row controls,p={p:.3f},28-screen bound={min(1,28*p):.3f}.",{'83_character_ASCII_parity_plant':True,'single_bit_corruption_detected':True},{'winning_order':[NAMES[i] for i in order],'readout':text,'p':p,'p_28':min(1,28*p),'null_mean':sum(null)/len(null),'null_histogram':dict(collections.Counter(null)),'limit':'Independent-row null preserves each support size but not cross-sheet overlap/prefixes. A nominal excess is not an Eye cipher proof.'})

def recheck():
    """One bounded fresh-control diagnosis of the nominal H03 lead.

    The original p/outputs remain intact. The conditional control is explicitly
    retrospective and cannot supply a new significance claim.
    """
    guard();original=json.loads((OUT/'H03_START.json').read_text())
    start=dt.datetime.fromisoformat(original['started_utc'])
    assert (utc()-start).total_seconds()<570
    write('H03_RECHECK_SCOPE.json',{'checked_utc':utc().isoformat(),'original_idea_start':original['started_utc'],
          'reason':'Nominal p=.005 at199-null resolution, adjusted .14; winning output has29 invalid bytes/41 and repeated W. Diagnose before reporting.',
          'fresh_trie_nulls':999,'fresh_seed':SEED+3303,'conditional_control':'Keep equality flags at original indices16..49 fixed; independently shuffle each pair Boolean tail at indices>=50, preserving its exact late equality count. Full unchanged32-reading menu.',
          'conditional_status':'Retrospective explanatory diagnostic only; original p remains authoritative and multiplicity is not reset.'})
    def flags_to_vectors(flags):
        vectors=[list(range(16)) for _ in range(9)]
        for t,bs in enumerate(flags):
            for j,b in enumerate(bs):
                a=(11*t+7*j+20)%83
                if a==vectors[2*j][-1]:a=(a+1)%83
                if b:c=a
                else:
                    c=(a+1)%83
                    while c==vectors[2*j+1][-1] or c==a:c=(c+1)%83
                # If an equality would repeat the prior B, choose a fresh A.
                if b and c==vectors[2*j+1][-1]:
                    a=(a+1)%83
                    while a==vectors[2*j][-1] or a==vectors[2*j+1][-1]:a=(a+1)%83
                    c=a
                vectors[2*j].append(a);vectors[2*j+1].append(c)
            vectors[8].append((11*t+9)%83)
        return vectors
    phrase='FOLLOW THE EYES TO THE NEXT CLUE'
    nibbles=[n for c in phrase for n in (ord(c)>>4,ord(c)&15)]
    flags=[[(n>>j)&1 for j in range(4)] for n in nibbles]
    plant=flags_to_vectors(flags)
    recovered=[display(ss[0]) for meta,ss in nibble_candidates(plant)]
    assert phrase in recovered
    flags[1][0]^=1
    corrupt=[display(ss[0]) for meta,ss in nibble_candidates(flags_to_vectors(flags))]
    assert phrase not in corrupt
    mods=models();vectors=eye()
    def score(v):return max(textscore(ss,mods) for meta,ss in nibble_candidates(v))
    observed=score(vectors);h=module('tier1_tablet_acrostics.py');trie=h.build_trie(vectors);rng=random.Random(SEED+3303);null=[]
    for _ in range(999):
        guard();sample,_=h.random_messages(trie,rng);null.append(score(sample))
    p=(1+sum(x>=observed-1e-12 for x in null))/1000
    n=min(min(len(vectors[2*j]),len(vectors[2*j+1])) for j in range(4))-16
    actual_flags=[[int(vectors[2*j][i+16]==vectors[2*j+1][i+16]) for j in range(4)] for i in range(n)]
    rng=random.Random(SEED+3350);conditional=[]
    for _ in range(999):
        cols=[]
        for j in range(4):
            col=[r[j] for r in actual_flags];tail=col[34:];rng.shuffle(tail);cols.append(col[:34]+tail)
        sampled=[list(r) for r in zip(*cols)];conditional.append(score(flags_to_vectors(sampled)))
    cp=(1+sum(x>=observed-1e-12 for x in conditional))/1000
    assert (utc()-start).total_seconds()<600
    write('H03_RECHECK.json',{'finished_utc':utc().isoformat(),'elapsed_from_original_start_seconds':(utc()-start).total_seconds(),
          'whole_pipeline_phrase_control':phrase,'single_bit_corruption_rejected':True,'original_score':observed,
          'fresh_trie_nulls':999,'fresh_p':p,'fresh_p_28':min(1,p*28),'conditional_nulls':999,'conditional_p':cp,
          'conditional_mean':sum(conditional)/len(conditional),'fresh_mean':sum(null)/len(null),
          'original_result_preserved':'UNCLEAR','final_assessment':'No readable text or independent structural break. Nominal pair-equality excess is a known-opening diagnostic, not a decryption.',
          'limits':'The conditional early50 cutoff is an explanatory post-screen choice, not an independent confirmation or replacement test.'})
    print('H03 RECHECK',json.dumps({'fresh_p':p,'p28':min(1,p*28),'conditional_p':cp,'seconds':(utc()-start).total_seconds()}),flush=True)

def finalize():
    catalog=json.loads((OUT/'CATALOG.json').read_text());results=[]
    if (OUT/'OVERLAP_ADDENDUM.json').exists():
        addendum=json.loads((OUT/'OVERLAP_ADDENDUM.json').read_text())
        for row in catalog:
            if row['id'] in addendum['override']:row.update(addendum['override'][row['id']])
    for r in catalog:
        if r['dropped_duplicate']:continue
        results.append(json.loads((OUT/f"{r['id']}_RESULT.json").read_text()))
    counts=collections.Counter(r['result'] for r in results)
    write('SUMMARY.json',{'finished_utc':utc().isoformat(),'ideas':len(catalog),'dropped':sum(r['dropped_duplicate'] for r in catalog),'tested':len(results),'results':dict(counts),
           'readable_complete_texts':0,'independently_confirmed_structural_breaks':0,'unknown_key_fits':0,'original_key_gate_credit':0,
           'numerical_lines':{r['id']:r['numerical_line'] for r in results},'limits':'Literal finite models, grammar/support preflights, four language extractions, one source preflight and one executable-string preflight; no general cipher exclusion.'})
    generated=[pin(p) for p in GEN.glob('*') if p.is_file()]
    write('MANIFEST.json',{'generated':generated,'script':pin(Path(__file__)),'dependencies':'Python3.12 standard library; exact local helper scripts imported without executing their main functions.',
           'source_files':[pin(ROOT/'scripts'/n) for n in ['rapid_fire_marathon_20261025.py','tier1_themes.py','tier1_tablet_acrostics.py','historical_wak_source.py']],
           'corpora':[pin(ROOT/'data/reference_texts'/n) for n in ['kalevala_english_pg5186.txt','kalevala_finnish_pg7000.txt']],
           'regenerate':'For each phase in prepare,simple,numeric,banks,face,operators,extract,recheck,finalize: python -B scripts/rapid_fire_marathon_2_20261025.py --out results/rapid_fire_marathon_2_20261025/generated/reproduce-YYYYMMDD --start NEW_AUTHORIZED_UTC_ISO --phase PHASE. A separate output and new owner-authorized three-hour window are required; never replace existing receipts.'})
    print(json.dumps({'ideas':len(catalog),'tested':len(results),'counts':dict(counts)}),flush=True)

def main():
    global START,DEADLINE,OUT,GEN
    parser=argparse.ArgumentParser();parser.add_argument('--phase',required=True,choices=['prepare','simple','numeric','banks','face','operators','extract','recheck','finalize']);parser.add_argument('--start');parser.add_argument('--out')
    args=parser.parse_args()
    if args.out:
        OUT=(ROOT/args.out).resolve()
        if not OUT.is_relative_to(ROOT):raise ValueError('Output must stay inside repository')
        GEN=OUT/'generated'
    GEN.mkdir(parents=True,exist_ok=True);temp=GEN/'tmp';temp.mkdir(exist_ok=True)
    os.environ.update(TEMP=str(temp),TMP=str(temp),PIP_CACHE_DIR=str(temp/'pip-cache'),PYTHONDONTWRITEBYTECODE='1')
    sys.dont_write_bytecode=True
    if args.start:START=dt.datetime.fromisoformat(args.start);DEADLINE=START+dt.timedelta(hours=3)
    globals()[args.phase]()
if __name__=='__main__':main()
