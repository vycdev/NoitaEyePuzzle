"""Finite controls and pilot, with checkpoints between all stages."""
import run910 as R
from run910 import D,G,ROOT,BASE,C1,OLD,C,math,json,random,collections,itertools,statistics,subprocess
import counter910 as M

def variants(): return [(c,[c]) for c in M.IDS]+[('ALL',M.IDS)]
def derive():
    R.clock('stage1_before'); assert R.read(D/'POSITIVE.json')['passed']
    start=R.datetime.datetime.now(R.datetime.timezone.utc)
    # This is an empty-projection SAT precheck, not a planted numerical cohort.
    assert M.isomorphic([1,2,1],[4,3,4])
    assert not M.isomorphic([1,2,1],[4,3,2])
    assert M.guarded_chart([0,1,0,2],[0,1,2,0])
    ws=M.windows(); sites=M.map_sites(); plan=R.read(R.PLANROOT/'REAL_0.json')
    quotient=UF()
    for i,j,s,e,u,v in M.windows():
        for t in range(e-s): quotient.union((i,s+t),(j,u+t))
    classes={quotient.find(x) for x in sites}
    assert len(sites)==363 and len(classes)==111
    positions=dict(indexing='zero based c1, ends exclusive',windows=ws,map_positions=sites,
                   map_positions_n=len(sites),position_classes=len(classes),
                   REAL_classes_on_map_positions=len({plan['ids'][OLD.OFF[b]+t] for b,t in sites}),
                   U6_LOCAL={machine:[[i,j,s+(3 if machine=='I_ARC' else 2),e,u+(3 if machine=='I_ARC' else 2),v] for i,j,s,e,u,v in ws] for machine in ['I_ARC','K_N1']},
                   U3_CUT={f'{machine}__{A}':[[b,t] for b,t in sites if (111-2*A if machine=='I_ARC' else 56)+t<83] for machine in ['I_ARC','K_N1'] for A in [27,30]})
    R.write(D/'POSITIONS.json',positions)
    cells={}
    for machine in ['I_ARC','K_N1']:
        for A in [27,30]:
            B=83*math.comb(83-A,A)//(83-A); total=math.factorial(83)*B
            cells[f'{machine}__{A}']=dict(label_bank_total=str(total),label_bank_bits=math.log2(total),
                full_map_valid_input_ceiling_bits=math.log2(total),
                U6_LOCAL_positive_case_ceiling_bits=0,U2_applicable_premise_ceiling_bits=0,
                U3_CUT_positive_case_ceiling_bits=math.log2(69/59) if machine=='I_ARC' and A==30 else 0,
                finite_ceiling_condition='at least one complete machine witness; arbitrary nulls may have zero survivors',
                useful_sub20_whole_map_ceiling_proved=False)
    R.write(D/'CEILING.json',dict(cells=cells,whole_map_scope='valid-input universal nominal label-bank ceiling; not a claim that it is attained',
        conditional_refinement='For each valid packet, log2(baseline_C1/A) upper-bounds any further label-bank loss; saved per pilot cell.',
        unknowns=['shared legal action rows','prefix plaintext/FIFO histories','K region partition and guard/spare branches','reset-linked hidden decks'],
        stage1_label='COUNTER_BUILT',full_U6_holonomy_counted=False,full_U3_support_flow_counted=False,
        U2='no proved common-state checkpoint at any map position; common right updates do not merge distinct decks'))
    R.write(D/'STAGE1.json',dict(label='COUNTER_BUILT',constraints=M.IDS,new_constraints=0,
        exact_projection='U6_LOCAL: one empty key tuple, exact Boolean chart-existence factor',
        interval_projection='U3_CUT: integer completion bound conditional on exact905+C1 count',
        positions_read_after_t24=True,whole_map_ceiling_low=False))
    assert (R.datetime.datetime.now(R.datetime.timezone.utc)-start).total_seconds()<3600
    R.clock('stage1_complete',label='COUNTER_BUILT',windows=len(ws),map_positions=len(sites),classes=len(classes))

def oracle():
    out=G/'oracle910.dylib'
    if not out.exists(): subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(D/'oracle910.cpp'),'-o',str(out)],check=True)
    lib=C.CDLL(str(out)); lib.toy910.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]
    lib.chart910.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_int];lib.chart910.restype=C.c_uint64
    return lib
def literal_count(lib,N,A,req,H,late):
    out=(C.c_uint64*3)(); p=(C.c_int*len(req))(*(v[0] for v in req)); n=(C.c_int*len(req))(*(v[1] for v in req)); ts=(C.c_uint64*N)(*late)
    lib.toy910(N,A,len(req),p,n,H,ts,out); return tuple(out)
def toy_controls(lib):
    rows=[]; chart_rows=[]; rng=random.Random(R.seed('toys',1))
    for N,A in [(7,2),(9,3)]:
        # Nontrivial primitive cut cases explicitly cover all N! labels/banks/origins.
        for req,H,late in [([(1,0),(2,0)],2,[0,0,1<<2]+[0]*(N-3)),
                           ([(1,0),(0,16)],1,[0,0,(1<<2)|(1<<3),1<<4]+[0]*(N-4))]:
            C0,actual,visited=literal_count(lib,N,A,req,H,late)
            signed=C1.signed_count(N,A,tuple(sorted(req))); assert signed==C0
            selected=[dict(bad_site_ceiling=N-H-min(t for t in range(N) if mask>>t&1)) for mask in late[len(req):] if mask]
            lo,hi=M.bound(C0,N,len(req),selected); assert lo<=actual<=hi
            assert visited==math.factorial(N)*(N*math.comb(N-A,A)//(N-A))*A
            rows.append(dict(kind='cut_primitive',N=N,A=A,req=req,H=H,late=late,base=C0,exact=actual,lower=lo,upper=hi,visited=visited))
        for machine in ['I_ARC','K_N1']:
            key=OLD.toy_key(N,A,machine,rng)
            # All toy rows have the committed +1 frame; use their exact support H.
            pt=[[rng.randrange(A) for _ in range(23)] for _ in range(2)]
            pt[1][9:19]=pt[0][6:16]
            S=OLD.toy_encrypt(pt,key); ws=[(0,1,6,16,9,19)]
            assert M.chart_check(S,machine,ws)[0]
            a=S[0][8:16]; b=S[1][11:19]
            ca=(C.c_int*len(a))(*a); cb=(C.c_int*len(b))(*b)
            charts=int(lib.chart910(N,ca,cb,len(a),int(machine=='K_N1')))
            exact=charts>0
            got=M.guarded_chart(a,b) if machine=='K_N1' else M.isomorphic(a[1:],b[1:])
            assert exact==got
            # Full baseline+C1 interface on this planted passage packet.
            reqmap=C1.signed_requirements(S,machine); faces=sorted(reqmap); req=[reqmap[c] for c in faces]
            H=max([p+1 for U in key['actions'] for p in range(N) if U[p]!=(p+1)%N] or [0])
            sel=M.selection(S,machine,A,N,H,ws,faces)
            remaining=[c for c in range(N) if c not in faces]
            order=faces+remaining; late=[0]*N
            for v in sel['selected']:
                for body,t in v['hits']: late[order.index(v['face'])]|=1<<t
            C0,actual,visited=literal_count(lib,N,A,req,H,late)
            assert C1.signed_count(N,A,tuple(sorted(req)))==C0
            lo,hi=M.bound(C0,N,len(faces),sel['selected']); assert lo<=actual<=hi
            rows.append(dict(kind='planted_nonzero_passage',N=N,A=A,machine=machine,spans=ws,H=H,base=C0,exact=actual,lower=lo,upper=hi,visited=visited,
                             chart_factor=True,all_origins=True,all_label_permutations=True,all_banks=True))
            chart_rows.append(dict(N=N,A=A,machine=machine,permutations=math.factorial(N),satisfying_charts=charts))
        # Disjoint, inconsistent pattern checks as well as positive plants.
        for a,b in [([0,1,0,2],[0,1,2,0]),([0,1,0,1,0],[0,1,2,1,2])]:
            for guarded in [0,1]:
                ca=(C.c_int*len(a))(*a);cb=(C.c_int*len(b))(*b)
                charts=int(lib.chart910(N,ca,cb,len(a),guarded))
                got=M.guarded_chart(a,b) if guarded else M.isomorphic(a[1:],b[1:])
                assert got==(charts>0)
                chart_rows.append(dict(N=N,guarded=guarded,a=a,b=b,permutations=math.factorial(N),satisfying_charts=charts))
    return rows,chart_rows
def fail(ok): return 'PASS' if ok else 'FAILED_CONTROL'
def construction_faults(lib):
    faults={}
    good=M.isomorphic([0,1,0],[0,1,2]); mutant=True
    faults['U6_LOCAL']=[dict(fault='drop_chart_injectivity',expected=good,mutant=mutant,final=fail(good==mutant))]
    a=[0,1,0,1,0];b=[0,1,0,1,2]
    good=M.guarded_chart(a,b); mutant=M.isomorphic(a[1:],b[1:])
    faults['U6_LOCAL'].append(dict(fault='remove_K_guard_disjunction',expected=good,mutant=mutant,final=fail(good==mutant)))
    req=[(1,0),(2,0)];late=[0,0,1<<2,0,0,0,0]
    C0,actual,_=literal_count(lib,7,2,req,2,late); assert actual<C0
    faults['U3_CUT']=[dict(fault='omit_cut_membership',base=C0,exact=actual,mutant_lower=C0,final=fail(C0<=actual)),
                     dict(fault='invalid_integer_lower_bound',exact=actual,mutant_lower=actual+1,final=fail(actual+1<=actual))]
    assert all(x['final']=='FAILED_CONTROL' for xs in faults.values() for x in xs)
    return faults
def controls():
    R.clock('stage2_before'); assert R.read(D/'STAGE1.json')['label']=='COUNTER_BUILT'; R.setup()
    lib=oracle(); toys,charts=toy_controls(lib); faults=construction_faults(lib)
    R.clock('stage2_toys_complete',toy_cases=len(toys),chart_cases=len(charts))
    cells={}
    with (G/'controls.jsonl').open('w') as f:
        for machine in ['I_ARC','K_N1']:
            for A in [27,30]:
                ret=collections.Counter()
                for i in range(64):
                    q=R.packet('controls',machine,A,i); q['rows']={}
                    for c,which in variants():
                        row=M.count(q['S'],machine,A,which); row['true_retained']=M.true_retained(q,which)
                        assert row['true_retained'] and not row['zero'],(machine,A,i,c)
                        ret[c]+=1; q['rows'][c]=row
                    R.dump(f,q)
                cell=f'{machine}__{A}';cells[cell]=dict(n=64,retained=dict(ret))
                R.clock('stage2_cell_complete',cell=cell,true_keys=64)
    R.write(D/'CONTROLS.json',dict(passed=True,full_size=cells,toys=toys,chart_permutation_oracles=charts,faults=faults,
        construction_repairs=['One fault-harness motif replaced because its post-predecessor tail had no repeated face; it could not distinguish injectivity from a renaming. Fresh toy plants use round1 and all full-size controls use new round1 seeds. No production predicate changed.'],fresh_round=1))
    R.clock('stage2_complete',passed=True)

class UF:
    def __init__(self): self.p={}
    def find(self,x):
        self.p.setdefault(x,x)
        if self.p[x]!=x:self.p[x]=self.find(self.p[x])
        return self.p[x]
    def union(self,a,b): self.p[self.find(a)]=self.find(b)
def null_packet(i,kind):
    """Paired templates; literal REAL quotient vs fresh overlap-conditioned charts."""
    plan=R.read(R.PLANROOT/'REAL_0.json'); ids=plan['ids']; n=len(plan['groups'])
    rng=random.Random(R.seed('null_template',i)); edges=set(tuple(sorted(e)) for e in plan['neq'])
    for off,l in zip(OLD.OFF,BASE.L):
        edges.update(tuple(sorted((ids[off+t],ids[off+t+1]))) for t in range(l-1))
    adj=[set() for _ in range(n)]
    for a,b in edges: assert a!=b; adj[a].add(b);adj[b].add(a)
    order=list(range(n));rng.shuffle(order); colors={}
    for a in order:
        ban={colors[b] for b in adj[a] if b in colors}; avail=[c for c in range(83) if c not in ban]
        colors[a]=rng.choice(avail)
    flat=[colors[c] for c in ids]; template=[flat[o:o+l] for o,l in zip(OLD.OFF,BASE.L)]
    if kind=='literal': S=template
    else:
        # Each side of each merged window gets its own independent partial chart.
        # Only overlapping physical positions force equality of chart variables.
        uf=UF(); at=collections.defaultdict(list); charts=[]
        for j,(bi,bj,s,e,u,v) in enumerate(M.windows()):
            for side,(b,lo,hi) in enumerate([(bi,s,e),(bj,u,v)]):
                chart=2*j+side; variables=set()
                for t in range(lo,hi):
                    node=(chart,template[b][t]);variables.add(node);uf.find(node);at[b,t].append(node)
                charts.append(variables)
        for nodes in at.values():
            for node in nodes[1:]: uf.union(nodes[0],node)
        # Unmapped sites only share required opening equalities; extra REAL ties
        # are deliberately absent from this renamed null.
        for b,l in enumerate(BASE.L):
            for t in range(l):
                if (b,t) not in at: at[b,t]=[('free',OLD.OFF[b]+t)];uf.find(at[b,t][0])
        for bi,bj,f in BASE.TREE:
            for t in range(f): uf.union(at[bi,t][0],at[bj,t][0])
        neq=[]
        for variables in charts: neq.extend(itertools.combinations(variables,2))
        for b,l in enumerate(BASE.L): neq.extend((at[b,t][0],at[b,t+1][0]) for t in range(l-1))
        neq.extend((at[bi,f][0],at[bj,f][0]) for bi,bj,f in BASE.TREE)
        graph=collections.defaultdict(set)
        for a,b in neq:
            a,b=uf.find(a),uf.find(b);assert a!=b
            graph[a].add(b);graph[b].add(a)
        nodes={uf.find(v[0]) for v in at.values()}; order=sorted(nodes,key=repr)
        rng=random.Random(R.seed('null_charts',i));rng.shuffle(order); output={}
        # Pair both nulls exactly outside the map. In particular every baseline
        # prefix is identical, so zero-rate differences cannot be early noise.
        mapped=set(M.map_sites())
        for (b,t),vs in at.items():
            if (b,t) not in mapped:
                a=uf.find(vs[0]); value=template[b][t]
                assert a not in output or output[a]==value
                output[a]=value
        # Largest-degree first with seeded tie order. Every graph has at most
        # 34-vertex chart cliques; the availability assertion makes the finite
        # construction explicit, without rejection on a counter result.
        order.sort(key=lambda a:-len(graph[a]))
        for a in order:
            if a in output: continue
            ban={output[b] for b in graph[a] if b in output};avail=[c for c in range(83) if c not in ban];assert avail
            output[a]=rng.choice(avail)
        S=[[output[uf.find(at[b,t][0])] for t in range(l)] for b,l in enumerate(BASE.L)]
        for bi,bj,s,e,u,v in M.windows():
            assert M.isomorphic(template[bi][s:e],S[bi][s:e])
            assert M.isomorphic(template[bj][u:v],S[bj][u:v])
    assert BASE.structural(S,83,'EYE',BASE.L) is None
    for bi,bj,s,e,u,v in M.windows(): assert M.isomorphic(S[bi][s:e],S[bj][u:v])
    return S
def pilot():
    R.clock('stage3_before');assert R.read(D/'CONTROLS.json')['passed'];R.setup()
    rows={}; nulls={};conditional={}
    with (G/'pilot.jsonl').open('w') as f:
        for machine in ['I_ARC','K_N1']:
            for A in [27,30]:
                cell=f'{machine}__{A}';caps=[]
                for i in range(32):
                    q=R.packet('pilot',machine,A,i);q['rows']={}
                    for c,which in variants():
                        row=M.count(q['S'],machine,A,which);row['true_retained']=M.true_retained(q,which)
                        assert row['true_retained'] and not row['zero'];q['rows'][c]=row
                        rows.setdefault((cell,c),[]).append(row)
                    caps.append(math.log2(int(q['rows']['ALL']['baseline_C1'])//A));R.dump(f,q)
                conditional[cell]=dict(min=min(caps),max=max(caps),median=statistics.median(caps))
                R.clock('stage3_plant_cell_complete',cell=cell,n=32)
        for i in range(64):
            for kind in ['renamed','literal']:
                S=null_packet(i,kind);q=dict(kind='null',null_kind=kind,i=i,S=S,rows={})
                for machine in ['I_ARC','K_N1']:
                    for A in [27,30]:
                        cell=f'{machine}__{A}';q['rows'][cell]={}
                        for c,which in variants():
                            row=M.count(S,machine,A,which);q['rows'][cell][c]=row
                            nulls.setdefault((kind,cell,c),[]).append(row)
                R.dump(f,q)
            if i%16==15:R.clock('stage3_null_checkpoint',paired_sets_complete=i+1)
    cells=sorted({cell for cell,c in rows}); plant={cell:{c:M.summary(rows[cell,c]) for c,_ in variants()} for cell in cells}
    ns={kind:{cell:{c:M.summary(nulls[kind,cell,c]) for c,_ in variants()} for cell in cells} for kind in ['renamed','literal']}
    continuing=[c for c in M.IDS if not all(plant[cell][c]['median_increment_bits'][1]<=1 for cell in cells)]
    stops={c:'STOP_UPPER_MEDIAN_AT_MOST_1_BOTH_MACHINES' for c in M.IDS if c not in continuing}
    labels={cell:M.decide(rows[cell,'ALL'],32) for cell in cells}
    R.write(D/'PILOT.json',dict(plants=plant,nulls=ns,continuing_constraints=continuing,stops=stops,labels=labels,
        true_keys={cell:32 for cell in cells},whole_map_conditional_ceiling_bits=conditional,
        power=dict(status='NOT_APPLICABLE_ALL_CONSTRAINTS_STOP' if not continuing else 'UNPOWERED',planned_n=256,
                   reason='Universal proved upper increment below1; no continuing constraint can reach20. No main authorized.')))
    R.write(D/'NULLS.json',dict(pilot=ns,main='NOT_RUN_ALL_CONSTRAINTS_STOP',paired=True,n_each=64,
        template='Sequential proper83-coloring of537-class REAL quotient, paired by i.',
        renamed='Fresh partial permutation per side of each of12 merged windows, conditioned by physical overlap equality, per-chart injection and no doubles against the fixed outside template. Positions outside the map (including opening/forks and their extra REAL ties) are identical to the literal partner. No cross-copy equality inside the map is imposed except physical overlaps; partial-chart injections can force additional equalities. Sequential coloring is not uniform over admissible permutations or packets. Internal patterns are those of the paired synthetic REAL template (95 REAL classes on111 map-only classes), not an additional Eye read.',
        literal='Same REAL template without chart renaming; literal copies and all REAL extra ties retained; report-only.',
        no_language_selection=True,no_counter_rejection_sampling=True))
    assert not continuing,'UNPOWERED: a continuing constraint needs a new finite separation proof before main'
    R.write(D/'MAIN.json',dict(status='NOT_RUN_RULE_STOP',reason='Every counted constraint has pilot certified upper median<=1 in every cell.',
        machine_labels={m:'MAP_NOTHING' for m in ['I_ARC','K_N1']},step_label='MAP_NOTHING',basis='32-case pilot plus universal constraint ceilings; no256-case main claimed'))
    R.write(D/'EYE_STATUS.json',dict(status='NOT_RUN_NOT_MAP_PAYS',raw_Eye_reads=0,raw_Eye_hashes=0,decoded_characters=0))
    R.clock('stage3_complete',labels=labels,continuing=continuing)
