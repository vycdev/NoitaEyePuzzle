"""Separate accounting of every call, physical witness and equivalence receipt."""
import sys
sys.dont_write_bytecode = True
from tq1011_common import *
from tq1011_packet import parse_input,pcost,witnesses
from tol1001_physical import encrypt,physical_key,decode

def extra_control_recount():
    old=ROOT/'results/joint_bound_1008_20261104';n=0
    full=read(G/'HISTORICAL_CERTIFICATES1011.json')
    controls=read(R/'CERTIFICATE_CONTROLS1011.json')
    calls={r['call'] for r in controls['historical']}
    for name in sorted(calls):
        A=30 if 'A30' in name else 27
        tag=re.sub(r'_p\d+(?:_report300)?$','',name)
        i=int(re.search(r'_p(\d+)',name)[1])
        ans=read(old/f'generated/answers/{tag}_{i}.json')
        d=parse_input(old/'generated/inputs'/(name+'.in'))
        hs=witnesses(old/'generated/outputs'/(name+'.jsonl'))
        rr=[r for r in full if r['call']==name]
        assert len(rr)==len(hs)
        # Control emitter preserves sorted witness order.
        for h,r in zip(hs,rr):
            independently_check_certificate(r['certificate'],h,ans,d['ct'],A);n+=1
        selected=next(r['selected'] for r in controls['historical'] if r['call']==name)
        independently_check_certificate(selected,hs[0],ans,d['ct'],A);n+=1
    variants=0
    for A,tag,i in [(27,'PILOT_e2',1),(27,'LAD_A27_L188_e1',0),(27,'LAD_A27_L188_e1',2)]:
        ans=read(old/f'generated/answers/{tag}_{i}.json');a=ans['text'][0][0]
        rs,h,moves=physical_key('M61_A4',ans['w'],ans['q'],A)
        _,chart,_=physical_key('M61_A4',ans['w'],list(range(83)),A)
        ct=encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)
        for beta in range(A):
            if moves[beta][rs[beta]]!=moves[a][rs[a]]:continue
            q=[chart.index(moves[beta].index(moves[a][p])) for p in h]
            text=[b[:] for b in ans['text']]
            for b in text:b[0]=beta
            assert encrypt('M61_A4',ans['w'],q,text,A)==ct
            assert decode('M61_A4',ans['w'],q,ct,A)==text
            variants+=1
    assert variants==controls['constructed_variants']==78
    assert controls['injected_faults_rejected']==3
    assert all(not r['certificate']['certified'] for r in controls['faults'])
    faults=read(G/'CERTIFICATE_FAULT_PACKETS1011.json');assert len(faults)==3
    for i,f in enumerate(faults):
        s,p,ct,A,c=[f[k] for k in ['selected','planted','ct','A','certificate']]
        diffs=[[b,t,a,z] for b,(x,y) in enumerate(zip(p['text'],s['text'])) for t,(a,z) in enumerate(zip(x,y)) if a!=z]
        assert diffs==c['residual'] and not c['certified']
        assert encrypt('M61_A4',p['w'],p['q'],p['text'],A)==ct
        matching=encrypt('M61_A4',s['w'],s['q'],s['text'],A)==ct
        assert matching==c['selected_reencrypts']
        if i==0:assert any(t!=0 for b,t,a,z in diffs) and not matching
        elif i==1:assert not matching and not diffs
        else:assert matching and len(diffs)==1 and diffs[0][1]!=0
    return dict(historical_certificates=n,constructive_variants=variants,injected_faults_rejected=3)

def independently_check_certificate(c,selected,planted,ct,A):
    assert c['total']==sum(map(len,ct))
    diff = [[b,t,a,z] for b,(x,y) in enumerate(zip(planted['text'],selected['text']))
            for t,(a,z) in enumerate(zip(x,y)) if a!=z]
    assert c['residual']==diff and c['correct']==c['total']-len(diff)
    for key in [selected,planted]:
        assert sorted(key['q'])==list(range(83)) and key['w'][2:]==[0,0]
        assert all(0<=v<A for v in key['w'][:2])
        assert encrypt('M61_A4',key['w'],key['q'],key['text'],A)==ct
    if c['status']=='UNCERTIFIED':
        assert not c['certified'];return
    if c['status']=='EXACT':assert not diff and c['certified'];return
    assert c['status']=='CERTIFIED_LEADING' and c['certified']
    a,beta = planted['text'][0][0],selected['text'][0][0]
    assert selected['w']==planted['w'] and diff==[[b,0,a,beta] for b in range(9)]
    rs,h,moves = physical_key('M61_A4',planted['w'],planted['q'],A)
    target = moves[a][rs[a]];assert target==moves[beta][rs[beta]]
    _,chart,_ = physical_key('M61_A4',planted['w'],list(range(83)),A)
    physical = [moves[beta].index(moves[a][p]) for p in h]
    q = [chart.index(p) for p in physical]
    assert q==c['construction']['constructed_q'] and sorted(q)==list(range(83))
    assert [moves[beta][p] for p in physical]==[moves[a][p] for p in h]
    assert encrypt('M61_A4',planted['w'],q,selected['text'],A)==ct
    assert decode('M61_A4',planted['w'],q,ct,A)==selected['text']
    assert c['residual_certificates']==[dict(coordinate=r[:2],class_id='1008_LEADING',constructed_key_sha256=digest([planted['w'],q])) for r in diff]

def main():
    clock('stage5_recount_before')
    frozen_checks=0
    for fp in [R/'LADDER_RULES1011.json',R/'GATE1011.json']:
        f=read(fp)
        for p,h in f['scripts'].items():assert sha(ROOT/p)==h,p;frozen_checks+=1
        assert sha(G/'engine')==f['binary_sha256']
        assert sha(ROOT/'scripts/jb1008_engine.cpp')==f['engine_sha256']
        for t in f['tables']:assert sha(G/'tables'/f"{t['A']}_M61_A4.actions")==t['sha256']
    logged = [json.loads(s) for s in (G/'calls1011.jsonl').read_text().splitlines()]
    by = {s['name']:s for s in logged};assert len(by)==len(logged)
    assert {p.stem for p in (G/'inputs').glob('*.in')}==set(by)
    assert {p.stem for p in (G/'outputs').glob('*.jsonl')}==set(by)
    rows,packet = [],[];characters=0
    for name,s in by.items():
        ip,op = G/'inputs'/(name+'.in'),G/'outputs'/(name+'.jsonl')
        assert sha(ip)==s['input_sha256'] and sha(op)==s['output_sha256']
        d = parse_input(ip);out = [json.loads(x) for x in op.read_text().splitlines()]
        assert d['N']==83 and d['B']==9 and d['base']==d['A'] and d['skip']==-1
        assert d['e']==1 and d['orth']==1 and d['mode']==0 and d['limit']==10000
        assert d['domains']==[list(range(d['A'])),list(range(d['A'])),[0],[0]]
        assert d['fixed']==[-1]*83 and list(map(len,d['ct']))==L and list(map(len,d['crib']))==SHAPES[188]
        assert d['cap']==(300 if name.endswith('_report300') else 60)
        summary = out[-1];assert summary.get('summary')
        assert all(s[k]==v for k,v in summary.items())
        hs = [h for h in out if 'q' in h];ks = [h for h in out if h.get('keyword_stats')]
        assert len(hs)==summary['hits'] and len(ks)==summary['words']
        for key in ['nodes','hits','masks','joint_checks','joint_pruned','joint_states','joint_reuses']:
            assert sum(k[key] for k in ks)==summary[key],(name,key)
        assert sum(k['root_pruned'] for k in ks)==summary['root_pruned']
        if summary['exhaustive']:assert summary['words']==math.prod(map(len,d['domains']))
        assert d['fault']==0
        for h in hs:
            assert sorted(h['q'])==list(range(83)) and all(w in dm for w,dm in zip(h['w'],d['domains']))
            assert all(p<0 or p==q for p,q in zip(d['fixed'],h['q']))
            assert list(map(len,h['text']))==list(map(len,d['ct']))
            assert encrypt('M61_A4',h['w'],h['q'],h['text'],d['A'])==d['ct']
            cc=[];paid=[];groups={}
            for b,known in enumerate(d['crib']):
                total=0
                for t,x in enumerate(known):
                    y=h['text'][b][t];cost=pcost(x,y,d['A'],d['orth']);total+=cost
                    if x!=y:
                        cc.append([b,t,x,y,cost]);key=(t,tuple(d['ct'][b][:t+1]),x,y,cost)
                        groups.setdefault(key,[]).append([b,t])
                paid.append(total)
            assert max(paid)<=d['e'] and cc==h['corrections'] and paid==h['errors']
            packet.append(dict(call=name,key=dict(w=h['w'],q=h['q']),text=h['text'],paid_path_totals=paid,
                grouped_corrections=[dict(coordinates=coords,supplied=x,recovered=y,paid_cost=n,reset_prefix_sha256=digest(pre)) for(t,pre,x,y,n),coords in groups.items()]))
            characters+=sum(map(len,h['text']))
        rows.append(dict(name=name,A=d['A'],status=s['status'],keys=len(hs),cap=s['cap_seconds'],input_sha256=sha(ip),output_sha256=sha(op)))
    for p in read(R/'PINS1011.json')['pins']:
        assert sha(p['path'])==p['sha256'] and Path(p['path']).stat().st_size==p['bytes']
    planned={j['name']:j for p in G.glob('*_jobs.json') for j in read(p)};seals=0
    for p in R.glob('*OUTPUT_SEAL*.json'):
        for s in read(p)['outputs']:
            assert s['name'] in by and sha(G/'outputs'/(s['name']+'.jsonl'))==s['sha256'];seals+=1
    for p in R.glob('*INPUT_SEAL*.json'):
        obj=read(p)
        for a in obj.get('answers',[]):assert sha(ROOT/a['path'])==a['sha256'];seals+=1
        for j in obj.get('jobs',[]):
            name=j['name'];d=parse_input(G/'inputs'/(name+'.in')) if name in by else planned[name]
            assert digest([d['ct'],d['crib']])==j['sha256'];seals+=1
    # Recount selected fresh grades without invoking the certificate checker.
    cert_count=0;graded=[]
    for cell in read(R/'LADDER1011.json')['cells']:
        A=cell['A'];tag=f'LAD_A{A}_L188_e1';passed=[]
        for g in cell['grades']:
            i=g['plant'];ans=read(G/'answers'/f'{tag}_{i}.json')
            for suffix,gg in [('',g),('_report300',g['report300'])]:
                if gg is None:continue
                name=f'{tag}_p{i}{suffix}';hs=witnesses(G/'outputs'/(name+'.jsonl'))
                if hs:
                    c=gg['certificate'];d=parse_input(G/'inputs'/(name+'.in'))
                    independently_check_certificate(c,hs[0],ans,d['ct'],A);cert_count+=1
                    eligible=c['certified'] and 100*c['correct']>=98*c['total']
                    assert gg['passed']==eligible
                else:assert not gg['passed']
            passed.append(g['passed'])
        negative=[s for s in cell['calls'] if s['kind']!='plant']
        assert cell['passed']==(sum(passed)>=3 and all(s['exhaustive'] and s['status']=='EMPTY' for s in negative))
        assert cell['exact']==sum(g['exact'] for g in cell['grades'])
        assert cell['certified_equivalent']==sum(g['certified_equivalent'] for g in cell['grades'])
        assert cell['capped']==sum(not s['exhaustive'] for s in cell['calls'] if s['kind']=='plant')
        graded.append(dict(A=A,passes=sum(passed),exact=cell['exact'],certified_equivalent=cell['certified_equivalent'],cell_pass=cell['passed']))
    gate=read(R/'GATE_RESULT1011.json')
    for arm in gate['arms']:
        A=arm['A'];rr=read(G/f'GATE_A{A}_rows.json');negative=[]
        for g in arm['grades']:
            ans=read(G/'answers'/f'GATE_A{A}_{g["plant"]}.json');allh=[]
            for s in rr:
                if s['tag']==f'p{g["plant"]}':allh += [dict(call=s['name'],**h) for h in witnesses(G/'outputs'/(s['name']+'.jsonl'))]
            allh.sort(key=lambda h:(h['w'],h['q']))
            if allh:
                assert g['selected_call']==allh[0]['call']
                d=parse_input(G/'inputs'/(allh[0]['call']+'.in'))
                independently_check_certificate(g['certificate'],allh[0],ans,d['ct'],A);cert_count+=1
                assert g['passed']==(g['certificate']['certified'] and 100*g['certificate']['correct']>=98*g['certificate']['total'])
            else:assert not g['passed']
            negative += [s for s in rr if s['plant']==g['plant'] and(s['tag']!=f'p{g["plant"]}' or s['index']!=ans['hidden_index'])]
        assert len(negative)==arm['negative_calls']
        assert arm['passed']==(arm['complete'] and sum(g['passed'] for g in arm['grades'])>=3 and len(negative)==248 and all(s['status']=='EMPTY' and s['exhaustive'] for s in negative))
    assert gate['authorized']==[a['A'] for a in gate['arms'] if a['passed']]
    eye=read(R/'EYE_RESULT1011.json');eye_calls=[s for s in logged if s['name'].startswith('EYE_')]
    if eye_calls:
        assert (R/'EYE_ACCESS1011.json').exists() and read(R/'EYE_ACCESS1011.json')['raw_reads']==1
        assert sha(G/'EYE_INPUT1011.json')==read(R/'EYE_INPUT_SEAL1011.json')['sha256']
        for a in eye['arms']:
            assert a['A'] in gate['authorized']
            for kind in ['real','decoy','null']:
                rr=[s for s in eye_calls if s['A']==a['A'] and ('_'+kind in s['name'])]
                assert a[kind+'_calls']==len(rr) and a[kind+'_keys']==sum(s['hits'] for s in rr)
    else:assert not (R/'EYE_ACCESS1011.json').exists()
    extra=extra_control_recount()
    write(G/'CALL_RECOUNT1011.json',rows);write(G/'CORRECTED_WITNESSES1011.json',packet)
    out=dict(status='PASS',native_calls=len(rows),valid_physically_reencrypted_witnesses=len(packet),physical_characters=characters,
        certificate_recounts=cert_count,control_recounts=extra,pins_unchanged=len(read(R/'PINS1011.json')['pins']),frozen_script_checks=frozen_checks,seals_verified=seals,
        all_calls_accounted=True,all_witnesses_physically_checked=True,grades=graded,
        native_search_seconds=sum(s['seconds'] for s in logged),logged_wall_seconds=sum(s['wall_seconds'] for s in logged),
        logged_cpu_seconds=sum(s['cpu_seconds'] for s in logged),
        caps=sum(not s['exhaustive'] for s in logged),eye_calls=len(eye_calls),
        call_inventory_sha256=sha(G/'CALL_RECOUNT1011.json'),witness_packet_sha256=sha(G/'CORRECTED_WITNESSES1011.json'))
    write(R/'RECOUNT1011.json',out);clock('stage5_recount_checkpoint',calls=len(rows),witnesses=len(packet),certificates=cert_count)

if __name__=='__main__':main()
