"""Fresh synthetic plaintext censuses, old-cell rescoring and second oracle."""
from ep1353_common import *
from ep1353_predict import options, predict
import random
import subprocess

FRACTIONS = [0,.5,.75,1]
LAW_IDS = {'L1249':0, 'W4':1, 'W8':2, 'free':3}


def encrypt(text, q, key, bank):
    out=[];n=len(q)
    for row in text:
        deck=q[:];cipher=[]
        for x in row:
            cipher.append(deck[bank[x]])
            deck=[deck[(key[x][r]+1)%n] for r in range(n)]
        out.append(cipher)
    return out


def make(spec, seed):
    n,a,lens,law=(spec[k] for k in ('n','a','lengths','law'))
    rng=random.Random(seed);bank=[n*j//a for j in range(a)];language=[]
    while len(language)<8:
        prefix=[rng.randrange(a),rng.randrange(a)]
        first,second=rng.sample(range(a),2)
        pair=[prefix+[v]+[rng.randrange(a) for _ in range(length-3)]
              for length,v in zip(lens,(first,second))]
        if pair not in language:language.append(pair)
    opts=options(n,law,tuple(bank))
    key=[list(rng.choice(o)) for o in opts]
    q=list(range(n));rng.shuffle(q);target=rng.randrange(8)
    plain=language[target];ct=encrypt(plain,q,key,bank)
    attempts=0;fallback=False
    while True:
        attempts+=1;null=[]
        for row in ct:
            suffix=row[2:];rng.shuffle(suffix);null.append(row[:2]+suffix)
        if null!=ct and all(x!=y for row in null for x,y in zip(row,row[1:])) and null[0][2]!=null[1][2]:break
        if attempts==1000:
            fallback=True;null=[row[:2] for row in ct]
            for m,length in enumerate(lens):
                while len(null[m])<length:
                    candidates=[x for x in range(n) if x!=null[m][-1] and
                                not(m==1 and len(null[m])==2 and x==null[0][2])]
                    null[m].append(rng.choice(candidates))
            if null==ct:continue
            break
    cribs=[[[v if t<int(frac*len(row)) else -1 for t,v in enumerate(row)]
            for row in plain] for frac in FRACTIONS]
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    return dict(spec,bank=bank,language=language,target=target,q=q,key=key,
                ciphertexts=[ct,null],cribs=cribs,null_shuffle_attempts=attempts,
                null_resampling_fallback=fallback)


def serialize(p):
    lines=[f"{p['n']} {p['a']} {LAW_IDS[p['law']]} 2 8 4",
           ' '.join(map(str,p['bank'])),' '.join(map(str,p['lengths']))]
    for collection in ('language','ciphertexts','cribs'):
        for text in p[collection]:
            lines.extend(' '.join(map(str,row)) for row in text)
    return '\n'.join(lines)+'\n'


def rescore():
    old=json.loads((ROOT/'results/eyebudget_1352_20261117/CENSUS.json').read_text())['cells']
    rows=[]
    for c in old:
        p=json.loads((ROOT/c['fixture']['path']).read_text())
        rungs=[]
        for f,r in enumerate(c['rungs']):
            pr=predict(p['n'],p['law'],p['bank'],p['language'],p['cribs'][f])
            actual=r['plant']['texts']==1
            rungs.append(dict(known_fraction=FRACTIONS[f],prediction=pr,
                plant=r['plant'],null=r['null'],matches=pr['predicted_pinned']==actual,
                old_key_prediction_matches_text=r['predicted_pinned']==actual,
                null_no_singleton_text=r['null']['texts']!=1))
        rows.append(dict(cell=c['cell'],n=c['n'],law=c['law'],lengths=c['lengths'],
                         all_rungs_match=all(r['matches'] for r in rungs),rungs=rungs))
    dump('OLD_CELLS',dict(held_out=False,cells=rows,matched_cells=sum(c['all_rungs_match'] for c in rows),
        old_key_formula_rescored_cells=sum(all(r['old_key_prediction_matches_text'] for r in c['rungs']) for c in rows),
        singleton_null_rungs=sum(not r['null_no_singleton_text'] for c in rows for r in c['rungs'])))
    clock('stage2_old_cells_checkpoint')


def run():
    clock('stage2_before')
    frozen=json.loads((R/'FREEZE.json').read_text())
    for p in frozen['code']:
        assert pin(ROOT/p['path'])['sha256']==p['sha256'],p['path']
    # The freeze must already be committed, not merely written.
    subprocess.run(['git','cat-file','-e','HEAD:results/eyepin_1353_20261117/FREEZE.json'],check=True)
    assert subprocess.check_output(['git','show','HEAD:results/eyepin_1353_20261117/FREEZE.json'])==(R/'FREEZE.json').read_bytes()
    binary=G/'ep1353_census';auditbin=G/'ep1353_audit'
    for source,dest in [('ep1353_census.cpp',binary),('ep1353_audit.cpp',auditbin)]:
        subprocess.run(['clang++','-std=c++17','-O2',str(ROOT/'scripts'/source),'-o',str(dest)],check=True,timeout=60)
    receipts=[];files=[]
    specs=frozen['primary_cells']+frozen['supplementary_cells']
    for i,spec in enumerate(specs):
        clock('stage2_cell_before',cell=i)
        p=make(spec,frozen['seed']+i)
        fixture=G/f'cell{i:02d}.json';inp=G/f'cell{i:02d}.txt';out=G/f'cell{i:02d}_out.json'
        fixture.write_text(json.dumps(p,indent=2)+'\n');inp.write_text(serialize(p))
        # Prediction is sealed to disk before the enumerator sees the packet.
        predictions=[predict(p['n'],p['law'],p['bank'],p['language'],crib) for crib in p['cribs']]
        predfile=G/f'cell{i:02d}_prediction.json';predfile.write_text(json.dumps(predictions,indent=2)+'\n')
        subprocess.run([str(binary),str(inp),str(out)],check=True,timeout=299)
        got=json.loads(out.read_text());assert got['status']=='COMPLETE'
        assert got['all_keys']==math.factorial(p['n'])*math.prod(map(len,options(p['n'],p['law'],tuple(p['bank']))))
        for witness in got['witnesses']:
            text=p['language'][witness['text_id']]
            assert sorted(witness['q'])==list(range(p['n']))
            for x,row in enumerate(witness['key']):
                assert rowlegal(row,p['bank'],x)
                assert tuple(row) in options(p['n'],p['law'],tuple(p['bank']))[x]
            assert encrypt(text,witness['q'],witness['key'],p['bank'])==p['ciphertexts'][witness['kind']]
        rungs=[]
        for f,pr in enumerate(predictions):
            plant,null=(got['counts'][kind][f] for kind in (0,1))
            assert plant['texts']>=1
            rungs.append(dict(known_fraction=FRACTIONS[f],prediction=pr,plant=plant,null=null,
                matches=pr['predicted_pinned']==(plant['texts']==1),
                null_no_singleton_text=null['texts']!=1))
        row=dict(cell=i,primary=i<10,**spec,all_keys=got['all_keys'],
            row_options=got['row_options'],row_tuple_text_trials=got['row_tuple_text_trials'],
            seconds=got['seconds'],witnesses_verified=len(got['witnesses']),rungs=rungs,
            all_rungs_match=all(r['matches'] for r in rungs),all_nulls_non_singleton=all(r['null_no_singleton_text'] for r in rungs),
            fixture=pin(fixture),input=pin(inp),output=pin(out),prediction=pin(predfile),
            null_resampling_fallback=p['null_resampling_fallback'])
        receipts.append(row);files.extend([pin(fixture),pin(inp),pin(out),pin(predfile)])
        dump('CENSUS',dict(cells=receipts))
        clock('stage2_cell_checkpoint',cell=i,seconds=got['seconds'],matched=row['all_rungs_match'])
    audits=[]
    for i in (0,1,2,11):
        c=receipts[i];clock('stage2_audit_before',cell=i)
        out=G/f'cell{i:02d}_audit.json'
        subprocess.run([str(auditbin),str(ROOT/c['input']['path']),str(out)],check=True,timeout=299)
        got=json.loads(out.read_text());expected=json.loads((ROOT/c['output']['path']).read_text())
        assert got['all_keys']==expected['all_keys'] and got['counts']==expected['counts']
        audits.append(dict(cell=i,all_keys=got['all_keys'],seconds=got['seconds'],
                           exact_key_and_text_counts=True,output=pin(out)))
        files.append(pin(out));clock('stage2_audit_checkpoint',cell=i,seconds=got['seconds'])
    dump('AUDIT',dict(status='PASS',independent_full_key_cells=audits,
                      complete_keys_enumerated=sum(x['all_keys'] for x in audits),
                      exact_rung_kind_comparisons=8*len(audits)))
    rescore()
    primary=receipts[:10];supp=receipts[10:]
    score=sum(c['all_rungs_match'] for c in primary)
    nullok=all(c['all_nulls_non_singleton'] for c in receipts)
    # Noncertified solver outputs do not supply unique-versus-multiple labels.
    directions=dict(status='UNKNOWN_IDENTIFIABILITY',verified_search_observations=[
        dict(law='L1249',known_fraction=f,null_certificate=False,identifiability='UNKNOWN') for f in (.5,.75)],
        W8_free='No certified null or alternative-plaintext witness in1325/1330/1335; unused-row equivalents leave text unchanged.',
        comparison='Failure to find a certified null is compatible with pinning but does not validate a uniqueness prediction; no 29-card negative identifiability label is invented.')
    dump('DIRECTIONS29',directions)
    empirical=score>=9 and all(c['all_rungs_match'] for c in supp) and nullok
    # UNKNOWN search outcomes cannot be scored as false uniqueness labels.
    # They supply no positive validation; no contrary certified null is claimed.
    passed=empirical
    dump('STAGE2',dict(status='PASS' if passed else 'STOP',primary_correct=score,primary_total=10,
        primary_rungs_correct=sum(r['matches'] for c in primary for r in c['rungs']),primary_rungs_total=40,
        supplementary_correct=sum(c['all_rungs_match'] for c in supp),supplementary_total=2,
        nulls_no_singleton_text=nullok,singleton_null_rungs=sum(not r['null_no_singleton_text'] for c in receipts for r in c['rungs']),
        directions29=directions['status'],empirical_calibration_passed=empirical,
        misses=[dict(cell=c['cell'],n=c['n'],a=c['a'],law=c['law'],
                     fractions=[r['known_fraction'] for r in c['rungs'] if not r['matches']])
                for c in receipts if not c['all_rungs_match']],
        stage3='AUTHORIZED' if passed else 'SKIPPED_RULE_CALIBRATION_FAILED',
        stage4='AUTHORIZED' if passed else 'SKIPPED_RULE_NO83_TABLE',
        eyes_fit=False,readable_text_recovered=False))
    dump('BULK_MANIFEST',dict(files=files+[pin(binary),pin(auditbin)],
        regeneration='/Users/vycdev/eyeloop/venv/bin/python -B scripts/ep1353_stage2.py',
        dependencies='Python3.12 standard library,clang++ C++17; numpy only in copied Stage0 LM rebuild',workers=1))
    clock('stage2_checkpoint',status='PASS' if passed else 'STOP',score=score)


if __name__ == '__main__':
    run()
