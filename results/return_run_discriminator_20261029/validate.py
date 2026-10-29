"""Independent string-run and scalar-deck checks of step164 receipts."""
import csv
import itertools
import json
import math
import re
from collections import Counter
import run as R
import support as U

def independent(bodies,drop):
    lengths=[];hits32=0;allruns={}
    for i,j in itertools.combinations(range(9),2):
        if drop and (i,j)==(0,1):continue
        a,b=bodies[i],bodies[j];limit=min(len(a),len(b))
        mismatch=next((t for t in range(limit) if a[t]!=b[t]),limit)
        mask=''
        if 0<mismatch<limit:
            mask=''.join('1' if a[t]==b[t] else '0' for t in range(mismatch+1,min(limit,mismatch+65)))
        hits32+=mask[:32].count('1')
        spans=[(m.start()+1,m.end(),len(m.group())) for m in re.finditer('1+',mask)]
        lengths.extend(z[2] for z in spans);allruns[i,j]=spans
    total=sum(lengths)
    return dict(Lmax=max(lengths,default=0),N4=sum(z>=4 for z in lengths),N8=sum(z>=8 for z in lengths),
        RF=sum(z for z in lengths if z>=2)/total if total else None,returns=total,S2=hits32,pairs=35 if drop else 36),allruns

def main():
    U.verify();R.clock('validation before independent packet census')
    inp=R.read(R.OUT/'INPUTS.json')
    for p in inp['files']:assert R.pin(p['path'])==p
    saved={(q['cohort'],q['trial']):q for q in R.rows(R.GEN/'packet_statistics.jsonl')}
    supportrows=list(csv.DictReader((R.OUT/'support_table.csv').open()))
    checked=0;fields=0;support_checked=0;TB3_runs=0
    for name in R.COHORTS:
        selected={}
        if name=='TB3':
            for s in supportrows:selected.setdefault(int(s['trial']),[]).append(s)
        for q in R.packets(name):
            for drop,cut in [(False,'full'),(True,'without_E1W1')]:
                z,runmap=independent(q['S'],drop)
                assert z==saved[name,q['trial']][cut],(name,q['trial'],cut);fields+=len(z)
                if name=='TB3' and not drop:
                    TB3_runs+=sum(l>=4 for spans in runmap.values() for _,_,l in spans)
                    for s in selected.get(q['trial'],[]):
                        i,j=R.C.NAMES.index(s['pair'].split('/')[0]),R.C.NAMES.index(s['pair'].split('/')[1])
                        assert (int(s['start_lag']),int(s['end_lag']),int(s['length'])) in runmap[i,j]
            # Scalar independent state and reader-transport audit of every saved long run.
            for s in selected.get(q['trial'],[]):
                i,j=map(R.C.NAMES.index,s['pair'].split('/'));left=q['key']['deck'][:];right=left[:]
                d=next(t for t,(a,b) in enumerate(zip(q['S'][i],q['S'][j])) if a!=b)
                start=d+int(s['start_lag']);length=int(s['length']);A=q['key']['actions'];read=q['key']['read']
                for t in range(start):
                    left=[left[p] for p in A[q['pt'][i][t]]];right=[right[p] for p in A[q['pt'][j][t]]]
                K={p for p in range(83) if left[p]!=right[p]};assert len(K)==int(s['k'])
                assert len(K.intersection(q['key']['regionF']))==int(s['k_F'])
                path=q['pt'][i][start:start+length];other=q['pt'][j][start:start+length]
                if path==other:
                    P=list(range(83));visited=[]
                    for a in path:
                        visited.append(P[read[a]]);P=[P[p] for p in A[a]]
                    h=len(set(visited));assert h==int(s['transported_distinct_sites'])
                    assert not K.intersection(visited)
                    assert math.comb(83-h,len(K))==int(s['exact_supports_avoiding'])
                    assert math.comb(83,len(K))==int(s['exact_support_sets'])
                support_checked+=1
            checked+=1
        R.clock('validation independent cohort checkpoint '+name)
    assert TB3_runs==len(supportrows)==support_checked==32
    table=list(csv.DictReader((R.OUT/'rank_tables.csv').open()))
    eye=R.read(R.OUT/'STAGE0.json');rank_checks=0
    for t in table:
        value=eye[t['reading']][t['statistic']]
        a=[z[t['reading']][t['statistic']] for z in saved.values() if z['cohort']==t['cohort'] and
            (t['mode']=='all' or 40<=z[t['reading']]['S2']<=100)]
        valid=[z for z in a if z is not None]
        assert len(valid)==int(t['n'])
        if valid:
            assert 1+sum(z<=value for z in valid)==int(t['lower_num'])
            assert 1+sum(z>=value for z in valid)==int(t['upper_num'])
        else:assert t['lower_num']==t['upper_num']=='' and float(t['p_two'])==1
        rank_checks+=1
    # Separate closed-form order-statistic implementation of Holm.
    groups={}
    for t in table:groups.setdefault((t['cohort'],t['mode'],t['reading']),[]).append(t)
    for a in groups.values():
        ps=sorted(float(t['p_two']) for t in a)
        for t in a:
            p=float(t['p_two']);adjusted=min(1,max((4-k)*v for k,v in enumerate(ps) if v<=p))
            assert abs(adjusted-float(t['p_holm4']))<1e-14
    # Independent inversion uses logarithms, not a power-grid search.
    k=math.floor(83*(-math.expm1(math.log(.05)/13)))
    assert k==R.read(R.OUT/'SUPPORT.json')['support_bound_k']==17
    control=R.read(R.OUT/'PLANTED_CONTROL.json')
    assert sum(z['equalities'] for z in control['pairs'])/65536==control['observed_equality']
    assert all(z['longest_run']>=13 for z in control['pairs'])
    for p in inp['files']:assert R.pin(p['path'])==p
    assert R.pin(eye['eye_table_pin']['path'])==eye['eye_table_pin']
    R.save('VALIDATION.json',dict(status='PASS',packets=checked,independent_statistic_fields=fields,
        two_readings_per_packet=True,rank_tail_rows=rank_checks,Holm4_groups=len(groups),
        independent_scalar_long_run_states=support_checked,all_sources_and_protocol_unchanged=True,
        analytic_bound_independent_log_inversion=k,
        dependencies=dict(python=R.sys.version.split()[0],numpy=R.np.__version__)))
    R.clock('validation complete checkpoint PASS')

if __name__=='__main__':main()
