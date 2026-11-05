"""One fresh four-plant gate, frozen before generation; no actual puzzle input."""
from rt1037_run import *
from rt1037_physical import *
from rt1037_sources import *
from rt1037_nulls import build,generate

clock('stage3 fresh gate freeze')
assert read(R/'CONTROLS1037.json')['status']=='PASS'
assert read(R/'CERTIFICATE_CONTROLS1037.json')['status']=='PASS'
assert read(R/'REPLAY1037.json')['root_count_agreement']
reservation=read(R/'RESERVATIONS1037.json')
assert reservation['metadata_files']>0
assert clock('stage3 time admission')['awake_seconds']<180*60-90*60
pilotrow=next(x for x in read(ROOT/'results/cl_ladder_1031_20261104/LADDER_PROTOCOL1031.json')['calls'] if x['name']=='ladder_151_0')
protocol=dict(status='FROZEN_BEFORE_GATE_PLANTS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),
    model='CL A27 N83, nine reset bodies, shared unknown83! naming',keyword_domain=531441,
    shape=SHAPE,lengths=LENGTHS,cap_native_seconds=300,root_policy='SPEC1037 unchanged',
    language=pin(MODEL),build=pin(G/'engine'),source=pin(ROOT/'scripts/rt1037_sources.py'),
    grader=pin(ROOT/'scripts/rt1037_physical.py'),certificate_checker_pin=pin(ROOT/'scripts/tq1011_certificate.py'),
    residual_policy='Unchanged1011checker via explicit validatedCLphysical-coordinate adapter; exact or certified nine-common-leading-letter class only; all messages reencrypt exactly',
    certificate_adapter=pin(ROOT/'scripts/rt1037_certificate.py'),
    books=reservation['books'],seeds=[1037400000+i for i in range(4)],
    wrong_seeds=[[1037410000+2*i+j for j in range(2)] for i in range(4)],
    null_seeds=[1037420000+i for i in range(4)],
    negatives='two independent wrong conditioned-English cribs plus one959/947structural null per synthetic positive; same300s cap',
    negative_rule='all12zero complete output; capped no-output negatives UNRESOLVED for exclusion',
    positive_rule='at least3of4 >=98%correct and certified ciphertext-equivalent residuals, legal key exact full reencryption',
    ordering='pilot first; then generate/commit inputs; all4positives then12negatives; seal all16streams before answers',
    source_law='verbatim collapsed public-book windows along equality chains;36opening forks and18copied34character passages; joined windows, not continuous natural documents',
    opening_relations=OPENINGS,copied_passages=PASSAGES,
    template_provenance='exposed historical synthetic992fixture source metadata; no actual puzzle file/menu',
    pilot=dict(packet=pilotrow['packet'],seed=1037300000,cap=300,exposed=True,not_gate=True),
    null_sources=[pin(ROOT/'scripts'/p) for p in ('efrt959_nulls.py','rt1037_null_kernel.cpp','rt1037_null_detect.cpp','rt1037_nulls.py')],
    blinding='single-executor procedural answer-file separation, no OS/human blinding',one_gate_only=True)
write(R/'GATE_PROTOCOL1037.json',protocol)
checkpoint('stage3 freeze one fresh gate before plants')
clock('stage3 exposed admission pilot')
pilotpacket=normalize(read(pilotrow['packet']['path']))
rows,s=solve('pilot_full_domain',pilotpacket,cap=300,seed=1037300000)
seal('PILOT_OUTPUT_SEAL1037',[s])
answer=read(pilotrow['answer']);answer['text']=answer.get('source',{}).get('plaintext',answer.get('text'))
if answer['text'] is None:answer['text']=answer['source']['text']
g=grade(next((x for x in rows if x['type']=='witness'),None),pilotpacket,answer);g.pop('text',None)
write(R/'PILOT1037.json',dict(grade=g,summary=s))
if not g['owner_pass']:
    write(R/'GATE1037.json',dict(status='NOT_ADMITTED',reason='exposed full-domain pilot did not recover within300s',pilot_cost=s))
    checkpoint('stage3 pilot fails fresh gate not admitted')
    raise RuntimeError('PILOT_NOT_ADMITTED')
clock('stage3 generate frozen gate inputs')
build();calls=[];answers=[];certificates=[]
for i,book in enumerate(reservation['books']):
    p,a=plant(book['path'],1037400000+i)
    name=f'gate_positive{i}';pp=G/(name+'_packet.json');ap=G/'answers'/(name+'.json')
    write(pp,p);write(ap,a)
    calls.append(dict(name=name,kind='positive',plant=i,packet=pin(pp),answer=pin(ap),seed=1037400000+i))
    answers.append(pin(ap))
for i,book in enumerate(reservation['books']):
    p=read(G/f'gate_positive{i}_packet.json')
    for j in range(2):
        wrong,meta=source(book['path'],1037410000+2*i+j)
        neg=dict(p,crib=[t[:k] for t,k in zip(wrong,SHAPE)])
        assert neg['crib']!=p['crib']
        name=f'gate_wrong{i}_{j}';pp=G/(name+'_packet.json');write(pp,neg)
        calls.append(dict(name=name,kind='wrong',plant=i,packet=pin(pp),seed=1037430000+2*i+j))
    null,certificate=generate(p['cipher'],1037420000+i)
    neg=dict(p,cipher=null)
    name=f'gate_null{i}';pp=G/(name+'_packet.json');write(pp,neg)
    calls.append(dict(name=name,kind='null',plant=i,packet=pin(pp),seed=1037440000+i))
    certificates.append(certificate)
write(R/'NULL_CERTIFICATES1037.json',dict(rows=certificates,law='unchanged959/947kernel, independent detector and certificate',synthetic_parents_only=True))
write(R/'GATE_INPUT_SEAL1037.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),calls=calls,
      answer_commitments=answers,before_solving=True,protocol=pin(R/'GATE_PROTOCOL1037.json')))
write(R/'GATE_SOURCE_USAGE1037.json',dict(used_ids=[b['book'] for b in reservation['books']],
      books=[dict(book=b['book'],status='planted',role='gate') for b in reservation['books']]))
checkpoint('stage3 sealed fresh inputs and answer commitments before solve')
clock('stage3 solve frozen fresh gate')
completed=[]
for row in calls:
    assert clock('fresh call '+row['name'])['awake_seconds']<180*60-300
    p=read(row['packet']['path'])
    rows,s=solve(row['name'],p,cap=300,seed=row['seed'])
    completed.append((row,p,rows,s))
seal('GATE_OUTPUT_SEAL1037',[x[3] for x in completed])
grades=[]
for row,p,rows,s in completed:
    answer=read(row['answer']['path']) if row['kind']=='positive' else None
    witness=next((x for x in rows if x['type']=='witness'),None)
    result=grade(witness,p,answer);result.pop('text',None)
    grades.append(dict(name=row['name'],kind=row['kind'],plant=row['plant'],grade=result,summary=s))
successes=sum(x['grade']['owner_pass'] for x in grades if x['kind']=='positive')
negative_keys=sum(x['summary']['keys'] for x in grades if x['kind']!='positive')
passed=successes>=3 and negative_keys==0
write(R/'GATE1037.json',dict(status='PASS' if passed else 'FAIL',positive_passes=successes,
      negative_outputs=negative_keys,negative_caps=sum(x['summary']['status']=='UNRESOLVED' for x in grades if x['kind']!='positive'),
      rows=grades,protocol=pin(R/'GATE_PROTOCOL1037.json'),input_seal=pin(R/'GATE_INPUT_SEAL1037.json'),
      output_seal=pin(R/'GATE_OUTPUT_SEAL1037.json'),eye_calls=0))
clock('stage3 gate complete')
checkpoint('stage3 sealed fresh gate '+('passes' if passed else 'fails'))
