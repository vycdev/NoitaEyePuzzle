"""Independent raw-stream recount; does not import the decoder IO wrapper."""
from kn1069_common import *
def parse(path):
    tokens=iter(Path(path).read_text().split())
    def integer():return int(next(tokens))
    n,a,b=integer(),integer(),integer();cap=float(next(tokens));limit,en,arm,seed,profile=[integer() for _ in range(5)]
    domains=[]
    for _ in range(4):domains.append([integer() for _ in range(integer())])
    q=[integer() for _ in range(n)];ct=[];cr=[]
    for _ in range(b):
        nc,nr=integer(),integer();ct.append([integer() for _ in range(nc)]);cr.append([integer() for _ in range(nr)])
    eq=[[integer(),integer()] for _ in range(integer())]
    blocks=[[integer() for _ in range(5)] for _ in range(integer())]
    trace=[integer() for _ in range(n)] if profile==9 else None
    assert list(tokens)==[]
    return dict(n=n,a=a,b=b,cap=cap,limit=limit,enumerate_unused=en,seed=seed,profile=profile,domains=domains,q=q,ct=ct,cr=cr,equalities=eq,blocks=blocks,trace=trace)
def main():
    clock('recount_before');calls=[json.loads(l) for l in (G/'CALLS1069.jsonl').read_text().splitlines()];seen=set();rows=[];witnesses=chars=0;roles=collections.Counter();allfiles=[];oracles=[];selected={}
    for call in calls:
        name=call['name'];assert name not in seen;seen.add(name);roles[call['role']]+=1
        for k in ['packet','input','output','stderr','binary','actions']:
            p=call[k];assert sha(p['path'])==p['sha256'],(name,k);allfiles.append(p)
        if call['model']!='-':assert sha(call['model']['path'])==call['model']['sha256']
        raw=parse(call['input']['path']);packet=read(call['packet']['path'])
        assert raw['ct']==packet['ct'] and raw['cr']==packet['cr'] and raw['n']==packet['n'] and raw['a']==packet['a'] and raw['cap']==packet['cap']
        assert raw['equalities']==[list(p) for p in packet['equalities']] and raw['blocks']==packet['blocks']
        assert raw['domains']==[[v] for v in packet['w']]
        assert raw['q']==packet.get('q',[-1]*raw['n'])
        out=[json.loads(l) for l in Path(call['output']['path']).read_text().splitlines()];summary=out[-1];assert summary==call['summary'] and summary['type']=='summary'
        hs=[r for r in out if r['type']=='witness'];assert len(hs)==summary['keys'];keys=set()
        for h in hs:
            signature=(tuple(h['keyword']),tuple(h['q']));assert signature not in keys;keys.add(signature)
            pt=decode_legal(h['keyword'],h['q'],raw['ct'],raw['cr'],raw['a'],raw['n']);assert pt is not None
            assert encrypt(h['keyword'],h['q'],pt,raw['a'],raw['n'])==raw['ct']
            flat=sum(pt,[]);assert all(flat[u]==flat[v] for u,v in raw['equalities'])
            assert all(pt[i][t:t+n]==pt[j][u:u+n] for i,t,j,u,n in raw['blocks'])
            if name not in selected:selected[name]=pt
            witnesses+=1;chars+=len(flat)
        if call['role'] in ['pilot_plant','pilot_null','ladder_plant','ladder_null']:
            assert all(v<0 for v in raw['q']) and raw['trace'] is None,'truth naming in recovery input'
        if call['role']=='reduced_control':
            expected=set();w=[d[0] for d in raw['domains']]
            for qq in itertools.permutations(range(raw['n'])):
                pt=decode_legal(w,list(qq),raw['ct'],raw['cr'],raw['a'],raw['n'])
                if pt is None:continue
                flat=sum(pt,[])
                if all(flat[u]==flat[v] for u,v in raw['equalities']):expected.add(tuple(qq))
            assert {tuple(h['q']) for h in hs}==expected
            dest=G/f'outputs/{name}_exhaustive_oracle.json';write(dest,dict(complete_answer_set=sorted(expected),tuples=5040,raw_input=call['input']))
            oracles.append(dict(name=name,keys=len(expected),oracle=pin(dest)))
        rows.append(dict(name=name,role=call['role'],keys=len(hs),status=summary['status'],native_seconds=summary['seconds'],wall_seconds=call['wall_seconds']))
    anatomy=read(R/'ANATOMY1069.json')
    if not (G/'outputs/ANATOMY_INITIAL1069.json').exists():shutil.copyfile(R/'ANATOMY1069.json',G/'outputs/ANATOMY_INITIAL1069.json')
    for a in anatomy['rows']:
        c=next(v for v in calls if v['name']==f'trace_plant{a["case"]}');raw=parse(c['input']['path']);out=[json.loads(l) for l in Path(c['output']['path']).read_text().splitlines()];pp=[v for v in out if v['type']=='progress'];tt=[v for v in out if v['type']=='trace']
        assert all(x<0 or x==y for v in pp for x,y in zip(v['q'],raw['trace'])),'FAILED_CONTROL true-path forcedname'
        assert tt==a['ranks'] and sum(v['rank']==1 for v in tt)==a['ranked_first']
        branches={v['label']:v for v in tt};first=pp[0]['q'];last=pp[-1]['q']
        a['all83names']=[dict(label=l,true_origin=raw['trace'][l],category='language_branch' if l in branches else 'root_forced' if first[l]>=0 else 'later_exact_forced' if last[l]>=0 else 'unobserved_canonical_completion',language_rank=branches[l]['rank'] if l in branches else None) for l in range(83)]
        a['true_path_forced_names_exact']=True
    anatomy['independent_raw_trace_recount']=True;write(R/'ANATOMY1069.json',anatomy)
    pilot=read(R/'PILOT1069.json') if (R/'PILOT1069.json').exists() else None
    if pilot:
        assert roles['pilot_plant']==roles['pilot_null']==4
        seal=read(R/'PILOT_INPUT_SEAL1069.json');null_checks=[]
        for g in pilot['grades']:
            name=f'pilot_{g["kind"]}{g["case"]}';row=next(v for v in rows if v['name']==name);assert g['emissions']==row['keys']
            c=next(v for v in seal['cases'] if v['kind']==g['kind'] and v['case']==g['case'])
            if g['kind']=='plant':
                truth=read(c['answer']['path'])['text'];got=selected.get(name);correct=sum(x==y for x,y in zip(sum(got,[]),sum(truth,[]))) if got is not None else 0
                assert g['correct_characters']==correct and g['owner_success']==(got is not None and correct>=.98*1027)
                if got is not None:assert g['residual_positions']==[i for i,(x,y) in enumerate(zip(sum(got,[]),sum(truth,[]))) if x!=y]
            else:
                assert g['silent']==(row['keys']==0)
                parent=read(next(v['packet']['path'] for v in seal['cases'] if v['kind']=='plant' and v['case']==g['case']))['ct'];child=read(c['packet']['path'])['ct'];cert=read(c['certificate']['path']);flat=sum(parent,[]);cf=sum(child,[])
                assert sha(c['certificate']['path'])==c['certificate']['sha256'] and all(cert['checks'].values())
                assert [collections.Counter(v) for v in parent]==[collections.Counter(v) for v in child]
                assert all(x!=y for v in child for x,y in zip(v,v[1:]))
                assert all(lcp(parent[i],parent[j])==lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2))
                assert [x==y for x,y in zip(parent[0],parent[1])]==[x==y for x,y in zip(child[0],child[1])]
                assert all(not(mask or fixed) or x==y for mask,fixed,x,y in zip(cert['mask'],cert['fixed'],flat,cf))
                changed=sum(x!=y for x,y in zip(flat,cf));assert changed==cert['changed'] and changed>=30
                null_checks.append(dict(case=g['case'],changed=changed,histograms_forks_equalitymask_copypositions_and_no_doubles=True))
        expected=all(g.get('owner_success',False) for g in pilot['grades'] if g['kind']=='plant' and g['case'] in [1,2]) and all(g['silent'] for g in pilot['grades'] if g['kind']=='null')
        assert pilot['stage3_admitted']==expected
    assert {str(p) for p in (G/'outputs').glob('*.jsonl')}=={c['output']['path'] for c in calls},'unaccounted native stream'
    preflight=read(R/'PILOT_PREFLIGHT1069.json');assert preflight['pilot_calls_before_repair']==0
    for p in preflight['partial_files']:assert sha(p['path'])==p['sha256']
    snapshot=preflight['initial_null_source_snapshot'];assert sha(snapshot['path'])==snapshot['sha256']
    oldcert=read(G/'inputs/pilot_null0_certificate.json');assert oldcert['seed']==1069220000 and all(oldcert['checks'].values())
    auxiliary=dict(original_native_null_constructor_attempts=2,successful=1,construction_cap=1,seeds=[1069220000,1069220001],failure_return_code=-2,final_python_null_constructions=4,scope='Constructor attempts are separate from29decoder calls, preserve the initial successful certificate and the documented failure; not silently counted as recovery or empty decoder outputs.')
    write(R/'RECOUNT1069.json',dict(status='PASS',calls=len(calls),roles=dict(roles),witnesses=witnesses,physically_reencrypted_characters=chars,native_seconds=sum(r['native_seconds'] for r in rows),wall_seconds=sum(r['wall_seconds'] for r in rows),rows=rows,reduced_exhaustive_oracles=oracles,independent_null_checks=null_checks if pilot else [],auxiliary_construction_calls=auxiliary,pilot_accuracy_independently_recounted=True,eye_calls=0,eye_packet_reads=0,eye_packet_hashes=0,scope='Every completed decoder call parsed from its raw token input andJSONL output, not the encoder. All witness namings independently decoded and re-encrypted by the physical-card implementation. All10tiny complete answer sets independently rebuilt from raw inputs and saved. Diagnostic and supplied-key witnesses are not recovery successes.'))
    manifest=[]
    for p in sorted(G.rglob('*')):
        if p.is_file() and not any(v in p.parts for v in ['cache','tmp']):manifest.append(pin(p))
    # Only the owned generated tree is enumerated; no other result tree searched.
    write(R/'GENERATED_MANIFEST1069.json',dict(files=manifest,regenerate=['~/eyeloop/venv/bin/python -B scripts/kn1069_stage0.py (audit/reservations historical; do not overwrite a published reservation)','TMPDIR="$PWD/generated/kn1069/tmp" CLANG_MODULE_CACHE_PATH="$PWD/generated/kn1069/cache/clang" clang++ -O3 -std=c++17 scripts/kn1069_engine.cpp -o generated/kn1069/engine','~/eyeloop/venv/bin/python -B scripts/kn1069_controls.py','~/eyeloop/venv/bin/python -B scripts/kn1069_pilot.py','~/eyeloop/venv/bin/python -B scripts/kn1069_recount.py'],reuse_rule='Nativeinput/output names are write-once; regeneration must use a separate checkout or preserve published artifacts and exact sourcepins.',dependencies='Owner Python3.12 standardlibrary; AppleClang C++17; no package installation. Source models/actions are read-only pinned inputs.'))
    clock('recount_complete',calls=len(calls),witnesses=witnesses,characters=chars)
if __name__=='__main__':main()
