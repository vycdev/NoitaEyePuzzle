"""Post-test description of frozen synthetic outputs; no retuning or Eye read."""
from el1287_common import *
from el1287_run import unpacked
def run():
    assert not read(R/'STAGE2.json')['primary_powered']
    out=[];setting=read(R/'PROTOCOL.json')['settings']['2']
    for row in read(G/'FRESH_INDEX.json'):
        if row['phase']!='fresh' or row['law']!='L1249':continue
        p=read(ROOT/row['packet']['path']);pt=p['answer']['plaintext']
        for q in scored(unpacked(ROOT/row['candidates']['path']),**setting):
            total=bad=0;trims=[]
            for w in link_windows([q]):
                bits=[pt[w['i']][w['s']+k]==pt[w['j']][w['t']+k] for k in range(w['n'])]
                total+=len(bits);bad+=sum(not b for b in bits)
                first=next((k for k,b in enumerate(bits) if b),len(bits));last=next((k for k,b in enumerate(reversed(bits)) if b),len(bits))
                core=bits[first:len(bits)-last] if first<len(bits) else []
                trims.append(bool(core) and all(core))
            delta=q['t']-q['s'];gapdiff=sum(pt[q['i']][t]!=pt[q['j']][t+delta] for t in range(q['e'],q['e']+q['gap']))
            out.append(dict(language=row['language'],index=row['index'],positions=total,bad_positions=bad,both_sides_only_endpoint_errors=all(trims),gap_differences=gapdiff))
    result=dict(posthoc_description_only=True,not_new_power_or_tuning=True,L1249_links=len(out),all_false_by_strict_truth=all(z['bad_positions']>0 or not z['gap_differences'] for z in out),links_with_wrong_side_positions=sum(z['bad_positions']>0 for z in out),links_without_actual_gap_edit=sum(z['gap_differences']==0 for z in out),only_endpoint_errors=sum(z['both_sides_only_endpoint_errors'] for z in out),bad_positions=sum(z['bad_positions'] for z in out),positions=sum(z['positions'] for z in out),rows=out)
    previous=read(R/'BOUNDARY_DIAGNOSTIC.json') if (R/'BOUNDARY_DIAGNOSTIC.json').exists() else None
    if previous:assert result==previous,'POSTHOC_REPRODUCTION_MISMATCH'
    dump('BOUNDARY_DIAGNOSTIC',result)
    dump('DIAGNOSTIC_CODE',dict(posthoc=True,code=pin(Path(__file__).resolve()),uses_only='Already scored fresh synthetic L1249 packets and sealed candidate output; no new model/statistic selection or Eye access.'))
    print(json.dumps({k:v for k,v in result.items() if k!='rows'}))
if __name__=='__main__':run()
