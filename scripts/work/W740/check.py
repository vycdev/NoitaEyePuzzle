"""Cross-check compact decisions and generate a manifest of deterministic local data."""
from core import GEN, OUT, LABELS, CODES, STOPS, KEYWORDS, save
import hashlib
import json


def load(name):
    return json.loads((OUT/(name+'.json')).read_text())


def digest(path):
    return dict(bytes=path.stat().st_size, sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    raw = load('audit')
    assert raw['tables']==raw['distinct']==len(raw['certificates'])==167
    assert raw['distinct_Q']==668 and sum(raw['panel_lengths'])==1036
    assert all(len(x['lengths'])==82 and sum(x['lengths'])==x['draws']
               for x in raw['certificates'])
    literal = load('literal')
    assert literal['settings']==668*4*len(KEYWORDS)*len(CODES)*sum(1+len(v) for v in STOPS.values())
    assert literal['panels']==9*literal['settings']==sum(literal['panel_first_bad_t'].values())
    assert not literal['complete']
    assert load('replay')['matched_histograms']==56
    decision = load('decision')
    assert decision['failure_sha256']==load('independent')['failure_sha256']
    copies = 0
    for group in decision['first_failure_c'].values():
        assert all(sum(counts.values())==668*82 for counts in group.values())
        for label in LABELS:
            assert group[label]==group[label+'+both'] and 'pass' not in group[label]
        copies+=group['both'].get('pass',0)
    lines = (GEN/'copy.txt').read_text().splitlines()
    cases = []
    i = 0
    while i<len(lines):
        idx,length = map(int,lines[i].split())
        assert idx==len(cases)
        cases.append(tuple(lines[i+1:i+1+length]))
        i+=length+1
    assert copies==len(cases)==40
    for method in ('join','origins'):
        small,copy_search,extra,full = [load(method+'_'+key) for key in ('test','data','control','full')]
        assert small['tiny']==292332 and small['tiny_ok']==134066
        assert small['cases']==small['possible']==extra['controls']==32
        assert copy_search['cases']==copies and copy_search['possible']==0
        assert full['checked']==full['suffixes'] and sum(full['excluded_cells'])==decision['structural']
        assert full['possible']==0 and full['cpu']<1500
    for p,q in [('pair','gap'),('reach','walk')]:
        assert (GEN/(p+'.bin')).read_bytes()==(GEN/(q+'.bin')).read_bytes()
    dg,da = load('delay_graph'),load('delay_gap')
    assert dg['cells']==da['cells']==1336
    assert dg['pair_lags']==da['pair_lags'] and dg['shapes']==da['shapes']
    for h in dg['shapes']:
        assert sum(h['pair_hist'].values())==1336*72 and sum(h['span_hist'].values())==1336
        assert h['relaxed']<=min(map(int,h['span_hist']))
    assert load('delay_plants')['plants']==256
    assert load('coupled_plants')['planted']==144
    left,right=load('coupled_reach'),load('coupled_walk')
    for key in ['finished','capped','possible','strata']:
        assert left[key]==right[key]
    assert left['finished']==26*1336 and not left['capped']
    for item in (left,right,dg,da):
        assert item['cpu']<1500
    span = load('span_subset')['bounds']
    period = load('period_masks')['bounds']
    assert span==load('span_orders')['bounds'] and period==load('period_direct')['bounds']
    assert load('span_tiny')['controls']==8192 and load('period_tiny')['cycles']==29791
    for s,p,d in zip(span,period,dg['shapes']):
        assert s['linear_upper']==s['linear_lower']>=d['fixed'][0]>136
        assert p['lower']==p['upper']>=p['without_closure']>=s['cycle_lower']
        assert p['lower']>s['linear_upper']
    address = load('address_run')
    assert load('address_plants')['plants']==312 and load('address_tiny')['tiny']==196608
    assert address['tests']==8760134784 and max(address['cpu'])<1500
    assert sum(sum(row[-1].values()) for row in address['first_empty'])==address['tests']
    assert address['possible']==sum(r[-1].get('137',0) for r in address['first_empty'])
    assert load('split_controls')['controls']==1536
    first,second=load('split_offsets'),load('split_intervals')
    for row,other in zip(first['cells'],second['cells']):
        assert all(row[k]==other[k] for k in ('deck','mode','nominal','possible','unique_streams'))
        count = (88*(1+85*(1+row['deck']))*164,
                 sum(len(w)**2 for w in KEYWORDS)*164**2,
                 85**2*(1+row['deck'])*164**2)
        assert row['nominal']==668*count[row['mode']]
        assert row['possible']==[0]*3
    switch=load('switch_run')
    assert load('switch_tiny')['tiny']==157464 and load('switch_plants')['possible']==128
    assert switch['cases']==1324 and not switch['capped']
    assert sum(switch['first_empty'].values())==1324 and switch['possible']==0
    manifest = {filename:digest(GEN/filename) for filename in
                ('tables.bin','copy.txt','covers.txt','branch.txt','delays.txt',
                 'feedback.txt','pair.bin','gap.bin','reach.bin','walk.bin',
                 'holds.bin','strides.txt','address.bin','phases.bin','residuals.bin','switch.bin')}
    save('verification',dict(local_data=manifest,command='sh scripts/work/W740/run.sh',
                             distinct_copy_columns=len(set(cases)),
                             distinct_late_copy_columns=len({x[-55:] for x in cases})))
    sizes = [f.stat().st_size for f in OUT.glob('*.json')]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Checks passed. Result files, largest bytes, total bytes:',len(sizes),max(sizes),sum(sizes))


if __name__=='__main__':
    main()
