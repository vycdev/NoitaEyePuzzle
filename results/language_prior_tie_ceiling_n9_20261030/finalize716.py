"""Actual frozen finalizer/Markdown renderer for716, including all branches."""
ROW_ORDER=('verdict','N9_ceiling','N7_ceiling','realised_predicted','n_star','anatomy','projection','scope','next')
def decide(d):
    if not d.get('control',False):return 'FAILED_CONTROL'
    if d.get('N9_finished',0)<60 or d.get('N9_width',1)>.05:return 'CEILING_UNRESOLVED'
    if not d.get('powered',False):return 'DESCRIPTIVE_ONLY'
    if d['n_upper'] is None or d['n_upper']>60:return 'CEILING_BINDS'
    if d['n_lower'] is not None and d['n_lower']<=60:
        return 'ROOM_EXISTS' if d['gap_lower']>=.05 else 'NEAR_CEILING_POWERED' if d['gap_upper']<.05 else 'NONE'
    return 'NONE'
def render(d):
    values=dict(d.get('display',{}),verdict=decide(d))
    return '\n'.join(f'| {key} | {values.get(key,"unavailable")} |' for key in ROW_ORDER)+'\n'
def finalize(d):return dict(verdict=decide(d),markdown=render(d),decision_input=d)
def rehearse():
    from common import save
    good=dict(control=True,N9_finished=60,N9_width=0.,powered=True,n_upper=70,n_lower=70,gap_lower=0.,gap_upper=0.)
    fixtures=[('FAILED_CONTROL',dict(good,control=False)),('CEILING_UNRESOLVED',dict(good,N9_width=.0500001)),('DESCRIPTIVE_ONLY',dict(good,powered=False)),('CEILING_BINDS',good),('ROOM_EXISTS',dict(good,n_lower=60,n_upper=59,gap_lower=.05,gap_upper=.06)),('NEAR_CEILING_POWERED',dict(good,n_lower=60,n_upper=59,gap_lower=.01,gap_upper=.049999)),('NONE',dict(good,n_upper=59,n_lower=61))]
    extra=[('FAILED_PRECEDENCE',dict(good,control=False,N9_finished=0,powered=False),'FAILED_CONTROL'),('COUNT_BOUNDARY',dict(good,N9_finished=59),'CEILING_UNRESOLVED'),('WIDTH_BOUNDARY',dict(good,N9_width=.05),'CEILING_BINDS'),('GAP_STRADDLE',dict(good,n_upper=59,n_lower=60,gap_lower=.049,gap_upper=.051),'NONE')]
    rows=[]
    for name,d,expected in [(n,d,n) for n,d in fixtures]+extra:
        v=finalize(d);assert v['verdict']==expected
        assert [r.split('|')[1].strip() for r in v['markdown'].splitlines()]==list(ROW_ORDER)
        rows.append(dict(name=name,expected=expected,**v))
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',row_order=list(ROW_ORDER),fixtures=rows,logic_repairs=0,format_repairs=0))
