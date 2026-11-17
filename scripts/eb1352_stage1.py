"""Frozen tiny exhaustive calibration of the scalar puzzle bit budget."""
from eb1352_common import *
import random
import subprocess


SPECS = [(6, (3, 4)), (6, (12, 13)), (7, (7, 9)),
         (8, (4, 5)), (8, (18, 21))]
FRACTIONS = (0, .5, .75, 1)


def freeze():
    clock('stage1_before')
    obj = dict(version='eb1352-capacity-v1', seed=1352001001,
        cells=[dict(n=n, lengths=lens, law=law) for n,lens in SPECS
               for law in ('L1249','W4')], alphabet=3, language_choices=8,
        known_fractions=FRACTIONS, readers='floor(n*j/3)',
        key='all n! initial names, T0 identity, every legal T1 and T2; readers supplied',
        language='eight distinct uniform generated message pairs with exact two-letter shared opening; fixed before target key generation; no natural text',
        prediction='mu=|K| * |finite_language_matching_crib| / [n*(n-1)^(M-2)*(n-2)], M=sum(lengths)-2; all reset-prefix observations count once; exact finite-language cardinality avoids an independent-tie approximation',
        predicted_pinned='mu < 0.5 (less than half an accidental key/text pair); expected planted survivors=1+mu',
        observed_pinned='exactly one raw full key; additionally report distinct text and read-path signatures without using these to tune the rule',
        cell_score='all four known fractions agree; ten primary cells, need at least eight; also report all40 rung comparisons',
        null='shuffle each suffix independently with fixed opening, reject adjacent equal glyphs or equal two branch emissions; same crib and prediction; zero solutions or >=2 are no unique key',
        directions29=['L1249 at50% pinned','L1249 at75% pinned','W8 whole text not pinned','free whole text not pinned'],
        stage2_rule='only if >=8/10 cells AND every29 direction AND no null cell has a unique key; otherwise STOP with no83 extrapolation')
    dump('STAGE1_FREEZE',obj)
    return obj


def encrypt(text, q, key, bank):
    n=len(q);out=[]
    for row in text:
        deck=q[:];c=[]
        for x in row:
            c.append(deck[bank[x]])
            deck=[deck[(key[x][r]+1)%n] for r in range(n)]
        out.append(c)
    return out


def make(n, lengths, law, seed):
    rng=random.Random(seed);bank=[n*j//3 for j in range(3)]
    language=[]
    while len(language)<8:
        prefix=[rng.randrange(3),rng.randrange(3)]
        first,second=rng.sample(range(3),2)
        pair=[prefix+[v]+[rng.randrange(3) for _ in range(length-3)]
              for length,v in zip(lengths,(first,second))]
        if pair not in language:language.append(pair)
    identity=tuple(range(n))
    options=[[],[],[]]
    for p in itertools.permutations(range(n)):
        good=is_l1249(p) if law=='L1249' else support(p)<=4
        if good:
            for j in (1,2):
                if rowlegal(p,bank,j):options[j].append(p)
    key=[identity]+[rng.choice(options[j]) for j in (1,2)]
    q=list(range(n));rng.shuffle(q)
    target=rng.randrange(8);plain=language[target]
    ct=encrypt(plain,q,key,bank)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    assert ct[0][:2]==ct[1][:2] and ct[0][2]!=ct[1][2]
    attempts=0
    while True:
        attempts+=1
        null=[]
        for row in ct:
            suffix=row[2:];rng.shuffle(suffix);null.append(row[:2]+suffix)
        if null!=ct and all(x!=y for row in null for x,y in zip(row,row[1:])) and null[0][2]!=null[1][2]:break
        # The shortest cell can have only one admissible multiset ordering;
        # deterministic no-double resampling is then the matched fallback.
        if attempts==1000:
            null=[row[:2] for row in ct]
            for m,length in enumerate(lengths):
                while len(null[m])<length:
                    candidates=[x for x in range(n) if x!=null[m][-1] and
                                not(m==1 and len(null[m])==2 and x==null[0][2])]
                    null[m].append(rng.choice(candidates))
            assert null!=ct
            break
    cribs=[[[v if t<int(frac*len(row)) else -1 for t,v in enumerate(row)]
            for row in plain] for frac in FRACTIONS]
    return dict(n=n,a=3,law=law,bank=bank,lengths=lengths,language=language,
                target=target,q=q,key=key,ciphertexts=[ct,null],cribs=cribs,
                null_shuffle_attempts=attempts)


def serialize(p):
    lines=[f"{p['n']} 3 {int(p['law']=='W4')} 2 8 4",
           ' '.join(map(str,p['bank'])),' '.join(map(str,p['lengths']))]
    for candidate in p['language']:
        lines.extend(' '.join(map(str,row)) for row in candidate)
    for ct in p['ciphertexts']:
        lines.extend(' '.join(map(str,row)) for row in ct)
    for crib in p['cribs']:
        lines.extend(' '.join(map(str,row)) for row in crib)
    return '\n'.join(lines)+'\n'


def directions29():
    rows=json.loads((R/'COUNT_CHECKS.json').read_text())['dense_receipt_banks']
    models=json.loads((R/'LANGUAGE.json').read_text())['models']
    geo=geometry();opening_classes=sum(geo['lengths'])-109
    c_bits=math.log2(29)+(opening_classes-1)*math.log2(28)
    answers=[]
    for law,frac,want in [('L1249',.5,True),('L1249',.75,True),
                          ('W8',1,False),('free',1,False)]:
        row=next(v for v in rows if v['n']==29 and v['law']==law)
        # L1249 and W8 pin T0. Give free all27 rows (conservative for pinning).
        counts=row['accepted'][int(law!='free'):]
        k_bits=math.log2(math.factorial(29))+sum(map(math.log2,counts))
        if law=='free':k_bits-=math.log2(math.factorial(29-27))
        # Whole-text W8/free directions do not depend on any source-entropy
        # or tie estimate. For the two L1249 directions, use both languages
        # and the exact S3 classes not already covered by the prefix mask.
        covered={(b,t) for b,length in enumerate(geo['lengths'])
                 for t in range(int(length*frac))}
        unobserved=sum(not any(tuple(cell) in covered for cell in group)
                       for group in geo['S3']['classes'])
        for m in models:
            h=0 if frac==1 else next(v['bits_per_unknown_letter'] for v in m['measurements'] if v['known_fraction']==frac)
            t_bits=unobserved*h
            excess=k_bits+t_bits-c_bits
            pinned=excess < -1
            answers.append(dict(law=law,known_fraction=frac,language=m['language'],
                key_bits=k_bits,ciphertext_bits=c_bits,unobserved_S3_classes=unobserved,
                conditional_text_budget_bits=t_bits,log2_accidental_survivors=excess,
                predicted_pinned=pinned,required_pinned=want,matches=want==pinned))
    dump('DIRECTIONS29',dict(rows=answers,
        source_warning='The named1325/1330/1335 notes report capped search, not null/wrong-key certification; requested labels are tested as supplied calibration requirements, not promoted to empirical facts.',
        caveat='The class-times-cross-entropy text budget is a scalar approximation; it is not conditional entropy on the actual tie graph. W8/free full-text misses remain even when its value is exactly zero.'))
    return answers


def run():
    frozen=freeze()
    binary=G/'eb1352_census'
    subprocess.run(['clang++','-std=c++17','-O2','scripts/eb1352_census.cpp','-o',str(binary)],check=True,timeout=60)
    receipts=[];bulk=[]
    for i,(n,lens) in enumerate(SPECS):
        for li,law in enumerate(('L1249','W4')):
            cell=2*i+li;clock('stage1_cell_before',cell=cell)
            p=make(n,lens,law,frozen['seed']+cell)
            stem=f'cell{cell:02d}_{law}_n{n}'
            fixture=G/(stem+'.json');fixture.write_text(json.dumps(p,indent=2)+'\n')
            inp=G/(stem+'.txt');inp.write_text(serialize(p));out=G/(stem+'_census.json')
            subprocess.run([str(binary),str(inp),str(out)],check=True,timeout=299)
            answer=json.loads(out.read_text())
            assert answer['status']=='COMPLETE'
            expected=math.factorial(n)*accepted(n,law,p['bank'],1)*accepted(n,law,p['bank'],2)
            assert expected==answer['all_keys']
            M=sum(lens)-2
            C=n*(n-1)**(M-2)*(n-2)
            rungs=[]
            for j,frac in enumerate(FRACTIONS):
                allowed=sum(all(known<0 or known==v for row,mask in zip(candidate,p['cribs'][j])
                                for v,known in zip(row,mask)) for candidate in p['language'])
                logmu=math.log2(expected)+math.log2(allowed)-math.log2(C)
                predicted=logmu < -1
                actual=answer['counts'][0][j]
                null=answer['counts'][1][j]
                assert actual['keys']>=1 and actual['texts']>=1
                rungs.append(dict(known_fraction=frac,language_choices=allowed,
                    ciphertext_space=C,log2_accidental_survivors=logmu,
                    predicted_log2_planted_survivors=math.log2(1+2**logmu),
                    actual_log2_planted_survivors=math.log2(actual['keys']),
                    predicted_pinned=predicted,actual_pinned=actual['keys']==1,
                    matches=predicted==(actual['keys']==1),
                    plant=actual,null=null,
                    predicted_null='empty' if predicted else 'ambiguous',
                    null_no_unique_key=null['keys']!=1))
            receipts.append(dict(cell=cell,n=n,letters=3,law=law,lengths=lens,
                all_keys=expected,row_options=answer['row_options'],
                row_pair_text_trials=answer['row_pair_text_trials'],seconds=answer['seconds'],
                all_rungs_match=all(r['matches'] for r in rungs),rungs=rungs,
                fixture=pin(fixture),input=pin(inp),output=pin(out),
                null_shuffle_attempts=p['null_shuffle_attempts']))
            bulk.extend([pin(fixture),pin(inp),pin(out)])
            dump('CENSUS',dict(cells=receipts))
            clock('stage1_cell_checkpoint',cell=cell,seconds=answer['seconds'])
    d29=directions29()
    score=sum(c['all_rungs_match'] for c in receipts)
    nullok=all(r['null_no_unique_key'] for c in receipts for r in c['rungs'])
    go=score>=8 and all(r['matches'] for r in d29) and nullok
    dump('STAGE1',dict(status='GO' if go else 'STOP',primary_cells=10,matched_cells=score,
        matched_rungs=sum(r['matches'] for c in receipts for r in c['rungs']),total_rungs=40,
        directions29_matched=sum(r['matches'] for r in d29),directions29_tests=len(d29),
        required_direction_labels=4,matched_direction_labels=sum(
            all(r['matches'] for r in d29 if r['law']==law and r['known_fraction']==frac)
            for law,frac in [('L1249',.5),('L1249',.75),('W8',1),('free',1)]),
        all_nulls_no_unique_key=nullok,stage2='AUTHORIZED' if go else 'SKIPPED_RULE_CALIBRATION_FAILED',
        incomplete_external_stages=[],next_action='Do not extrapolate an83-card key-pinning target after a failed calibration.'))
    dump('BULK_MANIFEST',dict(regeneration='/Users/vycdev/eyeloop/venv/bin/python scripts/eb1352_stage0.py && /Users/vycdev/eyeloop/venv/bin/python scripts/eb1352_stage1.py',
        single_worker=True,files=bulk+[pin(binary)]))
    clock('stage1_complete',status='GO' if go else 'STOP',matched_cells=score)


if __name__=='__main__':run()
