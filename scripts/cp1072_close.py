"""Independent receipt/count/seal recount and compact lane3 delivery."""
from cp1072_common import *

def verify_pin(p):
    assert sha(p['path'])==p['sha256'],p['path']
    assert Path(p['path']).stat().st_size==p['bytes'],p['path']

def geometry(consumer,c):
    if 'call'in c:
        tokens=list(map(int,Path(c['call']['input']['path']).read_text().split()))
        count=tokens[0];position=1;ct=[]
        for _ in range(count):
            n=tokens[position];ct.append(tokens[position+1:position+1+n]);position+=n+1
        assert position==len(tokens)
    else:ct=read(c['input']['path'])['ciphertext']
    framing(ct);labels=len(set(sum(ct,[])))
    doubles=sum(a==b for row in ct for a,b in zip(row,row[1:]))
    assert labels==83 and c['no_doubles']==(doubles==0)
    return dict(consumer=consumer,kind=c['kind'],labels=labels,doubles=doubles,exact_opening_forks=36)

def interval(path,begin,end):
    z=read(path);cursor=begin;seconds=0;hits=[];hist=collections.Counter()
    for r in z['rows']:
        assert r['begin']==cursor and cursor<r['end']<=min(cursor+2**24,end)
        assert r['seed_count']==r['end']-r['begin']
        assert sum(r['depth_histogram'].values())==r['seed_count']
        cursor=r['end'];seconds+=r['seconds'];hits+=r['hits'];hist.update(r['depth_histogram'])
    assert hits==z['hits']
    assert z['complete']==(cursor==end)
    return dict(begin=begin,end=cursor,entries=cursor-begin,chunks=len(z['rows']),native_seconds=seconds,hits=hits,depth_histogram=dict(hist),complete=cursor==end,remaining=None if cursor==end else[cursor,end])

def historical():
    """Every old negative is retained, not re-run under an unchanged kernel."""
    p=read(R/'PREMISE1072.json');old=ROOT/'results/m69c_989_20261103';fr=read(old/'FREEZE989.json');gates={x['id']:x for x in read(old/'GATE_RESULTS989.json')['rows']};eyes={x['id']:x for x in read(old/'EYE_RESULTS989.json')['rows']};gate_rows=[]
    for q in fr['proposals']:
        g=gates[q['id']];gate_rows.append(dict(consumer=q['id'],status='EXISTING_GATED_UNCHANGED',exact=g['exact_unique'],nulls_empty=g['nulls_empty'],fresh1072gate_credit=0,source=pin(old/'GATE_RESULTS989.json')))
        if q['id']in ['M69-05','M69-09']:continue
        if q['id'] in eyes:
            e=eyes[q['id']];result=dict(status='OLD_EYE_EMPTY_STANDS',domain=q['domain'],entries=e['covered_entries'],legal_keys=len(e['hits']),nulls_emitting=0,source=pin(old/'EYE_RESULTS989.json'))
        elif q['id']=='M69-01':
            src=ROOT/'results/m69run_1059_20261105/EYE1059.json';e=read(src);assert e['complete']and e['completed_range']==q['domain']and not e['legal_keys'];result=dict(status='OLD_EYE_EMPTY_STANDS',domain=q['domain'],entries=q['domain'][1]-q['domain'][0],legal_keys=0,source=pin(src))
        elif q['id']=='M69-02':
            src=ROOT/'results/m69run_1064_20261105/EYE1064_M69-02.json';e=read(src);assert not e['legal_keys'];result=dict(status='OLD_EYE_EMPTY_STANDS',domain=q['domain'],entries=q['domain'][1]-q['domain'][0],legal_keys=0,source=pin(src))
        else:result=dict(status='GATED_NOT_PREVIOUSLY_CENSUSED; AUDIT_ONLY',domain=q['domain'])
        write(R/f'EYE1072_{q["id"]}.json',dict(consumer=q['id'],classification='COPY_FREE',new_eye_calls=0,copy_conditional=False,**result))
    for model,folder,gatefile,eyefile,domain in [
      ('QROW','marathon81_1054_20261105','GATE1054.json','EYE1054.json',82**3*83),
      ('TRIROW','marathon81_1054_20261105','GATE1054.json','EYE1054.json',82**3*83),
      ('RAIL3','marathon82_1061_20261105','GATE1061.json','EYE1061.json',53784),
      ('SD_SWAP','marathon82_1061_20261105','GATE1061.json','EYE1061.json',60507),
      ('FOLD4','special_symbol_1062_20261105','FOLD_GATE1062.json','FOLD_EYE1062.json',20169),
      ('SD_TRIPLE','redteam_invariant_1065_20261105/v3','GATE1065.json','EYE1065.json',2**24)]:
        gp=ROOT/'results'/folder/gatefile;ep=ROOT/'results'/folder/eyefile;g=read(gp);e=read(ep)
        gr=next(r for r in g['models']if r['model']==model)if 'models'in g else g
        er=next(r for r in e['models']if r['model']==model)if 'models'in e else e
        assert er.get('legal_keys',er.get('keys'))==0
        gate_rows.append(dict(consumer=model,status='EXISTING_GATE_PASSED_UNCHANGED',grade=gr if 'models'in g else{k:v for k,v in g.items()if k in ['passed','owner_successes','exact_successes','status','exact','owner_passes','null_emissions']},source=pin(gp),fresh1072gate_credit=0))
        write(R/f'EYE1072_{model}.json',dict(consumer=model,classification='COPY_FREE',status='OLD_FINITE_EMPTY_STANDS',domain_size=domain,legal_keys=0,nulls_emitting=0,new_eye_calls=0,copy_conditional=False,source=pin(ep)))
    write(R/'GATE1072.json',dict(status='PRIOR_GATES_RETAINED_NO_MODEL_CHANGE',rows=gate_rows,new_gate_runs=0,new_gate_credit=0,openings_only_variants=0))
    for row in gate_rows:write(R/f'GATE1072_{row["consumer"]}.json',row)

def main():
    clock('stage4_recount_before')
    proof=read(R/'PREMISE1072.json');calls=[];geometry_rows=[]
    for r in proof['consumers']:
        assert r['classification']=='COPY_FREE'
        for c in r['proof']:
            if 'call'in c:
                x=c['call'];verify_pin(x['input']);verify_pin(x['output']);out=read(x['output']['path']);assert out.get('legal_keys',len(out.get('keys',[])))==1
            else:
                verify_pin(c['input']);verify_pin(c['output']);out=read(c['output']['path']);assert out['seed_count']==1 and len(out['hits'])==1 and sum(out['depth_histogram'].values())==1
            assert c['true_key_kept']and c['exact_reencryption']==1027
            calls.append(dict(consumer=r['consumer'],kind=c['kind'],kept=True))
            geometry_rows.append(geometry(r['consumer'],c))
    assert len(calls)==95
    sd=read(R/'SD_TRIPLE_NODOUBLE_PROOF1072.json');assert sd['status']=='PASS'
    for c in sd['proof']:
        verify_pin(c['call']['input']);verify_pin(c['call']['output'])
        out=read(c['call']['output']['path']);assert out['legal_keys']==1
        assert c['no_doubles']and c['all83labels']and c['exact_reencryption']==1027
        geometry_rows.append(geometry('SD_TRIPLE_extra_nodouble',c))
    write(R/'FUNCTIONAL_GEOMETRY1072.json',dict(rows=geometry_rows,all100_full83labels=True,all100_exact36openingforks=True,extra_SD_TRIPLE=pin(R/'SD_TRIPLE_NODOUBLE_PROOF1072.json')))
    controls=read(R/'CONTROLS1072.json')
    controls.update(additional_zero_double_SD_TRIPLE_proof=pin(R/'SD_TRIPLE_NODOUBLE_PROOF1072.json'),total_functional_true_key_tests=100)
    write(R/'CONTROLS1072.json',controls)
    logs=[json.loads(s)for s in(G/'CALLS1072.jsonl').read_text().splitlines()];assert len(logs)==35
    for c in logs:verify_pin(c['input']);verify_pin(c['output'])
    frozen=read(R/'FREEZE1072.json');verify_pin(frozen['controller'])
    a=interval(G/'suffix05/eye.json',3638165504,2**32);b=interval(G/'eye09/eye.json',0,2**32)
    previous05=interval(ROOT/'results/m69run_1064_20261105/generated/M69-05/eye.json',0,2**32)
    assert previous05['end']==a['begin']and previous05['entries']+a['entries']==a['end']
    for name,d in [('suffix05',a),('eye09',b)]:
        seal=read(G/name/'SEAL.json');assert seal['before_decode']and seal['sha256']==sha(G/name/'eye.json')
        fin=read(G/name/'FINISH.json');assert fin['covered_range']==[d['begin'],d['end']]and fin['resume_range']==d['remaining']
    n=read(R/'NULLS1072_M69-09.json');nullcalls=0
    pushed=read(R/'NULL_PUSH1072.json')
    nullrel=str((R/'NULLS1072_M69-09.json').relative_to(ROOT))
    assert subprocess.check_output(['git','show',pushed['commit']+':'+nullrel])==(R/'NULLS1072_M69-09.json').read_bytes()
    for row in n['rows']:
        verify_pin(row['input']);verify_pin(row['output']);z=read(row['output']['path']);cursor=None
        for rr,requested in zip(z['rows'],row['ranges']):
            assert [rr['begin'],rr['end']]==requested and rr['seed_count']==requested[1]-requested[0]
            assert sum(rr['depth_histogram'].values())==rr['seed_count'];nullcalls+=1
        assert len(z['rows'])==len(row['ranges'])and z['complete']and not z['hits']
        assert all(row['independent_certificate']['checks'].values())
    assert n['emitting']==0 and len(n['rows'])==4 and n['covered_entries']==4*8388608
    assert not a['hits']and not b['hits'],'Stage3 independent key inspection required'
    historical()
    write(R/'NULLS1072.json',dict(M69_05=read(R/'NULLS1072_M69-05.json'),M69_09=dict(nulls=4,emitting=0,entries=n['covered_entries'],native_calls=nullcalls,source=pin(R/'NULLS1072_M69-09.json')),NULL_LOOSE=False,scope='Windowed structural nulls,not whole-domain null censuses; no population emission-rate or significance inference. Observed emission rate0/4for each continuation.'))
    # Only enumerate our owned generated directory for a reproducible bulk manifest.
    manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and 'cache'not in p.parts and 'tmp'not in p.parts]
    write(R/'GENERATED_MANIFEST1072.json',dict(files=manifest,bytes=sum(p['bytes']for p in manifest),regenerate=['scripts/cp1072_stage0.py','scripts/cp1072_audit.py','scripts/cp1072_evidence.py','scripts/cp1072_run.py freeze','scripts/cp1072_run.py suffix','scripts/cp1072_sdproof.py','scripts/cp1072_run.py null9','git add/commit/push null seal','scripts/cp1072_run.py eye9','scripts/cp1072_close.py'],replay='Single-use parent outputs must not be rerun in-place. A future deterministic replay uses a fresh owned destination and records separate authorization; cached bulk is retained locally.'))
    write(R/'RECOUNT1072.json',dict(status='PASS',functional_true_key_calls=100,functional_M69_calls=65,functional_arithmetic_deck_triple_calls=35,functional_reencrypted_characters=100*1027,new_native_calls=100+a['chunks']+b['chunks']+nullcalls,old_null_reruns=0,suffix05=a,previous05=previous05,eye09=b,null09_native_calls=nullcalls,null09_entries=n['covered_entries'],null09_seal_commit=pushed['commit'],all_half_open_intervals_contiguous_nonrepeated=True,all_depth_histograms_sum_to_entries=True,all_output_seals_verified=True,all100functional_output_pins_verified=True,readable_eye_text=False,stage3='NOT_TRIGGERED_NO_LEGAL_EYE_KEY',copy_dependent_in_scope=0,openings_only_variants=0,REQUEST_DRAFT_1072_READY=None,clock_policy='Mac never sleeps per owner; all UTC elapsed charged as awake. No power/event logs read.',preservation='No protected long-job code/input/output accessed; no other clone writes; no1070/1071task paths written; no shared ledger,map,README orAGENTS edits.'))
    note=ROOT/'notes/COPY_PREMISE_20261105.md'
    m69=[r['consumer']for r in proof['consumers']if r['consumer'].startswith('M69')]
    text=f'''# Copy-premise audit and finite puzzle seed continuation, step1072

Started {START.isoformat()} UTC in lane3. One numerical worker; all elapsed time charged as awake. No readable Eye text appeared and no legal Eye key was emitted.

All 19 in-scope consumers are **COPY_FREE**: {', '.join(m69)}, QROW, TRIROW, RAIL3, SD_SWAP, FOLD4 and SD_TRIPLE. Their native APIs receive ciphertext and paid keys/domains, with no detected passage list. Each reads every observed symbol under its exact reset/action law. The code receipts distinguish candidate legality from source qualification and null construction. No old finite EYE_EMPTY verdict becomes conditional on copies. The invariant screen is a different consumer and its 1065 corrections remain intact.

Each consumer passed five true-key controls: one fresh 1,027-character plant with 36 exact opening forks and all 18 actual passage source equalities, the identical plant with its first passage extended at the right by 1, 2 and 3 letters, and that plant with the first passage replaced by noncopied source symbols. The replacement preserves all 36 forks and the other 17 passages. All 95 true keys were kept. Every returned text equals its supplied plant and re-encrypts all 1,027 characters. These are functional proofs, not new recovery gates.

The original SD_TRIPLE functional controls contain doubles, as does its expressly unconditioned original 1065 source law. Five additional SD_TRIPLE controls construct the exact zero-double, all-83-label geometry on the same 18 passage equality graph. All five retain the true key, including each extension and the false passage. No-double source constraints follow exactly by cancelling the deck permutation in the adjacent-output equality. Together the 100 functional calls re-encrypt 102,700 characters. The original unconditioned controls remain preserved.

The detectors' exact 18 zero-based half-open windows are in MAPS1072. Synthetic 989 and 1054 source-copy lists are separately recorded in CODE_EVIDENCE1072. No consumer enforces these as plaintext equalities. Input adapters authenticate lengths, 83 labels and no doubles. The 989 adapter also checks 36 ciphertext forks, and 1054 checks its 49-cell E1/W1 ciphertext mask. Same-reset injectivity derives opening-prefix equality from the ciphertext. Shifted-passage equality is never inferred by the candidate loops. The M69 initial-deal filter uses only the first leading output or first four delayed outputs of body 0 as an exact necessary reader-site test.

The frozen M69-05 helper's unchanged enumerate_once function completed the suffix [{a['begin']},{a['end']}): {a['entries']:,} new seeds in {a['chunks']} chunks, {a['native_seconds']:.3f} native seconds, zero keys. Joined with 1064's [0,3638165504), coverage is [0,{a['end']}) of 2^32. Its four previously pushed empty null windows were authenticated and reused, with zero new null calls and 67,108,864 previously checked null seeds. Output containment and progress reporting are task-local. The frozen engine and enumeration loop are unchanged.

M69-09's four fresh structural Eye-parent nulls use seeds 1072900000 through 1072900003. Each paid the frozen 8,388,608-seed window. All 33,554,432 null seeds completed and 0/4 nulls emitted. Both production and independent certificates pass. Their seal was committed and pushed before the Eye loop. The new Eye census covered [0,{b['end']}): {b['entries']:,} seeds in {b['chunks']} chunks, {b['native_seconds']:.3f} native seconds, zero keys. Its exact untouched resume range is [{b['end']},4294967296). The 160-minute numerical cutoff leaves this EYE_PARTIAL. Null rates describe four selected windows and supply no population estimate.

The existing QROW/TRIROW domains of 45,763,544 each, RAIL3 canonical domain 53,784, SD_SWAP domain 60,507, FOLD4 canonical domain 20,169 and SD_TRIPLE domain 16,777,216 retain their old zero-key, four-empty-null results. M69-01/02 retain complete [1,2147483647) coverage. The six prior 989 integer/menu sweeps retain their recorded complete empty domains. M69-03/04/10 remain gated but uncensused in this task. No OPENINGS_ONLY variant or new gate was needed, and no 1072 ready draft was necessary. Prior recovery gates are retained without regrading.

Report-only frozen contracts: REQUEST_DRAFT_1009, REQUEST_DRAFT_1021, REQUEST_DRAFT_1059_READY and 1066/1067 declare no passage-based key acceptance. Their copy clauses concern synthetic source/null geometry. The 1059 READY draft is the Finnish positional-crib tail. Step 1068 is not admitted and has no Eye census. Step 1069 explicitly requires all 18 supplied copy blocks and is copy-dependent at the contract level. Pushed FREEZE1070 declares no source, window or crib reaches the solver; its copying is in plant/null construction. These contract reports are not executable audits of the out-of-scope jobs. No live 1009 copy, alias or output was touched.

RESERVATIONS1072 records 1,642 committed metadata observations using the corrected 1066 exclusions before listing and explicit used_ids/books discovery. No public book was used or newly reserved. All proof sources are local integer symbols. Missing metadata steps are recorded rather than inferred. Steps 1006/1015/1045/1050 fall under the protected exclusion policy, and this task's reservation was created after the inventory. Initial filename-only discovery was broader than the exact-path rule, and one 1070 common bookkeeping header was read accidentally. Neither read accessed private/protected content or 1070 machine implementation/results. Both corrections are recorded. All later reads use exact paths or the corrected metadata allowlist.

RECOUNT1072 independently verifies all 100 functional output pins, every new census interval and depth count, both parent output seals and all fresh null certificates. It also recounts the historical M69-05 prefix before joining it to the suffix. Stage 3 was not triggered. Bulk and temporary files remain in ignored generated/cp1072; compact receipts are under results/copy_premise_1072_20261105. This task made no edits to shared lane 1 files or other lanes' working trees. No external post, login, game, install, settings, unrelated-process or event-log action occurred.

NEXT: Continue the unchanged M69-09 exact seed census from {b['end']} with the pushed 1072 null seals and one worker.
'''
    note.write_text(text)
    pending=ROOT/'notes/pending/step1072_IDEAS_ROWS.md'
    pending.parent.mkdir(parents=True,exist_ok=True)
    pending.write_text(f'''All 19 finite puzzle consumers passed copy-premise controls, so their old finite empty verdicts stand. M69-05 finished its 2^32 domain with zero keys; M69-09 reached {b['end']:,} seeds with zero keys and 0/4 fresh null emissions; no readable Eye text appeared.

| Idea | Expected observation | Test | Result | Numbers |
|---|---|---|---|---|
|1072 copy-premise-free finite legality audit|A false/overextended passage retains a true key if acceptance is copy-free|Code audit plus actual 18-window graph plants, baseline/1/2/3 extension/replacement|NOTHING: no hidden copy acceptance in 19 consumers|100/100 true keys retained; 102,700 characters re-encrypted; zero old finite verdicts newly conditional|
|1072 M69-05 exact suffix|A complete lawful seed decodes all nine bodies|Frozen helper continuation with authenticated prior null seals|NOTHING: full finite domain empty|{a['entries']:,} new seeds; 4,294,967,296 cumulative; zero keys; prior null 0/4|
|1072 M69-09 exact prefix|A complete lawful seed decodes all nine bodies|Frozen 989 recipe and four fresh sealed/pushed structural null windows|UNCLEAR: exact searched prefix empty, remaining domain unsearched|{b['entries']:,} Eye seeds; zero keys; 33,554,432 null seeds; 0/4 emitting; resume [{b['end']},4294967296)|

Detailed report: [COPY_PREMISE_20261105.md](../COPY_PREMISE_20261105.md). NEXT: resume unchanged M69-09 from {b['end']} using pushed 1072 null seals and one worker.
''')
    clock('stage4_checkpoint',functional_calls=100,new_native_calls=100+a['chunks']+b['chunks']+nullcalls,coverage05=a['end'],coverage09=b['end'])
if __name__=='__main__':main()
