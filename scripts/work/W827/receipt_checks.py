"""Cross-check main and supplementary decisions, support and recorded caps."""
from common827 import load,OUT,W
from collections import Counter

def menu(rows):
    assert len(rows)==12 and {(z['m'],z['f']) for z in rows}=={(i,f) for i in range(6) for f in (1,3)}

def certify():
    base=load('decision')
    extra=load('last')
    opens={(name,z['m'],z['f']) for name,rows in base.items() for z in rows if z['code']==-1}
    assert {(a,z['m'],z['f']) for a,v in extra.items() if a!='eye' for z in v}==opens
    for name,v in extra.items():
        for z in v:
            assert not z['code'] and z['splits']<=5000000 and z['excess']==0
            assert z['nodes']+z['last_rows']==z['splits']+1
            assert z['partners']>=z['last_rows']
            assert z['k']==(6 if name=='eye' else 5)
    menu(extra['eye'])
    for name in ['six_eye','overlap_eye']:
        rows=load(name)['eye']
        menu(rows)
        assert all(z['code']==0 and z['splits']<=5000000 for z in rows)
    per=load('overlap_eye')['eye']
    assert all(z['dead']==z['splits']+1==z['mark']+z['pair']+z['terminals'] for z in per)
    assert len(load('overlap_practice')['cases'])==48
    assert min(min(z['fault_uses'],z['reader_uses']) for z in load('overlap_practice')['cases'])>=2
    assert sum(load('overlap_practice')['five_slots'].values())==256
    assert [z[2:4] for z in load('overlap_controls')['tiny']]==[[104976,67296],[737280,600144]]
    tie=load('tie')
    assert tie['code']==0 and tie['dead']==tie['splits']+1==tie['terminals']+tie['pair']+tie['mark']
    assert tie['batches']<=tie['alternatives']<=96*tie['batches']
    long=load('longmin')
    assert long['lower_index']==22241 and sum(long['status'].values())==long['total']
    for idx,proof in load('refine').items():
        rows=proof['checks']
        menu(rows)
        assert sum(proof['plan'])==37 and sum(i>0 for i in proof['plan'])==2
        for z in rows:
            if z['code']==-1:
                assert idx=='22241' and z['splits']==5000000
                assert (z['m'],z['f'])==(tie['m'],tie['f']) and tie['plan']==proof['plan']
            else:assert z['code']==0
        record=load('longcheck_'+idx)
        assert record['plan']==proof['plan'] and len(record['packets'])==16
        for name,cells in record['packets'].items():
            codes=[r.get('repair',r['domains'])['code'] for r in cells]
            if 1 not in codes:
                menu(cells)
                assert codes==[0]*12 and (idx,name)==('22241','head7')
    # Reference fields and opening transcriptions in the note.
    note=(OUT.parents[2]/'notes/work/WORK_W827.md').read_text()
    for data in [load('minimum'),load('tie')]:
        for w,length in zip(W.eyes()[0],data['plan']):
            if length:
                assert ' '.join(map(str,w[1:length+1])) in note
    if (OUT/'individual_gap.json').exists():
        full=load('individual_eye')['eye']
        assert len(full)==9
        for group in full:menu(group)
        missing=[[(z['m'],z['f']) for z in group if z['code']!=0] for group in full]
        gap=load('individual_gap')
        assert gap['h']==min(range(9),key=lambda j:len(missing[j]))
        assert [(z['m'],z['f']) for z in gap['checks']]==missing[gap['h']]
        for packet in ('individual_eye','individual_comparisons'):
            for name,rows in load(packet).items():
                assert len(rows)==9
                for group in rows:
                    menu(group)
                    for z in group:
                        if not z['code']:assert z['dead']==z['splits']+1
    names=('first','tiny','practice','decision','check_old','front','front_controls',
           'minimum','shortcheck','longmin','six_controls','six_eye','six_comparisons',
           'last_controls','last','refine','longcheck_22241','longcheck_22249','tie',
           'tie_controls','overlap_controls','overlap_eye','overlap_comparisons',
           'overlap_practice','individual_controls','individual_eye','individual_comparisons',
           'individual_gap')
    sizes={n:(OUT/(n+'.json')).stat().st_size for n in names if (OUT/(n+'.json')).exists()}
    assert max(sizes.values())<2**20 and sum(sizes.values())<5*2**20
    print('Receipt sizes',len(sizes),sum(sizes.values()),max(sizes.values()))
    for name in ['decision','front','six_comparisons','six_eye','last','overlap_comparisons','overlap_eye',
                 'individual_eye','individual_comparisons']:
        if not (OUT/(name+'.json')).exists():continue
        for a,v in load(name).items():
            if name.startswith('individual'):v=sum(v,[])
            print(name,a,dict(Counter(z['code'] for z in v)),sum(z.get('splits',0) for z in v),
                  round(sum(z.get('cpu',0) for z in v),3))
if __name__=='__main__':certify()
