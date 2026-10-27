"""Twelve bounded Tier 1 screens. Standard library; exposed public inputs only.

Commands: setup, run ID, report, verify. Receipts are exclusive-created.
Reproduction needs a newly authorized window and a fresh results directory.
"""
from __future__ import annotations
import argparse, collections as co, csv, ctypes, datetime as dt, hashlib
import io, itertools as it, json, math, os, random, re, statistics, subprocess
import sys, time, unicodedata as ud
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/idea_marathon_4_20261027'; GEN=OUT/'generated'
MAIN=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle')
M3=Path('C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle-wt/marathon3/notes/RAPID_FIRE_MARATHON_3_20261027.md')
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
SEED=20261027195415; B=1023; TRAIN=128
sys.dont_write_bytecode=True
for d in ['tmp','pip-cache']:(GEN/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(GEN/'tmp'),TMP=str(GEN/'tmp'),PIP_CACHE_DIR=str(GEN/'pip-cache'),PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')

# id, persona, hypothesis, test, overlap, priority (0=candidate only), novelty
CAT=[
('M1','Noita modder','A Lua bitwise linear-feedback register directly emits the seven-bit labels.','Berlekamp-Massey on seven raw and Gray bitplanes, two frames; recurrence learned on first two thirds must predict the entire last third. Common-label null for total full-sequence complexity.','Earlier LFSR is an additive F83 keyword/crib mask of degree1..5, not direct GF2 bitstreams.',8,'new family'),
('M2','Noita modder','The labels are a keyboard press/release event log.','Two fixed 41-key up/down books, both polarities, forward/reverse, c1/body16;82 is a reset legal only with no held keys. Strict empty initial/final state.','A48 PC scan codes and A23 navigation do not enforce paired key state.',2,'new family'),
('M3','Noita modder','Nonuniform sprite animation waits carry the instruction.','Inspect exact Eye sprite XML timing declarations before any extraction.','A35/A38 metadata access may subsume timing; source audit needed.',0,'unrun overlap uncertain'),
('M4','Noita modder','Four-byte alignment padding in a serialized Lua table is meaningful.','Source-selected record layout and padding-capacity preflight; no free stride search.','Poro length prefix and native packing already covered; no source-selected new layout.',0,'extension'),
('A1','ARG designer','Each message is a Gauss crossing word for a knot or link.','Every used crossing occurs exactly twice; even interlacement is a secondary necessary check, two frames and directions; no repair or omitted crossings.','Dyck brackets and graph routes differ from double-occurrence crossing words.',1,'new family'),
('A2','ARG designer','The wall is a standard QR or ECC200 Data Matrix symbol.','Native dimensions without cropping/padding/rescaling, D4/inversion only; exact legal dimensions then finder/timing grammar.','Braille, raster pictures and overlays do not test standard matrix-barcode grammar.',3,'new family'),
('A3','ARG designer','The glyphs are literal paper-fold crease instructions.','Fixed39-column sheet, bounded fold state and complete crease grammar.','No source-backed crease semantics; rank below finite syntax tests.',0,'new family'),
('A4','ARG designer','Rows are a direct nonogram clue list.','Zero-separated positive runs, mandatory inter-run gaps and native width39; complete clue grammar.','Run extraction has prior coverage; direct clue grammar is a narrower fresh model.',0,'extension'),
('F1','Finnish linguist','Five within-trigram equality shapes encode Finnish quantity classes.','AAA/AAB/ABA/ABB/ABC; all120 assignments to space, vowel, doubled vowel, consonant, doubled consonant; frozen corpus Markov score and full-menu common-label null.','A52 tests raw-arrow vowel harmony; no quantity/equality-shape model located.',9,'new family'),
('F2','Finnish linguist','Decomposed diacritics change official tablet text lengths into the Eye lengths.','NFC/NFD uppercase complete bookdesc fields from pinned EN/FI tables, preserving punctuation/newlines; exact length eligibility before masks.','Marathon1 #15 tests UTF8 byte expansion; this tests combining-codepoint units.',4,'extension'),
('F3','Finnish linguist','Consonant gradation explains the related opening templates.','Finite kk:k/pp:p/tt:t/nk:ng/mp:mm/lt:ll/nt:nn/rt:rr corpus word pairs, no filler selection.','Related-text prior used arbitrary edits, not an inflection law; provenance weak.',0,'new source law'),
('F4','Finnish linguist','Syllable mora counts drive the cipher clock.','Corpus-defined short/long vowel and coda mora tokenization on fresh supplied-key simulations.','H6 syllable books differ, but source/model scope is broad; unrun.',0,'new source law'),
('S1','statistician','The carrier changes recurrence rate partway through a message.','Maximum early/late return-rate difference over lags2..12 and splits1/3,1/2,2/3, excluding shared openings; Euler segments freeze published isomorphs and all repeat-bearing length>=12 strength>=3 isomorph spans.','Old lag/rejoin batteries are stationary pooled scores; this is a change-point screen with stronger conditioning.',12,'extension'),
('S2','statistician','A leave-one-sheet-out numeric lead is robust to the shared templates.','Predeclared jackknife statistic and common-label null, without choosing a lead after results.','Would be a diagnostic of a selected feature, so retain as candidate.',0,'extension'),
('S3','statistician','Finite Euler nulls have too little effective randomization.','Exact conditional Euler type counts and independent sampler distribution audit.','Marathon3 tiny Euler check exists; large type-class entropy is new.',0,'new method'),
('S4','statistician','A rare-sheet effect dominates every pooled language score.','Nine role-weight influence functions with structure-matched controls.','Many historical aggregates/role priors; low independent evidence.',0,'extension'),
('I1','information theorist','The opening tree removes most of the nominal carrier capacity.','Exact falling-factorial count of83-label no-double packets with the observed prefix trie, including sibling distinctness; compare7-bit storage and independent no-double capacity.','No exact enumerative opening-trie capacity calculation located.',5,'new method'),
('I2','information theorist','Literal small signed numeric steps carry a shorter exact description.','Centered modular gaps; exact zigzag Elias-gamma and Rice k0..6 codecs, whole-message framing, shorter-of-menu codelength versus common-label null.','A64 interprets raw bits as codes; this encodes numeric gaps to measure description length.',10,'new method'),
('I3','information theorist','The missing42 base5 tiles form an error-detecting margin.','Frequency/outdegree correlation with retained Hamming-neighbour degree under common relabeling.','Different from raw support and voxel walks; unrun.',0,'new family'),
('I4','information theorist','Independent numeric bitplanes predict each other cheaply.','Exact KT cross-bit predictive coding with fixed predictor menu and shared-label null.','Direct register M1 is separate; avoid redundant bitplane screen in this run.',0,'extension'),
('P1','pixel artist','Known isomorph maps are literal pupil-position/gaze symmetries.','Six triangle-lane permutations times compass D4, centre fixed; pooled exact agreements on all five published sparse maps, common-label conjugation null.','A44 fits numeric affine maps; A82 reflects whole sheets, not passage symbol maps.',6,'new family'),
('P2','pixel artist','The encoder avoids visually confusable successive tiles.','Digit-Hamming1/2/3 transitions and equal pupil counts in c1/body16, max standardized common-label statistic.','Voxel Euclidean walks and no-double tests do not test Hamming confusability.',7,'new family'),
('P3','pixel artist','Opening branches change only one pupil as a visual cue.','All sibling-label pairs at every opening-trie fork; Hamming1 enrichment versus one common relabeling.','Marathon3 opening dependence is preserved exactly; this tests edit geometry only.',11,'new observation'),
('P4','pixel artist','The rows are transform coefficients rather than pixels.','Fixed inverse DCT on actual row-pair widths, total variation and matched relabeling; no width/phase search.','Audio FFT and direct raster reads differ, but low plausibility.',0,'new family'),
]

def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():
    v=ctypes.c_ulonglong()
    if not ctypes.windll.kernel32.QueryUnbiasedInterruptTime(ctypes.byref(v)):raise OSError('awake clock')
    return v.value/1e7
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=sha(b))
def get(n):return json.loads((OUT/n).read_bytes())
def put(n,v):
    with (OUT/n).open('x',encoding='utf8',newline='\n') as f:json.dump(v,f,ensure_ascii=True,separators=(',',':'),allow_nan=False);f.write('\n')
def clock(stage):
    s=get('START.json');a=awake();elapsed=a-s['conservative_awake_start']
    if elapsed>=s['cap_seconds']:raise TimeoutError('Owner awake-time cap')
    d=dict(stage=stage,utc=utc(),awake=a,elapsed_awake=elapsed,remaining_awake=s['cap_seconds']-elapsed)
    with (OUT/'CLOCK.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(d)+'\n')
    return d
def ledger(pattern):
    files=[ROOT/'notes/IDEAS.md',ROOT/'notes/AGENT_ONLY_DIRECTIONS_20261024.md',ROOT/'notes/RAPID_FIRE_MARATHON_20261025.md',ROOT/'notes/RAPID_FIRE_MARATHON_2_20261025.md',M3]
    hits=[]
    for p in files:
        z=p.read_text(encoding='utf8');m=[dict(line=i+1,text=s[:500]) for i,s in enumerate(z.splitlines()) if re.search(pattern,s,re.I)]
        hits.append(dict(**pin(p),hit_count=len(m),hits=m[:6]))
    return hits
def begin(ident):
    row=next(x for x in CAT if x[0]==ident);assert row[5]
    d=clock('Before '+ident)
    terms={'M1':r'LFSR|Berlekamp|GF2|bitplane','M2':r'press.release|scan.code|keyboard','A1':r'Gauss.word|knot|crossing.word|Dyck','A2':r'QR.code|Data.Matrix|barcode|Braille','F1':r'quantity|geminat|equality.shape|vowel','F2':r'NFD|UTF.8|decomposed.diacrit','S1':r'change.point|nonstationar|Euler|isomorph','I1':r'enumerativ|carrier.capacity|prefix.trie','I2':r'Rice|Elias|description.length|signed.gap','P1':r'gaze.symmetr|pupil.position|affine.*isomorph','P2':r'Hamming|confus|voxel','P3':r'branch.*pupil|opening.*geometry|Hamming'}
    put(ident+'_START.json',dict(clock=d,cap_seconds=1200,scope=row[3],overlap=row[4],ledger_check=ledger(terms[ident])))
    print(ident,'START',d['utc'],flush=True);return d['awake']
def finish(ident,start,status,line,details):
    d=clock('Checkpoint after '+ident);elapsed=d['awake']-start;assert elapsed<=1200
    result=dict(id=ident,result=status,numerical_line=line,elapsed_awake=elapsed,checkpoint=d,details=details,eye_unknown_key_fits=0,gate_credit=0)
    put(ident+'_RESULT.json',result);print(ident,status,line,flush=True)
def packet():
    p=ROOT/'data/derived/messages.json';b=p.read_bytes();assert sha(b)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
    return json.loads(b)['messages']
def seqs():return [packet()[n]['values'] for n in NAMES]
def maps():return json.loads((ROOT/'results/isomorph_sigma_deck_moves_20261024/NETWORK.json').read_bytes())['maps']
def perms(seed=SEED):
    r=random.Random(seed)
    for _ in range(B+TRAIN):
        p=list(range(83));r.shuffle(p);yield p
def relabel(S,p):return [[p[x] for x in s] for s in S]
def digits(x):return (x//25,x//5%5,x%5)
def hamming(a,b):return sum(x!=y for x,y in zip(digits(a),digits(b)))
def maxstat(target,controls,low=False):
    if isinstance(target,(float,int)):target=[target];controls=[[x] for x in controls]
    ref=controls[:TRAIN];test=controls[TRAIN:]
    mu=[statistics.fmean(x[j] for x in ref) for j in range(len(target))]
    sd=[statistics.pstdev(x[j] for x in ref) for j in range(len(target))]
    def score(x):return max([((m-v) if low else abs(v-m))/s if s else (0 if v==m else 1e12) for v,m,s in zip(x,mu,sd)])
    obs=score(target);ex=sum(score(x)>=obs-1e-12 for x in test)
    return dict(p=(ex+1)/(len(test)+1),exceedances=ex,null_draws=len(test),reference_draws=len(ref),statistic=obs,target=target,reference_mean=mu,reference_sd=sd,bonferroni12=min(1,12*(ex+1)/(len(test)+1)))
def verdict(q):return 'UNCLEAR' if q['bonferroni12']<=.05 else 'NOTHING'
def bm(s):
    C=D=1;L=0;m=1;hist=0
    for n,b in enumerate(s):
        hist=(hist<<1)|b;d=(C&hist).bit_count()&1
        if d:
            T=C;C^=D<<m
            if 2*L<=n:L=n+1-L;D=T;m=1
            else:m+=1
        else:m+=1
    return L,C
def regfeatures(S,details=False):
    total=0;pred=[]
    for frame,gray in it.product([1,16],[False,True]):
        comp=0
        for i,s in enumerate(S):
            v=[x^(x>>1) if gray else x for x in s[frame:]]
            for bit in range(7):
                b=[x>>bit&1 for x in v];L,C=bm(b);comp+=L
                if details:
                    k=len(b)*2//3;l,c=bm(b[:k]);hist=0;ok=True
                    for x in b[:k]:hist=(hist<<1)|x
                    for x in b[k:]:
                        expected=((c>>1)&hist).bit_count()&1;ok &= expected==x;hist=(hist<<1)|x
                    pred.append(dict(frame=frame,gray=gray,message=NAMES[i],bit=bit,degree=l,suffix=len(b)-k,exact=bool(ok),short=l<=32))
        total+=comp
    return ([total],pred) if details else [total]
def run_M1():
    start=begin('M1')
    r=random.Random(SEED);fixtures=0
    for degree in range(2,33):
        bits=[r.randrange(2) for _ in range(degree)];tap=(1<<(degree-1))|r.randrange(1<<(degree-1))
        for _ in range(160):bits.append(sum(bits[-j-1]*((tap>>j)&1) for j in range(degree))%2)
        l,c=bm(bits[:100]);hist=0
        for x in bits[:100]:hist=(hist<<1)|x
        for x in bits[100:]:assert (((c>>1)&hist).bit_count()&1)==x;hist=(hist<<1)|x
        assert l<=degree;fixtures+=1
    S=seqs();target,pred=regfeatures(S,True);q=maxstat(target,[regfeatures(relabel(S,p)) for p in perms()],low=True)
    good=[x for x in pred if x['short'] and x['exact']]
    finish('M1',start,verdict(q),f"{len(pred)} bitstreams;{len(good)} degree<=32 exact suffix predictions; total complexity{target[0]}; p={q['p']:.6g}, adjusted={q['bonferroni12']:.6g}.",dict(test=q,predictions=pred,recurrence_controls=fixtures,limit='A direct fixed GF2 output model only; truncating/mod83 nonlinear RNGs and encrypted text remain open.'))
def keylog(s,book,polarity):
    held=set()
    for i,x in enumerate(s):
        if x==82:
            if held:return False,i,'reset while held'
            continue
        key=x//2 if book==0 else x%41;down=((x%2) if book==0 else x//41)==polarity
        if down:
            if key in held:return False,i,'repeated press'
            held.add(key)
        else:
            if key not in held:return False,i,'unmatched release'
            held.remove(key)
    return not held,len(s),'complete' if not held else 'unreleased final keys'
def run_M2():
    start=begin('M2');r=random.Random(SEED);controls=0
    for book,pol in it.product(range(2),range(2)):
        def code(k,down):return 2*k+(pol if down else 1-pol) if book==0 else k+41*(pol if down else 1-pol)
        for _ in range(30):
            ks=r.sample(range(41),10);s=[code(k,True) for k in ks]+[code(k,False) for k in reversed(ks)]+[82]
            assert keylog(s,book,pol)[0];assert not keylog([code(ks[0],False)]+s,book,pol)[0];controls+=1
    rows=[]
    for f,rev,book,pol in it.product([1,16],[False,True],range(2),range(2)):
        checks=[keylog(s[f:][::-1] if rev else s[f:],book,pol) for s in seqs()]
        rows.append(dict(frame=f,reverse=rev,book=book,press_polarity=pol,checks=checks))
    complete=sum(v[0] for row in rows for v in row['checks'])
    finish('M2',start,'NOTHING' if complete==0 else 'UNCLEAR',f"16 fixed settings/144 log parses;{complete} complete logs;longest legal prefix{max(v[1] for row in rows for v in row['checks'])};120 balanced/damaged controls.",dict(rows=rows,controls=controls,limit='Empty initial/final state,82 reset; allowing arbitrary missing events is outside this grammar.'))
def gauss(s):
    counts=co.Counter(s);bad={k:v for k,v in counts.items() if v!=2}
    if bad:return dict(valid=False,bad_multiplicities=len(bad),crossings=len(counts),interlacement=None)
    places={x:[i for i,y in enumerate(s) if y==x] for x in counts};odd=0
    for x,(a,b) in places.items():
        degree=sum((a<c<b)!=(a<d<b) for y,(c,d) in places.items() if x!=y)
        odd+=degree%2
    return dict(valid=odd==0,bad_multiplicities=0,crossings=len(counts),interlacement_odd_vertices=odd)
def run_A1():
    start=begin('A1');assert gauss([0,1,2,0,1,2])['valid'];assert not gauss([0,1,0,1])['valid'];assert not gauss([0,1,0])['valid']
    rows=[dict(message=NAMES[i],frame=f,**gauss(s[f:])) for f in [1,16] for i,s in enumerate(seqs())]
    complete=sum(x['valid'] for x in rows)
    finish('A1',start,'NOTHING' if not complete else 'UNCLEAR',f"18 complete crossing-word frames;{complete} admissible;bad crossing multiplicities {min(x['bad_multiplicities'] for x in rows)}..{max(x['bad_multiplicities'] for x in rows)}.",dict(rows=rows,controls='Trefoil double-occurrence passes;odd-interlacement and missing crossing fail.',limit='Necessary plane-Gauss conditions only; no sufficiency claim. Reversal preserves these conditions.'))
def qr_dims(h,w):return h==w and 21<=h<=177 and (h-21)%4==0
def dm_dims(h,w):
    square=[10,12,14,16,18,20,22,24,26,32,36,40,44,48,52,64,72,80,88,96,104,120,132,144]
    rectangles=[(8,18),(8,32),(12,26),(12,36),(16,36),(16,48)]
    return (h==w and h in square) or (h,w) in rectangles or (w,h) in rectangles
def run_A2():
    start=begin('A2');assert qr_dims(21,21) and not qr_dims(20,21) and dm_dims(12,36) and not dm_dims(10,39)
    rows=[]
    for n,m in packet().items():
        widths=list(map(len,m['rows']));h=len(widths);rect=len(set(widths))==1
        rows.append(dict(message=n,height=h,row_widths=widths,rectangular=rect,qr=bool(rect and qr_dims(h,widths[0])),ecc200=bool(rect and dm_dims(h,widths[0]))))
    eligible=sum(x['qr']+x['ecc200'] for x in rows)
    finish('A2',start,'NOTHING' if not eligible else 'UNCLEAR',f"9 native grids;{eligible} legal QR/ECC200 dimension pairs;heights{sorted(set(x['height'] for x in rows))};0 finder decodes released.",dict(rows=rows,controls='QR21 square and DataMatrix12x36 positive;20x21/10x39 negative.',limit='Strict complete native symbol; no crop/pad/rescale, MicroQR,DMRE or invented module grouping. Dimension failure is exact and needs no null.'))
def corpus():
    p=ROOT/'data/raw/gutenberg_45046_finnish.txt';b=p.read_bytes();assert sha(b)=='b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'
    s=ud.normalize('NFC',b.decode('utf8')).upper();return ' '.join(''.join(c if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ' else ' ' for c in s).split()),pin(p)
def quantity(s):
    out=[];prev=''
    for c in s:
        out.append(0 if c==' ' else (2 if c==prev else 1) if c in 'AEIOUYÅÄÖ' else (4 if c==prev else 3));prev=c
    return out
def shape(x):
    a,b,c=digits(x)
    return 0 if a==b==c else 1 if a==b else 2 if a==c else 3 if b==c else 4
ASSIGN=list(it.permutations(range(5)))
def shape_score(S,lm):
    counts=co.Counter((shape(a),shape(b)) for s in S for a,b in zip(s[16:],s[17:]));den=sum(counts.values())
    vals=[sum(n*lm[p[a]][p[b]] for (a,b),n in counts.items())/den for p in ASSIGN]
    return [max(vals)]
def run_F1():
    start=begin('F1');text,source=corpus();q=quantity(text);counts=co.Counter(zip(q,q[1:]));tot=co.Counter(q[:-1]);lm=[[math.log((counts[a,b]+1)/(tot[a]+5)) for b in range(5)] for a in range(5)]
    assert quantity('TULI TUULI TULLI')==[3,1,3,1,0,3,1,2,3,1,0,3,1,3,4,1]
    S=seqs();target=shape_score(S,lm);result=maxstat(target,[shape_score(relabel(S,p),lm) for p in perms()],low=False)
    # Score is one-sided high likelihood, independently of the two-sided diagnostic.
    vals=[shape_score(relabel(S,p),lm)[0] for p in perms(SEED+1)];ex=sum(x>=target[0] for x in vals[TRAIN:]);result.update(p=(ex+1)/(B+1),exceedances=ex,bonferroni12=min(1,12*(ex+1)/(B+1)),tail='upper maximum likelihood; fresh seed+1 controls')
    finish('F1',start,verdict(result),f"120 fixed class assignments;source{len(text)} characters;best mean log-score{target[0]:.6f}; p={result['p']:.6g},adjusted={result['bonferroni12']:.6g}.",dict(test=result,source=source,source_class_counts=dict(co.Counter(q)),controls='TULI/TUULI/TULLI quantities independently asserted.',limit='Five feature classes only; no letters decoded or unknown cipher key fitted.'))
def run_F2():
    start=begin('F2');assert len(ud.normalize('NFD','ÄITI'))==5 and len(ud.normalize('NFC','ÄITI'))==4
    sources=json.loads((ROOT/'results/divergence_text_hunt_20261023/EXTRACTION.json').read_bytes())['translation_sources'];lengths=[len(s)-1 for s in seqs()];rows=[];pins=[]
    for entry in sources:
        p=Path(entry['origin']);raw=p.read_bytes();assert sha(raw)==entry['sha256'];pins.append(pin(p));table=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))))
        if not table:continue
        for col,language in enumerate(table[0]):
            if language not in ['en','fi']:continue
            cells={r[0]:r[col].replace('\\n','\n').upper() for r in table[1:] if r and col<len(r) and re.fullmatch(r'bookdesc\d+',r[0]) and r[col]}
            for norm in ['NFC','NFD']:
                z={k:ud.normalize(norm,v) for k,v in cells.items()};counts=co.Counter(map(len,z.values()));eligible=[counts[n] for n in lengths]
                rows.append(dict(version=entry['version'],language=language,normalization=norm,fields=len(z),expanded_fields=sum(len(z[k])!=len(ud.normalize('NFC',v)) for k,v in cells.items()),counts_by_role=eligible,all_nine=all(eligible)))
    n=sum(x['all_nine'] for x in rows)
    finish('F2',start,'NOTHING' if not n else 'UNCLEAR',f"{len(rows)} table/language/normalization pools;{n} cover all9 complete lengths;{sum(x['expanded_fields'] for x in rows if x['normalization']=='NFD')} expanded NFD fields.",dict(rows=rows,sources=pins,limit='Complete unedited tablet bodies, source punctuation/newlines retained. A length match would only release mask checks; no match is decoded text.'))
def trie(S):
    root={}
    for s in S:
        node=root
        for x in s:node=node.setdefault(x,{})
    return root
def triecap(S):
    root=trie(S);nodes=0;forks=0;bits=0.;edges=0
    def walk(node,isroot):
        nonlocal nodes,forks,bits,edges
        nodes+=1;d=len(node);edges+=d;forks+=d>1;n=83 if isroot else 82
        assert d<=n
        bits+=sum(math.log2(n-j) for j in range(d))
        for child in node.values():walk(child,False)
    walk(root,True);return dict(bits=bits,trie_edges=edges,trie_nodes=nodes,forks=forks)
def run_I1():
    start=begin('I1');assert abs(triecap([[0,1],[0,2]])['bits']-math.log2(83*82*81))<1e-10
    rows=[]
    for f in [1,16]:
        S=[s[f:] for s in seqs()];d=triecap(S);ind=sum(math.log2(83)+(len(s)-1)*math.log2(82) for s in S);raw=sum(map(len,S))*7
        rows.append(dict(frame=f,**d,total_events=sum(map(len,S)),independent_no_double_bits=ind,storage_bits=raw,saving_opening_bits=ind-d['bits'],fraction_remaining=d['bits']/ind))
    finish('I1',start,'NOTHING',f"c1/body16 exact trie capacities{rows[0]['bits']:.3f}/{rows[1]['bits']:.3f}bits;{100*rows[0]['fraction_remaining']:.2f}%/{100*rows[1]['fraction_remaining']:.2f}% of independent no-double capacity remains.",dict(rows=rows,formula='83 falling d(root), times product82 falling d(v) for every nonroot trie node. Branch children are distinct and exclude their parent label.',controls='Tiny exhaustive formula83*82*81 and separate verifier.',limit='Carrier-capacity upper bound conditional only on prefix tree and no doubles; additional isomorphs/count constraints reduce it. It is not plaintext entropy, semantic information, independence, or recoverability.'))
def gap(s):
    return [((b-a+41)%83)-41 for a,b in zip(s,s[1:])]
def zz(x):return 2*x if x>=0 else -2*x-1
def unzz(x):return x//2 if x%2==0 else -(x+1)//2
def encode_gap(s,k):
    out=f'{s[0]:07b}'
    for d in gap(s):
        u=zz(d)
        if k<0:
            b=bin(u+1)[2:];out+='0'*(len(b)-1)+b
        else:out+='0'*(u>>k)+'1'+(f'{u&((1<<k)-1):0{k}b}' if k else '')
    return out
def decode_gap(bits,k,count):
    s=[int(bits[:7],2)];i=7
    while len(s)<count:
        n=0
        while bits[i]=='0':n+=1;i+=1
        i+=1
        if k<0:u=int('1'+bits[i:i+n],2)-1;i+=n
        else:u=(n<<k)+(int(bits[i:i+k],2) if k else 0);i+=k
        s.append((s[-1]+unzz(u))%83)
    assert i==len(bits);return s
def mdl(S):return [min(sum(len(encode_gap(s[f:],k)) for s in S)+3 for k in range(-1,7)) for f in [1,16]]
def run_I2():
    start=begin('I2');r=random.Random(SEED);controls=0
    for k in range(-1,7):
        for _ in range(30):
            s=[r.randrange(83) for _ in range(100)];assert decode_gap(encode_gap(s,k),k,len(s))==s;controls+=1
    S=seqs();target=mdl(S);q=maxstat(target,[mdl(relabel(S,p)) for p in perms()],low=True)
    finish('I2',start,verdict(q),f"8 exact codecs,2 frames;best lengths{target}bits including3bit codec selector;240 roundtrips;p={q['p']:.6g},adjusted={q['bonferroni12']:.6g}.",dict(test=q,roundtrips=controls,raw7bit=[7*sum(len(s)-f for s in S) for f in [1,16]],limit='Message lengths/frame are side information; no free coordinate permutation, quantization, letter map or readout fitted. Small description length is not readable text.'))
def gaze(d,g):
    if d==0:return 0
    a=d-1;rot=g%4;mirror=g//4;return 1+(((-a if mirror else a)+rot)%4)
GLYPH_MAPS=[]
for lane in it.permutations(range(3)):
    for g in range(8):
        GLYPH_MAPS.append([sum(gaze(digits(x)[lane[j]],g)*[25,5,1][j] for j in range(3)) for x in range(83)])
def sym_score(edges,p):
    mapped=[(p[a],p[b]) for a,b in edges]
    return [max(sum(t[a]==b for a,b in mapped) for t in GLYPH_MAPS)]
def run_P1():
    start=begin('P1');assert all(t[0]==0 and len(set(t))==83 for t in GLYPH_MAPS)
    assert GLYPH_MAPS[0]==list(range(83));m=maps();edges=[tuple(e) for row in m for e in row['edges']];p=list(range(83));target=sym_score(edges,p);q=maxstat(target,[sym_score(edges,p) for p in perms()])
    # A map is a 125-tile transformation; outputs83..124 are retained as nonmatches.
    winner=max(range(48),key=lambda j:sum(GLYPH_MAPS[j][a]==b for a,b in edges));permap={row['id']:sum(GLYPH_MAPS[winner][a]==b for a,b in row['edges']) for row in m}
    finish('P1',start,verdict(q),f"48 literal glyph symmetries;{len(edges)} sparse edges;best{target[0]} agreements;per-map{permap};p={q['p']:.6g},adjusted={q['bonferroni12']:.6g}.",dict(test=q,winner=winner,agreements=permap,controls='All48 injective on83 input tiles;identity agrees83/83 and a transformed synthetic edge list agrees exactly.',limit='Some symmetries leave the legal83 palette. Such outputs remain nonmatches; no truncation/remapping. All known passage maps used without selecting edges.'))
def confus(S):
    out=[]
    for f in [1,16]:
        counts=co.Counter(hamming(a,b) for s in S for a,b in zip(s[f:],s[f+1:]));den=sum(counts.values());out.extend([counts[k]/den for k in [1,2,3]])
    return out
def run_P2():
    start=begin('P2');assert hamming(0,1)==1 and hamming(0,6)==2 and hamming(0,31)==3
    S=seqs();target=confus(S);q=maxstat(target,[confus(relabel(S,p)) for p in perms()])
    finish('P2',start,verdict(q),f"6 frame/distance cells;Hamming1 rates{target[0]:.5f}/{target[3]:.5f};p={q['p']:.6g},adjusted={q['bonferroni12']:.6g}.",dict(test=q,controls='Independent base5 single/double/triple-edit examples;null preserves every equality including no doubles.',limit='Literal three-pupil edit distance, not perceived sprite similarity or an arbitrary hidden palette.'))
def branches(S):
    pairs=[]
    def walk(node):
        pairs.extend(it.combinations(sorted(node),2))
        for child in node.values():walk(child)
    walk(trie(S));return pairs
def run_P3():
    start=begin('P3');S=[s[1:] for s in seqs()];edges=branches(S);assert branches([[0,1],[0,2],[0,3]])==[(1,2),(1,3),(2,3)]
    def feat(p):return [sum(hamming(p[a],p[b])==1 for a,b in edges)]
    target=feat(list(range(83)));q=maxstat(target,[feat(p) for p in perms()]);ex=sum(feat(p)[0]>=target[0] for p in perms(SEED+2));p=(ex+1)/(B+TRAIN+1);q.update(p=p,bonferroni12=min(1,12*p),tail='upper enrichment',exceedances=ex,null_draws=B+TRAIN,reference_draws=0)
    finish('P3',start,verdict(q),f"{len(edges)} sibling-label comparisons at opening forks;{target[0]} single-pupil edits;p={p:.6g},adjusted={q['bonferroni12']:.6g}.",dict(test=q,edges=edges,limit='Opening structure fixed in every common relabeling;few branches limit power. No branch means equal plaintext by assumption.'))

class Euler:
    """Wilson last-exit sampling, as in marathon3; parallel edges retained."""
    def __init__(self,s):
        self.s=s;self.root=s[-1];self.adj=co.defaultdict(list)
        for a,b in zip(s,s[1:]):self.adj[a].append(b)
        self.vertices=sorted(set(s))
    def draw(self,r):
        done={self.root};last={}
        for u in self.vertices:
            if u in done:continue
            path=[];where={};v=u;steps=0
            while v not in done:
                steps+=1
                if steps>200000:raise TimeoutError('own Euler walk cap')
                if v in where:
                    k=where[v]
                    for w in path[k:]:del where[w]
                    path=path[:k]
                where[v]=len(path);path.append(v);last[v]=r.choice(self.adj[v]);v=last[v]
            done.update(path)
        exits={}
        for v in self.vertices:
            z=self.adj[v].copy()
            if v!=self.root:z.remove(last[v])
            r.shuffle(z)
            if v!=self.root:z.insert(0,last[v])
            exits[v]=z
        out=[self.s[0]];v=out[0]
        while exits[v]:v=exits[v].pop();out.append(v)
        assert len(out)==len(self.s) and out[-1]==self.root
        assert co.Counter(zip(out,out[1:]))==co.Counter(zip(self.s,self.s[1:]));return out
def anchor_segments(S):
    fixed=[set(range(16)) for _ in S];known=[]
    for i,j in it.combinations(range(9),2):
        k=next((k for k,(a,b) in enumerate(zip(S[i][1:],S[j][1:]),1) if a!=b),min(len(S[i]),len(S[j])))
        fixed[i].update(range(k+1));fixed[j].update(range(k+1)) # also fix divergence children
    for row in maps():
        for n,k in [(row['a'],row['i']),(row['b'],row['j'])]:fixed[NAMES.index(n)].update(range(k,k+row['length']))
    # Freeze every maximal repeat-bearing isomorph, including within-sheet,
    # both orientations. Detection rule is fixed before target measurement.
    windows=[(i,k) for i,s in enumerate(S) for k in range(16,len(s)-11)]
    for ii,(i,a) in enumerate(windows):
        if ii%100==0:clock('S1 anchor scan')
        for j,b in windows[ii+1:]:
            for reverse in [False,True]:
                fwd={};back={};length=0;repeat=0
                while a+length<len(S[i]) and ((b-length>=16) if reverse else (b+length<len(S[j]))):
                    x=S[i][a+length];y=S[j][b-length if reverse else b+length]
                    if (x in fwd and fwd[x]!=y) or (y in back and back[y]!=x):break
                    repeat+=x in fwd;fwd[x]=y;back[y]=x;length+=1
                if length>=12 and repeat>=3:
                    fixed[i].update(range(a,a+length));fixed[j].update((b-t if reverse else b+t) for t in range(length))
    plans=[]
    for i,s in enumerate(S):
        fixed[i].add(len(s)-1);segments=[];k=0
        while k<len(s):
            if k in fixed[i]:k+=1;continue
            a=k
            while k<len(s) and k not in fixed[i]:k+=1
            segments.append((a-1,k,Euler(s[a-1:k+1])))
        plans.append(segments)
    return fixed,plans
def nonstation(S):
    v=[]
    for lag,split in it.product(range(2,13),[1/3,1/2,2/3]):
        cnt=[0,0];den=[0,0]
        for s in S:
            for t in range(16+lag,len(s)):
                side=(t-16)/(len(s)-16)>=split;den[side]+=1;cnt[side]+=s[t]==s[t-lag]
        v.append(cnt[0]/max(1,den[0])-cnt[1]/max(1,den[1]))
    return v
def run_S1():
    start=begin('S1');S=seqs();fixed,plans=anchor_segments(S);r=random.Random(SEED);controls=[];changed=[]
    assert co.Counter(Euler([0,1,0,2,0,1,2,0]).draw(r))==co.Counter([0,1,0,2,0,1,2,0])
    for b in range(B+TRAIN):
        T=[s.copy() for s in S]
        for i,segments in enumerate(plans):
            for a,z,e in segments:T[i][a:z+1]=e.draw(r)
            assert all(T[i][k]==S[i][k] for k in fixed[i]);assert co.Counter(T[i])==co.Counter(S[i]);assert co.Counter(zip(T[i],T[i][1:]))==co.Counter(zip(S[i],S[i][1:]));assert all(a!=b for a,b in zip(T[i][1:],T[i][2:]))
        changed.append(sum(a!=b for s,t in zip(S,T) for a,b in zip(s,t)));controls.append(nonstation(T))
        if b%100==0:clock('S1 conditional controls')
    target=nonstation(S);q=maxstat(target,controls);frozen=sum(map(len,fixed));total=sum(map(len,S))
    status=verdict(q) if max(changed) else 'UNCLEAR'
    finish('S1',start,status,f"33 lag/split cells;{frozen}/{total} events anchored;mean changed{statistics.fmean(changed):.2f};p={q['p']:.6g},adjusted={q['bonferroni12']:.6g}.",dict(test=q,fixed_positions={n:sorted(v) for n,v in zip(NAMES,fixed)},segments={n:[[a,z] for a,z,_ in ss] for n,ss in zip(NAMES,plans)},changed=dict(min=min(changed),mean=statistics.fmean(changed),max=max(changed)),limit='Segment-conditioned directed-bigram null preserves counts/endpoints/no doubles/exact opening tree and all frozen published and detected isomorph spans. It may create additional isomorphs and offers limited power when conditioning leaves little freedom.'))

def setup():
    d=clock('Catalog and protocol before target tests')
    baseline=['AGENTS.md','README.md','notes/IDEAS.md','data/research-map.json','research-map.html','notes/RAPID_FIRE_MARATHON_20261025.md','notes/RAPID_FIRE_MARATHON_2_20261025.md','notes/AGENT_ONLY_DIRECTIONS_20261024.md']
    put('SCOPE.json',dict(start=get('START.json'),baseline_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),clock=d,preservation=[pin(ROOT/p) for p in baseline],marathon3=pin(M3),owned=['scripts/idea_marathon_4_20261027.py','scripts/verify_idea_marathon_4_20261027.py','notes/IDEA_MARATHON_4_20261027.md','notes/pending/marathon4_IDEAS_ROWS.md','results/idea_marathon_4_20261027/'],input_allowlist=['data/derived/messages.json (all nine already exposed)','data/raw/gutenberg_45046_finnish.txt (public pinned corpus)','results/isomorph_sigma_deck_moves_20261024/NETWORK.json (public-derived maps)','results/divergence_text_hunt_20261023/EXTRACTION.json and its four exact pinned translation CSV origins','notes/IDEAS.md, requested direction/marathon notes, data/research-map.json and exact helper scripts for overlap/verification',str(M3)],delegation='Two read-only reviewers; no writes or target computation. One computing worker, standard library only.',prior='All nine already exposed; known no doubles, flatness, opening tree, rejoin/isomorphs, mod101 and marathon3 outcomes. No fresh/heldout target claim.',restrictions='Only worktree writes/tmp/cache, no private fixture or historical answer, broad scratch/results/raw/truth search, game/saves/login/download/install/contact/external posting, other-process intervention, settings or power/event logs. Requested branch push only.',gate='Exact-plaintext owner gate preserved;0 fitted unknown Eye keys,0 gate credit.'))
    put('CATALOG.json',[dict(id=x[0],persona=x[1],hypothesis=x[2],test=x[3],overlap=x[4],run_rank=x[5],novelty=x[6],status='RUN' if x[5] else 'NOT RUN',new_coverage=bool(x[5])) for x in CAT])
    put('PROTOCOL.json',dict(frozen_utc=utc(),seed=SEED,B=B,reference=TRAIN,ideas=24,run=12,cap_seconds_per_idea=1200,total_awake_cap=12600,selection='Subjective cheapness times plausibility, explicit run_rank in catalog; exact syntax/capacity preflights precede statistical screens.',common_label_null='One uniform83-label permutation applied to every message and every published sparse-map edge. Exactly preserves all equality relations, counts up to the same renaming, no doubles, opening tree, every isomorph, lengths, recurrence and geometry. Tests literal numeric/pupil meaning only.',tails='Independent128 reference scales;max absolute standardized cells within idea except declared lower MDL/complexity and upper F1/P3 tails;1023 test permutations. Bonferroni12 over all executed ideas. Statistical leads remain UNCLEAR without independent structural/predictive evidence.',S1='Frozen all published five-map spans, known opening and first divergence, and every maximal length>=12 strength>=3 isomorph in both orientations. Euler randomize only complementary intervals including fixed endpoints; preserve directed bigram counts exactly. Report degeneracy/power.',failure='Exact parser failure or no credible new evidence=NOTHING;unresolved access/power/numerical lead=UNCLEAR;readable exact reencryption or independently confirmed new structural break=SIGNAL. No numerical p alone is SIGNAL.',literal='No literal decoder is run;grammar/codelength/symmetry/feature tests cannot supply plaintext.',execution='One computation worker;two read-only novelty reviewers. No external research or installations.'))
    print(json.dumps(d))
RUNNERS={k[4:]:v for k,v in list(globals().items()) if k.startswith('run_') and callable(v)}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['setup','run']);p.add_argument('id',nargs='?');a=p.parse_args()
    if a.command=='setup':setup()
    else:
        assert (OUT/'PROTOCOL.json').exists();RUNNERS[a.id]()
