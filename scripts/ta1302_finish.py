"""Independently replay and compact TCALT synthetic basin selections."""
from ta1302_run import *
from scipy.optimize import linear_sum_assignment

def assignment_check(p,key):
    """Push initial labels independently; verify Hungarian optimum weight."""
    n=p['n'];W=np.zeros((n,n),dtype=np.int64)
    pushes=[inverse([(v+1)%n for v in row]) for row in key['T']]
    for text,ct in zip(p['crib'],p['ciphertext']):
        positions=list(range(n))
        for x,y in zip(text,ct):
            initial=positions.index(p['readers'][x]);W[initial,y]+=4
            positions=[pushes[x][v] for v in positions]
    ii,jj=linear_sum_assignment(W,maximize=True)
    optimum=int(W[ii,jj].sum());selected=int(W[np.arange(n),key['q']].sum())
    assert selected==optimum
    return optimum

def finish():
    clock('audit_before');protocol=read(R/'PROTOCOL.json')
    for v in protocol['pins']:assert pin(ROOT/v['path'])==v
    stage=read(R/'STAGE1.json');probes=read(R/'PROBES.json')['rows'];checked=[];assignments=[];physical_replays=[];beam_diagnostics=[]
    for rec in probes:
        tag=rec['tag'];p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(rec['case']+'.json'))
        assert pin(G/'inputs'/(tag+'.json'))==rec['input']
        rr=read(R/('GRADE_'+tag+'.json'))['row'];key=rr['selected_key'];e=projection(p,key)
        emitted=encrypt(p['crib'],key,p['n'])
        physical_hits=sum(x==y for r,s in zip(emitted,p['ciphertext']) for x,y in zip(r,s))
        assert (physical_hits==1027)==rr['certificate']
        physical_replays.append(dict(tag=tag,characters=1027,ciphertext_matches=physical_hits))
        for k,v in grade(p,key,a).items():
            if k=='objective':assert abs(v-rr[k])<1e-7
            else:assert v==rr[k],(tag,k)
        out=read(G/'outputs'/(tag+'.json'));seal=read(R/('SEAL_'+tag+'.json'))
        assert pin(G/'outputs'/(tag+'.json'))==seal['output']
        assert seal['utc']<=read(R/('GRADE_'+tag+'.json'))['graded_utc']
        if rec['side']==0:
            assert out['key']==key
            weight=assignment_check(p,key);assert weight==4*physical_hits
            assignments.append(dict(tag=tag,maximum_assignment_weight=weight))
            for k in ('objective','lm'):assert abs(out[k]-e[k])<1e-7
            for k in ('plaintext','reader_hits','crib_hits'):assert out[k]==e[k]
        else:
            if out['keys']:
                assert key==dict(q=inverse(out['keys'][0]['q']),T=out['keys'][0]['T'])
                assert certificate(p,key,e['plaintext'])
            else:assert key==dict(q=p['fixed_q'],T=out['rounding']['best_T'])
            choices=out['rounding']['top_choices'];unknown=sorted(map(int,choices))
            inds=[tuple(0 for _ in unknown)]+[tuple(z['indices']) for z in out['rounding'].get('beam',[])]
            matches=[1+sum(choices[str(j)][i]['row']==a['key']['T'][j] for j,i in zip(unknown,z)) for z in inds]
            covered=1+sum(any(v['row']==a['key']['T'][j] for v in choices[str(j)]) for j in unknown)
            beam_diagnostics.append(dict(tag=tag,best_componentwise_top8_original_rows=covered,best_tested_beam_original_rows=max(matches),
              selected_original_rows=rr['moves_correct'],beam_combinations_tested=len(inds),scope='Post-selection original-row equality diagnostics only, not selectable oracle proposals or recovery credit.'))
        # Rebuild the complete perturbation from the frozen seed, not a saved key.
        rng=random.Random(rec['seed']);n=p['n']
        if rec['side']==0:
            T=copy.deepcopy(a['key']['T']);sites=rng.sample(range(1,27),rec['level']);replacement,_=keygen(rec['seed']+10**13,n)
            for j in sites:
                while replacement['T'][j]==T[j]:replacement,_=keygen(rng.randrange(10**15),n)
                T[j]=replacement['T'][j]
            assert T==p['fixed_T'] and sites==rec['sites']
            assert sum(x!=y for x,y in zip(T,a['key']['T']))==rec['level']
        else:
            q=a['key']['q'][:];sites=rng.sample(range(n),rec['level']);values=[q[j] for j in sites];shuffled=values[:]
            while any(x==y for x,y in zip(shuffled,values)):rng.shuffle(shuffled)
            for j,v in zip(sites,shuffled):q[j]=v
            assert q==p['fixed_q'] and sites==rec['sites']
            assert sum(x!=y for x,y in zip(q,a['key']['q']))==rec['level']
        checked.append(tag)
    rebuilt=decision([read(R/('GRADE_'+r['tag']+'.json'))['row'] for r in probes])
    for k in ('levels','arm_A_starts','severe_pass','mild_pairs','allows_stage2'):assert rebuilt[k]==stage[k]
    children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launches=collections.Counter(x['pid'] for x in children if x['event']=='launch');reaps=collections.Counter(x['pid'] for x in children if x['event']=='reap')
    assert launches==reaps
    clocks=[json.loads(x) for x in (R/'CLOCK.jsonl').read_text().splitlines()]
    import scipy
    dump('AUDIT',dict(status='PASS',utc=utc(),independently_replayed=checked,selected_key_character_score_checks=1027*len(checked),seed_replayed_probes=len(checked),
      pinned_stage0=True,all_frozen_pins_unchanged=True,outputs_sealed_before_each_diagnostic_grade=True,
      independent_SciPy_naming_optima=assignments,
      independent_full_nine_reset_physical_replays=physical_replays,
      procedural_separation='Reusable dev plants and intentional truth perturbations, no blinding or fresh-recovery claim.',
      children_launched=sum(launches.values()),children_reaped=sum(reaps.values()),solver_children_timed=True,
      read_only_td1292_audit='Requested command executed once via tool session69803, exited0, explicitly polled/reaped before Stage0; zero solver calls. Log and parsed result pinned.',
      minimum_free_bytes=min(x['free_bytes'] for x in clocks),workers=2,python=sys.version,numpy=np.__version__,scipy=scipy.__version__,
      thread_environment={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS')},
      readable='All1027 text characters supplied; no new readable text accepted. No Eye data read, hashed or fitted.'))
    dump('BEAM_DIAGNOSTICS',dict(utc=utc(),rows=beam_diagnostics))
    dump('STAGES',dict(utc=utc(),stage0='PASS',stage1=dict(status='COMPLETE',probes=42,allows_stage2=stage['allows_stage2']),
      dev59=dict(attempted=0,status='NOT_ADMITTED_POWER_CHECK_FAILED'),
      fresh59=dict(plants=0,nulls=0,status='NOT_ADMITTED'),fresh83=dict(plants=0,nulls=0,status='NOT_ADMITTED'),
      p83_known_key_controls='Stage0 only; not unknown-name joint recovery',tracked_p83_number_changed=False,owner_gate_credit=0))
    # Preserve the exact full precompaction receipts under ignored bulk. The
    # compact aggregate points to per-probe selected keys, avoiding duplication.
    for name in ('STAGE1','STAGE1_PROGRESS'):
        raw=R/(name+'.json');backup=G/(name+'_full.json')
        if not backup.exists():shutil.copyfile(raw,backup)
        d=read(raw)
        for row in d['rows']:
            row.pop('selected_key',None);row['key_receipt']='GRADE_'+row['tag']+'.json'
        d['full_precompaction_receipt']=pin(backup);dump(name,d)
    # Keep legal key rows readable on one line each instead of one integer per
    # line; preserve the original current-run receipts in ignored bulk.
    saved=G/'grade_receipts';saved.mkdir(exist_ok=True)
    for path in sorted(R.glob('GRADE_*.json')):
        backup=saved/path.name
        if not backup.exists():shutil.copyfile(path,backup)
        obj=read(path);body=json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n'
        body=re.sub(r'\[\s*(?:-?\d+\s*,\s*)*-?\d+\s*\]',lambda m:json.dumps(json.loads(m[0]),separators=(',',':')),body)
        assert json.loads(body)==obj
        temp=G/'tmp'/('compact_'+path.name);temp.write_text(body);os.replace(temp,path)
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='.gitignore']
    dump('BULK_MANIFEST',dict(utc=utc(),files=files,total_bytes=sum(p['bytes'] for p in files),ignored_by='generated/ta1302/.gitignore',
      owned_source_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ta1302_*')) if p.is_file()],
      dependencies=dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,SAT='pysat cadical195; pinned tc1245 matrix/fold'),
      input_reproduction='Reuse1299 exact sources/seeds via scripts/tw1299_restore.py --fetch-sources if missing; upstream scripts/td1292_audit.py --restore if needed. Both restore public synthetic packets, no puzzle Eye data. TCALT uses archived2_en59/fresh2_en59/fresh2_fi59 only. Exact original source URLs/body hashes and seeds remain in1299 SOURCES/RESERVATIONS/INPUTS and are linked by INHERITED_INPUTS.',
      commands=[PY+' -B scripts/ta1302_replay.py',
        'Historical fresh campaign only, empty owned output directory and start clock required: ta1302_run.py freeze; ta1302_run.py stage0; ta1302_run.py stage1; ta1302_finish.py. Timed soft/SAT searches are not byte-deterministic; zero-search replay restores every selected key and recounts exact objectives.'],
      selection_restoration='ta1302_replay.py reconstructs inputs and selected outputs without any solver calls. Intermediate native binaries, marginals, round/beam/SAT diagnostics and runtime traces are retained hashes, not claimed byte-restorable.'))
    checkpoint('audit');dump('CLOSE',dict(utc=utc(),start_utc=START.isoformat(),charged_awake_seconds=clock('close_record'),limit_seconds=LIMIT,
      stage2='ELIGIBLE_PENDING' if stage['allows_stage2'] else 'NOT_RUN_POWER_CHECK_FAILED',stage3='NOT_RUN',owner_gate_credit=0))
    print('AUDIT PASS',len(checked),'probes; stage2',stage['allows_stage2'],flush=True)

if __name__=='__main__':finish()
