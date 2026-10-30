from core738 import *
from tables738 import build,markdown,exact_rank_growth,exact_binary_trend
from fractions import Fraction
def main():
    assert read('CONTROL_CHECKLIST.json')['status']=='PASS'
    cases=[]
    for short,long in [([1,2],[3,4]),([1,1],[2]),([2,2],[2,2]),([5],[1,2,3])]:
        got=exact_rank_growth(short,long);vals=short+long;n=len(vals)
        ranks=[2*sum(w<v for w in vals)+sum(w==v for w in vals)+1 for v in vals];obs=sum(ranks[len(short):])
        combos=list(itertools.combinations(range(n),len(long)));p=Fraction(sum(sum(ranks[j] for j in ii)>=obs for ii in combos),len(combos))
        assert Fraction(got['p'])==p;cases.append(got)
    assert Fraction(exact_binary_trend([[0,0],[21],[21]])['p'])==Fraction(1,6)
    m=metric([[0]*125],[[0]+[1]*21+[0]*103],2)
    toy=[dict(arm='SHARED',k=1,complete=True,rivals=[dict(differing_characters=m['changed'],beyond_root=m['beyond_root'],clocks=m['clocks'])],
        all_legal=dict(beyond_root=1,max_beyond_size=m['changed'],beyond_size_histogram={str(m['changed']):1}),all_positive=dict(beyond_root=0),mechanism_rivals=[],inclusive=dict(seconds=1)),
        dict(arm='SHARED',k=1,complete=False,rivals=[],inclusive=dict(seconds=1))]
    q=build(toy,[],[],[])['toy_cells'][0]
    assert q['attempted']==2 and q['complete']==1 and q['legal_rate']==.5 and q['legal_size_histogram']=={'21':1}
    vs=read('FINALIZER_FIXTURES.json');rows=[]
    for i,f in enumerate(vs):
        d=f['data'];scientific=[dict(**r,tag=i,language='en',A=27,expected_root_count=0,found_root_count=0) for r in d['rows']]
        summary=build([],scientific,[],[])
        # A finalizer override is carried explicitly; tables do not infer a
        # control pass from an empty scientific result.
        summary['N83_verdict']=finalize(d);rows.append(dict(id=f['id'],summary=summary))
    save('TABLE_FIXTURES.json',rows)
    serialized=read('TABLE_FIXTURES.json');m=''
    for r in serialized:m+=r['id']+'\n'+markdown(r['summary'],[])
    (ROOT/'TABLE_REHEARSAL.md').write_text(m)
    assert canonical(json.loads(json.dumps(rows,sort_keys=True)))==canonical(serialized)
    save('TABLE_CONTROLS.json',dict(status='PASS',branches=[r['id'] for r in rows],exact_rank_fixtures=cases,
        exact_binary_p='1/6',json_roundtrip=True,markdown_sha256=digest(ROOT/'TABLE_REHEARSAL.md'),checkpoint=clock('final_report_consumers_checked')))
    x=read('CONTROL_CHECKLIST.json')
    for n in ('exact_intervals','exact_rank_trend','exact_binary_trend','toy_rate_denominator','N83_zero_bound','discovery_cost_summary','production_tables_JSON','production_tables_Markdown'):
        x['items'].append(dict(name=n,status='DONE',receipt='TABLE_CONTROLS.json',sha256=digest(ROOT/'TABLE_CONTROLS.json')))
    x['items']=list({r['name']:r for r in x['items']}.values());save('CONTROL_CHECKLIST.json',x)
    p=read('PROTOCOL.json');p['pins']={str(f.relative_to(ROOT)):digest(f) for f in ROOT.rglob('*') if f.is_file() and 'generated' not in f.parts and f.suffix in ('.py','.cpp','.cjs','.md')}
    p['toy']['rivals']='Exhaustive legal catalogue primary; exact positive-source and A-top subsets reported separately. Fixed supplied-key period-two neighbourhood also reported. Pilot stopping uses any legal beyond-root rival.'
    p['toy']['pilot_inclusive_cap']=60;p['toy']['stage_a_cap']=3300;p['N83']['reserved_stage_seconds']=300
    p['toy']['optional_N9']='Four SHARED125-character N9/A4 packets at300s each only after a positive125 pilot and the mainN7 census, with at least1210 stage-a seconds and2400 global seconds remaining; report-only.'
    p['toy']['trend']='One-sided exact rank-sum permutation test125 vs500 among complete legal beyond-root-rival packets, using maximum legal rival distance; tied doubled midranks and exact subset-sum counting.250 descriptive. Also exact conditional binary linear trend across all3 lengths at distance>20.'
    p['stage4']['cap_rule']='At most475s per N11 case; equal allocation of remaining70minute stage after two300s pilots and16 saved N9 replays, reserving30s. Each N9 replay at most90s while reserving8*300s for N11. No answer-based allocation.'
    p['checkpoint']=clock('all_controls_final_freeze_before_production');save('PROTOCOL.json',p)
    print('TABLE CONTROLS PASS',flush=True)
if __name__=='__main__':main()
