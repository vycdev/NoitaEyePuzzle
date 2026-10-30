from study426 import *
OLD=ROOT/'results/structured_key_dose_frontier_20261030'

def main():
    try:os.nice(10)
    except OSError:pass
    clock('Stage0 pin and rehearse')
    inherited=[]
    for name in ['CORE_SEAL.json','SAMPLER_SEAL.json']:
        for p in json.loads((OLD/name).read_text())['pins']:
            assert pin(p['path'])==p,p['path'];inherited.append(p)
    local=[p for p in OUT.iterdir() if p.suffix in ['.py','.cjs']]+[OUT/'INPUT_CLOSURE.json']
    save('CORE_SEAL.json',dict(before_new_draw=True,pins=inherited+[pin(p) for p in local],copies=[dict(source=pin(OLD/p.name),copy=pin(p),byte_identical=(OLD/p.name).read_bytes()==p.read_bytes()) for p in local if (OLD/p.name).exists()]))
    save('PROTOCOL.json',dict(step=426,stage_caps_seconds=[1200,2700,3000,4200,1200],total_cap=14400,synthetic_only=True,allowed_targets=TARGETS,lag_reference=[4,11,17,34,17],floors=FLOORS,pilot_controls=dict(injected397_E8_max=.30,K0_E8=[.23,.57],OR0_minus_K0_S2_min_exclusive=150),separability='Paired bootstrap95 target excludes zero; abs(other normalized effect)<.5*abs(own normalized effect). S2 scale66,E8 scale.227. Marginal factorial contrasts averaged over the other dial; bootstrap stratifies whole groups by language.',advance=dict(E8_max=.30,S2_max=150,triangle_hits_min=3,one_cell_per_separable_family=True),main=dict(n=32,EN=16,FI=16,resamples=2000,E8_max=.227,E8_reference_in_central95=True,S2=[55,80],triangle_min=25,conflicts=0,joint_relative_to_K0_min=-.15),verdicts=['FAILED_CONTROL','PILOT_STOP','NONE','PARTIAL','HITS_CORNER']))
    clock('Stage0 before two419 saved row replay')
    trial=json.loads((OLD/'PILOT_PROTOCOL.json').read_text())['trials'][0]
    jobs=[dict(id=a,trial=trial,stage='pilot',control=False,make_null=True) for a in ['K0','OR0']]
    src=GEN/'replay419_jobs.json';dst=GEN/'replay419_packets.jsonl';src.write_text(json.dumps(jobs)+'\n')
    node('worker419.cjs',[src,dst,time.time()+600],GEN/'replay419.log',600)
    qq=rows(dst);sp=GEN/'replay419_scores.jsonl';stream(sp,[score(q) for q in qq])
    def selected_bytes(p):
        return {(q['id'],q['trial']):line for line in Path(p).read_bytes().splitlines() for q in [json.loads(line)] if q['trial']==trial and q['id'] in ['K0','K0_NULL','OR0','OR0_NULL']}
    assert selected_bytes(dst)==selected_bytes(OLD/'generated/pilot_packets.jsonl')
    assert selected_bytes(sp)==selected_bytes(OLD/'generated/pilot_scores.jsonl')
    save('REPLAY419.json',dict(status='PASS',saved_original_rows=2,with_own_null_records=len(qq),packet_and_score_bytes_identical=True,trial=trial,pins=[pin(dst),pin(sp)]))
    z,ss,qs=stage426('rehearsal',426090000,2,[],600)
    faults=[]
    for label in ['missing','duplicate','S2','support','key','null_histogram','null_permutation']:
        a,b=copy.deepcopy(qs),copy.deepcopy(ss)
        if label=='missing':a.pop();b.pop()
        elif label=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
        elif label=='S2':b[0]['S2']+=1
        elif label=='support':b[0]['triangle_agreements']+=1
        elif label=='key':a[0]['key']['deck'][0],a[0]['key']['deck'][1]=a[0]['key']['deck'][1],a[0]['key']['deck'][0]
        elif label=='null_histogram':a[1]['S'][0][0]=(a[1]['S'][0][0]+1)%83
        else:a[1]['null_receipt']['P'][0]=a[1]['null_receipt']['P'][1]
        try:validate(a,b,[],balanced(426090000,2))
        except (AssertionError,ValueError,IndexError,KeyError):faults.append(label)
        else:raise AssertionError('fault accepted '+label)
    fixtures=[]
    for i in range(32):
        for arm in ['K0','TEST']:
            for null in [False,True]:
                s=copy.deepcopy(ss[0]);s.update(id=arm+('_NULL' if null else ''),trial=426080000+i,language='en' if i<16 else 'fi',control=null,doubles=0,triangle_failures=0,closure_status='AT_LEAST')
                s.update(FLOORS);s['hits']={k:True for k in FLOORS};s['joint']=True
                s['lag_counts']=[0]*64;s['lag_counts'][0]=12 if i<16 else 16;s['lag_counts'][16]=66-s['lag_counts'][0]
                s['S2']=66;s['E8']=s['lag_counts'][0]/66;s['counts']=[sum(s['lag_counts'][a:b]) for a,b in C.EDGES];fixtures.append(s)
    branches={}
    for branch in ['FAILED_CONTROL','PILOT_STOP','NONE','PARTIAL','HITS_CORNER']:
        ff=copy.deepcopy(fixtures)
        for s in ff:
            if s['id']=='TEST' and branch in ['NONE','PARTIAL']:
                s['lag_counts']=[0]*64;s['lag_counts'][0]=30;s['lag_counts'][16]=36;s['E8']=30/66;s['counts']=[sum(s['lag_counts'][a:b]) for a,b in C.EDGES]
                if branch=='NONE':
                    s['triangle_agreements']=0;s['hits']['triangle_agreements']=False;s['joint']=False
        p=GEN/(branch+'_fixture.jsonl');stream(p,ff);zz=finalizer(rows(p),['TEST'],True);vv=verdict426(zz,['TEST'])
        if branch not in ['FAILED_CONTROL','PILOT_STOP']:assert vv['verdict']==branch,(branch,vv)
        else:vv=dict(verdict=branch,reason='Injected mandatory-control failure' if branch=='FAILED_CONTROL' else 'Injected absent dial separation')
        bundle=dict(verdict=vv,rehearsal=dict(artificial=True),pilot=z,main=zz)
        bp=GEN/(branch+'_bundle.json');bp.write_text(json.dumps(bundle));doc=render426(json.loads(bp.read_text()));assert branch in doc and doc==render426(bundle)
        (GEN/(branch+'_report.md')).write_text(doc);branches[branch]='PASS'
    save('REHEARSAL.json',dict(status='PASS',artificial_groups=2,branches=branches,rejected_faults=faults,full_serialized_export_validator_finalizer_report=True))
    save('VERDICT.json',dict(verdict='STAGE0_COMPLETE',reason='Required byte replay and all final branches passed before any new scientific draw.',next='Freeze new two-dial mechanisms after toy screening.'))
    report426();PENDING.write_text('Step426 replayed two419 pilot rows and own nulls byte for byte, then rehearsed the complete serialized report pipeline and all five final branches. Synthetic two-dial mechanism design is pending; no unknown text was sought or decoded.\n\n|Tier1 hypothesis|Test|Status|\n|---|---|---|\n|Separate rejoin frequency from lag timing with fixed-action covariant keys.|Rehearsal and frozen toy/pilot/main plan.|Stage0 PASS; no scientific draw yet.|\n')
    save('STAGE0_COMPLETE.json',dict(status='PASS',charged_seconds=clock('Stage0 complete')))
if __name__=='__main__':main()
