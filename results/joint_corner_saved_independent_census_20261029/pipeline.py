"""Independent saved-packet processing. Main requires sealed pilot and freeze."""
import hashlib,json,sys,time,datetime
from fractions import Fraction
from pathlib import Path
from measures import card,returns,onset,provenance
from physical import Machine
from source_replay import replay
from structure import structure
from verify import check,dump,load
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/joint_corner_fresh_redteam_20261029/generated')
OUT=Path(__file__).resolve().parent

def scalar(x):return float(x) if isinstance(x,Fraction) else x

def build_row(q,H,base,cache):
    tag=(q['trial'],q['source_level'])
    if tag not in cache:cache[tag]=replay(base,q['source_level'])
    for k,v in cache[tag].items():assert q[k]==v,(tag,k)
    machine=Machine(q['mechanism'],q['key'],q['trial'],q['pi'])
    for ct,pt in zip(q['S'],q['pt']):
        assert machine.run(ct,True)==pt
        assert machine.run(pt)==ct
    before,remaining=provenance(q)
    assert (before,remaining)==(q['copy_before'],q['copy_tokens'])
    c=card(q['S'],H);lag=returns(q['S']);check(q,H,{**c,**lag});graph=structure(q['S'],H)
    out={k:scalar(v) for k,v in c.items()};out.update({k:scalar(lag[k]) for k in ('S2','E8','lag_counts','opportunities','bins','bin_opportunities','marginals')})
    out.update(graph);out['onset']=onset(c['b'],lag['S2'],c['C6'],lag['E8']);out.update({k:q[k] for k in ('trial','id','control','language')})
    out.update(copy_before=before,copy_tokens=remaining,copy_fraction=remaining/sum(map(len,q['pt'])),events_count=len(q['events']),optional_events=len(q['events'])-4)
    return out

def run(stage):
    start=time.monotonic();selection=json.loads((OUT/'generated'/'SELECTION.json').read_text());ids={x['trial'] for x in selection['identities']}
    if stage=='pilot':
        ids={min(x['trial'] for x in selection['identities'] if x['language']==lang) for lang in ('en','fi')}
    elif stage=='main':
        assert (OUT/'FREEZE.json').exists() and json.loads((OUT/'FREEZE.json').read_text())['pilot']=='PASS'
    else:raise ValueError(stage)
    bases={x['trial']:x for x in map(json.loads,(SRC/'main_base.jsonl').open()) if x['trial'] in ids}
    det={(x['trial'],x['id'],x['control']):x['H'] for x in map(json.loads,(SRC/'main_detect.jsonl').open()) if x['trial'] in ids}
    packets=[x for x in map(json.loads,(SRC/'main_packets.jsonl').open()) if x['trial'] in ids]
    expected={(x['trial'],x['cell'],x['control']) for x in selection['identities'] if x['trial'] in ids}
    assert set(det)==expected and len(packets)==len(expected)
    cache={};rows=[]
    for q in packets:
        if datetime.datetime.now(datetime.timezone.utc)>=datetime.datetime(2026,10,29,22,2,4,tzinfo=datetime.timezone.utc):raise TimeoutError('delivery reserve reached; no replacement')
        k=(q['trial'],q['id'],q['control']);rows.append(build_row(q,det[k],bases[q['trial']],cache))
    path=OUT/'generated'/f'{stage}_rows.jsonl';dump(rows,path);again=load(path,expected);assert len(again)==len(rows)
    elapsed=time.monotonic()-start
    print(json.dumps({'stage':stage,'rows':len(rows),'seconds':elapsed,'groups':len(ids)}),flush=True)
if __name__=='__main__':run(sys.argv[1])
