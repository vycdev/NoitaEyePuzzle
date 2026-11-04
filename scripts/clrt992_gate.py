"""Independent replay of the sealed SW gate; freeze the Eye replay by pricing."""
from clrt992_common import *
import random
import statistics

SHAPE=[24,24,24,5,9,5,40,40,40]
REAL=ROOT/'results/marathon68_980_20261103/MENUS980/A27_real_ac9eb856c10d3ccdfe0ff1df3708af592515133998b46e4693de3e2301d2d9eb.jsonl'
DECOY=ROOT/'results/marathon68_980_20261103/MENUS980/A27_decoy_011d01416834b2866528d442e8d6e940d18fb4864e171e3794dcc23ed961763a.jsonl'

def menu(path):
    return [json.loads(s) for s in path.read_text().splitlines()]

def prefixes(entry):
    result=[]
    for text,length in zip(entry['prefixes'],SHAPE):
        assert len(text)>=length
        result.append([('abcdefghijklmnopqrstuvwxyz '.index(c)) for c in text[:length]])
    return result

def main():
    checkpoint('stage2_before_gate')
    assert read(R/'STAGE1_RESULT992.json')['passed']
    entries=menu(REAL)
    old=read(ROOT/'results/leading_free_naming_menu_984_20261103/GATE984_RESULT.json')
    schedule=[]
    for row in old['rows']:
        i=row['plant'];hidden=row['hidden_index']
        rng=random.Random(992200000+i)
        wrong=sorted(rng.sample([j for j in range(len(entries)) if j!=hidden],50))
        indices=sorted([hidden,*wrong])
        schedule.append(dict(plant=i,hidden=hidden,wrong=wrong,indices=indices))
    write(R/'GATE_REPLAY_FREEZE992.json',dict(shape=SHAPE,schedule=schedule,cap=60,selection='Numeric keyword then full naming; exhaustive complete set; historical replay, no new freshness credit',calls=612,structural_nulls='Both sealed984 nulls per plant, each the same51 selected menu entries',seeds='992200000+i',seal_before_answers=True))
    outputs=[]
    for sched in schedule:
        i=sched['plant']
        for tag,path in [(f'p{i}',S984/f'inputs/gate_{i}.json')]+[(f'n{i}_{n}',S984/f'inputs/gate_null_{i}_{n}.json') for n in range(2)]:
            c=read(path)['ciphertext']
            for j in sched['indices']:
                name=f's2_{tag}_m{j:04d}'
                w,s=solve(name,c,prefixes(entries[j]),cap=60)
                outputs.append(dict(plant=i,tag=tag,index=j,witnesses=w,summary=s))
                if s['status'] not in ['EMPTY','EXHAUSTIVE']:
                    write(R/'GATE_UNRESOLVED992.json',dict(name=name,summary=s,reason='Cap or witness limit is unresolved, never rejection'))
                    raise RuntimeError('GATE_UNRESOLVED: limit reached')
                if not tag.startswith('p') or j!=sched['hidden']:
                    assert not w and s['status']=='EMPTY','FAILED_CONTROL wrong/null not empty'
                else:
                    assert len(w)==1 and s['status']=='EXHAUSTIVE','FAILED_CONTROL true entry mismatch'
            print('finished',tag,flush=True)
    write(R/'GATE_OUTPUT_SEAL992.json',dict(rows=[dict(name=x['summary']['name'],sha256=x['summary']['output_sha256']) for x in outputs]))
    grades=[]
    for sched in schedule:
        i=sched['plant'];answer=read(S984/f'answers/gate_{i}.json')
        x=next(x for x in outputs if x['tag']==f'p{i}' and x['index']==sched['hidden'])
        w=x['witnesses'][0];c=read(S984/f'inputs/gate_{i}.json')['ciphertext']
        text=decode(c,w['keyword'],w['q'])
        assert text==answer['text'] and w['q']==answer['q'] and w['keyword']==answer['w'],'FAILED_CONTROL gate truth mismatch'
        # Old serialized output is data, never production source code.
        op=S984/f'outputs/gate_p{i}_m{sched["hidden"]:04d}.jsonl'
        oldrows=[json.loads(z) for z in op.read_text().splitlines()]
        oldwit=[z for z in oldrows if 'q' in z]
        assert len(oldwit)==1 and oldwit[0]['q']==w['q'] and oldwit[0]['w']==w['keyword'],'FAILED_CONTROL original engine key disagreement'
        grades.append(dict(plant=i,exact_keyword=True,exact_naming=True,correct=sum(map(len,text)),original_key_set_agrees=True))
    times=[x['summary']['wall_seconds'] for x in outputs if x['tag'].startswith('p') and x['index']!=schedule[x['plant']]['hidden']]
    times.sort();median=statistics.median(times);p95=times[int(.95*(len(times)-1))]
    # Conservative measured95th percentile plus20%; setup already in wall time.
    rate=1.2*p95
    full=2200*rate<=80*60
    real_indices=list(range(2000)) if full else sorted(random.Random(992300000).sample(range(2000),600))
    null_indices=sorted(random.Random(992300001).sample(range(2000),100))
    freeze=dict(choice='REPLAY_FULL' if full else 'REPLAY_SAMPLED',real_indices=real_indices,decoy_indices=list(range(200)),null_indices=null_indices,
                shape=SHAPE,cap_seconds=60,keyword_domain=531441,engine_sha256=sha(G/'engine'),source_sha256=sha(ROOT/'scripts/clrt992_engine.cpp'),
                wrong_median_seconds=median,wrong_p95_seconds=p95,forecast_rate_seconds=rate,eye_forecast_seconds=(len(real_indices)+200)*rate,
                stage3_forecast_seconds=(len(real_indices)+600)*rate,
                null_law='Unchanged981/904/759 physical structural kernel/detector, four parents with992900000+4j+i, j=0, i=0..3; certify before solving100frozen real entries each; no seed replacement',
                verdicts='REPLAY_AGREES only if every call exhaustive empty; any cap REPLAY_UNRESOLVED; any legal key requires separate physical and original engine replay, REPLAY_DISAGREES if sets differ',
                guard='Stop new Stage3 calls at180awake minutes or200charged machine minutes; no cap is rejection',
                gate_replay=True,fresh_gate=False,seal_before_eye=True)
    write(R/'GATE_RESULT992.json',dict(passed=len(grades)>=3,recoveries=len(grades),grades=grades,calls=len(outputs),wrong_calls=200,null_calls=408,null_keys=0,wrong_keys=0,caps=0,median_seconds=median,p95_seconds=p95))
    write(R/'REPLAY_FREEZE992.json',freeze)
    (R/'REPLAY992.md').write_text(f'''# Frozen independent Eye replay992

Choice: **{freeze['choice']}**, {len(real_indices)} real entries and all200 decoys.
Four structural Eye-parent nulls run first, each100 seeded real entries.
Only the framed933 packet SHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f is read.
CL rules, free83 naming, per-body reset, A27, SW{SHAPE}, all531441 keywords.
One worker;60s cap per entry; any cap unresolved. No settings chosen from Eyes.
Historical gate replay:4/4 exact full key/naming/text;200wrong+408null calls empty.
This audits the prior frozen gate; it supplies no newly fresh-source gate credit.
Measured wrong-call median{median:.6f}s,95th percentile{p95:.6f}s; price1.2*p95={rate:.6f}s.
Full2200-call price{2200*rate/60:.3f}minutes against80machine minutes.
Chosen Eye price{freeze['eye_forecast_seconds']/60:.3f}minutes; with400null calls{freeze['stage3_forecast_seconds']/60:.3f}minutes.
Null law: {freeze['null_law']}.
Exact indices and engine/source pins are in REPLAY_FREEZE992.json.
Prior all-nine geometry is calibration, not a held-out prediction.
Every witness is physically re-encrypted; any mismatch holds984/991claims.
Any readable Eye text triggers Tier2 and stops this run.
This protocol and machine-readable freeze must be committed and pushed before Eye values.
''')
    checkpoint('stage2_complete',calls=len(outputs),recoveries=len(grades),choice=freeze['choice'],forecast_minutes=freeze['stage3_forecast_seconds']/60)

if __name__=='__main__':main()
