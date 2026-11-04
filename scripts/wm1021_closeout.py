"""Independent saved-source, puzzle-certificate and null replay; no search."""
from wm1021_common import *
from wm1021_regenerate import strong
from wm1021_designs import known, invert

def main():
    clock('stage5_gate_null_replay_before')
    began=time.monotonic()
    from wm1021_plants import make
    from wm1021_physical import decode, encrypt
    from wm1021_gate import published
    published()
    gate=read(R/'GATE1021.json');proto=read(R/'EYE_RUN1021.json')
    sealed=read(G/'gate_results_sealed.json');result=read(R/'GATE_RESULT1021.json')
    import types
    checker=types.ModuleType('wm_replay_checker')
    src=(ROOT/'scripts/tq1011_certificate.py').read_text().replace('from tq1011_common import *','from wm1021_common import *').replace('from tol1001_physical import','from wm1021_physical import')
    exec(compile(src,'unchanged_1011_certificate','exec'),checker.__dict__)
    scientific=lambda z:{k:v for k,v in z.items()if not k.endswith('_seconds')}
    records=[]
    for i,book in enumerate(read(R/'GATE_SOURCES1021.json')['books']):
        assert sha(ROOT/book['path'])==book['normalized_sha256']
        ans,ct=make((ROOT/book['path']).read_text(),27,gate['plant_seeds'][i],spec=gate['design'])
        ans['book']=book;saved=read(G/'answers'/f'GATE_p{i}.json')
        assert digest(scientific(ans))==digest(scientific(saved))
        p=read(G/'inputs'/f'GATE_p{i}.json');assert p['ciphertext']==ct
        crib=[r[:n]for r,n in zip(ans['original'],SHAPE)]
        rng=random.Random(gate['crib_error_seeds'][i])
        for row in crib:
            a=row[-1];choices=[b for b in range(27)if b!=a and not any(ABC[27][a]in g and ABC[27][b]in g for g in ['vw','ck'])]
            row[-1]=rng.choice(choices)
        full=[r+[-1]*(n-len(r))for r,n in zip(crib,L)]
        assert known(full,SHAPE,gate['design'])==p['crib']
        for j in range(2):
            assert strong(ct,gate['null_seeds'][2*i+j])==read(G/'inputs'/f'GATE_p{i}_null{j}.json')['ciphertext']
        h=next(z for z in sealed if z['summary']['tag']==f'GATE_p{i}_plant')['hits'][0]
        text=decode('M61_A4',h['w'],h['q'],ct,27)
        assert encrypt('M61_A4',h['w'],h['q'],text,27)==ct
        original=[invert(row,gate['design'])for row in text]
        correct=sum(a==b for a,b in zip(flatten(original),flatten(ans['original'])))
        cert=checker.certificate(dict(w=h['w'],q=h['q'],text=text),ans,ct,27)
        assert cert==result['grades'][i]['certificate']and checker.passes(cert)
        assert correct==cert['correct']and correct/1027>=.98
        residual_original=[(b,j)for b,(x,y)in enumerate(zip(ans['original'],original))for j,(a,c)in enumerate(zip(x,y))if a!=c]
        records.append(dict(i=i,exact_seed_source_key_text_ciphertext=True,exact_crib=True,two_nulls_exact=True,
            correct_original=correct,certificate_status=cert['status'],certificate_equal=True,
            original_residual_coordinates=residual_original))
    parent=read(G/'EYE_INPUT1021.json')['ciphertext'];eye=[]
    for i,seed in enumerate(proto['null_seeds']):
        rebuilt=strong(parent,seed);saved=read(G/f'EYE_NULL1021_{i}.json')
        assert rebuilt==saved['ciphertext']and seed==saved['seed']
        eye.append(dict(i=i,seed=seed,exact=True,sha256=digest(rebuilt)))
    write(R/'FINAL_REPLAY1021.json',dict(passed=True,gate_plants=4,gate_nulls=8,Eye_parent_nulls=4,
        grades=records,eye_nulls=eye,unchanged_certificate_source_sha256=sha(ROOT/'scripts/tq1011_certificate.py'),
        no_native_search=True,no_Eye_candidate_or_answer_used=True))
    # The Eye runner occupies the other worker for this whole replay interval.
    duration=time.monotonic()-began
    overlap=read(G/'overlap.json');overlap.append(duration);write(G/'overlap.json',overlap)
    clock('stage5_gate_null_replay_checkpoint',gate_plants=4,nulls=12,overlap_charged=duration)

if __name__=='__main__':main()
