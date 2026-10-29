from common import *
import analysis,physical,stats,delivery

def verify():
    p=read('protocol.json');assert pin(OUT/'protocol.json')['sha256']==(OUT/'protocol.sha256').read_text().strip()
    for x in p['pins']:assert pin(x['path'])==x,x['path']
    return p

def generate(stage,base,n,selected=None):
    clock(stage+' before generation');verify()
    aa=CELLS if selected is None else list(dict.fromkeys([selected,'TB3-S0']))
    jobs=[dict(id=a,mechanism=a.split('-')[0],source_level=a.split('-')[1],trial=t,control=c,stage=stage) for t in balanced(base,n) for a in aa for c in [False,True]]
    z=node('draw',jobs,stage,min(3600,CAP-clock(stage+' before serial worker')-900));clock(stage+' generation checkpoint');return z

def scoring(stage,qs):
    clock(stage+' before scoring');ss=[]
    with (GEN/(stage+'_scores.jsonl')).open('x') as f:
        for i,q in enumerate(qs):
            s=analysis.score(q);assert s['S2']==q['values']['S2'];ss.append(s);f.write(json.dumps(clean(s))+'\n')
            if (i+1)%64==0:clock(stage+' score checkpoint '+str(i+1))
    clock(stage+' scoring checkpoint');return ss

def pilot():
    clock('Stage2 before pilot32');verify();ss=scoring('pilot',generate('pilot',229000000,32));p=analysis.pilot(ss);save('PILOT.json',clean(p));clock('Stage2 pilot checkpoint selected='+str(p['selected']))

def capability():
    clock('Stage3 before binding capability');verify();p=read('PILOT.json')
    if p['selected'] is None:c=dict(status='NOT_RUN binding pilot eligibility stop',pass_capability=False)
    else:
        ss=rows(GEN/'pilot_scores.jsonl');test=analysis.mcnemar_pairs(ss,p['selected']);c=dict(status='COMPLETE',selected=p['selected'],**analysis.power_from_table(test['table']),pilot_mcnemar=test)
        if not c['pass_capability']:c['needed_n']=analysis.needed_n(test['table'])
    save('CAPABILITY.json',clean(c));clock('Stage3 capability checkpoint '+c['status'])

def main():
    clock('Stage4 before conditional main');verify();p=read('PILOT.json');c=read('CAPABILITY.json');r=analysis.route(p,c)
    if r['main_status']=='AUTHORIZED':
        ss=scoring('main',generate('main',229100000,128,p['selected']));m=analysis.main(ss,p['selected'])
    else:m=dict(status=r['main_status'],verdict='NONE',cells={},controls={})
    save('MAIN.json',clean(m));save('DECISION.json',analysis.route(p,c,m));clock('Stage4 main checkpoint '+m['status'])

def validate():
    clock('Stage5 before independent physical/scalar checks');verify();old=load('independent229',ROOT/'results/marathon14_20261029/independent.py');counter=load('lagcounter229',ROOT/'results/lag_shape_redteam_20261029/counter.py')
    allq=[];allss=[];checks=[];spans=0;paired=0;io=[];maxerr=0
    for stage in ['pilot','main']:
        pp=GEN/(stage+'_packets.jsonl')
        if not pp.exists():continue
        qq=rows(pp);ss=rows(GEN/(stage+'_scores.jsonl'));lookup={(s['id'],s['trial'],s['control']):s for s in ss};allq+=qq;allss+=ss;gg={}
        for j,q in enumerate(qq):
            s=lookup[q['id'],q['trial'],q['control']];machine=physical.Machine(q['key'])
            for ct,pt in zip(q['S'],q['pt']):assert machine.codec(ct)[0]==pt;assert machine.codec(pt,False)[0]==ct
            assert list(map(len,q['S']))==LENGTHS;assert all(0<=x<83 for b in q['S'] for x in b);assert all(x!=y for b in q['S'] for x,y in zip(b,b[1:]))
            for drop in [False,True]:
                z=s['dropped'] if drop else s;ir=stats.independent_runs(q['S'],drop);assert all(ir[k]==z[k] for k in ir)
            w=physical.block_witnesses(q);spans+=w['spans'];gg.setdefault(q['trial'],[]).append(q)
            if (j+1)%64==0:clock(stage+' independent physical checkpoint '+str(j+1))
        for trial,g in gg.items():
            for source in ['S0','S1']:
                sub=[q for q in g if q['source_level']==source]
                if sub:assert len({q['source_hash'] for q in sub})==1;assert len({json.dumps(q['copy'],sort_keys=True) for q in sub})==1
            assert len({q['base_key_hash'] for q in g})==1;paired+=1
        # Sixteen distributed actual packets per stage, no cherry-picked scores.
        unique=[]
        for a in CELLS:
            for c0 in [False,True]:
                z=next((q for q in qq if q['id']==a and q['control']==c0),None)
                if z:unique.append(z)
        for q in qq:
            if len(unique)>=16:break
            if not any(q['id']==z['id'] and q['trial']==z['trial'] and q['control']==z['control'] for z in unique):unique.append(q)
        for q in unique:
            s=lookup[q['id'],q['trial'],q['control']];v=old.measure(q,OPEN)
            for k,x in v.items():
                assert (x is None and s[k] is None) or abs(x-s[k])<1e-9,(k,x,s[k]);maxerr=max(maxerr,abs(x-s[k]) if x is not None else 0)
            cc,oo=counter.pool(counter.count_packet(q['S']));mm=counter.stats(cc,oo)
            for k,x in zip(MARGINAL_NAMES,mm):
                got=s[k];assert (x is None and got is None) or (math.isinf(x) and got=='+inf') or abs(x-got)<1e-12,(k,x,got)
            checks.append(dict(stage=stage,id=q['id'],trial=q['trial'],control=q['control'],independent_scalars=True,independent155_marginals=True))
        io+=json.loads(Path(str(pp)+'.IO.json').read_text())
    replayq=[]
    for a in CELLS:
        for c in [False,True]:
            q=next((q for q in allq if q['id']==a and q['control']==c),None)
            if q:replayq.append(q)
    replayq=replayq[:8]
    if replayq:
        zz=node('draw',[{k:q[k] for k in ['id','mechanism','source_level','trial','control','stage']} for q in replayq],'seed_replay',600);assert zz==replayq;io+=json.loads((GEN/'seed_replay_packets.jsonl.IO.json').read_text())
    pins={x['path'] for x in read('protocol.json')['pins']};un=[x for x in set(io) if (not x.startswith(str(GEN)) and x not in pins)];assert not un,un
    save('PROVENANCE.json',dict(status='PASS',runtime_reads=sorted(set(io)),unpinned=[]))
    save('VALIDATION.json',dict(status='PASS',packets=len(allq),physical_decoded_and_reencrypted_packets=len(allq),characters=len(allq)*1027,all_length_range_no_doubles=True,paired_groups=paired,copied_span_witnesses=spans,independent_scalar_packets=len(checks),checks=checks,maximum_scalar_error=maxerr,independent_run_checks=len(allq)*2,seed_replays=len(replayq),no_unpinned_reads=True))
    clock('Stage5 validation checkpoint PASS')

def finalize():
    clock('Stage6 before final report/receipts');verify();ss=[]
    for st in ['pilot','main']:
        p=GEN/(st+'_scores.jsonl')
        if p.exists():ss+=rows(p)
    d=read('DECISION.json');delivery.finalize(OUT,ROOT,read('PILOT.json'),read('CAPABILITY.json'),read('MAIN.json'),read('VALIDATION.json'),(OUT/'protocol.sha256').read_text().strip(),d,ss);clock('Stage6 report checkpoint')

if __name__=='__main__':
    try:os.nice(5)
    except OSError:pass
    globals()[sys.argv[1]]()
