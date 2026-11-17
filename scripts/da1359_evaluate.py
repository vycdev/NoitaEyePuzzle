"""Separate sealed block production and development-only evaluation."""
from da1359_common import *
from da1359_select import selectors

NAMES=['D-RANK','D-ALL','D-ALL-16x13','D-ALL-19x9','S-CF','v2']

def seal():
    clock('stage1_seal_before',True); f=read(R/'FREEZE.json');panel=read(R/'PANEL.json')
    assert panel['K']==f['K']==3
    for p in f['pins']+[f['binary'],f['refill']]+list(read(R/'STAGE0.json')['pins'].values()):
        assert pin(ROOT/p['path'])==p
    old=read(ROOT/f['control_seals']['path']);assert pin(ROOT/f['control_seals']['path'])==f['control_seals']
    rows=[];panels=[]
    for pp in f['panels']:
        members=[]
        for m in pp['members']:
            p=pin(ROOT/m['path'])
            if m['reused']:assert p==m['pin']
            else:assert p==next(r['output'] for r in panel['new'] if r['tag']==m['tag'])
            packet=read(ROOT/pp['packet']);out=read(ROOT/m['path'])
            assert legal(out['key'],packet['n'],packet['a'])
            projected=projection(packet,out['key'])
            assert projected['text']==out['plaintext'] and abs(projected['objective']-out['objective'])<1e-7
            assert abs(lm_score(out['plaintext'],packet['language'])-out['lm'])<1e-7
            members.append(dict(m,pin=p,independent_key_text_objective_replay=True))
        panels.append(dict(pp,members=members))
    for i,s in enumerate(f['states']):
        assert pin(ROOT/s['state'])==s['state_pin'];assert pin(ROOT/s['packet'])==s['packet_pin']
        target=read(ROOT/s['state'])['key'];pp=next(p for p in panels if p['packet']==s['packet'])
        control=next(r for r in old['rows'] if r['tag']==s['tag'])
        assert pin(ROOT/control['output']['path'])==control['output']
        prior=read(ROOT/control['output']['path'])
        cfB=prior['cf_row_scores'];cfN=prior['cf_name_scores']
        inside=any(m['path']==s['state'] for m in pp['members'])
        for K in (2,3):
            refs=[m for m in pp['members'] if m['path']!=s['state']][:K-1 if inside else K]
            assert len(refs)==(K-1 if inside else K)
            other=[read(ROOT[m['path']])['key'] for m in refs]
            got=selectors(target,other,cfB,cfN)
            blocks=dict(got['blocks'],**{'S-CF':prior['selectors']['S-CF'],'v2':prior['v2_control']})
            randoms={}
            for j,name in enumerate(NAMES):
                B,N=blocks[name]['B'],blocks[name]['N'];rng=random.Random(135920000+i*10000+K*100+j)
                randoms[name]=[dict(B=sorted(rng.sample(range(1,27),len(B))),N=sorted(rng.sample(range(29),len(N)))) for _ in range(1024)]
            output=G/'outputs'/f'{s["tag"]}_K{K}_BLOCKS.json'
            write(output,dict(got,tag=s['tag'],K=K,references=[m['tag'] for m in refs],target_is_panel_member=inside,
                              blocks=blocks,random_blocks=randoms))
            rows.append(dict(tag=s['tag'],K=K,output=pin(output),references=[m['tag'] for m in refs],
                             blocks={name:{t:blocks[name][t] for t in ('B','N')} for name in NAMES}))
    dump('STAGE1_SEALS',dict(sealed_utc=utc(),rows=rows,panels=panels,
                          all_blocks_and_random_draws_sealed_before_grading=True,fresh_answers_parsed=False))
    checkpoint('sealed all disagreement and matched-random blocks before grading',extras=['scripts/da1359_select.py','scripts/da1359_evaluate.py'])

def metric(B,N,wr,wn):
    rb=len(set(B)&set(wr))/len(wr) if wr else 1.
    rn=len(set(N)&set(wn))/len(wn) if wn else 1.
    return dict(row_recall=rb,name_recall=rn,combined=(rb+rn)/2,complete=set(wr)<=set(B) and set(wn)<=set(N),
                row_hits=len(set(B)&set(wr)),name_hits=len(set(N)&set(wn)),
                missing_rows=sorted(set(wr)-set(B)),missing_names=sorted(set(wn)-set(N)))

def aggregate(rows):
    return dict(row_recall=sum(x['row_recall'] for x in rows)/len(rows),
                name_recall=sum(x['name_recall'] for x in rows)/len(rows),
                combined=sum(x['combined'] for x in rows)/len(rows),complete=sum(x['complete'] for x in rows),draws=len(rows))

def grade_all():
    clock('stage1_grade_before');f=read(R/'FREEZE.json');seals=read(R/'STAGE1_SEALS.json')
    # A committed seal is a hard barrier before any development error sets.
    subprocess.run(['git','diff','--exit-code','HEAD','--',str(R/'STAGE1_SEALS.json')],check=True,stdout=subprocess.DEVNULL)
    assert subprocess.run(['git','ls-files','--error-unmatch',str(R/'STAGE1_SEALS.json')],stdout=subprocess.DEVNULL).returncode==0
    records=[];audit=[]
    for s in f['states']:
        key=read(ROOT/s['state'])['key'];truth=read(ROOT/s['answer'])['key']
        wr=[x for x in range(1,27) if key['T'][x]!=truth['T'][x]]
        wn=[r for r in range(29) if key['q'][r]!=truth['q'][r]]
        for K in (2,3):
            ss=next(z for z in seals['rows'] if z['tag']==s['tag'] and z['K']==K)
            assert pin(ROOT/ss['output']['path'])==ss['output'];data=read(ROOT/ss['output']['path'])
            metrics={name:metric(data['blocks'][name]['B'],data['blocks'][name]['N'],wr,wn) for name in NAMES}
            random={name:aggregate([metric(z['B'],z['N'],wr,wn) for z in data['random_blocks'][name]]) for name in NAMES}
            pp=next(p for p in seals['panels'] if p['packet']==s['packet'])
            others=[read(ROOT/m['path'])['key'] for tag in data['references'] for m in pp['members'] if m['tag']==tag]
            # Independent push maps and inverse-name slots verify every fraction
            # in the same physical origin coordinates, on all full-size states.
            for r in range(29):
                expected=sum(inverse(z['q'])[key['q'][r]]!=r for z in others)/len(others)
                assert expected==data['name_disagreement'][r]
            for x in range(27):
                push=inverse([(v+1)%29 for v in key['T'][x]])
                expected=sum(push!=inverse([(v+1)%29 for v in z['T'][x]]) for z in others)/len(others)
                assert expected==data['row_disagreement'][x]
            rec=dict(tag=s['tag'],K=K,total_wrong_rows=len(wr),total_wrong_names=len(wn),
                     wrong_rows=wr,wrong_names=wn,metrics=metrics,random=random,
                     all_size=[len(data['blocks']['D-ALL'][z]) for z in ('B','N')],
                     consensus_wrong_rows=[x for x in wr if data['row_disagreement'][x]==0],
                     consensus_wrong_names=[r for r in wn if data['name_disagreement'][r]==0])
            records.append(rec);audit.append(dict(tag=s['tag'],K=K,row_and_origin_fractions_independently_checked=56))
    summaries={}
    for K in (2,3):
        cohort=[r for r in records if r['K']==K]
        summary={name:aggregate([r['metrics'][name] for r in cohort]) for name in NAMES}
        random={name:dict(row_recall=sum(r['random'][name]['row_recall'] for r in cohort)/8,
                          name_recall=sum(r['random'][name]['name_recall'] for r in cohort)/8,
                          combined=sum(r['random'][name]['combined'] for r in cohort)/8,
                          complete=sum(r['random'][name]['complete'] for r in cohort),draws=8192) for name in NAMES}
        summaries[str(K)]=dict(selectors=summary,random=random)
    eligible=[]
    for name in ('D-RANK','D-ALL-16x13','D-ALL-19x9'):
        values=summaries['3']['selectors'][name]
        harder=any(r['K']==3 and (r['tag'].startswith('en0') or r['tag'].startswith('fresh')) and r['metrics'][name]['complete'] for r in records)
        if values['complete']>=3 and harder and values['combined']>summaries['3']['selectors']['v2']['combined']:eligible.append(name)
    eligible.sort(key=lambda name:(-summaries['3']['selectors'][name]['complete'],-summaries['3']['selectors'][name]['combined'],NAMES.index(name)))
    go=bool(eligible)
    dump('STAGE1',dict(status='GO' if go else 'STOP',GO=go,winner=eligible[0] if go else None,
                      graded_utc=utc(),K=3,K4='NOT_RUN_STAGE_CAP',summary=summaries,rows=records,
                      interpretation='D-ALL uncapped is diagnostic only; full error coverage outside demonstrated envelopes does not qualify.',
                      awake_seconds=clock('stage1_after')))
    dump('AUDIT',dict(status='PASS',rows=audit,fresh_answers_parsed=False,panel_outputs_sealed_before_grading=True))
    panel_grades=[]
    for pp in seals['panels']:
        spec=next(s for s in f['states'] if s['packet']==pp['packet'])
        packet=read(ROOT/spec['packet']);answer=read(ROOT/spec['answer'])
        assert certificate(packet,answer['key'],answer['plaintext'])
        for member in pp['members']:
            out=read(ROOT/member['path']);result=grade(packet,answer,out)
            panel_grades.append(dict(tag=member['tag'],reused=member['reused'],readability=readability(packet,out),
                                     **result,pass_98=result['certified'] and result['correct']>=1007,
                                     interpretation='unchanged restart panel diagnostic; not selector LNS or held-out validation'))
    dump('PANEL_GRADES',dict(rows=panel_grades,graded_after_block_seals=True))
    if not go:
        dump('STAGE2',dict(status='NOT_RUN_STAGE1_STOP',certificates=0,attempts=0,null='NOT_RUN',control='historical1350v2:2/6, not a new run'))
        dump('STAGE3',dict(status='NOT_RUN_STAGE1_STOP',handoff_written=False,fresh_answers_parsed=False))
    checkpoint('Stage 1 disagreement power '+('GO' if go else 'STOP'),extras=['scripts/da1359_select.py','scripts/da1359_evaluate.py'])
    print(json.dumps(dict(GO=go,summary=summaries),indent=2),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
