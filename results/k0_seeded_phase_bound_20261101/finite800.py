print('800_FINITE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common800 import *
import symbolic800 as S
import consumer800 as C
from validator800 import direct_tables,rebuild_rows,validate
FRAMES={
 'MIXED':dict(S=list(range(6)),read=[0,1],WF=[0,1,2],WN=[3,4,5]),
 'ZERO':dict(S=list(range(6)),read=[0,1],WF=[2,3],WN=[4,5]),
 'FULL':dict(S=[2,3,0,1,4,5],read=[0,1],WF=[0,1],WN=[4,5])}
def execute(widths,folder):
    folder.mkdir(parents=True);started=time.process_time();rows=[];states=letters=zero_mass=exhausted=0
    S.OPS.update(nodes=0,abstract_words=0);C.STATS.update(comparisons=0,intersections=0)
    path=folder/'verdicts.jsonl'
    with path.open('w') as fd:
        for w in widths:
            for name,f in FRAMES.items():
                B,d,g,L,k=S.geometry(w,5);cap=min(5,L)
                q=S.tree(w,f);write(folder/f'{w}_{name}_certificate.json',q)
                q=C.parse((folder/f'{w}_{name}_certificate.json').read_text())
                truth,by_state,ends=direct_tables(w,f);C.inclusion(q,truth)
                result=C.compose(q,cap);assert result['counts']['unknown']==0
                text=C.render(f'{w}_{name}',result,'FINITE_ONLY');(folder/f'{w}_{name}_report.md').write_text(text)
                parsed=C.parse_rendered(text);write(folder/f'{w}_{name}_result.json',result)
                separate=validate(q,result,text,truth)
                literal=rebuild_rows(w,f,cap,by_state,ends)
                index={(z['r'],j):z for z in result['transfers'] for j in range(z['lo'],z['hi'])}
                for raw in literal:
                    s=raw['start'];r=s%g;j=(((s-r)//g)*pow(k,-1,L))%L
                    tr=index[r,j];phase=(j+tr['value'])%L if tr['kind']=='shift' else tr['value']
                    end=r+g*((k*phase)%L)
                    assert raw['out']==tr['out'] and raw['state']==end and raw['failed_letter']==tr['failed_letter']
                    fd.write(canonical(dict(width=w,frame=name,**raw))+'\n')
                masses=[sum(row) for row in zip(*by_state)]
                if name=='ZERO':assert result['counts']==dict(success=0,fail=B,unknown=0) and masses==[0,0]
                if name=='FULL':assert result['counts']==dict(success=B,fail=0,unknown=0) and masses==[B,B]
                counts=result['counts'];states+=B;letters+=B*len(f['read']);zero_mass+=sum(x==0 for x in masses);exhausted+=counts['fail']
                rows.append(dict(width=w,frame=name,states=B,letters=B*2,cap=cap,L=L,counts=counts,one_proposal_accept_counts=masses,certificate_leaves=sum(1 for root in q['roots'] for _ in S.leaves(root)),validation=separate))
                checkpoint('finite_cell_complete',width=w,frame=name,states=B,counts=counts)
    return dict(widths=list(widths),frames=len(rows),initial_states=states,letter_predicates=letters,zero_mass_letters=zero_mass,cap_exhausted_initial_states=exhausted,rows=rows,abstract_operations=dict(S.OPS),consumer_operations=dict(C.STATS),cpu_s=time.process_time()-started,verdicts_sha256=sha(path),verdicts_bytes=path.stat().st_size,mismatches=0)
if __name__=='__main__':
    mode=sys.argv[1];entry('finite_'+mode);require_controls()
    if mode=='pilot':
        r=execute(range(4,7),G/'pilot')
        # Fixed3-width pilot costs are scaled by state coverage, factor2 for
        # full plus independent rebuild, then factor2 safety and60s overhead.
        forecast=4*r['cpu_s']*(3*sum(1<<w for w in range(4,13)))/r['initial_states']+60
        strong=any(x['frame']=='MIXED' and x['counts']['success']>0 and x['counts']['fail']>0 for x in r['rows'])
        available=min(2400,9000-(time.time()-START))
        r.update(forecast_full_plus_rebuild_s=forecast,available_s=available,factor2_margin=True,instrument_strong=strong,passed=strong and forecast<available)
        write(D/'PILOT.json',r);assert r['passed'],('INSTRUMENT_WEAK/PILOT_TOO_SLOW',r)
        # Native phase cells are proof obligations, never sampled states. Freeze
        # uniform depth7 before any native query, with all leaves non-singleton.
        native_nodes=8*((1<<8)-1)
        estimate=2*native_nodes*r['cpu_s']/max(1,r['abstract_operations']['nodes'])+10
        assert native_nodes<=2047 and estimate<300
        write(D/'NATIVE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),maxdepth=7,node_cap=native_nodes,abstract_word_cap=24*native_nodes,queries=1,query_inclusive_cpu_cap_s=300,total_native_cpu_cap_s=900,forecast_s=estimate,state_samples=0,fixture=dict(S=list(range(83)),read=[0,1],WF=[0,1,2],WN=[41,42]),no_singleton_native_cells=True))
    elif mode=='full':
        assert read(D/'PILOT.json')['passed'];r=execute(range(4,13),G/'full');r['complete']=True;write(D/'FINITE.json',r)
    else:raise ValueError(mode)
    checkpoint('finite_'+mode+'_complete',states=r['initial_states'],cpu_s=r['cpu_s'],mismatches=0)
