"""Step959 owner gates and conditional single Eye calls using unchanged954 ports."""
from efrt959_common import *
from efrt959_port_models import encode,decode,IDS,ABC
from efrt959_port_frame import map_packet
from efrt959_port_search import solve,compare
from efrt959_nulls import generate,independent_blocks,native_blocks,certificate
import random,argparse
MODELS=['K1','K2','R1','R2'];BOOKS=[62293,22006,43941,41745]
def pins():
    paths=['scripts/efrt959_gate.py','scripts/efrt959_common.py','scripts/efrt959_nulls.py']+[f'scripts/efrt959_port_{x}.py'for x in ['common','models','search','source','frame']]+['scripts/efrt959_port_native.cpp','results/m62_a30_20261103/PORTS.json']
    return {p:sha(ROOT/p)for p in paths}
def verify(fr):
    for p,h in fr['files'].items():assert sha(ROOT/p)==h,('PORT_FROZEN_PIN',p)
    for p,h in fr['runtime'].items():assert sha(ROOT/p)==h,('RUNTIME_PIN',p)
def freeze():
    clock('stage4_freeze_before')
    assert read(R/'FRAMING_RESULT.json')['label']=='FRAMING_SOUND'
    assert read(R/'HISTORICAL_NULL_AUDIT.json')['label']=='NULLS_SOUND'
    assert all(x['label']=='REPLAY_AGREES'for x in read(R/'REPLAY_RESULTS.json')['rows'])
    fr=dict(utc=utc(),models=MODELS,files=pins(),original_ports_sha256=sha(ROOT/'results/m62_a30_20261103/PORTS.json'),
      runtime={str(p.relative_to(ROOT)):sha(p)for p in [G/'census954.dylib',G/'null_938_943.dylib']+[G/'books'/f'text{b}.txt'for b in BOOKS]},
      books=BOOKS,source_receipt_sha256=sha(R/'GATE_SOURCES.json'),source_freshness_sha256=sha(R/'SOURCE_FRESHNESS.json'),
      source_seeds={m:[959200000+100*j+i for i in range(4)]for j,m in enumerate(MODELS)},
      key_seeds={m:[959210000+100*j+i for i in range(4)]for j,m in enumerate(MODELS)},
      null_seeds={m:[959220000+100*j+i for i in range(4)]for j,m in enumerate(MODELS)},
      solver='Unchanged954 scientific equations/native census and forward/reverse independent full-domain compare; owned administrative paths/imports only; no scorer',
      nominal_domain=74700,cap_seconds=120,cap_candidates=10000,
      success='>=3/4 plants; EVERY legal text >=1007/1027; every returned key physically reencrypts every body exactly; all residual positions certified by full alternative legal key; unique text class requires exact; all4 matched nulls0keys; cap fails',
      null_law='Unchanged904/759 native kernel with detector blocks, their borders, opening/fork,18 planted pairs and borders; independent exhaustive detector/certificate before search',
      selection='All legal keys/texts retained. Minimum accuracy across every distinct text determines the case, stronger than choosing one. No fitted/ranked Finnish scorer.',
      all32_outputs_sealed_before_any_answer_grade=True,no_cases_generated=True,procedural_separation='inputs and evaluator answers in separate owned directories; same executor, no technical/human blind claim',max_machine_seconds_step=7800)
    write(R/'GATE959_FREEZE.json',fr)
    for m in MODELS:(R/f'GATE959_M62A30_{m}.md').write_text('# Frozen step959 owner gate '+m+' A30\n\n'+json.dumps(fr,indent=2,sort_keys=True)+'\n')
    print('four gate freezes ready')
def build():
    clock('stage4_build_before');t=time.monotonic();fr=read(R/'GATE959_FREEZE.json');verify(fr)
    for m in MODELS:pushed(R/f'GATE959_M62A30_{m}.md')
    assert not (R/'GATE959_INPUTS.json').exists(),'NO_GATE_REGENERATION'
    plans=[];rows=[];certs=[]
    for m in MODELS:
        for i,bid in enumerate(BOOKS):
            name=f'GATE959_{m}_{i}';source=map_packet(bid,fr['source_seeds'][m][i]);rng=random.Random(fr['key_seeds'][m][i])
            key=[rng.randrange(30),rng.randrange(30),rng.randrange(83)];ct=encode(m,key,source['plaintext']);assert decode(m,key,ct)==source['plaintext']
            hits=independent_blocks(ct);assert hits==native_blocks(ct,'938_943')
            null,cert=generate(ct,fr['null_seeds'][m][i],hits=hits,extra_pairs=source['pairs']);assert cert['label']=='NULL_CERTIFIED',(name,cert)
            write(G/'answers'/f'{name}.json',dict(key=key,source=source))
            for suffix,cipher in [('',ct),('_NULL',null)]:
                label=name+suffix;write(G/'inputs'/f'{label}.json',dict(model=m,ciphertext=cipher));plans.append(label)
            rows.append(dict(model=m,case=i,book=bid,plant_sha256=digest(ct),null_sha256=digest(null),answer_sha256=sha(G/'answers'/f'{name}.json')))
            certs.append(dict(name=name,certificate=cert))
    write(R/'GATE959_INPUTS.json',dict(rows=rows,plans=plans));write(R/'GATE959_NULL_CERTIFICATES.json',dict(rows=certs,before_search=True))
    charge('stage4_gate_generation_and_independent_null_certification',time.monotonic()-t);clock('stage4_inputs_checkpoint');print('16plants+16nulls built')
def outputs():
    clock('stage4_solve_before');fr=read(R/'GATE959_FREEZE.json');verify(fr);seals=[]
    for name in read(R/'GATE959_INPUTS.json')['plans']:
        p=G/'outputs'/f'{name}.json';assert not p.exists(),('NO_PRODUCTION_RERUN',name)
        assert machine_seconds()+250<7800
        packet=read(G/'inputs'/f'{name}.json');out=solve(packet);write(p,out);seals.append(dict(name=name,sha256=sha(p)))
    write(R/'GATE959_OUTPUT_SEAL.json',dict(utc=utc(),rows=seals,all_before_answer_grading=True))
    clock('stage4_outputs_checkpoint');print('32outputs sealed before grading')
def grade():
    clock('stage4_grade_before');fr=read(R/'GATE959_FREEZE.json');verify(fr)
    for z in read(R/'GATE959_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{z["name"]}.json')==z['sha256']
    rows=[];equiv=[];audits=[];t=time.monotonic()
    # reverse native recounts charge their own calls; overhead charged separately.
    for m in MODELS:
        cases=[]
        for i in range(4):
            name=f'GATE959_{m}_{i}';packet=read(G/'inputs'/f'{name}.json');out=read(G/'outputs'/f'{name}.json');null=read(G/'outputs'/f'{name}_NULL.json')
            for suffix,o in [('',out),('_NULL',null)]:audits.append(dict(name=name+suffix,**compare(read(G/'inputs'/f'{name+suffix}.json'),o)))
            ans=read(G/'answers'/f'{name}.json');pt=ans['source']['plaintext'];assert sha(G/'answers'/f'{name}.json')==next(z['answer_sha256']for z in read(R/'GATE959_INPUTS.json')['rows']if z['model']==m and z['case']==i)
            assert any(c['key']==ans['key']and c['plaintext']==pt for c in out['candidates']),'PLANTED_KEY_DROPPED'
            texts={digest(c['plaintext']):c['plaintext']for c in out['candidates']};correct=[sum(a==b for row,got in zip(pt,text)for a,b in zip(row,got))for text in texts.values()]
            certs=[]
            for c in out['candidates']:
                assert encode(m,c['key'],c['plaintext'])==encode(m,ans['key'],pt)==packet['ciphertext']
                residual=[[b,t,a,z]for b,(row,got)in enumerate(zip(pt,c['plaintext']))for t,(a,z)in enumerate(zip(row,got))if a!=z]
                certs.append(dict(key=c['key'],text_sha256=digest(c['plaintext']),correct=1027-len(residual),residual=residual,whole_ciphertext_exact_reencryption=True))
            equiv.append(dict(name=name,planted_key=ans['key'],planted_text_sha256=digest(pt),certificates=certs))
            qualifies=bool(correct)and min(correct)>=1007 and(len(texts)>1 or min(correct)==1027)and out['status']=='EXHAUSTIVE'
            cases.append(dict(case=i,book=BOOKS[i],legal=out['legal'],distinct_texts=len(texts),minimum_correct=min(correct)if correct else 0,maximum_correct=max(correct)if correct else 0,qualifies=qualifies,null_legal=null['legal'],all_keys_reencrypt=True,every_residual_certified=True))
        passed=sum(c['qualifies']for c in cases)>=3 and all(c['null_legal']==0 for c in cases)
        rows.append(dict(model=m,label='GATE_PASSES'if passed else'GATE_FAILS',plant_passes=sum(c['qualifies']for c in cases),cases=cases))
    write(R/'GATE959_RESULTS.json',dict(rows=rows));write(R/'GATE959_EQUIVALENCE.json',dict(rows=equiv));write(R/'GATE959_RECOUNTS.json',dict(rows=audits))
    charge('stage4_grade_physical_and_metadata_overhead',max(1,time.monotonic()-t)) # conservative double charge includes recount time
    clock('stage4_gate_checkpoint',labels={z['model']:z['label']for z in rows});print([(z['model'],z['label'],[(x['legal'],x['distinct_texts'],x['minimum_correct'],x['null_legal'])for x in z['cases']])for z in rows])
def freeze_eye():
    clock('stage4_eye_freeze_before');fr=read(R/'GATE959_FREEZE.json');verify(fr)
    models=[z['model']for z in read(R/'GATE959_RESULTS.json')['rows']if z['label']=='GATE_PASSES'];assert models
    ef=dict(utc=utc(),models=models,files=pins(),runtime=fr['runtime'],nominal_domain=74700,cap_seconds_per_call=120,
      gate_result_sha256=sha(R/'GATE959_RESULTS.json'),gate_output_seal_sha256=sha(R/'GATE959_OUTPUT_SEAL.json'),equivalence_sha256=sha(R/'GATE959_EQUIVALENCE.json'),
      packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',parent_null_seeds={m:[959800000+4*MODELS.index(m)+i for i in range(4)]for m in models},
      controls='All4 nulls independently certified with959 checker BEFORE any parent search; nulls must exhaust0keys before parent release; no new seed or replacement on failure',
      one_new_production_eye_call_per_passing_model=True,independent_recount='One reverse954 verification census for each output, charged and separately counted; unchanged scientific code',
      depths='Exact independent-body maximum over all74700 keys, not one common witness',stop='Any Eye key: exact full decryption/re-encryption, EYE_CANDIDATE and stop all new work',prior_exposure='All nine lengths, openings and isomorph facts are calibration, not held-out evidence')
    write(R/'EYE959_FREEZE.json',ef);(R/'EYE_RUN959_M62A30.md').write_text('# Frozen single earned M62 A30 Eye runs, step959\n\n'+json.dumps(ef,indent=2,sort_keys=True)+'\n')
    print('Eye freeze ready',models)
def eye():
    clock('stage4_eye_before');pushed(R/'EYE_RUN959_M62A30.md');ef=read(R/'EYE959_FREEZE.json');verify(ef)
    assert sha(R/'GATE959_RESULTS.json')==ef['gate_result_sha256']
    assert not(R/'EYE959_STARTED.json').exists(),'NO_SECOND_EYE_RUN'
    assert sha(G/'EYE_INPUT.json')==ef['packet_sha256'];parent=read(G/'EYE_INPUT.json')['ciphertext'];hits=independent_blocks(parent)
    write(R/'EYE959_STARTED.json',dict(utc=utc(),models=ef['models'],packet_sha256=ef['packet_sha256']))
    rows=[]
    for m in ef['models']:
        clock('stage4_eye_model_before',model=m);t=time.monotonic();nulls=[];certs=[]
        for seed in ef['parent_null_seeds'][m]:
            null,cert=generate(parent,seed,hits=hits);assert cert['label']=='NULL_CERTIFIED';nulls.append(null);certs.append(cert)
        write(R/f'EYE959_NULL_CERTIFICATES_{m}.json',dict(rows=certs,before_parent_search=True));charge('stage4_eye_null_generation_'+m,time.monotonic()-t)
        outs=[];audits=[];seals=[]
        for i,null in enumerate(nulls):
            name=f'EYE959_{m}_NULL{i}';packet=dict(model=m,ciphertext=null);write(G/'inputs'/f'{name}.json',packet);assert not(G/'outputs'/f'{name}.json').exists()
            out=solve(packet);write(G/'outputs'/f'{name}.json',out);outs.append(out);audits.append(compare(packet,out));seals.append(dict(name=name,sha256=sha(G/'outputs'/f'{name}.json')))
        write(R/f'EYE959_NULL_SEAL_{m}.json',dict(utc=utc(),rows=seals,counts=[o['legal']for o in outs],all_before_parent=True))
        if any(o['legal']or o['status']!='EXHAUSTIVE'for o in outs):
            rows.append(dict(model=m,label='NULL_ACCEPTS_OR_CAP',parent_run=False));write(R/'EYE959_RESULTS.json',dict(rows=rows));continue
        name=f'EYE959_{m}';packet=dict(model=m,ciphertext=parent);assert not(G/'outputs'/f'{name}.json').exists()
        out=solve(packet);write(G/'outputs'/f'{name}.json',out);audit=compare(packet,out)
        row=dict(model=m,label='EYE_CANDIDATE'if out['legal']else'EYE_EMPTY',legal=out['legal'],distinct_texts=len({digest(c['plaintext'])for c in out['candidates']}),parent_run=True,null_counts=[o['legal']for o in outs],body_max_depths=audit['body_max_depths'],parent_recount=audit,null_recounts=audits,output_sha256=sha(G/'outputs'/f'{name}.json'))
        rows.append(row);write(R/'EYE959_RESULTS.json',dict(rows=rows));clock('stage4_eye_model_checkpoint',model=m,label=row['label'])
        if out['legal']:
            lines=['# EYE_CANDIDATE '+m]
            for c in out['candidates']:
                assert encode(m,c['key'],c['plaintext'])==parent
                lines+=['Key '+json.dumps(c['key']),'```text','\n'.join(''.join(ABC[a]for a in b)for b in c['plaintext']),'```']
            (R/'EYE_CANDIDATES.md').write_text('\n\n'.join(lines)+'\n');break
    clock('stage4_eye_checkpoint');print([(x['model'],x['label'],x.get('body_max_depths'))for x in rows])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['freeze','build','outputs','grade','freeze_eye','eye']);a=p.parse_args();globals()[a.mode]()
