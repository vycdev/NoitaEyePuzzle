"""Independent receipt checks for the frozen puzzle practice benchmark."""
from eg1279_generator import *
from fractions import Fraction

def pattern(row):
    first={};return tuple(first.setdefault(v,k) for k,v in enumerate(row))

def exhaustive_detector(ct):
    # Equality-pattern signatures rather than the native pair of glyph maps.
    cut=[max([0]+[lcp(ct[i],ct[j]) for i in range(j)]) for j in range(9)]
    hits=[]
    for i,j in itertools.combinations(range(9),2):
        for d in range(1-L[i],L[j]):
            begin=max(cut[i],cut[j]-d);end=min(L[i],L[j]-d)
            for s in range(begin,end-23):
                if pattern(ct[i][s:s+24])!=pattern(ct[j][s+d:s+d+24]):continue
                t=s+24
                while t<end and pattern(ct[i][s:t+1])==pattern(ct[j][s+d:t+d+1]):t+=1
                left,right=ct[i][s:t],ct[j][s+d:t+d]
                if t-s-len(set(left))<3 or 4*sum(a==b for a,b in zip(left,right))>t-s:continue
                if s>begin and pattern(ct[i][s-1:t])==pattern(ct[j][s+d-1:t+d]):continue
                hits.append((i,s,j,s+d,t-s))
    return sorted(hits)

def run():
    clock('replay_before');proto=read(R/'PROTOCOL.json');measure=read(R/'MEASUREMENTS.json');g=geometry()['S3']
    assert measure['complete'] and len(measure['records'])==320
    for p in proto['code_pins']:assert pin(ROOT/p['path'])==p
    samples=[];checked=0;independent_tallies=[]
    for row in measure['records']:
        p=G/'plants'/f"{row['language']}_{row['model']}_{row['law']}_{row['index']}.json";plant=read(p);solver,answer=plant['solver'],plant['answer'];ct=solver['ciphertext'];pt=answer['plaintext']
        assert list(map(len,ct))==L and set(solver)=={'ciphertext','n','a','readers','body_order','openings','detected_windows'}
        assert all(pt[a[0]][a[1]]==pt[b[0]][b[1]] for a,b in g['fixed_background']+g['retained_copy_equalities'])
        assert all(v['before']!=v['after'] and pt[v['body']][v['position']]==v['after'] for v in answer['source']['changes'])
        # Enumerate pairs directly, then deduplicate(earlier clock,glyph).
        events=set()
        for i,j in itertools.permutations(range(9),2):
            for t in range(min(len(ct[i]),len(ct[j])-1)):
                if ct[i][t]==ct[j][t+1]:events.add((t,ct[i][t]))
        assert len(events)==row['adjacent']
        cells=[(i,j,t) for i,j,l in DEDUP for t in range(l,l+16)]
        assert sum(ct[i][t]==ct[j][t] for i,j,t in cells)==row['primary']
        if row['language']=='en' and row['model']=='P' and row['index']==0:
            expected=exhaustive_detector(ct);actual=sorted((w['i'],w['s'],w['j'],w['t'],w['n']) for w in solver['detected_windows']);assert expected==actual
            samples.append(dict(law=row['law'],detected_windows=len(expected),independent_signature_scan=True))
        checked+=sum(L)
    # All percentiles recomputed with exact rational interpolation.
    for arm in measure['arms']:
        rows=[r for r in measure['records'] if all(r[k]==arm[k] for k in ('language','model','law'))]
        for k,values in arm['statistics'].items():
            v=sorted(r[k] for r in rows);expected=[]
            for p in (Fraction(1,20),Fraction(1,2),Fraction(19,20)):
                at=(len(v)-1)*p;lo=at.numerator//at.denominator;hi=math.ceil(at);expected.append(float(v[lo]+(at-lo)*(v[hi]-v[lo])))
            assert all(abs(a-b)<1e-10 for a,b in zip(expected,values))
        independent_tallies.append(dict(language=arm['language'],model=arm['model'],law=arm['law'],n=20))
    dev=read(R/'DEV_MANIFEST.json');corpus=corpora()
    for case in dev['cases']:
        assert pin(ROOT/case['solver']['path'])==case['solver'] and pin(ROOT/case['answer']['path'])==case['answer']
        old=read(ROOT/case['answer']['path']);solver,answer=packet(old['law'],old['language'],old['model'],old['seed'],corpus,old['book_index']);answer['verification']=roundtrip(solver,answer)
        # The frozen narrow-law sampler returns tuple-valued pull rows; JSON
        # stores those rows as lists. Compare the actual serialized schema.
        assert solver==read(ROOT/case['solver']['path']) and json.loads(json.dumps(answer))==old
    dump('REPLAY',dict(passed=True,main_packets=320,source_and_adjacent_cells=checked,independent_primary_cells=320*80,independent_signature_detectors=samples,all96_quantile_triples_replayed=True,arms=independent_tallies,dev_seed_replays=4,dev_answers_sha256_verified=4,all_frozen_code_pins_match=True,eye_decoder=False,eye_key_fit=False))
    clock('replay_checkpoint',passed=True,packets=320,dev_replays=4)
if __name__=='__main__':run()
