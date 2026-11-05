"""Four synthetic parents and four certified nulls per parent/candidate."""
import sys; sys.dont_write_bytecode = True
from m80_1049_census import *
import shutil, urllib.request, unicodedata, statistics
clock('stage3_start')
pushed(R/'PROPOSALS1049.json');assert read(R/'CONTROLS1049.json')['status']=='PASS'
books=[]
for bid in [56600,56601]:
    dst=G/'books'/f'A27_{bid}.txt';src=None
    for directory in ['marathon78_1038_20261105','marathon79_1044_20261105','leader_frame_1046_20261105','hybrid_naming_1019_20261104']:
        try:src=locate(f'results/{directory}/generated/books/A27_{bid}.txt');break
        except FileNotFoundError:pass
    if src:
        shutil.copy2(src,dst);origin=dict(source=pin(src),method='EXPOSED_NORMALIZED_PROSE_COPY')
    else:
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        raw=urllib.request.urlopen(url,timeout=30).read();rp=G/'books'/f'PG{bid}.txt';rp.write_bytes(raw)
        text=raw.decode('utf-8-sig');assert 'Language: English' in text[:16000]
        body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',text,maxsplit=1,flags=re.I)[-1]
        body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,maxsplit=1,flags=re.I)[0]
        body=''.join(c for c in unicodedata.normalize('NFKD',body.lower()) if not unicodedata.combining(c))
        body=re.sub('[^a-z]+',' ',body).strip();body=re.sub(r'(.)\1+',r'\1',body)
        dst.write_text(body);origin=dict(url=url,raw=pin(rp),method='PUBLIC_EXPOSED_BOOK_REGENERATED')
    assert dst.stat().st_size>15000
    books.append(dict(book=bid,normalized=pin(dst),**origin))
write(R/'SOURCES1049.json',dict(books=books,exposed=True,fresh_gate_credit=False,
  normalization='A27 lowercase accentfold prose, punctuation collapsed to space, adjacent repeated characters collapsed; disclosed joins from1019 copied-window source'))
src=source_context();nulls=null_context();parents=[];answers=[];inputrows=[];certs=[]
for p in range(4):
    source=src['packet']('A27',[56600,56601][p%2],1049300000+p)
    assert src['provenance'](source)==1027
    rng=random.Random(1049320000+p);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
    rs,moves=tables(83,27,w);ct=enc(source['plaintext'],q,rs,moves)
    assert set(sum(ct,[]))==set(range(83))
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    packet=G/'inputs'/f'parent_{p}.json';answer=G/'answers'/f'parent_{p}.json'
    write(packet,dict(ciphertext=ct,n=83,a=27,crib=[[] for _ in L]));write(answer,dict(w=w,q=q,source=source))
    parents.append(ct);answers.append(answer);inputrows.append(dict(parent=p,packet=pin(packet),answer=pin(answer)))
    hits=nulls['independent_blocks'](ct)
    assert nulls['native_blocks'](ct,'938_943')==hits,('DETECTOR_DIFFERENCE',p)
    for j,candidate in enumerate(['PINPATH','TWINPATH']):
        for i in range(4):
            seed=1049400000+100*j+4*p+i
            child,cert=nulls['generate'](ct,seed,'938_943',hits)
            assert cert['label']=='NULL_CERTIFIED'
            childp=G/'inputs'/f'null_{candidate}_{p}_{i}.json';write(childp,dict(ciphertext=child))
            certs.append(dict(candidate=candidate,parent=p,replicate=i,packet=pin(childp),**cert))
write(R/'PILOT_INPUT_SEAL1049.json',dict(status='FROZEN_INPUTS_BEFORE_COUNTS',parents=inputrows,nulls=certs,
  projection='Full729roots, no crib, arbitrary initial83! naming. Four SAME parents used for both constraints. Different frozen null seeds per candidate.',
  separation='Same executor and filesystem, procedural input/answer separation only; no human or OS blindness claimed; not an owner recovery gate.'))

# Exercise the independent null certificate's rejection of two actual faulty
# packets, without changing any accepted seed or the law.
example=read(G/'inputs'/'null_PINPATH_0_0.json')['ciphertext'];c=certs[0]
mutants=[]
for name in ['IDENTITY_PARENT','CREATE_DOUBLE']:
    mutant=json.loads(canon(parents[0] if name=='IDENTITY_PARENT' else example))
    if name=='CREATE_DOUBLE':mutant[8][-1]=mutant[8][-2]
    z=nulls['certificate'](parents[0],mutant,list(range(83)) if name=='IDENTITY_PARENT' else c['permutation'],c['blocks'])
    assert z['label']=='NULL_BUILDER_FAULT'
    mutants.append(dict(name=name,caught=True,failed=[k for k,v in z['checks'].items() if not v]))
write(R/'NULL_CONTROLS1049.json',dict(status='PASS',certified=32,independent_detector_agreements=4,sensitive_faults=mutants))
clock('stage3_inputs_sealed',parents=4,nulls=32)
summaries=[];outputpins=[]
for candidate in ['PINPATH','TWINPATH']:
    nullcounts=[];parentrecords=[]
    for p in range(4):
        for i in range(4):
            tag=f'pilot_{candidate}_null_{p}_{i}'
            child=read(G/'inputs'/f'null_{candidate}_{p}_{i}.json')['ciphertext']
            result=census(child,candidate,tag);outputpins.append(pin(G/'outputs'/f'{tag}.json'))
            nullcounts.append(result['survivor_count'])
            print(canon(dict(candidate=candidate,parent=p,null=i,survivors=result['survivor_count'],seconds=result['seconds'])),flush=True)
        tag=f'pilot_{candidate}_parent_{p}';result=census(parents[p],candidate,tag)
        outputpins.append(pin(G/'outputs'/f'{tag}.json'));parentrecords.append(result)
        clock('stage3_pilot_checkpoint',candidate=candidate,parent=p,survivors=result['survivor_count'])
    # Output vectors are sealed BEFORE evaluating the planted root IDs.
    write(R/f'PILOT_OUTPUT_SEAL1049_{candidate}.json',dict(candidate=candidate,outputs=outputpins[-20:],
      build=read(R/'BUILD1049.json'),rule_sha256=sha(R/'PROPOSALS1049.json')))
    truekept=[];killed=[]
    for p,result in enumerate(parentrecords):
        ans=read(answers[p]);truth=ans['w'][0]*27+ans['w'][1]
        truekept.append(truth in result['survivor_ids'])
        wrongalive=sum(root!=truth for root in result['survivor_ids'])
        killed.append((728-wrongalive)/728)
    median=statistics.median(killed);nullsurvive=sum(c>0 for c in nullcounts)
    complete=all(x['complete'] for x in parentrecords) and all(read(p['path'])['complete'] for p in outputpins[-20:])
    passed=sum(truekept)>=3 and (median>=.8 or nullsurvive<=4)
    summaries.append(dict(candidate=candidate,status='PASS' if passed else 'FAIL_POWER',
      truth_survives=sum(truekept),parents=4,truth_by_parent=truekept,wrong_root_kill_fractions=killed,
      median_wrong_root_killed=median,parent_survivor_counts=[x['survivor_count'] for x in parentrecords],
      null_survival_cases=nullsurvive,null_cases=16,null_survivor_counts=nullcounts,
      complete=complete,owner_recovery_gate_credit=0,readable_texts_emitted=0))
    write(R/'PILOTS1049.json',dict(status='IN_PROGRESS' if len(summaries)<2 else 'COMPLETE',candidates=summaries))
    clock('stage3_candidate_complete',candidate=candidate,status=summaries[-1]['status'],median_kill=median,null_cases_survive=nullsurvive)
clock('stage3_complete')
checkpoint('stage3 sealed four-parent power pilots and certified nulls')
