"""Frozen synthetic plants, ciphertext-only calls, seals and separate grading."""
import argparse
import json
import os
import random
import subprocess
from pathlib import Path
from rg1146_admin import ROOT,OUT,BULK,dump,sha,clock
from rg1146_model import NAMES,CHAIN,LENGTHS,spec,encode,literal_encode
from rg1146_source import source
from rg1146_nulls import strict_null

PY='/Users/vycdev/eyeloop/venv/bin/python'
ALL=NAMES+[CHAIN]


def selected(stage):
    if stage=='pilot':return ALL
    rows=json.loads((OUT/'POWER1146.json').read_text())['rows']
    eligible=[v['design'] for v in rows if v['verdict']=='FULL_POWERED']
    return sorted(eligible,key=lambda x:([CHAIN,'DENSITY_QUAD','DENSITY_MIRROR','SUTURE_EUCLID']+ALL).index(x))


def protocol(stage):
    files=['scripts/rg1146_'+s for s in ('model.py','sat.py','source.py','nulls.py','detect.cpp','campaign.py')]
    books=json.loads((OUT/'SOURCES1146.json').read_text())['books']
    dump(OUT/f'{stage.upper()}_PROTOCOL1146.json',dict(status='FROZEN_BEFORE_CASE_GENERATION',
         stage=stage,designs=selected(stage),runtime=[dict(path=p,sha256=sha(ROOT/p)) for p in files],
         owner_rule_sha256=json.loads((ROOT/'results/marathon96_1141_20261106/FREEZE1141.json').read_text())['owner_rule_sha256'],
         books=books[:2] if stage=='pilot' else books[2:6],framing=dict(lengths=LENGTHS,c0='dropped',clock='local0',order='E1 W1 E2 W2 E3 W3 E4 W4 E5'),
         solver='One-hot forward-emission Boolean SAT with Glucose4; lexicographically least full wheel vector; no language or source constraints.',
         budget=dict(seconds_per_call=10,worker_threads=1),
         source='rg1146_source.source, one book/key draw, union-consistent verbatim windows, exact fork/copy/mask and reset no-double conditioning only. No recovery redraw.',
         pilot_seeds='1146100000+100*catalogueindex+case(0,1)',pilot_null_seeds='1146150000+100*catalogueindex+case(0,1)',
         gate_seeds=list(range(1146400000,1146400004)),gate_null_seeds=list(range(1146450000,1146450004)),
         power='Both plants>=98% plus exact two-way re-encryption and both strict nullsUNSAT ->FULL_POWERED. Both plantsSAT and both nullsUNSAT ->EXCLUSION_POWERED. Else WALL. No WALL gate.',
         gate='At least3/4 with>=98% correct, every residual certified ciphertext-equivalent by literal legal-key re-encryption of both outputs; unique plaintext requires exact. All4 strict nullsUNSAT (stronger than no readable null).',
         blinding='Procedural one-executor separation only: inputseal pushed before standalone ciphertext-only calls; outputseal pushed before evaluator opens answers. No OS secrecy or independent-human claim.',
         historical_comparison='Fresh source books and seeds, no reuse or regrading of historical gates. Source/code read limitation in SPEC_GAPS remains.'))
    clock(stage+' protocol')


def generate(stage):
    clock(stage+' generate')
    contract=json.loads((OUT/f'{stage.upper()}_PROTOCOL1146.json').read_text())
    for p in contract['runtime']:assert sha(ROOT/p['path'])==p['sha256']
    cases=2 if stage=='pilot' else 4
    entries=[]
    for design in contract['designs']:
        d=spec(design);index=ALL.index(design)
        for case in range(cases):
            seed=1146100000+100*index+case if stage=='pilot' else 1146400000+case
            nullseed=1146150000+100*index+case if stage=='pilot' else 1146450000+case
            book=contract['books'][case];corpus=(ROOT/book['normalized']).read_text()
            rng=random.Random(seed);key=[rng.randrange(83) for _ in range(d['P'])]
            plaintext,provenance=source(d,key,corpus,seed)
            ciphertext=encode(d,key,plaintext)
            assert literal_encode(d,key,plaintext)==ciphertext
            null,meta=strict_null(ciphertext,nullseed)
            for kind,packet in [('plant',ciphertext),('null',null)]:
                label=f'{stage}_{design}_{kind}{case}'
                inputpath=BULK/'inputs'/f'{label}.json';answerpath=BULK/'answers'/f'{label}.json'
                dump(inputpath,dict(design=design,ciphertext=packet))
                answer=(dict(key=key,plaintext=plaintext,seed=seed,book=book['book'],provenance=provenance)
                        if kind=='plant' else dict(seed=nullseed,parent=seed,strict=meta))
                dump(answerpath,answer)
                entries.append(dict(design=design,case=case,kind=kind,seed=seed if kind=='plant' else nullseed,
                                    input=str(inputpath.relative_to(ROOT)),input_sha256=sha(inputpath),
                                    answer=str(answerpath.relative_to(ROOT)),answer_sha256=sha(answerpath)))
            print('GENERATE',stage,design,case,'draws',provenance['draws'],'nullchanges',meta['changes'],flush=True)
    dump(OUT/f'{stage.upper()}_INPUT_SEAL1146.json',dict(stage=stage,entries=entries,before_solving=True,
                                                     protocol_sha256=sha(OUT/f'{stage.upper()}_PROTOCOL1146.json')))


def run(stage):
    clock(stage+' ciphertext-only solve')
    seal=json.loads((OUT/f'{stage.upper()}_INPUT_SEAL1146.json').read_text())
    outputs=[]
    for entry in seal['entries']:
        ip=ROOT/entry['input'];assert sha(ip)==entry['input_sha256']
        op=BULK/'outputs'/(ip.stem+'.json');op.parent.mkdir(parents=True,exist_ok=True)
        env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',
                 TMPDIR=str(BULK/'tmp'),TMP=str(BULK/'tmp'),TEMP=str(BULK/'tmp'),PYTHONDONTWRITEBYTECODE='1')
        (BULK/'tmp').mkdir(exist_ok=True)
        try:
            completed=subprocess.run([PY,'-B','scripts/rg1146_sat.py',str(ip),str(op)],cwd=ROOT,env=env,
                                     timeout=10,capture_output=True,text=True)
            if completed.returncode!=0:
                dump(op,dict(status='ERROR',stderr=completed.stderr))
        except subprocess.TimeoutExpired:
            dump(op,dict(status='UNKNOWN',reason='FROZEN_10_SECOND_LIMIT'))
        result=json.loads(op.read_text())
        outputs.append(dict(design=entry['design'],case=entry['case'],kind=entry['kind'],
                            output=str(op.relative_to(ROOT)),sha256=sha(op),status=result['status']))
        print('SOLVE',stage,entry['design'],entry['kind'],entry['case'],result['status'],flush=True)
    dump(OUT/f'{stage.upper()}_OUTPUT_SEAL1146.json',dict(stage=stage,outputs=outputs,before_answer_grading=True,
                                                      input_seal_sha256=sha(OUT/f'{stage.upper()}_INPUT_SEAL1146.json')))


def grade(stage):
    clock(stage+' separate evaluator')
    inputs=json.loads((OUT/f'{stage.upper()}_INPUT_SEAL1146.json').read_text())['entries']
    outputs=json.loads((OUT/f'{stage.upper()}_OUTPUT_SEAL1146.json').read_text())['outputs']
    rows=[]
    for design in selected(stage):
        plants=[];nulls=[];d=spec(design)
        for entry,out in zip(inputs,outputs):
            if entry['design']!=design:continue
            assert sha(ROOT/out['output'])==out['sha256']
            result=json.loads((ROOT/out['output']).read_text());answer=json.loads((ROOT/entry['answer']).read_text())
            packet=json.loads((ROOT/entry['input']).read_text())['ciphertext']
            if entry['kind']=='null':
                changed=answer['strict']['first_change']
                nulls.append(dict(case=entry['case'],seed=entry['seed'],status=result['status'],
                                  first_death=result.get('first_death'),first_change=changed,
                                  law_differs_in_horizon=changed<=1027,
                                  changed_before_death=result.get('first_death') is not None and changed<=result['first_death'],
                                  readable=False if result['status']=='UNSAT' else 'UNKNOWN'))
                continue
            if result['status']!='SAT':
                plants.append(dict(case=entry['case'],seed=entry['seed'],status=result['status'],success=False));continue
            truept=answer['plaintext'];pt=result['plaintext']
            correct=sum(a==b for a,b in zip(sum(truept,[]),sum(pt,[])))
            planted=literal_encode(d,answer['key'],truept)==packet
            returned=literal_encode(d,result['key'],pt)==packet
            equivalent=planted and returned
            success=correct>=1007 and equivalent and (not result['unique'] or correct==1027)
            plants.append(dict(case=entry['case'],seed=entry['seed'],book=answer['book'],status='SAT',
                               correct=correct,total=1027,unique=result['unique'],key_count=result['key_count'],
                               planted_reencrypts=planted,returned_reencrypts=returned,
                               all_residuals_certified=equivalent,success=success))
        successes=sum(x['success'] for x in plants)
        nullpass=all(x['status']=='UNSAT' and x['changed_before_death'] for x in nulls)
        full=successes==2 and nullpass if stage=='pilot' else successes>=3 and nullpass
        exclusion=all(x['status']=='SAT' for x in plants) and nullpass
        verdict=('FULL_POWERED' if full else 'EXCLUSION_POWERED' if exclusion else 'WALL') if stage=='pilot' else ('PASS' if full else 'FAIL')
        row=dict(design=design,plants=plants,nulls=nulls,successes=successes,verdict=verdict,
                 Hstar=max((x['first_death'] for x in nulls if x['first_death'] is not None),default=None))
        rows.append(row);print('GRADE',stage,design,verdict,[x.get('correct') for x in plants],flush=True)
    dump(OUT/('POWER1146.json' if stage=='pilot' else 'OWNER_GATE1146.json'),dict(rows=rows,
         stage=stage,outputs_sealed_before_grade=True,fully_unknown_paid_key=True,
         limitation='Single executor, different SAT formulation; original solver was exposed in a disclosed source-range overrun.'))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['protocol','generate','run','grade']);parser.add_argument('stage',choices=['pilot','gate']);args=parser.parse_args()
    globals()[args.action](args.stage)
