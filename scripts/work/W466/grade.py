"""Post-seal grading only. No generator or solver calls."""
from itertools import pairwise
from time import process_time
from collections import defaultdict
from bench import G,R,ARMS,w,audit,read,verify,write,ROOT,digest,utc,gauged_move,packets
from audit import check_twin
from cc2123_common import seed


def decode(key, wire):
    """Track position by physical glyph. Pull row becomes a push on coordinates."""
    push = [key['row'].index(i) for i in range(83)]
    names = {p:i for i,p in enumerate(key['sites'])}
    result = []
    for row in wire:
        positions = [key['physical'].index(i) for i in range(83)]
        tokens = []
        for glyph in row:
            token = names[positions[glyph]]
            tokens.append(token)
            positions = [(p-1)%83 for p in positions]
            if token==26:
                positions = [push[p] for p in positions]
        result.append(tokens)
    return result


def hybrid(packet,moves,result):
    trace=iter(result['steps'])
    native=iter(result['native'])
    spent=0.
    short={}
    longs=[]
    chosen=None
    checks=0
    def step(tag,m,starter,remaining=None):
        nonlocal spent,checks
        item=next(trace)
        assert (item['stage'],item['index'])==(tag,m['index'])
        assert 0<item['cpu_left']<=328.-spent+1e-6
        if not item['native_count']:
            assert item['result'] is None
            return None
        call=next(native)
        assert item['native_count']==1
        assert 0<call['cpu_requested']<=call['launch_cpu_left']+1e-6<=item['cpu_left']+.00001
        output=audit.native_input(packet,m,call,starter)
        spent+=call['cpu_s']
        if tag=='short':
            assert call['cpu_requested']==7
        if tag=='long':
            before=call['cpu_requested']*remaining+63
            assert before>64 and -.00001<=before-item['cpu_left']<.05
        if call['returncode']:
            assert item['result'] is None
            return None
        if tag.startswith('name'):
            selected,charge=item['result']
            assert abs(charge-call['cpu_s'])<1e-8
            audit.native_name(output,packet,m,starter,selected)
            return selected
        checks+=1
        return audit.native_repair(output,call,packet,m,item['result'])
    for move in moves:
        if 328.-spent-result['host_cpu_s']<=7.15 and not any(
                s['stage']=='short' and s['index']==move['index'] for s in result['steps']):
            break
        incumbent=step('short',move,move['deck'])
        if incumbent:
            short[move['index']]=incumbent
            if incumbent['depth']==1027:
                chosen=step('name-short',move,incumbent['deck'])
                if chosen is not None:
                    break
    rank=sorted(short,key=lambda i:-short[i]['depth'])
    assert rank==result['ranked'] and rank[:3]==result['finalists']
    for pos,index in enumerate(rank[:3]):
        if chosen is not None or (328.-spent-result['host_cpu_s']<=64 and not any(
                s['stage']=='long' and s['index']==index for s in result['steps'])):
            break
        move=next(m for m in moves if m['index']==index)
        incumbent=step('long',move,short[index]['deck'],min(3,len(rank))-pos)
        longs.append(index)
        if incumbent and incumbent['depth']==1027:
            chosen=step('name-long',move,incumbent['deck'])
    assert next(trace,None) is None and next(native,None) is None
    assert abs(result['native_cpu_s']-spent)<1e-8 and abs(result['cpu_s']-result['host_cpu_s']-spent)<1e-8
    assert chosen==result['selected']
    return dict(checked=checks,judged=list(short),ranked=rank,longs=longs,
                depths={i:v['depth'] for i,v in short.items()},
                max_depth=max((s['result']['depth'] for s in result['steps']
                               if s['stage'] in ('short','long') and s['result']),default=0))


def grade(box,packet,answer,proposal,moves,real):
    grades={}
    for arm in ARMS:
        root=box/arm
        result=read(root/'summary.json')
        if arm=='first_offer':
            proof=audit.audit_first(root,packet,moves,result)
            calls=[(a['index'],c) for a in result['attempts'] for c in read(root/a['folder']/'audit.json')['native']]
        else:
            proof=(hybrid(packet,moves,result) if arm=='hybrid' else
                   audit.audit_short(packet,moves,result,328.,7.,True))
            calls=list(zip([s['index'] for s in result['steps'] if s['native_count']],result['native'],strict=True))
        selected=result['selected']
        info=audit.grade_selected(result,packet,answer,proposal)
        if selected:
            assert decode(selected['key'],packet['glyphs'])==selected['plaintext']
        info['structural_qualification'] &= real is not None
        accounting=defaultdict(float)
        for i,c in calls:
            accounting['naming' if c['program']=='cc2123-namer' else
                       'short' if c['label'].startswith(('judge','short')) else 'long']+=c['cpu_s']
        grades[arm]=info|dict(proof=proof,real_judged=real in proof['judged'],phases=accounting,
                              host=result['host_cpu_s'],calls=len(calls))
    return grades


def main():
    start=process_time()
    reveal=read(G/'reveal.json')
    for stage,ref in reveal['seals'].items():
        sealed=audit.validate_seal({stage+'_seal':ref},stage)
        assert all(not x['failure'] for x in sealed['tickets'].values())
    freeze=read(R/'freeze.json')
    for ref in freeze['files']+[freeze[k] for k in ('protocol','book','build')]:
        verify(ref)
    inputs=read(R/'inputs.json')
    for ref in read(R/'offers.json').values():
        verify(ref)
    reservations=read(ROOT/'results/work/W431/reservations.json')
    old=sum(reservations['prior'].values(),[])+reservations['fresh']
    old+=read(ROOT/'results/work/W431/conversion_inputs.json')['fresh_windows']
    book=dict(packets.runos())
    windows=sorted(old+inputs['fresh'])
    assert all(r!=s or b<=c for (r,a,b),(s,c,d) in pairwise(windows))
    assert len({bytes(book[r][a:b]) for r,a,b in windows if b-a==136})==378
    answers=reveal['answers']
    rows={}
    readings={}
    for group in range(1,5):
        cases={a['role']:t for t,a in answers.items() if a['group']==group}
        plant=answers[cases['plant']]
        pair=plant['pair']
        tape=G/'tapes'/pair
        packet=read(tape/'packet.json')
        proposal=read(tape/'proposal.json')
        history=audit.audit_order(tape,packet,proposal)
        moves=history['moves']
        assert len(moves)<=16 and proposal['moves']==len(moves)
        assert proposal['status'] in ('CPU_CAP','COVERED_16','EXHAUSTED')
        if proposal['status']=='COVERED_16':
            assert len(moves)==16
        generating=gauged_move(plant['key'])
        real=next((m for m in moves if m['move']==generating),None)
        index=real['index'] if real else None
        delayed=bool(real and len(moves)>=10)
        seeds={m['index']:{kind:seed(digest([pair,m['move']])+'/'+kind) for kind in ('repair','name')} for m in moves}
        row=dict(width=plant['width'],block=plant['block'],attempt=plant['source']['source_attempt'],
                 pair=pair,proposal=proposal,queries=len(history['queries']),real=index,seeds=seeds,
                 delayed=delayed)
        wires={}
        for role,ticket in cases.items():
            answer=answers[ticket]
            receipt=inputs['tickets'][ticket]
            assert receipt['commitment']==digest(answer)
            full=read(ROOT/verify(receipt['packet'])['path'])
            assert full['ticket']==pair and full['crib']==packet['crib'] and packets.frame_ok(full['glyphs'])
            wires[role]=full['glyphs']
            assert [r[:30] for r in wires[role]]==packet['glyphs']
            if role=='plant':
                assert audit.verify_full(plant['key'],plant['plain'],full)
                assert decode(plant['key'],full['glyphs'])==plant['plain']
            for stage in ['main','delay']:
                box=G/stage/ticket
                if stage=='delay' and not delayed:
                    assert not box.exists()
                    continue
                assert full==read(box/'packet.json')
                build,offers=read(box/'offers.json')
                assert offers==(moves if stage=='main' else [m for m in moves if m!=real][:9]+[real])
                for move in offers:
                    audit.check_arcs(full,move)
                grades=grade(box,full,answer,proposal,offers,index)
                row[stage+'_'+role]=grades
                for arm,g in grades.items():
                    if g['selected']:
                        display=g.pop('display')
                        key=digest(display)
                        readings[key]=display
                        g['reading']=key
        row['changes']=check_twin(wires['plant'],wires['euler'])
        assert all(a!=b for a,b in zip(wires['plant'],wires['euler']))
        rows[group]=row
    write(R/'readings.json',readings)
    write(R/'grades.json',dict(utc=utc(),rows=rows,audit_cpu_s=process_time()-start,
                                reveal_sha256=digest(reveal),seals=reveal['seals']))
    for i,r in rows.items():
        print(i,r['width'],r['proposal']['moves'],r['real'],r['proposal']['status'])
        for k,g in r.items():
            if k.startswith(('main_','delay_')):
                print(k,[(a,x['correct'],round(x['cpu_s'],3),x['proof']['max_depth']) for a,x in g.items()])


if __name__=='__main__':
    main()
