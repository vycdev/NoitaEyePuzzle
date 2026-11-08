"""Frozen wider-prior COLRED bands; independent source and physical encrypter."""
import gc, hashlib, json, math, random, re, sys
from cr1197_common import *
import numpy as np
from cr1197_stat import geometry,eligible,statistic,legal_random_packet
from cr1197_sources import ALPHABETS,body_text,normalize,Segmented,Continuous,assert_tree
from cr1197_cipher import draw,encode

NAMES,FORKS,EDGES=geometry()
CELLS=np.array(eligible(9,FORKS,EDGES),dtype=np.int32)
A,B,T,D=CELLS.T
MASKS=np.array([np.ones(len(A),bool)]+[(D>lo)&(D<=hi) for lo,hi in [(0,4),(4,8),(8,16),(16,24),(24,36),(36,48)]]+
              [np.array([NAMES[a].startswith('east')==NAMES[b].startswith('east') for a,b in zip(A,B)]),
               np.array([NAMES[a].startswith('east')!=NAMES[b].startswith('east') for a,b in zip(A,B)]),
               B<3,(A<3)&(B>=3),A>=3])
FEATURES=['K','d1_4','d5_8','d9_16','d17_24','d25_36','d37_48','same_side','cross_side','A_A','A_B','B_B']

def features(rows):
    p=np.asarray(rows);hits=p[A,T]==p[B,T]
    return np.count_nonzero(MASKS & hits,axis=1).astype(int)

def coded(rows,abc):return [[abc.index(ch) for ch in row] for row in rows]

def freeze():
    books=json.loads((OUT/'SOURCES1197.json').read_text())['books']
    cells=[]
    for book in books:
        for alphabet in ALPHABETS:
            for law in ['segmented','continuous']:
                cells.append(dict(book=book['book'],language=book['language'],role=book['role'],alphabet=alphabet,law=law))
    for i,lang in [(174,'EN'),(10492,'FI')]:
        for alphabet in ALPHABETS:
            for law in ['segmented','continuous']:
                cells.append(dict(book=i,language=lang,role='word_list',alphabet=alphabet,law=law))
    for b in books:
        if b['role']=='prose':cells.append(dict(book=b['book'],language=b['language'],role='BANK1193',alphabet='A27',law='segmented'))
    for i,c in enumerate(cells):c.update(id=f'cell{i:03d}',seed_start=1197100000+i*1000,n=200)
    dump('PANEL_FREEZE1197',dict(utc=utc(),cells=cells,pilot_books=[174,10492],pilot_n_per_book_per_class=20,
         power_rule='K-only midpoint of other-book class means; >=16/20 in EACH class in EACH book, separately T0 vs uniform83 and T0 vs M1-6. No Eye thresholds used.',
         main_rule='Eye K strictly below empirical 1% inverted-CDF quantile. ROBUST_LOW iff every nonempty natural-prose book/alphabet/law cell is low AND all48 planned natural-prose cells have200 draws; PRIOR_SENSITIVE iff some completed natural-prose cells low; NOT_LOW iff none.',
         empirical_percentile='100*count(K<=Eye K)/200, with ties also reported; raw descriptive finite-draw percentile, no independent-pair p-value.',
         empty_continuous_rule='A zero-support finite corpus/tree cell is EMPTY_SOURCE_SUPPORT, not a sampled band or evidence of low K. Count it explicitly; do not silently substitute spliced text for continuous windows.',
         segmented='Independent word-boundary suffixes at every tree fork; separate literal E1/W1 mask blocks. All post49 copied blocks are outside this statistic.',
         continuous='Nine single unedited normalized49-character corpus windows, conditioned on exact36-pair public opening tree via finite prefix index. Uniform choices of admissible prefix nodes and distinct next-character branches, then uniform occurrence per branch. May begin midword. E1/W1 postfork mask is not imposed.',
         non_prose='PG1322 verse; sorted unique token lists from PG174/10492; committed A27 BANK1193 nine-body C12 openings inserted over tree-sharing book continuations. Diagnostic books FR/DE are not in natural EN/FI verdict.',
         stretch='M1-6 on same main packets; numeric tau0..5, q entries for declared alphabet, no ciphertext-mask conditioning; pre49 physical permutation only. A26/A30 are explicitly alphabet diagnostic extensions of A27 decoder.',
         feature_order=FEATURES,source=pin(OUT/'SOURCES1197.json'),
         code=[pin(ROOT/'scripts'/n) for n in ['cr1197_panel.py','cr1197_sources.py','cr1197_stat.py','cr1197_cipher.py']],
         bank=pin(ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl')))

def pilot():
    clock('stage2_pilot')
    freeze=json.loads((OUT/'PANEL_FREEZE1197.json').read_text());bybook={}
    for j,book in enumerate(freeze['pilot_books']):
        text,starts=normalize(body_text(book),'A27');src=Segmented(text,starts);arr=[]
        for i in range(20):
            rng=random.Random(1197500100+j*100+i);rows,_=src.packet(rng);p=coded(rows,ALPHABETS['A27'])
            cfg,key,sig=draw(rng,27,6);c=encode(cfg,key,sig,p)
            z=legal_random_packet(rng,83)
            cfg0,key0,sig0=draw(rng,27,1);c0=encode(cfg0,key0,sig0,p)
            assert np.array_equal(features(p),features(c0))
            reference=statistic(c0)
            assert features(c0).tolist()==[reference['K'],*reference['Kd'],reference['side']['same'][0],reference['side']['cross'][0],*[reference['subtree'][s][0] for s in ['A_A','A_B','B_B']]]
            arr.append([features(c0).tolist(),features(z).tolist(),features(c).tolist()])
        bybook[str(book)]=arr
    tests=[]
    for book,rows in bybook.items():
        other=next(v for k,v in bybook.items() if k!=book)
        for cls,label in [(1,'uniform83'),(2,'M1_6')]:
            threshold=(np.mean([r[0][0] for r in other])+np.mean([r[cls][0] for r in other]))/2
            true=int(sum(r[0][0]>threshold for r in rows));null=int(sum(r[cls][0]<=threshold for r in rows))
            tests.append(dict(book=int(book),against=label,threshold=float(threshold),T0_correct=true,control_correct=null,pass_=true>=16 and null>=16))
    status='POWERED1197' if all(x['pass_'] for x in tests) else 'UNPOWERED1197'
    dump('PILOT1197',dict(utc=utc(),status=status,tests=tests,draws=bybook,independent_cipher_and_scalar_feature_checks=40))
    print(status,tests,flush=True)

def summary(a,eye):
    a=np.asarray(a,dtype=int)
    def one(col,value):
        return dict(mean=float(col.mean()),min=int(col.min()),max=int(col.max()),
                    q01=int(np.quantile(col,.01,method='inverted_cdf')),
                    q99=int(np.quantile(col,.99,method='inverted_cdf')),
                    eye=value,eye_percentile_le=100*float(np.mean(col<=value)),
                    below_eye=int(np.count_nonzero(col<value)),ties=int(np.count_nonzero(col==value)))
    return dict(K=one(a[:,0],eye[0]),late25_48=one(a[:,5]+a[:,6],eye[5]+eye[6]),
                cross_subtree=one(a[:,10],eye[10]),feature_means=a.mean(0).tolist(),
                feature_q01=np.quantile(a,.01,axis=0,method='inverted_cdf').astype(int).tolist(),
                feature_q99=np.quantile(a,.99,axis=0,method='inverted_cdf').astype(int).tolist())

def main_panel():
    clock('stage2_main')
    assert json.loads((OUT/'PILOT1197.json').read_text())['status']=='POWERED1197'
    freeze=json.loads((OUT/'PANEL_FREEZE1197.json').read_text())
    e=json.loads((OUT/'EYE_COLUMN1197.json').read_text());eye=[e['K'],*e['Kd'],e['side']['same'][0],e['side']['cross'][0],*[e['subtree'][s][0] for s in ['A_A','A_B','B_B']]]
    bank=[json.loads(x) for x in (ROOT/'results/marathon104_1193_20261108/BANK1193.jsonl').read_text().splitlines()]
    bank=[x for x in bank if x['alphabet']=='A27']
    rows=[];cached=None;src0=src1=None;text=None
    for cell in freeze['cells']:
        cache=(cell['book'],cell['alphabet'],cell['role']=='word_list')
        if cache!=cached:
            src0=src1=None;gc.collect()
            raw=body_text(cell['book'])
            if cell['role']=='word_list':
                words=re.findall(r'[a-zåäö]+',raw.lower());raw=' '.join(sorted(set(words)))
            text,starts=normalize(raw,cell['alphabet']);src0=Segmented(text,starts);cached=cache
        src=src0
        if cell['law']=='continuous':
            if src1 is None:src1=Continuous(text)
            src=src1
        if cell['law']=='continuous' and not src.support['root_pairs']:
            row=cell|dict(status='EMPTY_SOURCE_SUPPORT',support=src.support)
            rows.append(row);dump('PANEL_PROGRESS1197',dict(rows=rows,complete=False))
            print('EMPTY',cell,src.support,flush=True);continue
        features0=[];features1=[];examples=[]
        for i in range(cell['n']):
            rng=random.Random(cell['seed_start']+i);p,prov=src.packet(rng)
            if cell['role']=='BANK1193':
                entry=rng.choice(bank);p=[entry['letters'][j]+p[j][len(entry['letters'][j]):] for j in range(9)];assert_tree(p)
            p=coded(p,ALPHABETS[cell['alphabet']]);q=len(ALPHABETS[cell['alphabet']])
            cfg0,key0,sig0=draw(rng,q,1);ct0=encode(cfg0,key0,sig0,p,q)
            v=features(ct0);assert np.array_equal(v,features(p))
            cfg1,key1,sig1=draw(rng,q,6);ct1=encode(cfg1,key1,sig1,p,q)
            features0.append(v.tolist());features1.append(features(ct1).tolist())
            if i<2:examples.append(dict(seed=cell['seed_start']+i,provenance=prov))
        path=BULK/f'outputs/{cell["id"]}.npz'
        np.savez_compressed(path,T0=np.array(features0,dtype=np.int16),M1_6=np.array(features1,dtype=np.int16))
        s0=summary(features0,eye);s1=summary(features1,eye)
        row=cell|dict(status='COMPLETE',T0=s0,M1_6=s1,eye_low=s0['K']['eye']<s0['K']['q01'],
                      bulk=pin(path),examples=examples,
                      support=src.support if isinstance(src,Continuous) else None)
        rows.append(row);dump('PANEL_PROGRESS1197',dict(rows=rows,complete=False))
        print('CELL',cell['id'],cell['book'],cell['alphabet'],cell['law'],cell['role'],s0['K'],flush=True)
    natural=[r for r in rows if r['role']=='prose' and r['status']=='COMPLETE']
    low=[r['id'] for r in natural if r['eye_low']];notlow=[r['id'] for r in natural if not r['eye_low']]
    verdict='ROBUST_LOW' if len(natural)==48 and len(low)==48 else 'PRIOR_SENSITIVE' if low else 'NOT_LOW'
    dump('PANEL1197',dict(utc=utc(),verdict=verdict,rows=rows,natural_completed=len(natural),natural_planned=48,
                        natural_low=low,natural_not_low=notlow,
                        empty_cells=[r['id'] for r in rows if r['status']!='COMPLETE'],
                        panel_complete=all(r['status']=='COMPLETE' for r in rows),
                        total_T0_draws=sum(r['n'] for r in rows if r['status']=='COMPLETE'),
                        stretch_same_draw_count=True))
    clock('stage2_main_complete');print('VERDICT',verdict,'NOT_LOW',notlow,flush=True)

if __name__=='__main__':
    {'freeze':freeze,'pilot':pilot,'main':main_panel}[sys.argv[1]]()
