"""Conditional N11 execution; never overrides a failed frozen power gate."""
import json,time
import common555 as c
c.install();c.history()
from pilot555 import run

def main():
    pilot=json.loads((c.ROOT/'POWER_PILOT.json').read_text());passing=pilot['passing']
    if not passing:
        assert (c.ROOT/'N11_DISCOVERY.json').exists()
        print('NOT RUN: frozen power gate failed');return
    for file,want in json.loads((c.ROOT/'FREEZE.json').read_text())['files'].items():
        assert c.digest(c.ROOT/file)==want
    before=c.clock('stage3_before')
    tags=(425200002,425200006,555000002,555000003)
    from experiment349 import plant
    for tag in tags[2:]:plant(11,tag)
    jobs=[(mode,tag) for tag in tags for mode in passing]
    # Equal per-packet allocation within the remaining global window;2400 is
    # a maximum, and the mandatory final1800s reserve always takes precedence.
    budget=min(2400,(before['remaining_seconds']-1800-20)/len(jobs))
    if budget<3:raise TimeoutError('No research time remains after mandatory closeout reserve')
    c.save('N11_FREEZE.json',dict(passing=passing,per_packet_whole_cap=budget,cap_maximum=2400,
        input_hashes={str(t):c.digest(c.ROOT/f'generated/solver/packet{t}.input.json') for t in tags},
        checkpoint=c.clock('N11_before_timing')))
    rows=[];outputs={}
    for mode,tag in jobs:
        current=c.clock(f'N11_{mode}_{tag}_allocation')
        if current['remaining_seconds']-1800<3:
            rows.append(dict(mode=mode,tag=tag,status='NOT RUN',blocker='Global four-hour cap and mandatory closeout reserve'));continue
        row,out=run(mode,tag,min(budget,current['remaining_seconds']-1800))
        rows.append(row);outputs[mode,tag]=out
        c.save('N11_PROGRESS.json',dict(rows=rows,checkpoint=c.clock(f'N11_{mode}_{tag}_checkpoint')))
    c.save('N11_OUTPUT_SEAL.json',dict(rows=rows,checkpoint=c.clock('N11_outputs_sealed')))
    for row in rows:
        if row.get('status')=='NOT RUN':continue
        answer=json.loads((c.ROOT/f'generated/evaluator/packet{row["tag"]}.answer.json').read_text())
        plant=c.canon(x for body in answer['plaintext'] for x in body)
        row['planted_class_found']=any(tuple(r['plaintext'])==plant for r in outputs[row['mode'],row['tag']]['classes'])
    summaries={}
    for mode in passing:
        selected=[r for r in rows if r['mode']==mode]
        done=sum(r.get('complete',False) and r.get('planted_class_found',False) for r in selected)
        summaries[mode]=dict(complete_with_plant=done,verdict='DISCOVERY_PASS_N11' if done>=3 else 'DISCOVERY_PARTIAL' if done else 'NO_DISCOVERY_GAIN')
    best=max(summaries.values(),key=lambda r:r['complete_with_plant'])
    c.save('N11_DISCOVERY.json',dict(status='RUN',verdict=best['verdict'],rows=rows,summary=summaries,
        checkpoint=c.clock('stage3_checkpoint')))
    print(json.dumps(summaries))

if __name__=='__main__':main()
