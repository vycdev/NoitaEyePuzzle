"""Plaintext-side copy-origin calibration, without ciphertext or puzzle fitting."""
from m111_1233_common import *
from functools import lru_cache
@lru_cache(None)
def corpus(lang):
    rows=[]
    for b in read(R/'SOURCES1233.json')['books']:
        if b['language']!=lang:continue
        raw=(ROOT/b['body']['path']).read_text();s=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',raw.lower()).encode('ascii','ignore').decode()).strip()
        rows.append((b['book'],s))
    return rows
def windows():return read(G/'pins/SKELETON1225.json')['windows']
def raw_source(lang,seed):
    rng=random.Random(seed);pt=[];prov=[]
    for n in L:
        bid,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);pt.append(s[off:off+n]);prov.append(dict(book=bid,offset=off))
    return pt,prov
def freeze():
    setup();clock('stage1_freeze');disk('stage1_freeze');pushed('RESERVATIONS1233')
    fi=read(G/'fi_pg_candidates.json');assert not fi
    dump('SOURCE_SUPPLEMENT1233',dict(utc=utc(),Finnish_Gutenberg_unreserved=0,Finnish_Runeberg_unreserved=0,catalog=pin(G/'books/pg_fi_catalog.html'),candidate_list=pin(G/'fi_pg_candidates.json'),scope='These two checked public catalogs contain no ID unreserved by the committed union. No new Finnish publication qualifies here; exercise the authorized English-only fallback.',EN_independence='Two separately numbered volumes of one work; no across-author replication claim.'))
    dump('COPYORIGIN_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),books=pin(R/'SOURCES1233.json'),seed_start=1233000000000,n=2000,windows=18,input='Fresh independent normalized A27 natural body windows at the published S3 lengths and positions; no forced ties.',categories=dict(exact='identical complete strings',near='same length, 1..3 mismatched characters or same word count and exactly one different word',pattern_only='identical complete equality pattern but nonidentical strings'),additional='For each source, index all length25,28,30,33,34 natural substrings at word starts; count duplicate strings/patterns and near-word pairs with a common stem of at least4 letters and 1..3 changed suffix characters. These are corpus-relative diagnostics, not Eye evidence.',Eye_parent_reads=0))
    checkpoint('stage1 freeze copy-origin calibration and English-only source qualification')
def main():
    setup();pushed('COPYORIGIN_FREEZE1233');tick=clock('stage1_start');disk('stage1_start');rows=[]
    for lang in sorted({b['language']for b in read(R/'SOURCES1233.json')['books']}):
        counts=[collections.Counter()for _ in windows()]
        for j in range(2000):
            if j%100==0:assert clock('calibration_draw')-tick<1500
            pt,_=raw_source(lang,1233000000000+j)
            for w,c in zip(windows(),counts):
                a=pt[w['i']][w['start']:w['end']];b=pt[w['j']][w['other_start']:w['other_end']];h=sum(x!=y for x,y in zip(a,b));wa,wb=a.split(),b.split()
                c['trials']+=1;c['exact']+=a==b;c['near']+=0<h<=3 or (len(wa)==len(wb)and sum(x!=y for x,y in zip(wa,wb))==1);c['pattern_only']+=a!=b and pattern(a)==pattern(b);c['mismatches']+=h
        natural=[]
        for bid,s in corpus(lang):
            starts=[m.start()for m in re.finditer(r'(?<![a-z])[a-z]',s)];rng=random.Random(1233000020000);rng.shuffle(starts);starts=starts[:10000];blocks=[]
            for n in sorted({w['length']for w in windows()}):
                strings=collections.Counter(s[o:o+n]for o in starts if o+n<len(s));pats=collections.Counter(pattern(s[o:o+n])for o in starts if o+n<len(s));ex=sum(v*(v-1)//2 for v in strings.values());pa=sum(v*(v-1)//2 for v in pats.values());blocks.append(dict(length=n,windows=sum(strings.values()),exact_pairs=ex,pattern_only_pairs=pa-ex))
            words=collections.Counter(re.findall('[a-z]{5,}',s));stem=collections.defaultdict(list)
            for w in words:stem[w[:4]].append(w)
            pairs=[]
            for group in stem.values():
                for a,b in itertools.combinations(group,2):
                    k=next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
                    if k>=4 and max(len(a),len(b))-k<=3:pairs.append((a,b))
            natural.append(dict(book=bid,natural_windows=blocks,suffix_pair_types=len(pairs),suffix_pair_examples=pairs[:12]))
        rows.append(dict(language=lang,window_counts=[dict(clause=w['clause'],length=w['length'],**c)for w,c in zip(windows(),counts)],natural=natural))
    dump('COPYORIGIN1233',dict(utc=utc(),rows=rows,design_input='Untied natural windows seldom repeat at the exact coordinates. Refrain/template mechanisms must introduce a source relationship explicitly. Changed word endings are not assumed to preserve the entire character equality pattern. Pattern copies are a mechanism to test, not proof of plaintext identity.',seconds=clock('stage1_complete')-tick,Eye_parent_reads=0))
    checkpoint('stage1 natural repeat and suffix calibration complete')
if __name__=='__main__':globals()[sys.argv[1]]()
