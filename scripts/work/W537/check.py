"""Post-seal W537 replay. Reconstruct the short repair order without using native depths."""
from itertools import pairwise, zip_longest
from pathlib import Path
from random import Random
from time import process_time
from screen import G,R,ROOT,NS,b,audit,packets,w,read,verify,write,seed,digest,utc,pin
from unittest.mock import patch
from screen import prior_windows,clipped,pattern
from grade import decode,hybrid
from audit import check_twin


def depth_dp(glyphs,deck,row):
    # Inverse glyph positions. DP takes or skips every site, forcing the sites read so far.
    inv = [row.index(i) for i in range(83)]
    positions = [[deck.index(i) for i in range(83)] for _ in glyphs]
    required = {0}
    depth = 0
    for column in zip_longest(*glyphs):
        for j,g in enumerate(column):
            if g is None:
                continue
            s = positions[j][g]
            required.add(s)
            skip,take = -1000,1
            for i in range(1,83):
                skip,take = (max(skip,take) if i not in required else -1000,
                             1+skip if i!=82 and row[i]!=82 else -1000)
            if row[0]==82 or len(required)>27 or max(skip,take)<27:
                return depth
            positions[j] = [(x-1)%83 if s else inv[(x-1)%83] for x in positions[j]]
            depth+=1
    return depth


def seals(reveal):
    for stage,ref in reveal['seals'].items():
        sealed=audit.validate_seal({stage+'_seal':ref},stage)
        assert all(not x['failure'] for x in sealed['tickets'].values())


def check_ticket(root,ticket,full,moves,answer,proposal,real,ns):
    idx = [m['index'] for m in moves]
    results = {}
    packet=read(root/'probe'/ticket/'packet.json')
    for stage in ['probe','main']:
        folder = root/stage/ticket
        active=packet if stage=='probe' else full
        expected=moves if stage=='probe' else [m for m in moves if m['index']==win]
        assert read(folder/'packet.json')==active and read(folder/'offers.json')[1]==expected
        result = read(folder/'summary.json')
        for s in result['steps']:
            if s['stage'] in ('short','long') and s['result']:
                m = moves[idx.index(s['index'])]
                r = s['result']
                assert depth_dp(active['glyphs'],r['deck'],m['move'])==r['depth']
        if stage=='probe':
            with patch.object(audit,'CELLS',216):
                proof=audit.audit_short(packet,moves,result,20.,2.,False)
            results['unchanged']=[s['index'] for s in result['steps'] if s['result'] and
                                  s['result']['deck']==moves[s['index']-1]['deck']]
            assert result['cpu_s']<=20 and len(result['native'])==len(moves)
            rank=proof['ranked']
            random=idx[:]
            Random(seed(ns+'/random/'+full['ticket'])).shuffle(random)
            assert random==result['random']
            depths=proof['depths']
            win=rank[0] if rank else None
            scores={s['index']:s['result']['score'] for s in result['steps'] if s['result']}
            score_rank=sorted(scores,key=lambda i:(-scores[i],i))
            results.update(scores=scores,score_rank=score_rank,probe=proof,probe_cpu=result['cpu_s'],random_order=random,
                           winner=win,hit=bool(rank and win==real),
                           first_hit=bool(idx and idx[0]==real),random_hit=bool(random and random[0]==real),
                           top_ties=sum(d==depths[win] for d in depths.values()) if rank else 0)
        else:
            proof=hybrid(full,[m for m in moves if m['index']==win],result)
            assert result['cpu_s']<=180. and all(s['cpu_left']<=178 for s in result['steps'])
            spent=0.
            calls=iter(result['native'])
            for step in result['steps']:
                assert 178.-spent-result['host_cpu_s']-1e-5<=step['cpu_left']<=178.-spent+1e-5
                if step['native_count']:
                    spent+=next(calls)['cpu_s']
            if result['selected']:
                sel=result['selected']
                assert decode(sel['key'],full['glyphs'])==sel['plaintext']
                assert sel['key']['row']==moves[idx.index(win)]['move']
            grade=audit.grade_selected(result,full,answer,proposal)
            grade['structural_qualification'] &= results['hit']
            results.update(hybrid=proof,grade=grade,charges=[
                [s['stage'],c['cpu_requested'],c['cpu_s']] for s,c in
                zip([x for x in result['steps'] if x['native_count']],result['native'],strict=True)])
    return results


def check_group(root,inputs,answers,tape,ns,readings):
    cases={v['role']:k for k,v in answers.items()}
    plant=answers[cases['plant']]
    pair=plant['pair']
    packet=read(tape/'packet.json')
    proposal=read(tape/'proposal.json')
    assert proposal['total_cpu_s']<=180. and proposal['status'] in ('COVERED_8','CPU_CAP','EXHAUSTED')
    assert all(len(x)==24 for x in packet['glyphs']+packet['crib'])
    history=audit.audit_order(tape,packet,proposal)
    moves=history['moves']
    assert len(moves)==proposal['moves']<=8
    if proposal['status']=='COVERED_8':
        assert len(moves)==8
    generating=b.gauged_move(plant['key'])
    real=next((m['index'] for m in moves if m['move']==generating),None)
    row=dict(width=plant['width'],block=plant['block'],attempt=plant['source']['source_attempt'],
             pair=pair,proposal=proposal,queries=len(history['queries']),real=real,
             widths=[m['width'] for m in moves],move_pins=[digest(m['move']) for m in moves])
    wires={}
    for role,ticket in cases.items():
        answer=answers[ticket]
        receipt=inputs['tickets'][ticket]
        assert receipt['commitment']==digest(answer)
        full=read(ROOT/verify(receipt['packet'])['path'])
        assert digest(full)==receipt['packet_digest']
        assert full['ticket']==pair and packets.frame_ok(full['glyphs'])
        assert clipped(plant['plain'],full['glyphs'],pair)==packet==read(root/'probe'/ticket/'packet.json')
        assert pattern([r[:30] for r in plant['plain']],26)[0]==full['crib']
        wires[role]=full['glyphs']
        assert [x[:24] for x in wires[role]]==packet['glyphs']
        for m in moves:
            audit.check_arcs(packet,m)
        if role=='plant':
            assert audit.verify_full(plant['key'],plant['plain'],full)
            assert decode(plant['key'],full['glyphs'])==plant['plain']
        row[role]=check_ticket(root,ticket,full,moves,answer,proposal,real,ns)
        grade=row[role].get('grade',dict(selected=False))
        if grade['selected']:
            text=grade.pop('display')
            grade['reading']=digest(text)
            readings[digest(text)]=text
    assert row['plant']['probe']==row['euler']['probe']
    row['changes']=check_twin(wires['plant'],wires['euler'])
    assert all(a!=b for a,b in zip(wires['plant'],wires['euler']))
    return row


def verify_sources(fresh):
    prev=ROOT/'results/work/W431'
    reservations=read(prev/'reservations.json')
    used=sum(reservations['prior'].values(), []) + reservations['fresh']
    used+=read(prev/'conversion_inputs.json')['fresh_windows']
    used+=read(ROOT/'results/work/W466/inputs.json')['fresh']
    book=dict(packets.runos())
    used+=prior_windows()
    windows=sorted(fresh)
    assert all(r!=s or b<=c or d<=a for r,a,b in fresh for s,c,d in used)
    assert not {bytes(book[r][a:b]) for r,a,b in fresh}&{bytes(book[r][a:b]) for r,a,b in used}
    assert all(r!=s or b<=c for (r,a,b),(s,c,d) in pairwise(windows))
    assert len({bytes(book[r][a:b]) for r,a,b in windows if b-a==136})==len(windows)
    return len(windows)


def main():
    start=process_time()
    reveal=read(G/'reveal.json')
    seals(reveal)
    freeze=read(R/'freeze.json')
    for ref in freeze['files']+[freeze[k] for k in ('protocol','book','build')]:
        verify(ref)
    inputs=read(R/'released.json')
    original=read(R/'inputs.json')
    assert original['fresh']==inputs['fresh']
    for t,p in original['tickets'].items():
        assert p.items()<=inputs['tickets'][t].items()
    rows,readings={},{}
    for i in range(1,5):
        cases={t:a for t,a in reveal['answers'].items() if a['group']==i}
        pair=next(iter(cases.values()))['pair']
        rows[i]=check_group(G,inputs,cases,G/'tapes'/pair,NS,readings)
    write(R/'readings.json',readings)
    write(R/'grades.json',dict(utc=utc(),rows=rows,windows=verify_sources(inputs['fresh']),
          capacity_checks=audit.finite_capacity(),reveal=pin(G/'reveal.json'),audit_cpu_s=process_time()-start))


if __name__=='__main__':
    main()
