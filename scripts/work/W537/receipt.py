"""Reconcile grades, admissions and compact receipts for W537."""
from collections import Counter
from itertools import chain
from time import process_time
from screen import S,G,R,read,write,pin,utc,verify,digest


def group(root,out):
    inputs=read(out/'inputs.json')
    grades=read(out/'grades.json')
    held=read(out/'held.json')['rows']
    ambiguity=read(out/'ambiguity.json')['rows']
    replay=read(out/'source_replay.json')['rows']
    seals=[read(out/f'{s}_seal.json')['utc'] for s in ['tapes','probe','main']]
    assert seals==sorted(seals)
    assert len(inputs['fresh'])==grades['windows']==14*len(grades['rows'])
    reveal=read(root/'reveal.json')
    assert set(held)==set(grades['rows'])==set(ambiguity)==set(replay)
    counts=Counter()
    costs=Counter()
    table=[]
    for group,r in grades['rows'].items():
        p,e=r['plant'],r['euler']
        rows=held[group]
        proposal=r['proposal']
        n=len(r['widths'])
        real=r['real']
        win=p['winner']
        counts['plants']+=1
        counts['empty']+=not n
        counts['offered_moves']+=n
        counts['queries']+=r['queries']
        counts[proposal['status']]+=1
        counts['missing']+=real is None
        counts['lost_rank']+=real is not None and win!=real
        counts['hit']+=p['hit']
        counts['structural']+=p['grade']['structural_qualification']
        costs['proposal']+=proposal['total_cpu_s']
        for role,info in [('plant',p),('euler',e)]:
            counts[role+'_selected']+=info['grade']['selected']
            counts[role+'_unchanged']+=len(info['unchanged'])
            counts[role+'_full_depth']+=sum(d==216 for d in info['probe']['depths'].values())
            counts[role+'_zero_penalty']+=sum(v==0 for v in info['scores'].values())
            costs[role+'_probe']+=info['probe_cpu']
            costs[role+'_main']+=info['grade']['cpu_s']
            assert n==len(info['probe']['depths'])
        if win:
            assert len(rows['changes'])==54
            checks=[rows['original']]+rows['changes']
            counts['forecast_'+rows['original']['sat']]+=1
            counts.update(rows['counts'])
            counts['solver_agree']+=sum(c['graph']==c['sat']!='UNKNOWN' for c in checks)
            costs['held_solver']+=sum(sum(c['cpu']) for c in checks)
            if p['hit']:
                assert rows['original']['sat']!='UNSAT'
            if rows['original']['sat']=='UNSAT':
                assert not p['grade']['crib']
        for h,a in ambiguity[group].items():
            counts[h+'_multiple']+=a['count']>1
            counts[h+'_framed']+=a['alternative'] is not None
            counts[h+'_singleton_missing']+=a['count']==1 and real is None
        table.append([int(group),r['width'],n,real,win,
                      rows['original']['sat'] if win else None,p['hybrid']['max_depth'],
                      e['hybrid']['max_depth'],p['grade']['correct'],
                      ambiguity[group]['24']['count'],ambiguity[group]['30']['count']])
    for t,answer in reveal['answers'].items():
        assert digest(answer)==inputs['tickets'][t]['commitment']
        for stage in ['probe','main']:
            folder=root/stage/t
            result=read(folder/'summary.json')
            for call in result['native']:
                assert call['returncode']==0
                if stage=='probe':
                    f=(G.parents[1]/call['output']['path']).read_text().splitlines()
                    counts['initial_score_zero']+=int(f[0].split()[1])==0
    return dict(counts=dict(counts),costs=dict(costs),table=sorted(table),seals=seals,
                reveal=reveal['utc'],audit_cpu=grades['audit_cpu_s'])


if __name__=='__main__':
    data={name:group(root,out) for name,root,out in [('primary',G,R),('repeat',G/'repeat',R/'repeat')]}
    bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not p.is_symlink()]
    write(R/'bulk.json', [p for p in bulk if not p['path'].endswith('/bulk.json')])
    script_pins=[pin(p) for p in sorted(S.rglob('*.py'))]
    files=[pin(p) for out in (R,R/'repeat') for p in sorted(out.iterdir())
           if p.is_file() and p.name!='receipt.json']
    write(R/'receipt.json',dict(utc=utc(),bulk=pin(R/'bulk.json'),files=files,scripts=script_pins,**data))
    sizes=[p['bytes'] for p in files]+[(R/'receipt.json').stat().st_size]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))
    for k,v in data.items():
        print(k,v)
