"""Fresh, predeclared98-percent puzzle ladders; historical grades unchanged."""
import sys
sys.dont_write_bytecode = True
from tq1011_campaign import *
from tq1011_source import corrupt as unused_generic_corrupt
from tq1011_certificate import certificate,passes
from tq1011_packet import witnesses

FROZEN_MODULES = ['common','models','search','source','nulls','campaign','packet','certificate','ladder']

def freeze():
    clock('stage1_rules_before')
    controls = read(R/'CERTIFICATE_CONTROLS1011.json')
    assert controls['status']=='PASS' and controls['injected_faults_rejected']==3
    rule = dict(alphabets=[27,30],model='M61_A4',keywords={'27':729,'30':900},
        initial_deck='free bijective83-card naming',framing='nine933reset bodies; lengths'+str(L),
        shape=SHAPES[188],letters=188,e=1,orthography=CLASSES,
        orthography_sha256=sha(ROOT/'results/tolerant_crib_1001_20261104/ORTHOGRAPHY1001.md'),
        plants_per_cell=4,wrong_entries=4,certified_structural_nulls=2,
        cap_seconds=60,report_cap_seconds=300,witness_limit=10000,
        selection='lexicographic complete(keyword,naming) among all emitted witnesses in the60s call; no score',
        plant_pass='>=98percent correct; every residual certified EXACT or1008_LEADING by frozen checker; both legal keys physically reencrypt all9bodies exactly',
        positive_cap='A complete physically valid selected witness emitted within60s is eligible; incomplete naming enumeration is reported separately and supplies no uniqueness claim. A capped truth without a selected valid witness fails.',
        cell_pass='>=3of4plant passes, plus every wrong and structural null call exhaustive EMPTY; negative caps fail cell',
        reports='300s truth-only reports diagnostic; never replace or regrade60s selected output',
        Lstar='188 iff this sole tested e1cell passes; otherwise not established, not a length/family exclusion',
        error_law='1008construction: correct natural-menu crib copied into full synthetic text; guess corrupted by exactly1paid error per body. Even plants share a random position0or1; odd plants have1private error/body. Key/source and error streams separate.',
        construction='1008 menu-conditioned copied-block public book windows; not continuous natural prose',
        seeds=dict(ladder='1011200000+10000A+1880+100+i',key_source='ladder+1000; make uses+1000 again for key',
                   errors='ladder+5000',nulls='ladder+3000'),
        stage2_deadline_seconds=6600,stage3_deadline_seconds=10200,
        task_limits='240awake minutes;200machine minutes; one serial worker; all elapsed time charged conservatively; at least300s closeout reserve',
        quotient_adopted=False,quotient_reason='Optional optimization omitted; unchanged1008engine and selection avoid altering the answer set',
        engine_sha256=sha(ROOT/'scripts/jb1008_engine.cpp'),binary_sha256=sha(G/'engine'),
        checker_sha256=sha(ROOT/'scripts/tq1011_certificate.py'),source_sha256=sha(R/'SOURCES1011.json'),
        pins_sha256=sha(R/'PINS1011.json'),tables=read(R/'BUILD1011.json')['tables'],
        scripts={f'scripts/tq1011_{m}.py':sha(ROOT/f'scripts/tq1011_{m}.py') for m in FROZEN_MODULES},
        sealing='All60s outputs in each alphabet sealed before answer reads; all report outputs sealed before grade; same executor procedural separation, no OS-enforced blindness',
        historical1008grades='unchanged; certificates here are controls only and never regrade1008',
        authorization='No gate plants before this rule is pushed; no Eye values without a passing fresh owner gate')
    write(R/'LADDER_RULES1011.json',rule)
    clock('stage1_rules_checkpoint',quotient_adopted=False)

def checkfreeze():
    f = read(R/'LADDER_RULES1011.json');p = read(R/'LADDER_RULES_PUSHED1011.json')
    assert p['pushed'] and p['sha256']==sha(R/'LADDER_RULES1011.json')
    assert sha(G/'engine')==f['binary_sha256']
    assert sha(ROOT/'scripts/jb1008_engine.cpp')==f['engine_sha256']
    assert sha(R/'SOURCES1011.json')==f['source_sha256']
    for path,digest_ in f['scripts'].items():assert sha(ROOT/path)==digest_,path
    return f

def grade(name,ans,ct,A):
    hs = witnesses(G/'outputs'/(name+'.jsonl'))
    if not hs:return dict(selected=False,passed=False,status='NO_WITNESS',correct=0,exact=False,certified_equivalent=False,residual=[])
    c = certificate(hs[0],ans,ct,A)
    return dict(selected=True,passed=passes(c),status=c['status'],correct=c['correct'],exact=c['status']=='EXACT',
                certified_equivalent=c['status']=='CERTIFIED_LEADING',residual=c['residual'],certificate=c)

def main():
    clock('stage2_ladder_before');f = checkfreeze();src = read(R/'SOURCES1011.json');cells = []
    for A in [27,30]:
        clock('stage2_cell_before',A=A)
        assert elapsed()+600+300<6600,'Stage2 deadline'
        books = [b for b in src['books'] if b['A']==A][:2]
        real,_ = menus(A);tag = f'LAD_A{A}_L188_e1';jobs,answers,certs = [],[],[]
        for i in range(4):
            seed = 1011200000+A*10000+1880+100+i
            rng = random.Random(seed);idx = rng.randrange(len(real));known = crib(real[idx],A)
            ans,ct = make('M61_A4',A,books[i%2]['book'],known,seed+1000)
            supplied,edits = corrupt(known,A,1,seed+5000)
            ans.update(edits=edits,true_crib=known,base_menu_index=idx)
            ap = G/'answers'/f'{tag}_{i}.json';write(ap,ans)
            answers.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)))
            wrong = rng.choice([j for j in range(len(real)) if j!=idx])
            jobs += [dict(name=f'{tag}_p{i}',kind='plant',plant=i,ct=ct,crib=supplied),
                     dict(name=f'{tag}_w{i}',kind='wrong',plant=i,ct=ct,crib=crib(real[wrong],A))]
            if i<2:
                nul,cert = null904(ct,seed+3000,PAIRS);assert nul is not None,cert
                certs.append(cert);jobs.append(dict(name=f'{tag}_n{i}',kind='null',plant=i,ct=nul,crib=supplied))
        write(G/f'{tag}_jobs.json',jobs)
        write(R/(tag+'_INPUT_SEAL1011.json'),dict(answers=answers,
              jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['crib']])) for j in jobs],null_certificates=certs))
        rows,reports = [],[]
        for j in jobs:
            s,h = call(j['name'],A,j['ct'],j['crib'],e=1,orth=True,cap=60)
            rows.append(dict(kind=j['kind'],plant=j['plant'],**s))
        seal(tag,rows)
        for j,s in zip(jobs,rows):
            if j['kind']=='plant' and not s['exhaustive']:
                if elapsed()+300+300<6600:
                    z,h = call(j['name']+'_report300',A,j['ct'],j['crib'],e=1,orth=True,cap=300)
                    reports.append(dict(plant=j['plant'],**z))
                else:reports.append(dict(plant=j['plant'],status='NOT_RUN_TIME_LIMIT',blocker='Stage2 110minute deadline'))
        seal(tag+'_REPORT',[r for r in reports if 'output_sha256' in r])
        grades = []
        for i in range(4):
            ans = read(G/'answers'/f'{tag}_{i}.json')
            s = next(s for s in rows if s['kind']=='plant' and s['plant']==i)
            j = next(j for j in jobs if j['kind']=='plant' and j['plant']==i)
            g = grade(s['name'],ans,j['ct'],A)
            rr = next((r for r in reports if r['plant']==i),None)
            report_grade = grade(rr['name'],ans,j['ct'],A) if rr and 'name' in rr else None
            grades.append(dict(plant=i,status60=s['status'],keys60=s['hits'],enumeration_capped60=not s['exhaustive'],
                              **g,report300=report_grade))
        neg = [s for s in rows if s['kind']!='plant']
        passed = sum(g['passed'] for g in grades)>=3 and all(s['status']=='EMPTY' and s['exhaustive'] for s in neg)
        cell = dict(A=A,shape=188,e=1,passed=passed,grades=grades,
            exact=sum(g['exact'] for g in grades),certified_equivalent=sum(g['certified_equivalent'] for g in grades),
            capped=sum(g['enumeration_capped60'] for g in grades),no_witness=sum(not g['selected'] for g in grades),
            negative_empty=sum(s['status']=='EMPTY' for s in neg),negative_total=len(neg),
            negative_keys=sum(s['hits'] for s in neg),calls=rows,reports=reports)
        cells.append(cell);write(R/'LADDER1011.json',dict(cells=cells))
        clock('stage2_cell_checkpoint',A=A,passed=passed,exact=cell['exact'],equivalent=cell['certified_equivalent'],
              capped=cell['capped'],negative_empty=cell['negative_empty'])
    ls = {str(c['A']):{'1':188 if c['passed'] else None} for c in cells}
    write(R/'LADDER1011.json',dict(cells=cells,Lstar=ls))
    clock('stage2_ladder_checkpoint',Lstar=ls)

if __name__ == '__main__':
    if '--freeze' in sys.argv:freeze()
    else:main()
