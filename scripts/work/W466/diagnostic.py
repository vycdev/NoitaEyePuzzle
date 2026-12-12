"""Audit eighth-place follow-up, account for the unused tail and compare timed judges."""
from collections import defaultdict
from itertools import combinations
from grade import grade
from bench import G,R,ARMS,audit,read,verify,write,utc,pin,digest,gauged_move,ROOT


def read_deck(call):
    line=(ROOT/verify(call["output"])["path"]).read_text().splitlines()[2]
    return list(map(int,line.split()[1:]))


def judges(box,arm):
    root=box/arm
    result=read(root/'summary.json')
    if arm=='first_offer':
        for attempt in result['attempts']:
            a=read(root/attempt['folder']/'audit.json')
            for j in a['judges']:
                output=read_deck(a['native'][0])
                yield attempt['index'], (j['depth'],digest(output))
    else:
        for step in result['steps']:
            if step['stage']=='short' and step['result']:
                j=step['result']
                yield step['index'], (j['depth'],digest(j['deck']))


def main():
    seal=pin(R/'last_seal.json')
    audit.validate_seal(dict(last_seal=seal),'last')
    for ref in read(R/'last_inputs.json')['offers']:
        verify(ref)
    answers=read(G/'reveal.json')['answers']
    grades=read(R/'grades.json')['rows']
    repeated=defaultdict(dict)
    extra={}
    tails={}
    for ticket,answer in answers.items():
        info=grades[str(answer['group'])]
        real=info['real']
        root=G/'main'/ticket
        packet=read(root/'packet.json')
        build,moves=read(root/'offers.json')
        for stage in ('main','delay','last'):
            box=G/stage/ticket
            if not box.exists():
                continue
            for arm in ARMS:
                for i,score in judges(box,arm):
                    repeated[ticket+'/'+str(i)][stage+'/'+arm]=score
            if stage=='last':
                assert packet==read(box/'packet.json') and len(moves)==8
                order=[m for m in moves if m['index']!=real]+[moves[real-1]]
                assert [build,order]==read(box/'offers.json')
                for move in order:
                    audit.check_arcs(packet,move)
                extra[answer['role']]=grade(box,packet,answer,info['proposal'],order,real)
            if stage=='delay' and answer['role']=='plant':
                first=read(root/'short_first'/'summary.json')
                direct=read(box/'hybrid'/'summary.json')
                short={s['index']:s['result'] for s in first['steps'] if s['stage']=='short'}
                order=[m['index'] for m in moves if m['index']!=real]
                order.insert(9,real)
                assert len(short)==len(order)
                complete=[i for i in order if short[i] and short[i]['depth']==1027]
                same=(first['selected'] is not None and direct['selected'] is not None and
                      first['selected']['key']==direct['selected']['key'] and
                      first['selected']['plaintext']==direct['selected']['plaintext'])
                record=dict(order=order,full=complete,same=same)
                if complete==[real] and same:
                    assert [s['stage'] for s in first['steps']]==['short']*len(order)+['name-short']
                    avoided=sum(short[i]['cpu_s'] for i in order[10:])
                    fraction=avoided/first['native_cpu_s']
                    record.update(avoided=avoided,fraction=fraction,positive=fraction>=.25,
                                  full_native=first['native_cpu_s'],replay_native=first['native_cpu_s']-avoided)
                tails[ticket]=record
    stats={}
    for name,predicate in [('all',lambda a,b:True),('same_order',lambda a,b:a.split('/')[0]==b.split('/')[0]),
                            ('same_arm',lambda a,b:a.split('/')[1]==b.split('/')[1])]:
        pairs=[(v[a],v[b]) for v in repeated.values() for a,b in combinations(v,2) if predicate(a,b)]
        stats[name]=dict(n=len(pairs),deck=sum(a[1]==b[1] for a,b in pairs),
                         depth=sum(a[0]==b[0] for a,b in pairs),full=sum((a[0]==1027)==(b[0]==1027) for a,b in pairs))
    write(R/'diagnostic.json',dict(utc=utc(),last=extra,tails=tails,stats=stats,
                                   repeated=repeated,seal=seal))
    print(stats,tails)
    for role,rows in extra.items():
        for arm,g in rows.items():
            print(role,arm,g['correct'],g['cpu_s'],g['real_judged'],g['proof']['max_depth'])
            if g['selected']:
                print(digest(g['display']))

if __name__=='__main__':
    main()
