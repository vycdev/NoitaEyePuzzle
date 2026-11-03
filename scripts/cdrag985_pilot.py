"""Frozen development census: exact words and exhaustive per-word escape."""
from cdrag985_run import *
ORDER=[('H2',27),('H2',30),('H3',27),('H3',30),('B3',27),('B3',30),('L1',30),('T1',27),('T1',30),('L1',27),('B2',27),('B2',30)]
def freeze():
    assert read(R/'CONTROLS.json')['status']=='PASS'
    clock('stage1_pilot_freeze_before')
    write(R/'PILOT_FREEZE985.json',dict(
        before_pilot_data=True,cells=ORDER,vocabulary=32000,escape=True,call_cap_seconds=60,frontier_cap=65536,node_cap=200000000,max_witnesses=16,
        source='Original24 development plants, two per cell, intentionally reused; no owner-gate credit.',
        calls_per_cell=['1x plant0','1x plant1','0x plant0','0x plant1','wrong1x plant0 entry0 from original972 944-selector','structural null0 1x plant0','structural null0 0x plant0'],
        shapes_from='980 CELL_TABLE980 S_star and PILOT_FREEZE980 shapes',
        controls='One preselected wrong opening and one preselected structural null per cell, with the null tested on both rungs. Controls must be exhaustive with0keys to qualify; caps are unknown.',
        exact_selection='First emitted complete physical witness; dictionary order by source frequency, trie children by first dictionary occurrence; escape space first then ascending letters; lazy digits smallest radix then index, ascending value; most constrained body by exact next-letter count, body-index ties. No pruning by frequency or language.',
        labels=dict(DRAG_0X='3/4 exact selected full decodes at0x and all controls exhaustive0keys',DRAG_1X='Otherwise3/4 exact selected full decodes at1x and all controls exhaustive0keys',DRAG_EXPLODES='Both original plants on at least one rung reach the frontier cap within word expansion; every observed increasing word transition on that rung has a generated frontier lower bound >2 times its parent count. Partial waves are explicitly censored, not a measured full count.',DRAG_OOV='Truth is outside both dictionary and frozen escape',DRAG_SLOW='Capped otherwise, including Phase A before word levels'),
        four_case_resolution='972 supplies two plants per cell, not four. If at least one of the two original plants has an exact selected full decode on either rung, generate two supplementary985 development plants from the same pinned972 public books/source law under a separately logged seed985200000+10000*rule_index+100*A+rep. Otherwise even two further successes could not attain3/4 and the4-case passing rule is unreachable, so skip supplementation. A 2/2 observation alone never passes.',
        passing_prices='Only passing cells:100 wrong openings per cell, same60s cap and selected frozen menu order, within remaining Stage1 budget; incomplete pricing prevents Eye freeze.',
        stage1_clock='At most6000s from stage1_build_before and stop by8100s total elapsed; reserve full60s cap+10s before each call.',
        no_eye_access=True,
        files={str(p.relative_to(ROOT)):sha(p) for p in sorted((ROOT/'scripts').glob('cdrag985_*')) if p.is_file()},
        binary_sha256=sha(G/'drag985'),vocab_sha256=sha(R/'VOCAB.json')))
    (R/'ENGINE_SPEC985.md').write_text('''# Exact word dragging, step985

The physical reader paths, swaps and action periods are unchanged972 definitions.
H2 uses six residues modulo12; H3 uses3,3,3,4,4,4; B3 modulo13;
L1 modulo16; T1/B2 use the full alphabet. Every residue has a legal key.
Initial83-label naming is a free injection, completed to a legal permutation.
All bodies reset to a common physical deck. Equal whole ciphertext prefixes
force equal plaintext by979's induction; shifted repeats are never tied.

Phase A checks every supplied opening first, lazily binding only the action
digits demanded by backwards reader paths. It stores all admitted seeds or
stops at the frozen cap. A capped seed census is never passed to Phase B.
Phase B advances one complete word (through its following space), or a word
fragment at S*, per wave. The next body minimizes the exact count of legal
next letters, with index ties. A frequency-ordered trie shares dictionary
letter work. Legality checks extend the existing partial key, naming and body
text in memory; no new full engine invocation occurs inside an expansion.

Every word has a single residual wide escape branch. Its concrete completions
are generated lazily: any nonspace string of total length at most136, followed
by space, or clipped at S*. The bound is the largest body length, so it excludes
no possible complete body text. Empty strings admit leading/repeated spaces.
Dictionary-covered paths are skipped only in the escape, avoiding duplicate
word paths; dictionary and escape together contain every possible text up to
S*. Artificial source seams and mid-word openings are therefore reachable.
No truth flag, frequency score, language score or beam removes legal states.
Truth flags only annotate emitted growth receipts and never affect the search.

The65536-state frontier cap STOPS the whole call; it never truncates a beam
and continues. The60s and200million-operation caps are likewise UNKNOWN.
Partial wave counts are lower bounds, and unobserved truth ranks are censored.
One wide escape can have many concrete word completions; both counts are saved.
At S*, exact legal letter continuation recovers whole bodies in this same core.
Unused action digits and naming entries receive legal completions; reduced
controls enumerate every nominal completion, production represents unseen
naming permutations by one witness. Up to16 full witnesses are emitted, and
selection is the first, before answer grading. Every key must re-encrypt all
messages under the independent physical specification before any recovery claim.

Controls compare complete reduced key/naming/text sets against both unchanged972
and independent976, then check supplied full text/key paths and three faults.
This is a synthetic development pilot, not a blind owner recovery gate.
''')
    clock('stage1_pilot_freeze_checkpoint')

def run():
    f=read(R/'PILOT_FREEZE985.json'); assert f['binary_sha256']==sha(G/'drag985')
    before=[json.loads(s) for s in (R/'CLOCK.jsonl').read_text().splitlines() if json.loads(s)['stage']=='stage1_build_before'][0]
    stage_start=datetime.datetime.fromisoformat(before['utc'])
    clock('stage1_pilot_before')
    specs=read(ROOT/'results/marathon68_980_20261103/PILOT_FREEZE980.json')['shapes']
    cells=read(ROOT/'results/marathon68_980_20261103/CELL_TABLE980.json')['cells']
    menus=read(OG/'MENU.json')['alphabets'];phys=physical_api()
    done={x['name'] for x in map(json.loads,(R/'CALLS.jsonl').read_text().splitlines())}
    rows=read(R/'PILOT985.json')['rows'] if (R/'PILOT985.json').exists() else []
    skips=[]
    for rule,A in ORDER:
        cell=next(x for x in cells if x['rule']==rule and x['A']==A);shape=specs[cell['S_star']]
        for kind,pi in [('truth1x',0),('truth1x',1),('truth0x',0),('truth0x',1),('wrong1x',0),('null1x',0),('null0x',0)]:
            name=f'pilot_{rule}_A{A}_{pi}_{kind}'
            if name in done:continue
            now=datetime.datetime.now(datetime.timezone.utc)
            if (now-stage_start).total_seconds()+70>6000 or (now-START).total_seconds()+70>8100:
                skips.append(dict(name=name,reason='full60s+10s cap does not fit Stage1 limit'));continue
            clock('stage1_call_before',name=name)
            p,a=plant(f'{rule}_A{A}_{pi}');ct=p['ciphertext'];pt=a['source']['plaintext']
            crib=[x[:n] for x,n in zip(pt,OPEN)] if kind.endswith('1x') else [[] for _ in pt]
            if kind=='wrong1x':
                old=read(OLD/f'PILOT_{rule}_A{A}.json')['plants'][pi]['wrong'][0]['menu_entry']
                entry=next(x for x in menus[str(A)] if x['id']==old)
                crib=[[] if x is None else [ALPH[A].index(c) for c in x] for x in entry['prefixes']]
            if kind.startswith('null'):ct=read(OG/f'inputs/{rule}_A{A}_{pi}_null0.json')['ciphertext']
            w=[x%(12 if rule=='H2' else (3 if j<3 else 4) if rule=='H3' else 13 if rule=='B3' else 16 if rule=='L1' else A) for j,x in enumerate(a['word'])]
            truth=dict(plaintext=pt,word=w,q=a['q'])
            r,h=call(name,ct,crib,A,rule,shape=shape,cap=f['call_cap_seconds'],frontier=f['frontier_cap'],maxhits=f['max_witnesses'],truth=truth)
            correct=[]
            for hit in h:
                assert sorted(hit['q'])==list(range(83)) and all(0<=x<A for x in hit['word'])
                assert phys['encrypt'](hit['plaintext'],hit['word'],hit['q'],rule,A)==ct,'FAILED_CONTROL_REENCRYPT'
                correct.append(sum(x==y for a,b in zip(hit['plaintext'],pt) for x,y in zip(a,b)))
            r.update(kind=kind,plant=pi,cell=f'{rule}/A{A}',S_star=cell['S_star'],selected_correct=correct[0] if correct else None,all_correct=correct,all_reencrypt=True,exact_selected=bool(correct and correct[0]==1027))
            rows.append(r);write(R/'PILOT985.json',dict(rows=rows,skips=skips))
            clock('stage1_call_checkpoint',name=name,status=r['native']['status'],full_decodes=len(h),selected_correct=r['selected_correct'],levels=r['native'].get('levels'),peak=r['native'].get('peak'))
        clock('stage1_cell_checkpoint',rule=rule,A=A)
    write(R/'PILOT985.json',dict(rows=rows,skips=skips));clock('stage1_pilot_checkpoint',calls=len(rows),skips=len(skips))
if __name__=='__main__':globals()[sys.argv[1]]()
