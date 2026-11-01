"""Independent literal-loop arithmetic, no spec/engine imports or outcomes."""
import json,copy
from pathlib import Path

def check(s,spent=0,premain=False):
    assert s['cells']==[[5,3],[83,27],[83,30]]
    assert s['tiny_lengths']==[0,1,2,3]
    assert s['native_words']==[[],[0],[1],[2],[0,1],[0,2]]
    assert s['actual_catalogues']==['coldA','coldB','suppress','global12','mainA','mainB']
    assert s['screens']==1 and s['unused_reserves_per_screen']==8
    assert s['preparation_passes']==s['paid_preparation_passes']==16,'unpaid/duplicated preparation'
    assert len(s['lawful_controls'])>=7 and len(s['fault_controls'])>=16
    multiplier=s['naming_count']*s['prior_count']*s['law_count'];assert multiplier==12
    words=sum(3**k for k in s['tiny_lengths'])
    events=sum(k*3**k for k in s['tiny_lengths'])
    rows=multiplier*(words+2*len(s['native_words']))
    eps=multiplier*3
    events=multiplier*(events+2*sum(map(len,s['native_words'])))
    states=multiplier*sum(n for n,a in s['cells'])
    cells=multiplier*sum(n*n for n,a in s['cells'])
    actions=multiplier*sum(n*a for n,a in s['cells'])
    assert (rows,events,eps,states,cells,actions)==(624,1392,36,2052,165636,56952)
    b=s['full_bounds']
    # A or B plus C and the entire parsed report. A state-kernel container is
    # one construction occurrence; its ALL action/cell operations have their
    # own separately bounded components and inclusive coordinate charges.
    floors={'occurrences':rows*16+states*6+18*8,'transitions':events*12+actions,
            'candidates':cells+83*events+actions,'grammar':rows+36,
            'pairs':cells//2,'incidences':0,'kernel_cells':cells*4,
            'rational':cells*2+cells//2+events*12,
            'parser':2*(cells*2+rows*60+states*4),
            'bytes':8000000*8,'coordinates':2200000,'cpu':20}
    for k,v in floors.items():assert b[k]>=v,(k,b[k],v)
    # Independent inclusive literal-loop sum, rather than adding overlapping
    # loose component ceilings. All kernel owner/probability materializations,
    # full parser AND C scalar passes, reverse-edge candidates, exact rational
    # work and pair comparisons are charged. Byte serialization/hash work is
    # separately charged in bytes/CPU, not relabelled as coordinate arithmetic.
    scalar_bound=450000
    assert b['parser']>=2*scalar_bound
    work=4*cells+2*scalar_bound+(cells+83*events+2*actions)+cells+(cells+2*actions+12*events)+20*events+10000
    assert b['coordinates']>=work
    assert s['preparation_files_per_pass']==128 and s['preparation_file_bytes']==2097152 and s['preparation_pass_bytes']==16777216
    fixed={k:sum(x[k] for x in s['fixed_components'].values()) for k in b}
    assert fixed['occurrences']==120000 and fixed['coordinates']==7500000 and fixed['cpu']==500
    prep=s['fixed_components']['preparation']
    assert prep['occurrences']>=16*128*2
    assert prep['bytes']>=16*s['preparation_pass_bytes']
    ctl=s['fixed_components']['controls_contract_oracles']
    assert ctl['occurrences']>=26*(72*8+60*6)+720*4
    assert ctl['coordinates']>=26*50000+2*actions+720*30
    assert ctl['kernel_cells']>=26*300*4
    assert ctl['parser']>=26*(600+72*60)
    assert s['tiny_oracle_permutations']*s['tiny_oracle_priors']*s['tiny_oracle_words']==720
    equivalent=6+8
    if premain:
        assert spent==4
        equivalent=spent+2*(6-spent)+8
        assert equivalent==16,'four spent + twice two remaining + eight UNUSED =16'
    totals={k:fixed[k]+equivalent*b[k] for k in b}
    for k in b:assert totals[k]<=s['limits'][k],(k,totals[k],s['limits'][k])
    return dict(status='PASS',premain=premain,spent_full_allowances=spent,equivalents=equivalent,unused_reserves=8,rows=rows,events=events,epsilon=eps,kernel_states=states,kernel_cells=cells,outgoing_actions=actions,full_component_floors=floors,full_component_bounds=b,fixed=fixed,totals=totals,limits=s['limits'])

def main():
    import sys
    d=Path(__file__).resolve().parent;s=json.loads((d/'schedule.json').read_text())
    premain='premain' in sys.argv
    r=check(s,4 if premain else 0,premain)
    # Independently force the exact two historically missed authorization errors.
    rejected=[]
    for label in ['omit_reserve','duplicate_unpaid_preparation']:
        bad=copy.deepcopy(s)
        if label=='omit_reserve':bad['unused_reserves_per_screen']=0
        else:bad['preparation_passes']+=1
        try:check(bad,4 if premain else 0,premain)
        except AssertionError:rejected.append(label)
    assert len(rejected)==2
    r['checker_faults_rejected']=rejected
    print(json.dumps(r,sort_keys=True))
if __name__=='__main__':main()
