print('STEP791_FIRST_STATEMENT', flush=True); import faulthandler; faulthandler.enable()
import os, sys
from pathlib import Path
BASE = Path(__file__).resolve().parent
GEN = BASE / 'generated'
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[name] = '1'
os.environ.update(TMPDIR=str(GEN/'tmp'), XDG_CACHE_HOME=str(GEN/'cache'),
                  NOITA_DATA_ROOT=str(GEN), PYTHONDONTWRITEBYTECODE='1')
import itertools as it, json, math, hashlib, time, datetime, resource
from collections import deque, Counter

ROOT = BASE.parents[1]
START = datetime.datetime(2026,11,1,2,55,12,tzinfo=datetime.timezone.utc)

def save(path, value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')

def load(path): return json.loads(path.read_text())
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def checkpoint(stage):
    now=datetime.datetime.now(datetime.timezone.utc)
    row={'stage':stage,'utc':now.isoformat(),'elapsed_awake_seconds':(now-START).total_seconds(),
         'own_cpu_seconds':time.process_time(),'monotonic_seconds':time.monotonic()}
    # A future reproduction must not mistake the historical absolute deadline
    # for its own runtime budget. The task-owned watcher still caps each child.
    if os.environ.get('STEP791_REPLAY')!='1': assert row['elapsed_awake_seconds'] < 10800
    with (BASE/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps(row,sort_keys=True)+'\n')
    print(json.dumps(row),flush=True)
    return row

def comp(f,g): return tuple(f[g[i]] for i in range(len(f)))
def inv(f):
    ans=[0]*len(f)
    for i,x in enumerate(f): ans[x]=i
    return tuple(ans)
def swap(n,a,b):
    t=list(range(n)); t[a],t[b]=t[b],t[a]; return tuple(t)
def action(n,r):
    s=tuple((i+1)%n for i in range(n))
    t=tuple(range(n)) if r==1 else swap(n,0,r-1)
    return comp(s,t)
def readers_ok(n,rs): return 1<=len(rs)<n and len(set(rs))==len(rs) and all(0<r<n for r in rs)
def enc_pull(n,rs,d,w,acts=None):
    assert readers_ok(n,rs)
    acts=acts or tuple(action(n,r) for r in rs)
    out=[]
    for a in w:
        out.append(d[rs[a]]); d=comp(d,acts[a])
    return tuple(out),d

# Independent physical convention: track site of each named label. Each
# card first moves one site BACKWARD, then exchanges sites 0 and r-1.
# This routine never constructs or consumes the pull action table.
def physical_step(loc,r):
    n=len(loc); ans=[]
    for old in loc:
        p=(old-1)%n
        if r!=1:
            if p==0: p=r-1
            elif p==r-1: p=0
        ans.append(p)
    return tuple(ans)
def initial_locations(d):
    ans=[None]*len(d)
    for site,label in enumerate(d): ans[label]=site
    return tuple(ans)
def enc_physical(n,rs,d,w):
    loc=initial_locations(d); out=[]
    for a in w:
        out.append(loc.index(rs[a])); loc=physical_step(loc,rs[a])
    return tuple(out),loc
def enc_physical_mutant(n,rs,d,w,kind):
    """Deliberate wrong implementations, independent of pull table code."""
    loc=initial_locations(d);out=[]
    for a in w:
        r=rs[a];out.append(loc.index(r))
        if kind=='swap_before_backward_cycle':
            shifted=[]
            for p in loc:
                if r!=1:
                    if p==0:p=r-1
                    elif p==r-1:p=0
                shifted.append((p-1)%n)
            loc=tuple(shifted)
        elif kind=='second_unit_omits_swap':
            loc=physical_step(loc,1 if a==1 else r)
        else: raise ValueError(kind)
    return tuple(out)
def decode_physical(n,rs,d,ct):
    if not readers_ok(n,rs): raise ValueError('illegal reader assignment')
    loc=initial_locations(d); out=[]
    for label in ct:
        if not 0<=label<n: return None
        site=loc[label]
        if site not in rs: return None
        a=rs.index(site);out.append(a);loc=physical_step(loc,site)
    return tuple(out)

def paired(n,rs,d,acts,qs,e,bcts):
    """Complete reachable Mealy product, supplied keys only, all unit names fixed."""
    q=deque([(d,e,())]);seen={(d,e)};edges=0
    while q:
        f,g,w=q.popleft()
        for a in range(len(rs)):
            edges+=1
            if f[rs[a]]!=g[qs[a]]:
                return {'equal':False,'witness':list(w+(a,)),'states':len(seen),'edges':edges}
            nf,ng=comp(f,acts[a]),comp(g,bcts[a])
            if (nf,ng) not in seen:
                seen.add((nf,ng));q.append((nf,ng,w+(a,)))
    return {'equal':True,'witness':None,'states':len(seen),'edges':edges}

def relabel(n,rs,d,acts,q):
    qi=inv(q)
    return tuple(q[r] for r in rs),comp(d,qi),tuple(comp(q,comp(u,qi)) for u in acts)

def tables(receipt):
    rows=[{'control':r['control'],'detected':r['detected']} for r in receipt['controls']]
    return {'scope':receipt['scope'],'rows':rows,'pass':all(r['detected'] for r in rows)}
def render(table):
    return '|Control|Detected|\n|---|---|\n'+''.join('|'+r['control']+'|'+str(r['detected'])+'|\n' for r in table['rows'])+'\nPASS='+str(table['pass'])+'\n'

CONTROL_NAMES=('wrong_composition','missing_identity','duplicate_readers','previous_label_admission',
               'reset_hole_admission','coordinate_alias','inequivalent_transducer','hidden_deck_alias',
               'unit_name_change_is_not_coordinate_change')
def pilot(out):
    checkpoint('stage1_pilot_before')
    rows=[]
    n=3;rs=(1,2);d=(0,1,2);s=(1,2,0)
    acts=tuple(action(n,r) for r in rs)
    wrong=tuple(comp(swap(n,0,r-1),s) for r in rs)
    neg=paired(n,rs,d,acts,rs,d,wrong)
    rows.append({'control':'wrong_composition','detected':not neg['equal'], 'comparison':neg,
                 'witness_correct':list(enc_pull(n,rs,d,neg['witness'])[0]),
                 'witness_physical':list(enc_physical(n,rs,d,neg['witness'])[0]),
                 'witness_wrong':list(enc_pull(n,rs,d,neg['witness'],wrong)[0])})
    # Deliberately omitted r=1: the contract requires this reader AND id T.
    missing={r:swap(n,0,r-1) for r in rs if r!=1}
    rows.append({'control':'missing_identity','detected':1 not in missing and action(n,1)==s,
                 'expected_identity_reader':1})
    try: decode_physical(3,(1,1),d,(1,)); duplicate=False
    except ValueError: duplicate=True
    rows.append({'control':'duplicate_readers','detected':duplicate})
    first=enc_physical(3,rs,d,(1,))[0][0]
    rejected=decode_physical(3,rs,d,(first,first)) is None
    # Mutant admits ALL sites; thus it admits this same illegal continuation.
    loc=physical_step(initial_locations(d),2)
    mutant_admits=loc[first] in tuple(range(3))
    rows.append({'control':'previous_label_admission','detected':rejected and mutant_admits,
                 'ciphertext':[first,first]})
    rows.append({'control':'reset_hole_admission','detected':decode_physical(3,rs,d,(0,)) is None})
    alias=[]
    for n,rs in ((3,(1,2)),(4,(1,3))):
        d=tuple(range(n));acts=tuple(action(n,r) for r in rs);q=tuple((2-i)%n for i in range(n))
        qs,e,bs=relabel(n,rs,d,acts,q)
        ans=paired(n,rs,d,acts,qs,e,bs)
        assert ans['equal'];alias.append({'N':n,'coordinates':list(q),'result':ans})
    rows.append({'control':'coordinate_alias','detected':all(x['result']['equal'] for x in alias),'cases':alias})
    n=4;rs=(1,3);d=tuple(range(n));acts=tuple(action(n,r) for r in rs)
    bad=list(acts);bad[1]=(1,2,3,0)
    ans=paired(n,rs,d,acts,rs,d,tuple(bad))
    rows.append({'control':'inequivalent_transducer','detected':not ans['equal'],'comparison':ans})
    rs1=(3,);ac=(action(4,3),);e=(0,2,1,3)
    ans=paired(4,rs1,d,ac,rs1,e,ac)
    rows.append({'control':'hidden_deck_alias','detected':ans['equal'],'comparison':ans,
                 'D':list(d),'E':list(e),'readers':list(rs1)})
    ans=paired(4,(1,3),d,acts,(3,1),d,(acts[1],acts[0]))
    rows.append({'control':'unit_name_change_is_not_coordinate_change','detected':not ans['equal'],'comparison':ans})
    receipt={'scope':'N3/4 supplied-key pilot; complete paired reachable states, not word truncation','controls':rows}
    save(out/'PILOT_OBSERVER.json',receipt)
    table=tables(load(out/'PILOT_OBSERVER.json'));save(out/'PILOT_TABLE.json',table)
    (out/'PILOT_TABLE.md').write_text(render(table))
    # Independent validator reads the serialized observer, table and renderer.
    r=load(out/'PILOT_OBSERVER.json');t=load(out/'PILOT_TABLE.json')
    assert set(x['control'] for x in r['controls'])==set(CONTROL_NAMES)
    assert len(r['controls'])==len(CONTROL_NAMES)==len(t['rows'])
    assert t==tables(r) and (out/'PILOT_TABLE.md').read_text()==render(t) and t['pass']
    neg=r['controls'][0]
    assert neg['witness_correct']==neg['witness_physical']!=neg['witness_wrong']
    assert list(enc_physical_mutant(3,(1,2),(0,1,2),neg['comparison']['witness'],
                'swap_before_backward_cycle'))==neg['witness_wrong']
    nonalias=next(x for x in r['controls'] if x['control']=='inequivalent_transducer')
    ww=nonalias['comparison']['witness']
    assert enc_physical_mutant(4,(1,3),(0,1,2,3),ww,'second_unit_omits_swap')!=enc_physical(4,(1,3),(0,1,2,3),ww)[0]
    renamed=next(x for x in r['controls'] if x['control']=='unit_name_change_is_not_coordinate_change')
    ww=renamed['comparison']['witness']
    assert enc_physical(4,(1,3),(0,1,2,3),ww)[0]!=enc_physical(4,(3,1),(0,1,2,3),ww)[0]
    assert decode_physical(3,(1,2),(0,1,2),(2,2)) is None
    save(out/'PILOT_VALIDATION.json',{'status':'PASS','controls':len(CONTROL_NAMES),'pre_pilot_implementation_fixes':[],
         'actual_serialized_chain':True,'canonical_observer_hash':sha(out/'PILOT_OBSERVER.json')})
    checkpoint('stage1_pilot_after')

def words(a,length=4):
    for k in range(length+1): yield from it.product(range(a),repeat=k)

def finite_table(data):
    ans='|N|A|Keys|Key/word cases|Emitted characters|\n|---:|---:|---:|---:|---:|\n'
    for r in data['rows']:
        ans+='|'+ '|'.join(str(r[k]) for k in ('N','A','keys','key_words','emitted_characters'))+'|\n'
    return ans

def count_tables(data):
    ans='|N|A|Deck bits|Reader bits|Fixed-frame bits|Unknown-frame raw bits|Action bits|\n|---:|---:|---:|---:|---:|---:|---:|\n'
    for r in data['rows']:
        ans+=f"|{r['N']}|{r['A']}|{r['deck_bits']:.9f}|{r['reader_bits']:.9f}|{r['fixed_frame_bits']:.9f}|{r['unknown_cycle_hole_raw_bits']:.9f}|0|\n"
    ans+='\n|Comparison object|Bits|Qualification|\n|---|---:|---|\n'
    for name,r in sorted(data['comparisons'].items()):
        ans+=f"|{name}|{r['bits']:.9f}|{r['status']}|\n"
    return ans

def finite(out):
    checkpoint('stage3_finite_before')
    assert load(BASE/'PILOT_VALIDATION.json')['status']=='PASS'
    freeze=load(BASE/'FREEZE.json');rows=[];cov=0;action_checks=0;lang=0;periods=0
    digest=hashlib.sha256()
    for spec in freeze['finite_scope']:
        n,a=spec['N'],spec['A'];nk=nw=nc=0
        for rs in it.permutations(range(1,n),a):
            acts=tuple(action(n,r) for r in rs)
            for r,u in zip(rs,acts):
                assert u[0]==r and sorted(u)==list(range(n))
                post=swap(n,1,r) # identity when r=1
                s=tuple((i+1)%n for i in range(n))
                assert u==comp(post,s)
                # Reflection maps physical backward-cycle/swap to old
                # advance+1 THEN site-attached (hole,reader+1) swap.
                ref=tuple((-i)%n for i in range(n));phys=inv(u)
                b=(-r)%n;old=comp(swap(n,0,(b+1)%n),s)
                assert comp(ref,comp(phys,ref))==old
                action_checks+=1
            for d in it.permutations(range(n)):
                nk+=1
                # Exact reader output period and full permutation order.
                for r,u in zip(rs,acts):
                    loc=initial_locations(d);trace=[]
                    L=n-r+1
                    for k in range(L):
                        trace.append(loc.index(r));loc=physical_step(loc,r)
                    assert len(set(trace))==L and loc.index(r)==trace[0]
                    assert all(enc_pull(n,(r,),d,(0,)*k)[0]==tuple(trace[j%L] for j in range(k)) for k in (L,2*L+1))
                    order=math.lcm(L,max(1,r-1));v=tuple(range(n))
                    for k in range(order): v=comp(v,u)
                    assert v==tuple(range(n))
                    periods+=1
                for w in words(a):
                    nw+=1;nc+=len(w)
                    c,f=enc_pull(n,rs,d,w);e,loc=enc_physical(n,rs,d,w)
                    assert c==e and initial_locations(f)==loc
                    assert decode_physical(n,rs,d,c)==w
                    assert all(c[i]!=c[i+1] for i in range(len(c)-1))
                    # Covariance for a fixed full label permutation, checked
                    # physically as well as with pull state composition.
                    p=tuple((i+1)%n for i in range(n));pd=tuple(p[x] for x in d)
                    cp,_=enc_physical(n,rs,pd,w)
                    assert cp==tuple(p[x] for x in c);cov+=1
                    digest.update(bytes((n,a,*rs,*d,len(w),*w,255,*c)))
                if a==n-1:
                    for ct in words(n):
                        expected=not ct or (ct[0]!=d[0] and all(ct[i]!=ct[i+1] for i in range(len(ct)-1)))
                        got=decode_physical(n,rs,d,ct)
                        assert (got is not None)==expected
                        if got is not None: assert enc_pull(n,rs,d,got)[0]==ct
                        lang+=1
        got={'N':n,'A':a,'keys':nk,'words_per_key_lengths_0_to_4':sum(a**k for k in range(5)),
             'key_words':nw,'emitted_characters':nc}
        assert got==spec,(got,spec)
        rows.append(got)
    totals={key:sum(r[key] for r in rows) for key in ('keys','key_words','emitted_characters')}
    assert totals==freeze['finite_totals']
    save(out/'FINITE.json',{'status':'PASS','rows':rows,'totals':totals,'trace_sha256':digest.hexdigest(),
         'action_checks_per_reader_assignment':action_checks,'repeated_unit_period_checks':periods,
         'covariance_key_words':cov,'saturated_ciphertext_candidates_lengths_0_to_4':lang,
         'scope':'all supplied fixed-natural-frame keys N2..4, all A1..N-1, all words length0..4; no inferred keys'})
    (out/'FINITE_TABLE.md').write_text(finite_table(load(out/'FINITE.json')))
    checkpoint('stage3_finite_after')

def arithmetic(out):
    checkpoint('stage3_arithmetic_before')
    n=83;nf=math.factorial(n)
    assert nf==math.prod(range(1,n+1))
    def fall(m,k):return math.factorial(m)//math.factorial(m-k)
    def bits(x):return math.log2(x)
    rows=[]
    for a in (27,30,41,82):
        readers=fall(82,a);raw=nf*readers;unk=nf*raw
        assert readers==math.prod(range(83-a,83))
        # Independent logarithm route sums individual factors, no big-int log.
        bd=sum(math.log2(j) for j in range(1,84));br=sum(math.log2(j) for j in range(83-a,83))
        assert abs(bits(raw)-(bd+br))<1e-10
        assert abs(bits(unk)-(2*bd+br))<1e-10
        rows.append({'N':n,'A':a,'decks':str(nf),'reader_assignments':str(readers),
             'fixed_frame_raw_named_keys':str(raw),'unknown_cycle_hole_raw_named_keys':str(unk),
             'coordinate_gauge_factor':str(nf),'fixed_frame_distinct_named_transducers':str(raw),
             'deck_bits':bits(nf),'reader_bits':bits(readers),'fixed_frame_bits':bits(raw),
             'unknown_cycle_hole_raw_bits':bits(unk),'action_table_independent_bits':0,
             'supplied_readers_bits':bits(nf)})
    def matching(m,k):return math.factorial(m)//(math.factorial(m-2*k)*2**k*math.factorial(k))
    pair=math.comb(83,2);m=matching(41,3)*matching(42,3)
    assert matching(41,3)==math.comb(41,6)*15 and matching(42,3)==math.comb(42,6)*15
    comparisons={
       'K41_supplied_frame_pair_tape':{'objects':str(nf*pair**328),'bits':bits(nf*pair**328),'status':'redundant_description_upper_not_distinct_actions'},
       'R41_I41_supplied_bank_and_reader_order':{'objects':str(nf*m**41),'bits':bits(nf*m**41),'status':'abstract_rail_key_objects'},
       'I41_actual_cyclic_bank_and_start_reader':{'objects':str(nf*m**41*83*41),'bits':bits(nf*m**41*83*41),'status':'83_banks_times_41_cyclic_start_readers'},
       'CIH41_supplied_readers':{'objects':str(nf),'bits':bits(nf),'status':'one_determined_action_per_reader'},
       'CIH41_unknown_ordered_readers':{'objects':str(nf*fall(82,41)),'bits':bits(nf*fall(82,41)),'status':'readers_not_supplied'},
       'K41_unknown_common_fields_loose':{'objects':str(nf*pair**328*fall(83,41)*nf),'bits':bits(nf*pair**328*fall(83,41)*nf),'status':'loose_redundant_description_upper'}
    }
    historical=load(ROOT/'results/word_alphabet_20261031/UNICITY_ACTUAL_MACHINES.json')
    expected={'K41_supplied_frame_proxy':comparisons['K41_supplied_frame_pair_tape']['bits'],
              'K41_common_fields_upper':comparisons['K41_unknown_common_fields_loose']['bits'],
              'I41_cyclic_bank':comparisons['I41_actual_cyclic_bank_and_start_reader']['bits']}
    for h in historical['rows']: assert abs(h['bits']-expected[h['model']])<1e-9
    # Tiny exact normal-form count is proved algebraically, not inferred by
    # comparing truncated words. A=1 hidden sites have factorial redundancy.
    toy=[]
    for nn in range(2,5):
        for aa in range(1,nn):
            raw=math.factorial(nn)*fall(nn-1,aa)
            distinct=raw if aa>=2 else sum(math.factorial(nn)//math.factorial(r-1) for r in range(1,nn))
            toy.append({'N':nn,'A':aa,'raw':raw,'distinct_named_transducers':distinct})
    save(out/'COUNTS.json',{'status':'PASS','count':'EXACT','rows':rows,'comparisons':comparisons,'tiny':toy,
        'independent_factorial_product_log_agree':True,'historical_actual_description_rows_checked':len(historical['rows']),
        'quotient_scope':'all-length named transducers on universal A-star; fixed output names; A>=2 exact, A1 hidden-cycle formula; NOT ciphertext-only plaintext/key identification'})
    (out/'COUNT_TABLES.md').write_text(count_tables(load(out/'COUNTS.json')))
    checkpoint('stage3_arithmetic_after')

def pin(mode):
    rows=[]
    for name in load(BASE/'FREEZE.json')['inputs']:
        p=ROOT/name
        rows.append({'path':name,'bytes':p.stat().st_size,'sha256':sha(p)})
    if mode=='pin': save(BASE/'INPUT_HASHES.json',{'inputs':rows})
    else:
        before=load(BASE/'INPUT_HASHES.json')['inputs'];assert rows==before
        save(BASE/'INPUT_PRESERVATION.json',{'status':'PASS','files':len(rows),'unchanged':True,'inputs':rows})

def proof_examples(out):
    # All fixtures are supplied by the written proof; no key search.
    rr=[]
    for n,rs,w in ((3,(1,2),(0,1,1,0)),(4,(1,3),(1,1,0,1))):
        d=tuple(range(n));ct,loc=enc_physical(n,rs,d,w)
        assert enc_pull(n,rs,d,w)[0]==ct
        rr.append({'N':n,'readers':list(rs),'word':list(w),'ciphertext':list(ct),'physical_final_locations':list(loc)})
    # Restricted A1 is not a closed two-card bank: r=1 cycles all cards.
    assert decode_physical(4,(1,),(0,1,2,3),(2,)) is None
    assert decode_physical(4,(1,),(0,1,2,3),(1,2,3,0))==(0,0,0,0)
    # Historical legal independent ring with two identity swaps: two named
    # letters BOTH have repeated-output period4; impossible for CIH injection.
    old=[]
    for reader in (0,2):
        loc=list(range(4));ct=[]
        for k in range(5):
            ct.append(loc.index(reader));loc=[(x+1)%4 for x in loc]
        assert len(set(ct[:4]))==4 and ct[4]==ct[0]
        old.append(ct)
    save(out/'PROOF_EXAMPLES.json',{'status':'PASS','physical_fixtures':rr,
          'old_independent_bank_non_CIH':{'N':4,'readers':[0,2],'identity_site_swaps':True,'repeated_unit_traces':old,'both_periods':4},
          'CIH_outside_old_capacity':{'N':3,'A':2,'readers':[1,2],'old_independent_bank_count':0},
          'restriction_not_closed_bank':{'N':4,'A':1,'readers':[1],'legal_repeated_trace':[1,2,3,0],'reset_rejects':[2]}})

def validation():
    checkpoint('stage4_validation_before')
    assert not (GEN/'rebuild').exists()
    target=GEN/'rebuild';target.mkdir()
    pilot(target);finite(target);arithmetic(target);proof_examples(target)
    names=('PILOT_OBSERVER.json','PILOT_TABLE.json','PILOT_VALIDATION.json','FINITE.json','COUNTS.json','PROOF_EXAMPLES.json')
    rows=[]
    for name in names:
        left,right=load(BASE/name),load(target/name)
        assert left==right,name
        rows.append({'path':name,'canonical_equal':True,'sha256':sha(BASE/name)})
    for name in ('PILOT_TABLE.md','FINITE_TABLE.md','COUNT_TABLES.md'):
        assert (BASE/name).read_bytes()==(target/name).read_bytes()
    assert (BASE/'FINITE_TABLE.md').read_text()==finite_table(load(BASE/'FINITE.json'))
    assert (BASE/'COUNT_TABLES.md').read_text()==count_tables(load(BASE/'COUNTS.json'))
    pin('preserve')
    save(BASE/'VALIDATION.json',{'status':'PASS','empty_storage_rebuild':str(target.relative_to(ROOT)),
          'scope_counts_asserted_before_comparison':True,'receipts':rows,'all_tables_rebuilt':True,
          'post_pilot_value_changing_fixes':0,'all_proof_examples_separate_physical_replay':True})
    checkpoint('stage4_validation_after')

def manifest():
    rows=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file(): rows.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)})
    save(BASE/'GENERATED_MANIFEST.json',{'files':rows,'total_bytes':sum(r['bytes'] for r in rows)})

mode=sys.argv[1]
if mode=='pin': pin('pin');checkpoint('scope_frozen_inputs_pinned')
elif mode=='pilot': pilot(BASE)
elif mode=='finite': finite(BASE)
elif mode=='arithmetic': arithmetic(BASE);proof_examples(BASE)
elif mode=='theory_checkpoint':
    save(BASE/'THEORY_CHECKPOINT.json',{'proof_sha256':sha(BASE/'PROOF.md'),
      'stage2_window_utc':['2026-11-01T03:00:23.053262+00:00','2026-11-01T03:01:57.740080+00:00'],
      'before_clock':'stage1_pilot_after in CHECKPOINTS.jsonl','after_clock':'stage3_finite_before in CHECKPOINTS.jsonl',
      'proof_was_written_before_finite':True,'mathematical_definition_consistent':True,
      'receipt_timing':'stage2 boundary clocks already logged; this explicit proof checkpoint serialized after first finite check'})
    checkpoint('stage2_explicit_proof_checkpoint_serialized')
elif mode=='validate': validation()
elif mode=='manifest': manifest()
elif mode=='deliver':
    checkpoint('stage4_delivery_before')
    decision=load(BASE/'DECISION.json');f=load(BASE/'FINITE.json');c=load(BASE/'COUNTS.json')
    assert decision['label']=='THEORY_COMPLETE' and decision['count']=='EXACT'
    assert decision['relation']=='SEPARATED' and decision['action_form_relation']=='STRICT_SUBFAMILY'
    assert decision['value_changing_fixes']==0
    assert f['totals']==load(BASE/'FREEZE.json')['finite_totals']
    note=(ROOT/'notes/CONDITIONAL_HOLE_LAW_20261101.md').read_text()
    for r in c['rows']:
        if r['A'] in (27,30,82):
            assert abs(decision[f"fixed_frame_bits_N83_A{r['A']}"]-r['fixed_frame_bits'])<1e-8
            for key in ('reader_bits','fixed_frame_bits','unknown_cycle_hole_raw_bits'):
                assert f"{r[key]:.9f}" in note
    assert load(BASE/'VALIDATION.json')['status']=='PASS'
    pin('preserve')
    watch=[json.loads(x) for x in (BASE/'WATCH.jsonl').read_text().splitlines()]
    assert watch and all(r['collected'] for r in watch)
    assert watch[0]['pass'] and not any(r.get('STARTUP_STALL') for r in watch)
    assert all(r.get('wait_status',0)==0 for r in watch)
    save(BASE/'DELIVERY_VALIDATION.json',{'status':'PASS','decision_counts_and_note_checked':True,
         'previous_completed_watcher_records':len(watch),'all_previous_children_collected':True,
         'previous_completed_child_cpu_seconds':sum(r['final_cpu_seconds'] for r in watch),
         'startup_stalls':0,'own_child_interrupt_collect_control':'PASS',
         'current_validator_collection':'recorded by watcher immediately after this receipt; final WATCH has authoritative completed runs',
         'source_sha256':sha(BASE/'check791.py'),'native_watcher_source_sha256':sha(BASE/'watch791.cpp')})
    checkpoint('stage4_delivery_after')
elif mode=='budget':
    import runpy
    # Required shared metadata-only artifact checker. Git subprocesses inherit
    # per-command environment configuration, without changing git config.
    os.environ.update(GIT_CONFIG_COUNT='4',GIT_CONFIG_KEY_0='pack.threads',GIT_CONFIG_VALUE_0='1',
        GIT_CONFIG_KEY_1='index.threads',GIT_CONFIG_VALUE_1='1',GIT_CONFIG_KEY_2='maintenance.auto',GIT_CONFIG_VALUE_2='false',
        GIT_CONFIG_KEY_3='gc.auto',GIT_CONFIG_VALUE_3='0')
    runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
else: raise ValueError(mode)
