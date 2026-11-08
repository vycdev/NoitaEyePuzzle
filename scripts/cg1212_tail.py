"""Ordered full-cap synthetic puzzle diagnostics; never modifies gate credit."""
import ast, json, subprocess
import cg1212_run as cg
from cg1212_run import ROOT,R,G,OLD,run,gate,read,write,pin,clock,remaining,disk,checkpoint,config,draw,encode,structural_null,compact,check

def source_function():
    source=(ROOT/'scripts/rg1199_sources.py').read_text().replace("R/'SOURCES1199.json'","R/'TAIL_SOURCES1212.json'")
    nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in {'Corpus','source_packet'}]
    ns=vars(run).copy();exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen1183_tail_source','exec'),ns)
    return ns['source_packet']

def plant(host,seed,lang,tag,source):
    book=2852 if lang=='EN'else 13745;c=config(host)
    pt,pr=source(lang,seed,mode='A30'if host=='A30'else'A27',book=book)
    k,s=draw(c,seed^0x12120000);ct=encode(c,k,s,pt)
    sk=read(OLD/'SKELETON1205.json')['levels']['S2'];assert run.ties_hold(pt,sk)
    ip=G/f'inputs/packet_{tag}.json';ap=G/f'answers/{tag}.json'
    assert not ip.exists() and not ap.exists()
    write(ip,dict(ct=ct));write(ap,dict(plaintext=pt,key=k,sigma=s,provenance=pr,seed=seed))
    return dict(packet=pin(ip),answer=pin(ap),book=book,language=lang,host=host,seed=seed)

def main():
    clock('stage3_before');assert (R/'GATE1212.json').exists()
    result=dict(status='IN_PROGRESS',owner_gate_credit=False,gate_verdict_unchanged=True,Eye_verdict_unchanged=True,stage_a='Capped-plant diagnostics only if gate FAIL; otherwise not applicable.',diagnostics=[],A30=[],M16=[],not_run=[])
    gr=read(R/'GATE1212.json');sk=read(OLD/'SKELETON1205.json')['levels']['S2'];c=config('CARRY')
    if gr['status']=='FAIL':
        failed=[i for i,g in enumerate(gr['grades'])if g['status']=='CAPPED']
        packets=read(R/'GATE_INPUT1208.json')['packets'];outs=[]
        for pos in range(0,len(failed),2):
            batch=failed[pos:pos+2]
            if remaining()<3600+1200 or disk('diagnostic_wave')<5*1024**3:
                result['not_run'] += [dict(stage='failed_gate_diagnostic',plant=i,status='NOT_RUN_TIME_OR_DISK',cap=3600)for i in failed[pos:]];break
            jobs=[(dict(config=c,ct=read(ROOT/packets[i]['plant']['path'])['ct'],ties=sk),3600,f'diagnostic_gate_{i}')for i in batch]
            oo=run.wave(jobs,workers=2);outs.extend(zip(batch,oo));write(R/f'DIAGNOSTIC_SEAL1212_{pos}.json',dict(outputs=[compact(o)for i,o in outs],diagnostic_only=True,sealed_before_regrading=True));checkpoint('tail capped-gate diagnostics sealed')
        gate.load_selector()
        for i,o in outs:
            assert o['status']!='UNSAT','FAILED_CONTROL'
            p=packets[i];g=gate.grade(o,read(ROOT/p['answer']['path']),c,read(ROOT/p['plant']['path'])['ct'],sk,f'diagnostic_gate_{i}')
            result['diagnostics'].append(dict(plant=i,output=compact(o),grade=g,no_gate_credit=True))
        write(R/'TAIL1212.json',result);checkpoint('tail gate-power diagnosis only')
    if remaining()<1800+1200:
        result['not_run'] += [dict(stage='A30',status='NOT_RUN_TIME',calls=6,cap=1800),dict(stage='M1-6',status='NOT_RUN_TIME',calls=2,cap=1800)]
        result['status']='TIME_LIMIT_PARTIAL';write(R/'TAIL1212.json',result);checkpoint('stage3 full-call time limit');return
    # The reservation and source pins must already have been pushed, before plants.
    remote=subprocess.check_output(['git','show','origin/main:results/carrygate_1212_20261108/TAIL_PLAN1212.json'])
    assert remote==(R/'TAIL_PLAN1212.json').read_bytes()
    for b in read(R/'TAIL_SOURCES1212.json')['books']:
        for k in ('raw','body'): assert pin(ROOT/b[k]['path'])==b[k]
    source=source_function()
    import cg1212_sources
    reserved=read(R/'TAIL_PLAN1212.json');used=set();audit=[]
    subprocess.run(['git','fetch','origin'],check=True)
    for prior in reserved['reservations']:
        raw=subprocess.check_output(['git','show','origin/main:'+prior['path']]);x=json.loads(raw);bb=set(cg1212_sources.books(x));used.update(bb)
        audit.append(dict(path=prior['path'],active_books=sorted(bb,key=str)))
    assert not {p['book']for p in reserved['books']}&used,'TAIL_BOOK_RESERVATION_COLLISION'
    write(R/'TAIL_RESERVATION_REFRESH1212.json',dict(status='PASS',utc=cg.utc(),metadata=audit,before_plants=True,books=[p['book']for p in reserved['books']]))
    for host,section,seeds in [('A30','A30',[1212100000,1212100001]),('M1-6','M16',[1212100100,1212100101])]:
        clock('tail_host_before',host=host)
        if remaining()<1800+1200 or disk('tail_'+host)<5*1024**3:
            result['not_run'].append(dict(stage=host,status='NOT_RUN_TIME_OR_DISK',cap=1800,calls=6 if host=='A30'else 2));continue
        assert run.controls(host),'FAILED_CONTROL'
        pp=[plant(host,seed,lang,f'tail_{host}_{i}',source)for i,(seed,lang)in enumerate(zip(seeds,('EN','FI')))]
        jobs=[];meta=[];c=config(host)
        for level in (('S2','R')if host=='A30'else('S2',)):
            for i,p in enumerate(pp):
                jobs.append((dict(config=c,ct=read(ROOT/p['packet']['path'])['ct'],ties=sk if level=='S2'else []),1800,f'tail_{host}_{level}_{i}'))
                meta.append(dict(level=level,plant=i,packet=p))
            if host=='A30':
                nu,cert=structural_null(read(ROOT/pp[0]['packet']['path'])['ct'],1212150000)
                npth=G/f'inputs/tail_A30_null_packet.json'
                if not npth.exists():write(npth,dict(ct=nu,certificate=cert))
                jobs.append((dict(config=c,ct=nu,ties=sk if level=='S2'else []),1800,f'tail_A30_{level}_null'))
                meta.append(dict(level=level,null=True,packet=pin(npth)))
        write(R/f'TAIL_INPUT_{section}1212.json',dict(packets=pp,plan=pin(R/'TAIL_PLAN1212.json'),jobs=[dict(tag=j[2],cap=j[1],**m)for j,m in zip(jobs,meta)],before_decode=True));checkpoint('tail '+host+' fresh plants sealed before search')
        oo=[]
        for pos in range(0,len(jobs),2):
            if remaining()<1800+1200 or disk('tail_wave_'+host)<5*1024**3:
                result['not_run'] += [dict(stage=host,tag=j[2],status='NOT_RUN_TIME_OR_DISK',cap=1800)for j in jobs[pos:]];break
            new=run.wave(jobs[pos:pos+2],workers=2)
            for o,m in zip(new,meta[pos:pos+2]):assert m.get('null')or o['status']!='UNSAT','FAILED_CONTROL known legal plant UNSAT'
            oo.extend(new)
            write(R/f'TAIL_PARTIAL_SEAL_{section}_{pos}1212.json',dict(outputs=[compact(o)for o in oo],before_answers=True));checkpoint('tail '+host+' wave sealed before answers')
        write(R/f'TAIL_OUTPUT_SEAL_{section}1212.json',dict(outputs=[compact(o)for o in oo],all_completed_outputs_sealed_before_answers=True))
        gate.load_selector()
        for o,m in zip(oo,meta):
            ties=sk if m['level']=='S2'else []
            if m.get('null'):
                nu=read(ROOT/m['packet']['path'])['ct'];grade=gate.null_grade(o,c,nu,ties)
            else:
                assert o['status']!='UNSAT','FAILED_CONTROL'
                p=m['packet'];ct=read(ROOT/p['packet']['path'])['ct'];a=read(ROOT/p['answer']['path'])
                grade=gate.grade(o,a,c,ct,ties,o['tag'])
                cg.independent_replay(c,a['key'],a['sigma'],a['plaintext'],ct)
                if o['status']=='SAT':
                    q=read(ROOT/grade['selected']['path']);cg.independent_replay(c,q['key']|dict(tau=q['tau'][:c['alphabet']]),q['sigma'],q['plaintext'],ct)
            result[section].append(m|dict(output=compact(o),grade=grade))
        write(R/'TAIL1212.json',result);checkpoint('tail '+host+' diagnostic grades')
    result['status']='COMPLETE'if not result['not_run']else'TIME_LIMIT_PARTIAL'
    write(R/'TAIL1212.json',result);checkpoint('stage3 ordered tail '+result['status'])

if __name__=='__main__':main()
