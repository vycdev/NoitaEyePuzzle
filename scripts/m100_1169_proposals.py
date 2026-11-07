"""Persona and exact encoder catalogue, checked against committed records."""
from m100_1169_common import *
def audit():
    files=subprocess.check_output(['git','ls-files','results/*/PERSONAS*.json','results/*/KILL_TABLE*.json'],text=True).splitlines()
    files += ['notes/IDEAS.md','data/research-map.json']
    files += ['results/famdiv2_1148_20261106/CLASSDEF1148.json','results/famdiv3_1150_20261106/CLASSDEF1150.json','results/famdiv3b_1153_20261106/CLASSDEF1153.json']
    files=[p for p in files if not any(x in p for x in ('zsucc','tcpath','marathon100'))]
    texts={p:(ROOT/p).read_text() for p in files if (ROOT/p).exists()}
    # Every committed historical PERSONAS blob, including superseded revisions.
    pf=[p for p in files if '/PERSONAS' in p];seen=set();historical=[]
    for line in subprocess.check_output(['git','rev-list','--objects','--all','--',*pf],text=True).splitlines():
        if ' ' not in line:continue
        sha,p=line.split(' ',1)
        if p not in pf or sha in seen:continue
        seen.add(sha);s=subprocess.check_output(['git','cat-file','blob',sha]).decode();texts['git:'+sha+':'+p]=s;historical.append(dict(path=p,git_blob=sha))
    def hits(terms):
        out=[]
        for term in terms:
            rr=[]
            for p,s in texts.items():
                found=[(i+1,l[:420]) for i,l in enumerate(s.splitlines()) if term.lower() in l.lower()]
                if found:rr.append(dict(path=p,count=len(found),examples=found[:1]))
            out.append(dict(term=term,matching_files=len(rr),hits=sum(r['count'] for r in rr),examples=rr[:4]))
        return out
    personas=[('muon spin-rotation spectroscopist',['muon','spin-rotation spectroscop'],'Separates a finite set of reversible pulse maps from coordinate calibration.'),('diatom frustule morphometrician',['diatom','frustule','morphometrician'],'Distinguishes repeated local shape codes from a global correspondence of labels.'),('glass harmonica acoustician',['glass harmonica','harmonica acoustician'],'Uses interval cutting and register alignment rather than a frequency score.'),('insect wing-vein developmental anatomist',['wing-vein','developmental anatomist'],'Tests hierarchical branching maps and their exact inverses.'),('spherulite nucleation kinetician',['spherulite','nucleation kinetician'],'Separates mechanical mixtures from their observable output support.')]
    pr=[]
    for title,stems,bg in personas:
        h=hits([title,*stems]);pr.append(dict(name=title,occupation_stems=stems,background=bg,audit=h,unused=all(x['hits']==0 for x in h)))
    assert all(p['unused'] for p in pr),pr
    write(R/'PERSONAS1169.json',dict(personas=pr,one_executor_perspectives=True,historical_persona_blobs=historical,audit_files=[pin(ROOT/p) for p in files if (ROOT/p).exists()],scope='New professional domains, not additional agents. Literal title and specific occupation stems checked in every committed PERSONAS revision plus ledger/map/kill definitions.'))
    live=[
    ('TRIADIC17','NEW_AXIS',3,'Four independently keyed S3 permutations act on the four base3 digits of x<81;81,82 stay fixed. Add an independently keyed w mod83. Seventeen independent phase tuples.', '1296*83','Branch on one finite phase-map catalogue: each observation intersects legal 27-point image bitsets. At most107568 maps per phase;1027 intersections; no plaintext search.','A81 digit-product automorphism completed by two fixed points; differs from coordinate transposition and quinary digit addition, and from the pair-wreath action1061.',['triadic digit','digit-product automorphism','TRIADIC17','digitwise','wreath']),
    ('TOFFOLI19','NEW_AXIS',0,'For x<64, output bit j is x_j XOR (k_j AND product(x_i,i<j)), j=0..5, with empty product1. For64..82 use x. Add w mod83. Nineteen independent k in0..63,w in0..82.', '64*83','Enumerate5312 phase maps and intersect exact image bitsets. Triangular equations invert from low bits upward. Full-size cost linear in1027 after catalogue.','Nested Boolean monomial gates inside a64-point block with19 sentinels; no Feistel cycle-walk or additive state update.',['Toffoli','Boolean monomial','triangular Boolean','TOFFOLI19']),
    ('CUTEX13','NEW_AXIS',2,'Choose1<=i<j<=82. Move interval[i,j) before[0,i), retain[j,83): output x+j-i if x<i, x-i if i<=x<j, else x. Add w mod83. Thirteen independent cut/shift triples.', '3321*83','Enumerate275643 phase maps; quotient equal 27-point maps, then exact image intersection. The two-cut branch never grows with source length.','Discrete three-interval exchange keyed per phase, distinct from per-letter prefix reversal and a single full rotation.',['interval exchange','CUTEX13','two-cut exchange','prefix reversal']),
    ('POLEFIX17','EXTENSION',4,'Choose p,w inF83. Output inv0(x-p)+w, inv0(0)=0, inv0(z)=z^-1 otherwise. Seventeen independent pairs. Poles inside the A27 bank are explicitly legal.', '83*83','Enumerate6889 phase maps; exact intersections. The exceptional pole is a genuine83rd permutation point, not an omitted undefined value.','Extension of1158 projective phases: zero-completed inverse has a finite exceptional value at a bank pole, whereas1158 forbids bank poles; slope fixed1. No general new rational-map axis.',['pole completion','POLEFIX17','PROJECTIVE13'])]
    dead=[
    ('NEGABASE32','NEW_AXIS',1,32,'For each permuted source rank a, compute the canonical base(-2) representation of a+1, emit unary bit-length (1 repeated length then0), then the big-endian representation. Concatenate, append1, pad0 to5bits, emit5-bit ranks. Source length supplied.','Negative positional numeration and variable sign weights.',['negabinary','negative positional','base(-2)']),
    ('PELL3','NEW_AXIS',4,3,'Represent permuted rank a+1 greedily in weights12,5,2,1, with digits0..2; emit exactly4 raw trits. Decoder evaluates and requires canonical replay.','Pell/Ostrowski bounded numeration, with no radix packing.',['Pell numeration','Ostrowski','PELL3']),
    ('COXETER5','NEW_AXIS',0,5,'Choose the a-th of first27 lexicographic permutations of five objects. Starting at identity, bubble-sort toward that permutation with the leftmost needed adjacent swap; emit swap index0..3, then separator4. Decode by applying swaps and finding the permutation rank.','Reduced adjacent-reflection words, not Lehmer digits or a sorted source block.',['Coxeter word','COXETER5','Schubert']),
    ('FUBINI5','NEW_AXIS',1,5,'Order all length5 strings whose used alphabet is exactly0..k-1 for some k<=5, lexicographically; use first27 strings as codewords for permuted A27 ranks. Emit five raw digits0..4 per rank.','Ordered-set-partition (Fubini) words as a literal source code.',['Fubini','ordered-set-partition','FUBINI5']),
    ('NCROSS6','NEW_AXIS',3,6,'Enumerate restricted-growth words of length6, max symbol<=5; retain exactly words with no a<b<c<d having w[a]=w[c]!=w[b]=w[d]. Use first27 lexicographic words as six-digit codewords.','Noncrossing set partitions, distinct from arbitrary equality-pattern statistics or Dyck serialization.',['noncrossing partition','NCROSS6','noncrossing set']),
    ('FUSS2','NEW_AXIS',4,2,'Enumerate full ordered ternary trees with5 internal vertices by lexicographic preorder 1(internal),0(leaf); take first27 of273 trees. Emit16 raw bits per permuted source rank.','Fuss-Catalan ternary-tree source code; binary Dyck and Motzkin codes are nearest prior.',['Fuss-Catalan','FUSS2','ternary-tree source']),
    ('GOLAY81','EXTENSION',0,81,'Write each permuted source rank in three trits as a degree2 polynomial overF3. Multiply by g(X)=2+X^2+2X^3+X^4+X^5. Emit the eight resulting coefficient trits in two groups of4, each packed base3. Decode by polynomial division and exact re-encoding.','A fixed cyclic-check polynomial and four-trit packing; broad error-control coding and81 support are prior.',['GOLAY81','cyclic-check','error-control']),
    ('HAMMING64','EXTENSION',2,64,'Place the five bits of a permuted A27 rank at positions3,5,6,7,9 in a9bit word; even parity at1,2,4,8. Append three zero bits and emit two6bit groups. Decoder checks syndrome and padding.','Shortened parity-check serialization; broad Hamming/binary packing are prior.',['HAMMING64','shortened Hamming','Hamming']),
    ('FANOEDGE7','EXTENSION',3,7,'Enumerate directed distinct-vertex pairs(u,v) of seven Fano point labels lexicographically; assign first27 pairs to permuted A27 ranks and emit two raw7-ary coordinates.','Directed-incidence serialization, not the prior Fano card dynamics; fixed support proof reused.',['FANOEDGE7','Fano','directed-incidence']),
    ('INVERSEQUENCE5','EXTENSION',1,5,'Enumerate inversion sequences e_1..e_5 with0<=e_i<i lexicographically; assign first27 to permuted A27 ranks. Emit five raw0..4digits per source character.','Inversion-sequence code, a nearby permutation-index extension rather than a new counting theorem.',['INVERSEQUENCE5','inversion sequence','Lehmer'])]
    rows=[]
    for ident,new,persona,rule,k,dec,axis,terms in live:
        count=math.prod(map(int,k.split('*')));P={'TRIADIC17':17,'TOFFOLI19':19,'CUTEX13':13,'POLEFIX17':17}[ident]
        rows.append(dict(id=ident,novelty=new,persona=personas[persona][0],encrypter=rule+' Common B[a]=(a+1)^5 mod83. Phase=t modP before49, (t-ALIGN[b]) modP afterwards; apply fixed public C_b after49. Reset each body.',key_space=f'({k})^{P}',mechanical_bits=P*math.log2(count),naming_bits=0,bits_to_deduce=P*math.log2(count),support_upper=83,decoder=dec,axis=axis,nearest_prior_review=hits(terms),naming_scope='Fixed public A27 order, numeric glyph coordinates and body charts. No unknown global glyph permutation; no83! gauge waiver.',copy_prediction='Aligned copied source ranks use identical phase maps. C_j o C_i^-1 is one exact relabelling on each entire34-cell copied span, for every legal key.'))
    for ident,new,persona,q,rule,axis,terms in dead:
        mc=math.factorial(27);nc=math.factorial(83)//math.factorial(83-q)
        rows.append(dict(id=ident,novelty=new,persona=personas[persona][0],encrypter=rule+' Key: one A27 rank permutation plus one injective embedding of the fixed output ranks into83 glyphs, held for every body and clock.',key_space=f'27! *83!/(83-{q})!',mechanical_bits=math.log2(mc),naming_bits=math.log2(nc),bits_to_deduce=math.log2(mc*nc),support_upper=q,decoder='Branch on finite source-code assignments and output embedding; parse fixed blocks or codewords and require canonical re-encoding. Parsing is linear in1027 but the unknown dictionary could be expensive; this proposal must first pass support.',axis=axis,nearest_prior_review=hits(terms),copy_prediction='Repeated codewords can preserve copied blocks at compatible coding boundaries; no noncommutation claim until the ordered screens.'))
    assert len(rows)==14 and sum(r['novelty']=='NEW_AXIS' for r in rows)>=7
    write(R/'PROPOSALS1169.json',dict(count=len(rows),new_axes=sum(r['novelty']=='NEW_AXIS' for r in rows),proposals=rows,novelty_scope='Scoped complete encoder/representation axes in the committed corpus; inherited source grammar, alignment, charts, polynomial bank and numeric naming credited. No worldwide novelty claim; local structural claims need no external literature lookup.'))
    return rows
if __name__=='__main__':audit()
