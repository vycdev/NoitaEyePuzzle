"""Ordered COUNTGATE, unary motif,1054 and universal-prefix admission."""
from m96_1141_source import *
import ctypes
def arr(v):return (ctypes.c_int*len(v))(*v)
def prepare_metrics():
    global METRICS
    src=ROOT/'scripts/m96_1141_metrics.cpp';src.write_text((ROOT/'scripts/cy1135_metrics.cpp').read_text().replace('#include "rt1065_native.cpp"',(ROOT/'scripts/rt1065_native.cpp').read_text()))
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/'metrics.dylib')],check=True)
    METRICS=ctypes.CDLL(str(G/'metrics.dylib'));METRICS.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
def structural(ct):
    c=collections.Counter(sum(ct,[]));N=sum(map(len,ct))
    return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(c),pearson=sum((c[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(c.values()))
def measures(ct):
    out=(ctypes.c_int*(8+len(COPIES)))();assert METRICS.cy_metrics(arr(sum(ct,[])),arr(L),arr(sum(map(list,COPIES),[])),len(COPIES),out)==0
    keys=['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found']
    return structural(ct)|dict(zip(keys,map(int,out[:8])))
defs(ROOT/'scripts/cy1135_measure.py',{'invariant_checks'},globals())
def novelty():
    paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json']+sorted((ROOT/'notes').glob('*MARATHON*.md'))
    texts={str(p.relative_to(ROOT)):p.read_text() for p in paths}
    terms=['blue-intensity densitometrist','ammonite suture fractal','levitation nodal-trap','embolism microtomography','exine aperture taxonomist']
    hits={s:[dict(path=p,count=len(re.findall(re.escape(s),v,re.I))) for p,v in texts.items() if re.search(re.escape(s),v,re.I)] for s in terms};assert not any(hits.values()),hits
    oldterms=['phase palette','49 independent','64 independent','copy-aligned','phase-aligned','independent phase offsets','periodic substitution','Vigenere','known copy']
    termhits={s:[dict(path=p,count=len(re.findall(re.escape(s),v,re.I))) for p,v in texts.items() if re.search(re.escape(s),v,re.I)] for s in oldterms}
    B=[bank(d['bank_recipe']) for d in DESIGNS];signatures=[tuple(sorted(b)) for b in B];assert len(set(signatures))==16
    # Stronger than different source orders: reject all affine-equivalent
    # public-bank sets. This is a design audit, never an affine key search.
    orbits=[]
    for b in B:orbits.append(min(tuple(sorted((u*x+v)%83 for x in b)) for u in range(1,83) for v in range(83)))
    assert len(set(orbits))==16,'DUPLICATE_BANK_ORBITS'
    write(R/'PERSONAS1141.json',dict(personas=PERSONAS,occupation_stems=hits,scope='Five perspectives of one executor; no subagents.',prior_note_paths=list(texts)))
    write(R/'NOVELTY1141.json',dict(status='PASS',designs=16,new_complete_rules=16,exact_duplicates=0,bank_affine_orbits_distinct=16,bank_orbit_signatures=orbits,term_hits=termhits,qualification='Scoped complete-rule novelty in the reviewed local ledger, not new abstract cipher families. Long periodic substitution, arithmetic banks, nonaffine body charts, copy-aligned clocks and independent offsets are prior primitives. All16complete public bank/P/mode rules differ; none fits a single affine naming or runs1135grammar/1130operators/M90members.',nearest_priors=[dict(step='1140',difference='83^Pactuallypaidindependenthiddenphasedials, not6806names or a public-state multiplier.'),dict(step='1135',difference='No whole-deck or parity-conjugate state action; each output has a separable independent dial.'),dict(step='1085',difference='Sourceindependentcopyalignedphasekey rather than cumulativeletterincrements plus publicbodychart.')],inputs=[pin(ROOT/'notes/IDEAS.md'),pin(ROOT/'data/research-map.json')]))
def freeze():
    clock('stage2_before')
    novelty()
    from pathlib import Path
    lane1=ROOT.with_name('NoitaEyePuzzle')
    for b in [11,84]:
        src=lane1/f'generated/fs1076/books/TRAIN{b}.txt';dst=G/f'books/TRAIN{b}.txt';dst.write_bytes(src.read_bytes())
    write(R/'PROPOSALS1141.json',dict(status='FROZEN_BEFORE_DEVELOPMENT',designs=DESIGNS,source='m96_1141_source.py exact verbatim-window constructor; one fixed key/book per case; only predeclared inequalities/no-double reject offsets. No recovery/flatness/key-domain conditioning.',development_seeds=[1141010000,1141010001],training_books=[pin(G/f'books/TRAIN{b}.txt') for b in [11,84]],legality='Independent per-dial intersections are exact necessary AND sufficient. First49E1usesdistinctdials, so every83ary49string has a legal key and named plaintext, universally, before any Eye read. MASKSATuses two differing source ranks at eight gap cells and equal source elsewhere.',matched_null='Unchanged1084strict block shuffle with first49E1/W1,36forks, original detected spans/borders and perbodyhistograms fixed; noadjacentdoubles,>=30changes, different global equalitypattern. No recovery-output conditioning.',admission_order=['COUNTGATE1141','UNARY_SCREEN1100','1054labelling_invariant','CORESCREEN2_or_own_exact49prefix','MASKSAT'],core_applicability='Affine241factandorderedkeyfiltersdo not enumerate83^Pphasekeys. Use allowed own exact universal49prefixdecision, then full projected49maskwitness. No reconstruction of Eye glyph cells.',ranking='Increasing period, then catalogue order; at most6admittedmembers. No outcome-based refill.',input_prior='Post49publicphaseoriginALIGN[b]usespublishedcopypositions. This is a strong declared layout prior; not independent confirmation of copied plaintext or a generalcipher claim.',code=[pin(ROOT/'scripts'/n) for n in ['m96_1141_models.py','m96_1141_source.py','m96_1141_countgate.py','m96_1141_admission.py']]))
    checkpoint('stage2 freeze16 paid phase designs and five unused personas')
def run():
    clock('stage2_admission_before');prepare_metrics();reports={r['label']:r for r in read(R/'COUNTGATE_DESIGNS1141.json')['reports']};rows=[]
    for d in DESIGNS:
        row=dict(id=d['id'],period=d['period'],new_complete_rule=True,countgate=reports[d['id']]['admitted'],uniform_survive49=reports[d['id']]['uniform_survive49'],cases=[])
        if not row['countgate']:row.update(verdict='COUNTGATE_REJECT',kill=['random_survivor_budget']);rows.append(row);continue
        # Dial0anddial1independent. Choose both to emit glyph0 under rank0;
        # this is an exact1100cross-body neighbouring-clock witness.
        key=[0]*d['period'];key[0]=key[1]=(-bank(d['bank_recipe'])[0])%83
        assert glyph(d,key,0,0,0)==glyph(d,key,4,1,0)
        row['unary']=dict(admits_F=True,bodies=[0,4],clocks=[0,1],source_ranks=[0,0],glyph=0,dials=key[:2])
        for i,b in enumerate([11,84]):
            seed=1141010000+i;key=key_draw(d,seed);pt,prov=source(d,key,(G/f'books/TRAIN{b}.txt').read_text()[:25000],seed)
            p=G/f'answers/development_{d["id"]}_{i}.json'
            if pt is None:
                write(p,dict(design=d,key=key,seed=seed,provenance=prov));row['cases'].append(dict(case=i,status=prov['status'],artifact=pin(p)));continue
            ct=encode(d,key,pt);assert literal(d,key,pt)==ct
            ms=measures(ct);checks=invariant_checks(ms);write(p,dict(design=d,key=key,seed=seed,plaintext=pt,ciphertext=ct,provenance=prov,metrics=ms,checks=checks))
            row['cases'].append(dict(case=i,status='WITNESS',metrics=ms,checks=checks,artifact=pin(p)))
        bad=sorted({k for c in row['cases'] for k,v in c.get('checks',{'source':False}).items() if not v})
        if bad:row.update(verdict='1054_SOURCE_CONTRACT_REJECT',kill=bad)
        else:
            row['own_exact_prefix']=dict(status='SAT_FOR_EVERY49STRING',method='Choosefixedsource0, setdialt=ct[t]-B[0]mod83 for t0..48. Dialsdistinctandfree; no numericEyeimportneeded.',CORESCREEN2='NOT_APPLICABLE_AFFINE_KEY_SPACE')
            key=[0]*d['period'];pt=[[0]*49,[0]*49]
            for t,equal in enumerate(MASK):
                if not equal:pt[1][t]=1
            ct=encode(d,key,pt);assert [a==b for a,b in zip(*ct)]==MASK and literal(d,key,pt)==ct
            mp=G/f'outputs/mask_{d["id"]}.json';write(mp,dict(key=key,plaintext=pt,ciphertext=ct))
            row['masksat']=dict(status='SAT',witness=pin(mp),full_projected49=True);row.update(verdict='ADMITTED',kill=[])
        rows.append(row);print('ADMISSION',d['id'],row['verdict'],row['kill'],flush=True)
    admitted=[r['id'] for r in rows if r['verdict']=='ADMITTED'];selected=admitted[:6]
    write(R/'KILL_TABLE1141.json',dict(status='COMPLETE',rows=rows,proposed=16,new_complete=16,exact_duplicates=0,countgate_passes=sum(r['countgate'] for r in rows),admitted=admitted,selected=selected,ranking='Increasing paidperiod thencatalogueorder; atmost6, no power-outcome refill.',synthetic_only=True,source_failure_scope='Rejects these fixed development source/design contracts only; not whole mechanism or key-space UNSAT.'))
    clock('stage2_complete',proposed=16,admitted=len(admitted),selected=selected)
    checkpoint('stage2 ordered kill table and exact49cell prefix witnesses')
if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='books':fetch_books()
    else:run()
