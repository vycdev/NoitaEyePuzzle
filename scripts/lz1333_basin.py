"""Matched LAZYROWS basin controls; no Eye inputs and no annealer."""
from lz1333_run import *

def beam(la, moves, tag):
    p=read(ROOT/f'generated/cr1327/inputs/p43_{la}_75.json')
    stem=G/'outputs'/tag
    beam_input(p,str(stem)+'.in')
    keyfile(str(stem)+'.warm',dict(q=list(range(43)),T=moves))
    batch([([G/'beam',str(stem)+'.in',ROOT/f'generated/cr1327/lm_{la}.bin',
             str(stem)+'.out',0,256,1327001,str(stem)+'.warm',8],tag,300)])
    dump('SEAL_'+tag,dict(output=pin(str(stem)+'.out'),utc=utc()))
    out=beam_parse(str(stem)+'.out')
    assert out['key']['T']==moves
    write(str(stem)+'.json',out)
    ans=read(ROOT/f'generated/cr1327/answers/p43_{la}_75.json')
    correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt))
    cert=certificate(p,out['key'],out['plaintext'])
    if cert:
        assert physical(out['plaintext'],out['key'],43)==p['ciphertext']
    grade=dict(correct=correct,complete=out['complete'],depth=out['depth'],certificate=cert,
               residual_equivalence=cert,success=correct>=1007 and cert,
               exact_moves=sum(x==y for x,y in zip(moves,ans['key']['T'])),lm=out['lm'])
    return grade

def basin():
    background(); clock('stage1_before',True)
    assert not read(R/'STAGE0.json')['power_stop'], 'STAGE0_POWER_STOP'
    original=(ROOT/'scripts/mf1322_beam.cpp').read_text()
    widened=original.replace('array<uint8_t,32>','array<uint8_t,64>').replace('array<int8_t,32>','array<int8_t,64>').replace('n<=32&&','n<=64&&')
    inherited=ROOT/'generated/cr1327/beam.cpp'
    assert widened==inherited.read_text(), 'ONLY_INHERITED_CAPACITY_WIDENING'
    (G/'beam.cpp').write_text(widened)
    dump('BASIN_PROTOCOL',dict(utc=utc(),stage1_search_seconds=300,
         controls=['unchanged1332 eager-first-use','lazy random feasible-value order'],
         same_fixed_rows=True,blank_damaged_rows=True,no_answer_names=True,
         lazy_reuse='Reuse Stage0 pilot after exact fixed-row equality check: blank rows are erased before search, and warm names are discarded. The two starts thus specify identical lazy problems.',
         beam_width=256,beam_seed=1327001,beam_seconds_cap=300,
         beam_source=pin(inherited),beam_change='Exactly inherited1324/1327 capacity-only32-to64 widening; unchanged1322 algorithm.',
         sources=[pin(ROOT/'scripts'/x) for x in ('lz1333_search.cpp','lz1333_basin.py','pd1332_search.cpp','mf1322_beam.cpp')],
         success='certified>=1007 at k>=8 in either language while eager control fails same cell'))
    batch([(['clang++','-O3','-std=c++17',ROOT/'scripts/pd1332_search.cpp','-o',G/'eager'],'compile_eager',120)])
    batch([(['clang++','-O3','-std=c++17',G/'beam.cpp','-o',G/'beam'],'compile_beam64',120)])
    rows=[]
    # Pair the two languages at a fixed k/arm to keep at most two workers.
    for k in (3,8,14):
        for arm in ('lazy','eager','random'):
            jobs=[]; selected=[]
            for s in specs():
                if s['k']!=k: continue
                tag='basin_'+s['tag']+'_'+arm
                if arm=='lazy':
                    old=ROOT/f'generated/cr1327/inputs/{s["tag"]}.warm'
                    values=list(map(int,old.read_text().split()))
                    true=list(map(int,(G/f'inputs/{s["language"]}.warm').read_text().split()))
                    for j in range(27):
                        if j not in s['corrupted_letters']:
                            assert values[43*(j+1):43*(j+2)]==true[43*(j+1):43*(j+2)]
                    source=G/f'outputs/pilot_{s["language"]}_{k}.json'
                    shutil.copyfile(source,G/f'outputs/{tag}.json')
                    dump('REUSE_'+tag,dict(source=pin(source),damaged_start=pin(old),
                         fixed_rows_equal=True,blank_entries_and_names_discarded=True))
                else:
                    jobs.append(search_job(tag,s['language'],s['corrupted_letters'],
                         random_order=arm=='random',eager=arm=='eager',
                         warm=ROOT/f'generated/cr1327/inputs/{s["tag"]}.warm'))
                selected.append((tag,s))
            if jobs: batch(jobs)
            for tag,s in selected:
                raw=seal(tag); grade=None
                if raw['solutions']:
                    p=read(ROOT/f'generated/cr1327/inputs/p43_{s["language"]}_75.json')
                    assert independent(p,dict(q=list(range(43)),T=raw['moves']))['conflicts']==0
                    grade=beam(s['language'],raw['moves'],tag+'_beam')
                row=dict(language=s['language'],k=k,arm=arm,blank=s['corrupted_letters'],
                         search={key:val for key,val in raw.items() if key!='moves'},grade=grade,
                         success=bool(grade and grade['success']))
                rows.append(row); dump('CASE_'+s['tag']+'_'+arm,row)
            checkpoint('stage1_'+str(k)+'_'+arm,results=rows[-2:])
    win=any(v['k']>=8 and v['arm']=='lazy' and v['success'] and
            not next(c['success'] for c in rows if c['language']==v['language'] and c['k']==v['k'] and c['arm']=='eager')
            for v in rows)
    dump('STAGE1',dict(status='PASS' if win else 'FAIL',success=win,rows=rows,
         stage2='ADMITTED' if win else 'SKIPPED_RULE',fresh='PENDING_STAGE2' if win else 'SKIPPED_RULE'))
    checkpoint('stage1_complete',success=win)
if __name__=='__main__':
    basin()
