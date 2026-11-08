"""Assess sealed synthetic matched outputs; no search or Eye access."""
import sk1208_run as m

def assess():
    rows=[]
    loaded=False
    for host in ('CARRY','A30'):
        rp=m.R/f'MATCHED_{host}1208.json'
        if not rp.exists()or not m.read(rp).get('complete'):continue
        data=m.read(rp)
        assert (m.R/f'FALLBACK_SEAL_{host}_R1208.json').exists()
        assert (m.R/f'FALLBACK_SEAL_{host}_S21208.json').exists()
        packets=m.read(m.R/f'FALLBACK_INPUT_{host}1208.json')['packets']
        for row in data['rows']:
            if row['status']!='SAT':continue
            if not loaded:m.load_selector();loaded=True
            p=next(p for p in packets if p['language']==row['language'])
            assert m.pin(m.ROOT/p['answer']['path'])==p['answer']
            spec=m.read(m.G/f'inputs/{row["tag"]}.json')
            assert m.pin(m.ROOT/row['output']['path'])==row['output']
            o=m.read(m.ROOT/row['output']['path'])
            g=m.grade(o,m.read(m.ROOT/p['answer']['path']),spec['config'],spec['ct'],spec['ties'],'assessment_'+row['tag'])
            q=m.read(m.ROOT/g['selected']['path'])
            ft=m.readability(q['plaintext'],spec['config']['alphabet'])
            rows.append(dict(host=host,level=row['level'],language=row['language'],tag=row['tag'],seconds=row['seconds'],correct=g['correct'],total=1027,exact=g['correct']==1027,equivalence_certified=g['equivalence_certified'],source_recovered=g['success'],frozen_readable=bool(ft['accepted_v3']),features=ft,selected=g['selected'],selector=g['selector']))
    result=dict(status='COMPLETE',rows=rows,source_recovered=sum(r['source_recovered']for r in rows),frozen_readable=sum(r['frozen_readable']for r in rows),all_matched_arms_sealed_before_answers=True,owner_gate_credit=False,Eye_read_or_hashed=False,scope='Post-run synthetic assessment with frozen1205 identity/reflection selector, independent physical replay and A27v3. Does not alter matched selection, power or gate decisions.')
    m.write(m.R/'READABLE_PRACTICE1208.json',result)
    return result

if __name__=='__main__':
    print(m.json.dumps(m.compact(assess())))
