from common662 import *
import subprocess,shutil
from run662 import generate
from metrics662 import measure
from physical646 import verify_original,verify_null
from graph662 import graph,solve
from certify662 import certify,independent
from finalize662 import write
import importlib.util

def loadrows(path):return [json.loads(s) for s in path.open()]
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)

def selections(packets,n):
    by={q['trial']:q for q in packets if q['id']=='DICE24'};out=[]
    for lang in ('en','fi'):
        choices=[q for q in by.values() if q['language']==lang];seen=set();picked=[]
        for q in choices:
            mark=q['book']['id']
            if mark not in seen:picked.append(q['trial']);seen.add(mark)
            if len(picked)==n//2:break
        for q in choices:
            if len(picked)==n//2:break
            if q['trial'] not in picked:picked.append(q['trial'])
        out+=picked
    assert len(set(out))==n;return sorted(out)

def slow(packets,rows,graphs,tag):
    chosen=selections(packets,16);qs=[q for q in packets if q['trial'] in chosen and not q.get('FAIL')]
    inp=G/(tag+'_slow_input.json');out=G/(tag+'_slow_output.json');save(inp,[{'S':q['S']} for q in qs])
    subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(P/'discover646.cjs'),str(inp),str(out)],check=True)
    hh=json.loads(out.read_text());assert len(hh)==len(qs)
    spec=importlib.util.spec_from_file_location('independent662',ROOT/'results/canonical_saved_card_census_20261029/counters.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
    index={(r['trial'],r['id']):r for r in rows};gi={(r['trial'],r['id']):r for r in graphs};checks=[]
    for q,h in zip(qs,hh):
        assert h['H']==q['H'];r=index[q['trial'],q['id']]
        f=C.structure_count(q['S'],h['H']);l=C.lag_count(q['S']);s=C.scalar_count(q['S'],h['H'])
        for name in ('passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'):assert f[name]==r[name],(q['trial'],q['id'],name)
        assert (f['closures']>=69 and f['closure_status']!='UNKNOWN')==(r['closures']>=69 and r['closure_status']!='UNKNOWN')
        assert l['lag_counts']==r['raw_hits'] and l['opportunities']==r['raw_opportunities'] and l['S2']==r['S2'] and l['E8']==r['E8']
        assert s['flatness']==r['flatness'] and s['b']==r['b']
        j=f['passages']>=18 and f['extras']>=13 and f['closures']>=69 and f['closure_status']!='UNKNOWN' and f['noncommuting']>=119 and f['triangle_agreements']>=25 and f['triangle_failures']==0
        onset=l['counts'][0]*144<=6*l['bin_opportunities'][0] and l['counts'][1]*144>=8*l['bin_opportunities'][1]
        assert j==r['J5'] and bool(j and 45<=l['S2']<=95 and onset)==r['C5']
        g=gi[q['trial'],q['id']];certify(q['S'],g)
        vertices,edges,u=independent(q['S']);assert u==r['U']
        # Rebuild the graph via the independent edge route and optimize it afresh.
        es=sorted(tuple(sorted(e)) if len(e)==2 else (next(iter(e)),)*2 for e in edges)
        fresh=solve(sorted(vertices),es,.05)
        assert max(fresh['lower'],r['OCT_lower'])<=min(fresh['upper'],r['OCT_upper'])
        checks.append(dict(trial=q['trial'],id=q['id'],U=u,old_bounds=[r['OCT_lower'],r['OCT_upper']],fresh_bounds=[fresh['lower'],fresh['upper']]))
    return dict(blocks=chosen,packets=len(qs),checks=checks,closure_comparison='floor certificate; implementations stop at69 versus70')

def run(packets,rows,graphs,jobs,flags,tag='main'):
    clock('stage_validation_before');index={(q['trial'],q['id']):q for q in packets};chars=0;physical=0;nulls=0
    # All originals are checked, exceeding the requested all-C5 plus sample scope.
    for q in packets:
        if q.get('FAIL'):continue
        if q['id']=='DP24_NULL':verify_null(index[q['trial'],'DP24'],q);nulls+=1
        else:chars+=verify_original(q);physical+=1
    recount=slow(packets,rows,graphs,tag)
    picks=selections(packets,8);replayjobs=[j for j in jobs if j['trial'] in picks];dest=G/(tag+'_empty_seed_rebuild.jsonl')
    regen=generate(replayjobs,dest);expected={(q['trial'],q['id']):q for q in packets if q['trial'] in picks}
    assert len(regen)==len(expected) and all(q==expected[q['trial'],q['id']] for q in regen)
    oldrows={(r['trial'],r['id']):r for r in rows};replayed=[]
    for q in regen:
        if q.get('FAIL'):r={k:q[k] for k in ('trial','id','language','replica','FAIL')}
        else:
            r,g=measure(q,.05)
            # Solver wall-time caps can change feasible bounds, but never score values.
            prior=oldrows[q['trial'],q['id']]
            for k in r:
                if k not in ('OCT_lower','OCT_upper','OCT_exact'):assert r[k]==prior[k],k
            assert max(r['OCT_lower'],prior['OCT_lower'])<=min(r['OCT_upper'],prior['OCT_upper'])
        replayed.append(r)
    # Full table rebuild from sealed serialized rows; no raw target access.
    empty=G/(tag+'_empty_table_rebuild');empty.mkdir(exist_ok=False)
    rebuilt=write(json.loads((G/(tag+'_rows.json')).read_text()),empty,'REPORT',flags)
    original=json.loads((P/(tag.upper()+'_REPORT.json')).read_text());assert canonical(rebuilt)==canonical(original)
    for suffix in ('.md','.html'):assert (empty/('REPORT'+suffix)).read_bytes()==(P/(tag.upper()+'_REPORT'+suffix)).read_bytes()
    out=dict(status='PASS',physical_originals=physical,physical_characters=chars,physical_C5_originals=sum(r.get('C5',False) for r in rows if r['id']!='DP24_NULL'),nulls_checked=nulls,slow=recount,seed_regenerated_blocks=picks,seed_regenerated_packets=len(regen),full_table_canonical_equal=True,markdown_and_HTML_equal=True,second_Eye_read=False)
    save(P/(tag.upper()+'_VALIDATION.json'),out);clock('stage_validation_checkpoint');return out
