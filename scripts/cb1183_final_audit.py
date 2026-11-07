"""Post-run administrative audit; no additional puzzle search or Eye statistic."""
from cb1183_common import *

def main():
    frozen=read(R/'FREEZE1183.json')
    assert all(pin(ROOT/x['path'])==x for x in frozen['code'])
    for field in ('beam_power','column','column_protocol','model','zero_count_uniform_auxiliary'):
        x=frozen[field];assert pin(ROOT/x['path'])==x
    x=frozen['menu']['authored'];assert pin(ROOT/x['path'])==x
    model=read(R/'MODEL1183.json')
    for x in [model['model'],*model['training']]:assert pin(ROOT/x['path'])==x
    sources=read(R/'SOURCES1183.json')
    for book in sources['books']:
        for field in ('raw','normalized'):
            x=book[field];assert pin(ROOT/x['path'])==x
    menu=read(R/'MENU1183.json')
    assert all(pin(ROOT/x['path'])==x for x in menu['banks'].values())
    banks={b:read(ROOT/x['path']) for b,x in menu['banks'].items()}
    assert all(len(es)==1024 for es in banks.values())
    summaries={}
    for name,cut in [('TOFFOLI19',12),('POLEFIX17',8)]:
        summary=read(R/f'{name}_1183.json')
        rows=read(ROOT/summary['rows']['path'])
        assert pin(ROOT/summary['rows']['path'])==summary['rows']
        assert len({(x['bank'],x['index']) for x in rows})==len(rows)
        assert all(x['status'] in ('SAT','UNSAT','CAPPED','UNRUN') for x in rows)
        c=collections.Counter((x['bank'],x['status']) for x in rows)
        for bank,counts in summary['counts'].items():
            assert sum(counts.values())==1024
            for status in ('SAT','UNSAT','CAPPED'):
                assert counts[status]==c[bank,status]
            assert counts['UNRUN']==1024-sum(c[bank,s] for s in ('SAT','UNSAT','CAPPED'))
        output_count=0
        for row in rows:
            if 'output' not in row:continue
            op=ROOT/row['output']['path'];assert pin(op)==row['output']
            out=read(op);assert out['status']==row['status']
            spec=read(G/'inputs'/op.name)
            assert spec['name']==name
            assert spec['seconds']==(590 if name=='TOFFOLI19' else 600)
            if name=='TOFFOLI19':assert spec['horizons'] is True
            expected=[[ABC.index(c) for c in s[:min(cut,OPEN[i])]] for i,s in enumerate(banks[row['bank']][row['index']]['prefixes'])]
            assert spec['crib']==expected
            if out['status']=='SAT':assert out['independent_reencryption']
            output_count+=1
        summaries[name]=dict(counts=summary['counts'],row_count=len(rows),rows_with_verified_output=output_count,distinct_full_outputs=len({x['output']['path'] for x in rows if 'output' in x}),status_sources=dict(collections.Counter(x['source'] for x in rows)),per_bank={b:dict(distinct_full_outputs=len({x['output']['path'] for x in rows if x['bank']==b and 'output' in x}),prefilter_status_counts=dict(collections.Counter(x['filter']['status'] for x in rows if x['bank']==b and 'filter' in x)),UNRUN_reasons=dict(collections.Counter(x['source'] for x in rows if x['bank']==b and x['status']=='UNRUN'))) for b in banks})
    write(R/'FINAL_AUDIT1183.json',dict(status='PASS',frozen_code_files=len(frozen['code']),frozen_code_unchanged=True,source_model_protocol_pins_unchanged=True,bank_pins_unchanged=True,exact_caps_and_projected_cribs=True,per_consumer=summaries,post_run_administrative_only=True,no_new_Eye_statistic=True))

if __name__=='__main__':main()
