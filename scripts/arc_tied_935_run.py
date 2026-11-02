"""Step935 stage driver. Synthetic only; all numerical work serial."""
from arc_tied_935_engine import *
from arc_tied_935_source import BOOKIDS
from arc_tied_935_readability import readability
from arc_tied_935_bank import full_support,support_banks
import urllib.request,re,argparse,copy

def books():
    excluded=set(read(ROOT/'results/b2_eye_job_20261102/PILOT_SOURCE.json')['disjoint_exclusion_ids'])
    excluded.update(read(ROOT/'results/joint_passages_v2_20261102/EXCLUSIONS.json')['book_ids'])
    excluded.update(read(ROOT/'results/joint_passages_v2_20261102/SOURCE_DISJOINTNESS.json')['new_exclusion_ids'])
    excluded.update([730,36,160,514,35])
    assert not excluded.intersection(BOOKIDS)
    out=[]
    for bid in BOOKIDS:
        url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
        raw=urllib.request.urlopen(url,timeout=60).read();(G/'books'/f'pg{bid}.txt').write_bytes(raw)
        t=raw.decode('utf-8-sig');t=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\*\*\*',t,maxsplit=1)[-1]
        t=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',t,maxsplit=1)[0]
        text=re.sub('[^a-z]+',' ',t.lower()).strip();(G/'books'/f'text{bid}.txt').write_text(text)
        out.append(dict(book=bid,url=url,raw=pin(G/'books'/f'pg{bid}.txt'),normalized=pin(G/'books'/f'text{bid}.txt')))
    write(D/'BOOKS.json',dict(selected=out,excluded_ids=sorted(excluded),disjoint_from_steps=list(range(917,932))))

def prepare_anchor():
    clock('anchor_prepare_before');gate('after_pins');timed('download_normalize_public_books',books)
    protocol='''# Anchor — frozen before fresh sources/calls

P874 byte-identical920 core,931 equality-class wrapper copied to935, plus an
exact support-aware outer bank generator. Full27 random action maps usually
connect all14 X and13 Y sites; the14-component cannot fit intoY, fixing both
pools. Enumerate every independent remaining13-reader subset and every cyclic
origin, with no original bank/label/crib hint. Other support patterns fall back
to931's complete bank enumeration. Native root cubes retain120s caps.

Sources: PG1232 and1250 plants, PG2814 kernel null, disjoint by book ID from
917–931 source receipts. Seeds935010000,935010001,935710000.924's word-aligned
segmented prose and three-letter-context copying unchanged; every packet must
pass18passage isomorphs+36opening forks and exact legal physical replay BEFORE
search. Null uses different prose/random actions, supplied maps fromplant0.
All labels,all reader sites and cyclic origin unknown; all equality classes;
no plaintext crib. Two plant calls300s each. Null cap=min(110s,720s minus
actual plant-call costs and source/control costs), so anchor costs<=12machine
minutes. The300s condition is an upper cap, not a required minimum.
Seal all3outputs before grading. SAT requires legal key and exact all-message
re-encryption; record exact text and every equivalent alternative. Null SAT is
scored with unchanged917A27v3; readable null meansFAILED_CONTROL.

If neither plant SAT, labelACTIONS_NOT_ENOUGH and run only same-plant reader-
supplied diagnostics,300s each,<=10machine minutes. Stop before template plants
or freeze. This is an engine/budget limitation, not family exclusion or proof
that tied priors could never help. If at least1plant SAT, continue taskStage2.
'''
    (D/'ANCHOR_PROTOCOL.md').write_text(protocol)
    rows=[]
    for ident,index,seed in [('anchor_plant0',0,935010000),('anchor_plant1',1,935010001),('anchor_null',2,935710000)]:
        p,t=timed('build_'+ident,lambda:fresh(ident,index,seed));rows.append((p,t))
    donor=rows[0][1]['key'];jobs=[]
    for p,t in rows:
        k=donor if p['id']=='anchor_null' else t['key']
        p['fixed']=dict(D_partial={},read_partial={},actions_partial={str(j):maps(k)[j*83:(j+1)*83] for j in range(27)})
        write(G/'inputs'/f'{p["id"]}.json',p)
        jobs.append(dict(id=p['id'],input=pin(G/'inputs'/f'{p["id"]}.json'),truth=pin(G/'answers'/f'{p["id"]}.json'),framing=check(p['cipher']),deduced_support=full_support(p['fixed'])))
    write(D/'ANCHOR_INPUTS.json',dict(jobs=jobs,source_sealed_before_solving=True))
    write(D/'ANCHOR_FREEZE.json',dict(protocol=pin(D/'ANCHOR_PROTOCOL.md'),files=[pin(x) for x in sorted((ROOT/'scripts').glob('arc_tied_935*.py'))],native=pin(BINARY),inputs=pin(D/'ANCHOR_INPUTS.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    clock('anchor_prepare_complete',packets=3)

def grade_one(z,t):
    if z['status']!='SAT':return dict(valid=False,readable=False)
    p=read(z['input']['path']);verify(p,z['key'],z['plaintext'])
    target=t['source']['pt'];diffs=[[b,j,u,v] for b,(x,y) in enumerate(zip(target,z['plaintext'])) for j,(u,v) in enumerate(zip(x,y)) if u!=v]
    return dict(valid=True,correct=1027-len(diffs),characters=1027,exact=not diffs,differences=diffs,equivalence_certified=True,reencryption=True,readability=readability(z['plaintext']),readable=readability(z['plaintext'])['accepted'])

def anchor():
    clock('anchor_before');gate('before_anchor');jobs=read(D/'ANCHOR_INPUTS.json')['jobs'];rows=[];start=used()
    for job in jobs:
        cap=300 if job['id']!='anchor_null' else min(110,710-(used()-start))
        assert cap>0
        z=call(read(job['input']['path']),'P874',cap,job['id'])
        rows.append(dict(id=job['id'],status=z['status'],seconds=z['seconds'],nodes=z['nodes'],bank_tests=z.get('bank_tests'),output=pin(G/'outputs'/f'{job["id"]}.json')))
        write(D/'ANCHOR_CHECKPOINT.json',dict(rows=rows,graded=False))
    write(D/'ANCHOR_SEAL.json',dict(outputs=[r['output'] for r in rows],before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
    for r,job in zip(rows,jobs):r['grade']=grade_one(read(r['output']['path']),read(job['truth']['path']))
    failed=any(r['id']=='anchor_null' and r['grade']['readable'] for r in rows) or any(r['id']!='anchor_null' and r['status']=='UNSAT' for r in rows)
    label='FAILED_CONTROL' if failed else 'ACTIONS_NOT_ENOUGH' if not any(r['id']!='anchor_null' and r['status']=='SAT' for r in rows) else 'ANCHOR_SOLVES'
    write(D/'ANCHOR.json',dict(label=label,rows=rows,seconds=used()-start,outputs_sealed_before_grading=True))
    clock('anchor_complete',label=label);gate('after_anchor')
    if label=='ACTIONS_NOT_ENOUGH':residual(jobs[:2])

def residual(jobs):
    clock('residual_before');rows=[];initial=used()
    for job in jobs:
        p=read(job['input']['path']);t=read(job['truth']['path']);p['fixed']['read_partial']={str(j):v for j,v in enumerate(t['key']['read'])}
        z=call(p,'P874',min(299,599-(used()-initial)),job['id']+'_readers')
        rows.append(dict(id=z['id'],status=z['status'],seconds=z['seconds'],nodes=z['nodes'],bank_tests=z.get('bank_tests'),output=pin(G/'outputs'/f'{z["id"]}.json')))
    write(D/'RESIDUAL_SEAL.json',dict(outputs=[r['output'] for r in rows],before_grading=True))
    for r,job in zip(rows,jobs):r['grade']=grade_one(read(r['output']['path']),read(job['truth']['path']))
    write(D/'RESIDUAL.json',dict(rows=rows,seconds=used()-initial,labels_unknown=True,reader_bank_and_origin_supplied=True,no_plaintext_crib=True))
    clock('residual_complete');gate('after_residual')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['prepare','anchor']);a=ap.parse_args()
    {'prepare':prepare_anchor,'anchor':anchor}[a.stage]()
