"""Independent replay, compact tables and reporting for the synthetic run."""
from collections import Counter
import csv
import importlib.util
import json
import math
from pathlib import Path
import struct
import subprocess
import sys

sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('decomposition',Path(__file__).with_name('progressive_decomposition_20261027.py'))
d=importlib.util.module_from_spec(spec);spec.loader.exec_module(d)
ROOT,OUT,GEN=d.ROOT,d.OUT,d.GEN
NEXT='Develop a disturbance-aware coordinate likelihood on fresh near-class plants with the read bank supplied.'

def table(path):
    b=Path(path).read_bytes();return struct.unpack('<'+'f'*(len(b)//4),b)

def logp(texts,lm,a,cap=False):
    score=0
    for body in texts:
        h=[a-1]*3
        for b in body:
            if b<0:v=-4.5
            else:
                v=lm[((h[0]*a+h[1])*a+h[2])*a+b]
                if cap:v=max(-5,v)
            score+=v;h=h[1:]+[a-1 if b<0 else b]
    return score

def audit():
    d.functions();d.clock('Before independent solver/input audit')
    inputs=0;characters=0
    for group,offset in [('development',0),('pure',1000),('near',2000),('null',3000),('natural',4000)]:
        rng=d.random.Random(d.SEED+offset)
        for r in d.read(OUT/f'INPUTS_{group}.json')['rows']:
            lang=r['language'];c=d.corpus(lang);a=len(c['alphabet']);q=d.read(GEN/'inputs'/f'{r["id"]}.json')
            if group=='null':expected=d.null(rng)
            else:
                pt=d.source_packet(c['text'],c['alphabet'],c['tree'],rng)['plaintext'] if group=='natural' else d.source(c,rng)
                k=d.single83(rng,a)
                if group in ['pure','development','natural']:k['transpositions']=[[-1,-1] for _ in range(a)]
                expected=d.physical(k,pt);phi,lam=d.coordinates(k)
                assert d.read(GEN/'truth'/f'{r["id"]}.json')==dict(plaintext=pt,key=k,phi=phi,lambda_=lam)
            assert expected==q['ciphertext'] and list(map(len,expected))==d.LENGTHS
            assert d.pairs(expected)==d.PREFIX
            assert all(all(x!=y for x,y in zip(b,b[1:])) for b in expected)
            inputs+=1;characters+=sum(d.LENGTHS)
    score_checks=0;max_error=0;coordinate_outputs=0
    for group in ['pure','near','null','natural']:
        for r in d.read(OUT/f'INPUTS_{group}.json')['rows']:
            stem=r['id'];q=d.read(GEN/'inputs'/f'{stem}.json');ct=q['ciphertext'];a=q['a']
            for tag in ['A','exact','maxsat']:
                path=GEN/'outputs'/f'{stem}.{tag}.json'
                if not path.exists():continue
                v=d.read(path)
                if 'phi' not in v:continue
                phi,bank=v['phi'],v['bank']
                assert sorted(phi)==list(range(83)) and phi[0]==0 and sum(bank)==a
                assert all(not(bank[z] and bank[(z+1)%83]) for z in range(83))
                if tag=='exact':assert all(bank[(phi[c]+t)%83] for body in ct for t,c in enumerate(body))
                if tag=='A':
                    h=[0.]*83
                    for body in ct:
                        for t,c in enumerate(body):h[(phi[c]+t)%83]+=1+4*math.exp(-t/25) if group in ['near','null'] else 1
                    value=sum(h[z]*bank[z]+.001*h[z]*h[z] for z in range(83));err=abs(value-v['score']);max_error=max(max_error,err)
                    assert err<1e-6 and max(abs(x-y) for x,y in zip(h,v['histogram']))<1e-6
                if tag=='maxsat' and 'weighted_misses' in v:
                    misses=sum(round(1000*(1+4*math.exp(-t/25)))*(1-bank[(phi[c]+t)%83]) for body in ct for t,c in enumerate(body))
                    assert misses<=v['weighted_misses']+.01 and misses>=v['bound']-.01
                coordinate_outputs+=1
            for tag in ['B','B_channel','B_maxsat']:
                path=GEN/'outputs'/f'{stem}.{tag}.json'
                if not path.exists():continue
                v=d.read(path);seal=d.read(OUT/'seals'/f'{stem}.{tag}.json');cmd=seal['command'];lm=table(cmd[4]);coords=list(map(int,Path(cmd[5]).read_text().split()));phi,bank=coords[:83],coords[83:]
                mapping=v['mapping'];assert sorted(x for x in mapping if x>=0)==list(range(a))
                assert [int(x>=0) for x in mapping]==bank
                raw=[[mapping[(phi[c]+t)%83] for t,c in enumerate(body)] for body in ct]
                assert raw==v['raw'] and sum(c<0 for body in raw for c in body)==v['missing']
                value=logp(raw,lm,a,bool(int(cmd[-1])));err=abs(value-v['score']);max_error=max(max_error,err);assert err<1e-6
                projected=[]
                for body in raw:
                    out=[];h=[a-1]*3
                    for b in body:
                        base=((h[0]*a+h[1])*a+h[2])*a
                        if b<0:b=max(range(a),key=lambda z:lm[base+z])
                        out.append(b);h=h[1:]+[b]
                    projected.append(out)
                assert projected==v['projected'];err=abs(logp(projected,lm,a)-v['projected_logp']);max_error=max(max_error,err);assert err<1e-6
                score_checks+=2
    preservation=[]
    for p in d.read(OUT/'SCOPE.json')['historical_pins']:
        assert d.pin(ROOT/p['path'])==p;preservation.append(p['path'])
    freeze_checks=0
    for path in sorted(OUT.glob('PROTOCOL*.json')):
        v=d.read(path)
        for p in v.get('pins',[]):assert d.pin(ROOT/p['path'])==p;freeze_checks+=1
        for row in v.get('rows',[]):
            for key in ['table','corpus']:
                if key in row:assert d.pin(ROOT/row[key]['path'])==row[key];freeze_checks+=1
        if 'exact_function_sha256' in v:
            import ast,hashlib
            text=(ROOT/'scripts/progressive_decomposition_20261027.py').read_text()
            node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name=='exact')
            assert hashlib.sha256(ast.get_source_segment(text,node).encode()).hexdigest()==v['exact_function_sha256'];freeze_checks+=1
    seals=0
    for path in sorted((OUT/'seals').glob('*.json')):
        p=d.read(path)['output'];assert d.pin(ROOT/p['path'])==p;seals+=1
    physical_checks=0
    for group in ['pure','natural']:
        for r in d.read(OUT/f'INPUTS_{group}.json')['rows']:
            stem=r['id'];q=d.read(GEN/'inputs'/f'{stem}.json');cp=d.read(GEN/'outputs'/f'{stem}.exact.json');v=d.read(GEN/'outputs'/f'{stem}.B.json');phi=cp['phi'];inv=[phi.index(z) for z in range(83)]
            k=dict(S=[inv[(phi[c]+82)%83] for c in range(83)],read=[inv[v['mapping'].index(b)] for b in range(q['a'])],transpositions=[[-1,-1] for _ in range(q['a'])])
            assert d.legal(k) and d.physical(k,v['raw'])==q['ciphertext'];physical_checks+=1
    for tag in ['repair','repair_maxsat']:
        for r in d.read(OUT/'INPUTS_near.json')['rows']:
            stem=r['id'];q=d.read(GEN/'inputs'/f'{stem}.json');v=d.read(GEN/'outputs'/f'{stem}.{tag}.json');phi=v['phi'];inv=[phi.index(z) for z in range(83)]
            k=dict(S=[inv[(phi[c]+82)%83] for c in range(83)],read=[inv[v['lambda'].index(b)] for b in range(q['a'])],transpositions=[sorted([inv[x],inv[y]]) if x>=0 else [-1,-1] for x,y in v['transpositions']])
            assert d.legal(k);encoded=d.physical(k,v['plaintext'])
            assert sum(x!=y for p,c in zip(encoded,q['ciphertext']) for x,y in zip(p,c))==v['missing'];physical_checks+=1
    clocks=[json.loads(s) for s in (OUT/'CLOCK.jsonl').read_text().splitlines()]
    assert all(0<=x.get('active_seconds',0)<14400 for x in clocks)
    d.put(OUT/'AUDIT.json',dict(status='PASS',regenerated_packets=inputs,regenerated_characters=characters,
        coordinate_outputs=coordinate_outputs,language_score_checks=score_checks,max_score_error=max_error,physical_checks=physical_checks,
        historical_files_unchanged=preservation,frozen_pin_checks=freeze_checks,sealed_outputs_unchanged=seals,clock_rows=len(clocks),clock=d.clock('Independent audit checkpoint')))
    print(dict(inputs=inputs,characters=characters,coordinate_outputs=coordinate_outputs,score_checks=score_checks,max_error=max_error))

def aggregate(rows,key):
    counts={}
    for row in rows:
        for name,(right,total) in row[key]['counts'].items():
            z=counts.setdefault(name,[0,0]);z[0]+=right;z[1]+=total
    return dict(exact=sum(row[key]['exact'] for row in rows),cases=len(rows),counts=counts,
                accuracy={k:r/n if n else None for k,(r,n) in counts.items()})

def summary():
    d.clock('Before compact summary and distributions');result={}
    for group in ['pure','natural','near']:
        for tag in ['B','B_channel','B_maxsat']:
            path=OUT/f'PLAINTEXT_{group}_{tag}.json'
            if not path.exists():continue
            rows=d.read(path)['rows']
            result[f'{group}_{tag}']={lang:{key:aggregate([r for r in rows if lang=='pooled' or r['language']==lang],key) for key in ['raw','projected']} for lang in ['en','fi','pooled']}
    repairs=d.read(OUT/'REPAIR_RESULTS.json')['rows']
    result['repair']={lang:aggregate([r for r in repairs if lang=='pooled' or r['language']==lang],'accuracy') for lang in ['en','fi','pooled']}
    result['repair']['valid_physical_outputs']=sum(r['reencryption'] for r in repairs)
    repairs2=d.read(OUT/'REPAIR_RESULTS_repair_maxsat.json')['rows']
    result['repair_maxsat']={lang:aggregate([r for r in repairs2 if lang=='pooled' or r['language']==lang],'accuracy') for lang in ['en','fi','pooled']}
    result['repair_maxsat']['valid_physical_outputs']=sum(r['reencryption'] for r in repairs2)
    oracles=d.read(OUT/'NEAR_ORACLE_DIAGNOSIS.json')['rows']
    result['oracle_progressive']=aggregate(oracles,'true_phi_lambda_progressive')
    result['oracle_selected_phi']=aggregate(oracles,'selected_phi_true_lambda')
    distributions=[]
    for group in ['pure','natural','near','null']:
        for r in d.read(OUT/f'INPUTS_{group}.json')['rows']:
            stem=r['id'];q=d.read(GEN/'inputs'/f'{stem}.json')
            for tag in ['A','exact','maxsat']:
                path=GEN/'outputs'/f'{stem}.{tag}.json'
                if not path.exists():continue
                v=d.read(path)
                if 'phi' not in v:continue
                row=dict(group=group,id=stem,language=r['language'],method=tag,**d.stats(q['ciphertext'],v['phi'],v['bank']))
                num=den=0
                for body in q['ciphertext']:
                    for t,c in enumerate(body):
                        w=1+4*math.exp(-t/25);num+=w*v['bank'][(v['phi'][c]+t)%83];den+=w
                row['early_weighted_coverage']=num/den
                distributions.append(row)
    lmrows=[]
    for group in ['near','null']:
        for tag in ['B','B_channel','B_maxsat']:
            path=OUT/f'PLAINTEXT_{group}_{tag}.json'
            if not path.exists():continue
            for r in d.read(path)['rows']:
                stem=r['id'];q=d.read(GEN/'inputs'/f'{stem}.json');v=d.read(GEN/'outputs'/f'{stem}.{tag}.json');a=q['a']
                original=table(ROOT/f'results/lag83_and_progressive_form_20261027/generated/native/lm_{r["language"]}.f32')
                lmrows.append(dict(group=group,id=stem,language=r['language'],method=tag,missing=r['missing'],
                    raw_objective_per_character=r['score']/sum(d.LENGTHS),training_table_projected_cross_entropy=r['projected_cross_entropy'],
                    original_table_projected_cross_entropy=-logp(v['projected'],original,a)/sum(d.LENGTHS)))
    for name,rows in [('CONCENTRATION_DISTRIBUTIONS',distributions),('LANGUAGE_DISTRIBUTIONS',lmrows)]:
        with (OUT/f'{name}.csv').open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result['distributions']={}
    for lang in ['en','fi']:
        cell={}
        for method in ['A','maxsat']:
            cell[method]={g:{k:[min(r[k] for r in distributions if r['group']==g and r['language']==lang and r['method']==method),
                                  max(r[k] for r in distributions if r['group']==g and r['language']==lang and r['method']==method)] for k in ['coverage','early_weighted_coverage','entropy','ic']} for g in ['near','null']}
        for method in ['B','B_channel','B_maxsat']:
            cell[method]={g:{k:[min(r[k] for r in lmrows if r['group']==g and r['language']==lang and r['method']==method),
                                  max(r[k] for r in lmrows if r['group']==g and r['language']==lang and r['method']==method)] for k in ['original_table_projected_cross_entropy','raw_objective_per_character']} for g in ['near','null']}
        result['distributions'][lang]=cell
    result['clock']=d.clock('Compact summary checkpoint');d.put(OUT/'SUMMARY.json',result)
    print(json.dumps({k:v for k,v in result.items() if k!='distributions'}))

def manifest():
    d.clock('Before generated artifact manifest')
    files=[d.pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
    d.put(OUT/'GENERATED_MANIFEST.json',dict(files=files,count=len(files),bytes=sum(x['bytes'] for x in files),
        policy='Ignored task-owned generated directory only; bulk inputs/new truth/binaries/tables/checkpoints retained locally, hashes and regeneration source committed.',clock=d.clock('Manifest checkpoint')))

def report():
    s=d.read(OUT/'SUMMARY.json');au=d.read(OUT/'AUDIT.json');cp=d.clock('Research complete; documentation/checks/commit/push within same cap')
    pct=lambda x:f'{100*x:.2f}%'
    pure=s['pure_B']['pooled']['projected'];near=s['near_B_maxsat']['pooled']['projected'];channel=s['near_B_channel']['pooled']['projected'];repair=s['repair_maxsat']['pooled']
    pc=d.read(OUT/'COORDINATES_pure_exact.json')['rows'];pa=d.read(OUT/'COORDINATES_pure_A.json')['rows'];nc=d.read(OUT/'COORDINATES_near_maxsat.json')['rows']
    pr=d.read(OUT/'PLAINTEXT_pure_B.json')['rows'];nr=d.read(OUT/'PLAINTEXT_near_B_maxsat.json')['rows'];rr=d.read(OUT/'REPAIR_RESULTS_repair_maxsat.json')['rows']
    lines=[
      '# Progressive decomposition — October 27, 2026','',
      f'**Coordinate recovery works in the pure model, but the noisy near-class pipeline is not ready for an Eye recovery gate.** '
      f'Concentration tempering recovers 3/8 exact pure phi maps; the exact clean constraint model recovers 7/8, with every position in the true read bank. '
      f'The main edited-source pure cohort reaches {pct(pure["accuracy"]["overall"])} character accuracy and 0/8 exact plaintexts. '
      f'Eight separate unedited natural controls reach 5/8 exact phi maps and 5/8 exact plaintexts. '
      f'The fixed near-class coordinate/naming pipeline reaches {pct(near["accuracy"]["overall"])} projected accuracy, 0/8 exact. '
      f'Global repeated-action repair reaches {pct(repair["accuracy"]["overall"])} overall, with best individual 530/1,027 = 51.61%, '
      f'{repair["exact"]}/8 exact texts and {s["repair_maxsat"]["valid_physical_outputs"]}/8 valid physical decodes. '
      'No Eye input is read, hashed or fitted, no gate is passed or drafted, and no new cipher SIGNAL or Tier2 promotion occurs.','',
      '## Scope, clock and freezing','',
      f'Owner/orchestrator Tier1 direction; conservative UTC start **2026-10-27 15:59:00 UTC**, hard cap **14,400 measured awake seconds**, including closeout. '
      f'Research ends **{cp["utc"]}**, at **{cp["active_seconds"]:.3f} awake seconds**. '
      f'Wall-minus-awake is **{cp["wall_minus_awake_seconds"]:.6f} seconds** at that checkpoint. '
      'Every stage/checkpoint samples QueryUnbiasedInterruptTime; no power/event logs or cause audit is used. '
      'Four own native processes run per batch; two CP cases run concurrently with two solver threads each. Independent batches sometimes overlap. '
      'Budgets are awake elapsed under shared load, not CPU time. Nominal 60/240-second limits retain their small measured stopping overheads in receipts. Native wake requests reset on exit.','',
      'The closeout audit catches concurrent Windows journal writes: one short fragment and two absent seal-clock rows. '
      'The original journal bytes are preserved with a hash; two seal timestamps are restored, while two native start entries remain explicitly unrecoverable. '
      'No timestamp is invented. Cap accounting always used the intact first sample plus the unbiased clock, and every native duration/seal remains intact. '
      'Remaining appends use an OS file lock; a two-process/eight-threads-each test passes40concurrent appends. No solver output is repeated or regraded. '
      '[Clock correction](../results/progressive_decomposition_20261027/CLOCK_WRITE_REPAIR.json), [lock test](../results/progressive_decomposition_20261027/CLOCK_LOCK_TEST.json).','',
      'All writes, temporary files, caches, binaries and new synthetic truth remain repository-local. No installation/download, game/saves/login, '
      'private fixture/historical answer, contact/external research post, unrelated-process intervention, persistent settings change or power/event-log access occurs. '
      'One agent, no subagents. Requested commit/push is authorized closeout. Historical source/receipt pins and the owner exact-plaintext gate are unchanged. '
      '[Scope](../results/progressive_decomposition_20261027/SCOPE.json), [clock](../results/progressive_decomposition_20261027/CLOCK.jsonl), '
      '[reproduction and exact input paths](../results/progressive_decomposition_20261027/REPRODUCE.md).','',
      'The pure, near and null settings/input rules are frozen before their respective fresh draws. Each named pass seals all eight outputs before its accuracy evaluation. '
      '**Ordering disclosure:** exact pure coordinates are revealed after all exact outputs but before the already frozen tempering companion runs, contrary to the companion order stated in its protocol. '
      'There is no subsequent native-source/settings tuning or regrading of that pass. Later naming/channel/repair variants use already revealed plants and are explicitly exploratory. '
      'Solvers receive only explicit ciphertext/table/estimated-coordinate paths; evaluator and solver share one OS user, so no security isolation or fully blinded recovery-gate claim is made.','',
      '## 1. Pure progressive coordinates and separate letter names','',
      'For a clean body, `v_t = (phi(c_t)+t) mod83 = x(p_t)`, with t=0 at each body reset and c0 excluded. '
      'Phi is a bijection of the 83 labels; phi(0)=0 fixes rotation. The bank has exactly 27 English or 30 Finnish sites, with no adjacent occupied sites on the ring. '
      'The concentration search uses coverage plus `.001 sum h²`, with no language score. For pure plants all event weights are one. '
      'Sixteen replicas use temperatures `.3*100^(i/15)`, phi transpositions and legal bank moves, for 60 awake seconds/case.','',
      'The exact alternative uses 83×83 Boolean phi choices, one per label and coordinate, and Boolean bank sites. Every distinct observed `(label,t mod83)` choice implies an occupied shifted site; bank cardinality and nonadjacency are exact. '
      'No frequencies, letter names, plaintext, corpus positions or key hints enter this model. Equal labels at equal reset times duplicate one such constraint; they are not an extra independent equation. '
      'All eight cases solve in 0.351–0.637 seconds, far below the 120-second cap. Six selected phi maps are proved unique by excluding the entire selected assignment; two admit alternatives. '
      'The planted concentration score exceeds all five nonexact annealer outputs by4.012–9.914, confirming a bounded-search gap there '
      '([score comparison](../results/progressive_decomposition_20261027/PURE_CONCENTRATION_DIAGNOSIS.json)). '
      'Thus there is enough information and a practical exact method in this clean cohort; annealer incompleteness and finite ambiguity are separated.','',
      '| Pure case | Tempered correct phi sites /83, after rotation | Exact-model correct phi sites /83 | Positions in true X | Exact solve seconds | Correct plaintext /1,027 |',
      '| --- | ---: | ---: | ---: | ---: | ---: |']
    for a,b,r in zip(pa,pc,pr):lines.append(f'| {r["id"]} | {a["correct_coordinates"]} | {b["correct_coordinates"]} | {pct(b["position_in_true_X"])} | {b["awake_seconds"]:.3f} | {r["raw"]["counts"]["overall"][0]} |')
    lines += ['',
      'The main cohort uses the historical all-template `.12` character-edit source from the same two public development books. '
      'B is a separate ordinary bijective simple-substitution search on the recovered sites, with the frozen fourgram table, no crib, and 60 seconds/case. '
      'It returns 0/4 English and 0/4 Finnish exact texts. Seven selected maps on the correct phi score higher than the planted names; errors concentrate on rare letter names under the edited source. '
      'The remaining case uses an alternative phi that swaps two labels and has a lower score than the true text. All eight selected clean keys independently re-encrypt, including their wrong named plaintexts. '
      'More annealing alone cannot make the seven planted mappings outrank those already found under this language objective. '
      '[Pure freeze](../results/progressive_decomposition_20261027/PROTOCOL_pure.json), [uniqueness](../results/progressive_decomposition_20261027/PURE_UNIQUENESS.json), '
      '[diagnosis](../results/progressive_decomposition_20261027/PURE_FAILURE_DIAGNOSIS.json).','',
      'Only after isolating these failures does the near-class stage begin. An additional, separately frozen eight-case **unedited natural-window** control checks the source effect: '
      'English 3/4 and Finnish 2/4 exact plaintexts, 98.73% overall accuracy. The same five cases have exact phi; the other three have 78 or 81 correct coordinates and alternate coordinate solutions. '
      'This supports the clean decomposition while leaving coordinate ambiguities to resolve. These controls do not replace the main cohort or pass the near-class owner gate. '
      '[Natural-source protocol](../results/progressive_decomposition_20261027/PROTOCOL_natural.json), [natural results](../results/progressive_decomposition_20261027/PLAINTEXT_natural_B.json).','',
      '## 2. Near-class plants and decay','',
      'Eight new plants use the legal half-active one-swap law, one 83-cycle and the same nine reset-body lengths/opening tree. '
      'Concentration-only A weights events by `1+4 exp(-t/25)`. Its legal fitted banks cover 71.67–80.33% of positions, with 9–52 correct phi sites after rotation. '
      'The robust CP model then minimizes weighted missed-bank events, seeded only by A, with 240 seconds/case. All eight return FEASIBLE relaxed coverage fits, without optimality proof; none is an exact phi or a full near-class key. '
      'They improve coverage to 74.49–82.86%, with 9–55 correct coordinates. Crucially, every A fit has a **higher concentration objective than the planted phi/bank**. '
      'This is an objective-alignment problem as well as search: maximizing this concentration score cannot identify the planted coordinates on these eight noisy cases. '
      'It does not prove that an equivalent physical key or exact plaintext is unrecoverable.','',
      '| Near case | CP correct phi /83 | Positions in true X | B after CP: correct projected /1,027 | Before divergence /151 | After divergence /876 | Final repair correct /1,027 | Final physical mismatches |',
      '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for c,n,r in zip(nc,nr,rr):
        z=n['projected']['counts'];lines.append(f'| {n["id"]} | {c["correct_coordinates"]} | {pct(c["position_in_true_X"])} | {z["overall"][0]} | {z["before_divergence"][0]} | {z["after_divergence"][0]} | {r["accuracy"]["counts"]["overall"][0]} | {r["missing"]} |')
    lines += ['',
      f'Baseline A→B gives {pct(s["near_B"]["pooled"]["projected"]["accuracy"]["overall"])} projected accuracy. '
      f'The fixed CP→B pipeline gives raw {pct(s["near_B_maxsat"]["pooled"]["raw"]["accuracy"]["overall"])} / projected {pct(near["accuracy"]["overall"])}; '
      f'English {pct(s["near_B_maxsat"]["en"]["projected"]["accuracy"]["overall"])} and Finnish {pct(s["near_B_maxsat"]["fi"]["projected"]["accuracy"]["overall"])}. '
      f'It reaches {pct(near["accuracy"]["before_divergence"])} before and {pct(near["accuracy"]["after_divergence"])} after the declared opening cuts, and {pct(near["accuracy"]["first40_after"])} in the first40 after them. '
      'Cuts are 24/24/24/5/9/5/20/20/20, totaling 151 positions, rather than an inferred semantic boundary. Missing sites count wrong in raw accuracy. '
      'Projection fills missing sites greedily with the LM and is not physical decryption.','',
      '| Reset time, zero-based | CP→B projected accuracy | Final physical-repair accuracy | True phi and true named reads, progressive approximation only |',
      '| --- | ---: | ---: | ---: |']
    for k in ['reset_0_20','reset_20_40','reset_40_60','reset_60_80','reset_80_100','reset_100_136']:
        lines.append(f'| {k.removeprefix("reset_").replace("_","–")} | {pct(near["accuracy"][k])} | {pct(repair["accuracy"][k])} | {pct(s["oracle_progressive"]["accuracy"][k])} |')
    lines += ['',
      f'The evaluator-only true-coordinate/true-letter progressive oracle reaches just {pct(s["oracle_progressive"]["accuracy"]["overall"])} overall: disturbed outputs can land inside X with the wrong letter. '
      'Read-bank coverage is neither clean-card probability nor character accuracy. '
      f'A later noisy-context fourgram diagnostic reaches {pct(channel["accuracy"]["overall"])} overall, with best individual 483/1,027 (47.03%, English index2). '
      'Its fourgram joint distribution is convolved with 50% independent uniform replacement on all four axes. The improvements are uneven; no exact text appears. '
      'There is no per-case oracle combination or fresh-validation credit for the later diagnostic. '
      '[Near protocol](../results/progressive_decomposition_20261027/PROTOCOL_near.json), [oracle/objective comparison](../results/progressive_decomposition_20261027/NEAR_ORACLE_DIAGNOSIS.json), '
      '[noisy-context protocol](../results/progressive_decomposition_20261027/PROTOCOL_channel.json).','',
      '## 3. Repair every repeated action globally','',
      'The new physical decoder updates a deck and its inverse in the progressive frame. Every proposed letter transposition is applied at every occurrence across all nine bodies. '
      'The search also permits phi, read-site and letter-name repairs. Valid reads fix the next letter; an invalid read uses the conditional LM mode, adds an eight-nat mismatch penalty and is counted as a physical mismatch. '
      'Sixteen tempered chains score complete global replays, rather than relying on the earlier incomplete single-occurrence explanation. This remains a heuristic with no completeness claim.','',
      f'All eight full supplied-key controls pass 8,216 characters exactly. An initial 240-second/case repair pass from A/B gives {pct(s["repair"]["pooled"]["accuracy"]["overall"])} accuracy and 0/8 exact/valid decodes. '
      f'After CP→B finishes, a separately frozen 240-second/case pass from that stronger initialization gives {pct(repair["accuracy"]["overall"])} and {repair["exact"]}/8 exact, '
      f'{s["repair_maxsat"]["valid_physical_outputs"]}/8 physically valid. Neither pass is regraded. '
      'Two 120-second true-phi/named-read **initialization** diagnostics also fail to recover exact text; those components remain mutable, so these are not fixed supplied-components rungs. '
      'For every returned repair key, an independent ordinary physical encryption verifies that its mismatch count equals the native missing count. '
      '[Repair protocol](../results/progressive_decomposition_20261027/PROTOCOL_repair.json), [stronger initialization](../results/progressive_decomposition_20261027/PROTOCOL_repair_maxsat.json), '
      '[final repair results](../results/progressive_decomposition_20261027/REPAIR_RESULTS_repair_maxsat.json).','',
      '## 4. Matched nulls and decision limits','',
      'Eight independent random no-double packets retain the same lengths and all36 pairwise opening lengths; four use each alphabet. '
      'They receive the same A, robust CP, B and noisy-context B budgets/settings as the plants. They do not preserve planted unigram/bigram frequencies. '
      'All eight are INFEASIBLE under the separate exact **no-swap** model; this is clean-model calibration, not exclusion of a model with swaps. '
      'Per-case coverage, early-weighted coverage, entropy, IC and original-table language scores are in '
      '[concentration CSV](../results/progressive_decomposition_20261027/CONCENTRATION_DISTRIBUTIONS.csv) and '
      '[language CSV](../results/progressive_decomposition_20261027/LANGUAGE_DISTRIBUTIONS.csv).','',
      '| Alphabet and coordinate method | Plant coverage range | Null coverage range | Plant early-weighted range | Null early-weighted range |',
      '| --- | ---: | ---: | ---: | ---: |']
    for lang in ['en','fi']:
        for method in ['A','maxsat']:
            c=s['distributions'][lang][method];fmt=lambda v:'–'.join(pct(x) for x in v)
            lines.append(f'| {lang.upper()} / {method} | {fmt(c["near"]["coverage"])} | {fmt(c["null"]["coverage"])} | {fmt(c["near"]["early_weighted_coverage"])} | {fmt(c["null"]["early_weighted_coverage"])} |')
    lines += ['',
      'For the fixed60-second A method, an **exploratory cutoff of coverage ≥0.71** accepts all8plants and none of8nulls in this sample. '
      'It is selected after seeing these controls, needs fresh validation and applies only to this score/budget/source prior. It is not an Eye decision or an established false-positive rate. '
      'For the separate240-second CP method, coverage≥0.73 likewise separates this sample (plants74.49–82.86%,nulls66.31–71.18%); this is also posthoc and must not reuse the60-second cutoff. '
      'The n-gram comparison is weaker: greedy null projections often score better than plant outputs, especially in English. Generated missing characters receive language-model credit despite having no physical justification. '
      'Thus no projected n-gram threshold can currently certify valid readable plaintext.','',
      '| Alphabet / naming method | Plant original-fourgram projected cross entropy | Null original-fourgram projected cross entropy |',
      '| --- | ---: | ---: |']
    for lang in ['en','fi']:
        for method in ['B','B_maxsat','B_channel']:
            c=s['distributions'][lang][method];fmt=lambda v:'–'.join(f'{x:.4f}' for x in v)
            lines.append(f'| {lang.upper()} / {method} | {fmt(c["near"]["original_table_projected_cross_entropy"])} | {fmt(c["null"]["original_table_projected_cross_entropy"])} |')
    lines += ['',
      '## 5. Gate decision, checks and preservation','',
      f'The requested high-accuracy prerequisite is not reached: coordinate/naming reaches14.17%, final repair {pct(repair["accuracy"]["overall"])}, and the best individual case is51.61%, '
      'and both repair passes have zero exact texts. **No frozen exact-plaintext gate protocol is drafted, and no Eye run is feasible or authorized by these results.** '
      'The standing owner rule remains exact planted plaintext in at least3/4fresh cases within frozen settings, plus nonreadable matched nulls. Equivalent keys count. '
      'Pure-source successes, approximate text, supplied-key witnesses and relaxed coverage fits earn zero near-class gate credit. The single83 model and other cipher/source families remain open; this is no family exclusion.','',
      f'The independent audit passes: **{au["regenerated_packets"]} regenerated input packets / {au["regenerated_characters"]:,} characters**, '
      f'**{au["coordinate_outputs"]} coordinate outputs**, **{au["language_score_checks"]} full language-score checks**, **{au["physical_checks"]} physical output checks**; '
      f'maximum score error **{au["max_score_error"]:.3g}**. Historical pins remain byte-identical. '
      '[Audit](../results/progressive_decomposition_20261027/AUDIT.json), [summary](../results/progressive_decomposition_20261027/SUMMARY.json), '
      '[generated-artifact manifest](../results/progressive_decomposition_20261027/GENERATED_MANIFEST.json). '
      'The research-map build/tests, syntax/link checks and staged artifact budget are recorded in CHECKS.json. Tier1 findings stay in IDEAS; no Tier2 node is added. '
      'The retired suppression-counter task remains retired.','',f'**NEXT:** {NEXT} New owner/orchestrator direction is required; it is not started here.','']
    (ROOT/'notes/PROGRESSIVE_DECOMPOSITION_20261027.md').write_text('\n'.join(lines),encoding='utf8',newline='\n')
    d.put(OUT/'REPORT_CLOCK.json',cp)

def docs():
    s=d.read(OUT/'SUMMARY.json');cp=d.read(OUT/'REPORT_CLOCK.json');repair=s['repair_maxsat']['pooled'];pct=lambda x:f'{100*x:.2f}%'
    for name in ['AGENTS.md','README.md','notes/IDEAS.md']:
        p=GEN/'source_versions'/Path(name).name;p.parent.mkdir(exist_ok=True)
        with p.open('xb') as f:f.write((ROOT/name).read_bytes())
    report='notes/PROGRESSIVE_DECOMPOSITION_20261027.md'
    daily=(
      'On October 27, we separated the cycle coordinates from the names of letters on fresh simulated messages.\n'
      'The exact clean model recovered seven of eight coordinate maps, but random source edits left rare letter names unresolved; unedited controls recovered five of eight complete texts.\n'
      'With changing swaps, coordinate and letter fitting reached 14.2 percent character accuracy, falling from about 20 percent near reset to about 10 percent after one hundred characters.\n'
      'Neither repair pass recovered a complete message, and random controls sometimes scored better as language despite lower concentration.\n'
      'No Eye input was read or fitted, and the next proposed task models disturbed-card likelihood with the read bank supplied on fresh simulations.\n\n')
    block=(
      '## Progressive decomposition — October 27\n\n'
      'Owner/orchestrator Tier1; conservative start **15:59:00 UTC**, four-hour measured awake cap including closeout. '
      f'[Report](PROGRESSIVE_DECOMPOSITION_20261027.md), [summary](../results/progressive_decomposition_20261027/SUMMARY.json), [reproduction](../results/progressive_decomposition_20261027/REPRODUCE.md). '
      'One agent, no subagents; fresh synthetic data only. No Eye read/hash/fit, gate credit, new cipher SIGNAL or Tier2 promotion. Historical sources/receipts and exact-plaintext owner gate preserved.\n\n'
      '| Tier1 hypothesis | Expected observation / test | Verdict / numerical line |\n'
      '| --- | --- | --- |\n'
      '| Concentration separates clean coordinates from letter naming. |8fresh pure plants,4EN4FI;16replica coverage tempering60s and exact phi/bank constraints120s. | **CALIBRATION:**tempering3/8exact phi, exact model7/8 in.351–.637s; all1,027positions/case in trueX. Six selected phi unique, two admit alternatives. |\n'
      '| Ordinary substitution naming reaches exact edited-source plaintext. |Independent60s4gram naming, no crib; compare planted and selected scores and physical reencryption. | **NOTHING for exact recovery:**0/8exact,8,052/8,216=98.00%; seven correct-coordinate outputs beat true letter naming under LM, eighth has alternate phi. All8selected clean keys reencrypt. |\n'
      '| Pure failure is entirely search failure. |Separately frozen8unedited natural-window controls with same geometry/books. | **NOTHING for sole-search diagnosis:**5/8exact phi and5/8exact texts (EN3/4,FI2/4),98.73%characters; three remaining coordinate ambiguities. Source edits/naming objective and coordinate ambiguity distinguished. |\n'
      '| Robust concentration identifies noisy single83cycle coordinates. |8fresh half-active one-swap plants; early-weighted concentration60s + robust CP240s. | **UNCLEAR / OBJECTIVE GAP:**0/8exact phi; A9–52/83 andCP9–55/83sites correct. All8legal A fits outscore planted coordinates; CP coverage74.49–82.86%, no optimality or physical-key claim. |\n'
      '| Separate noisy naming yields high plaintext accuracy. |Fixed CP→B60s; separately declared all-context50%noise LM diagnostic. | **NOTHING for high recovery:**0/8exact; best fixed pipeline14.17%projected,21.94%before/12.83%after divergence; reset0–19=20.21%,t≥100=9.79%. Best individual483/1,027=47.03% in later channel diagnostic; no per-case oracle combination. |\n'
      '| Global repeated-action replay repairs residual errors. |New legal physical decoder/search; two240s/case passes from A/B thenCP/B; all occurrences replayed; independent physical audit. | '
      f'**NOTHING for this search:**0/8exact/valid in each pass; first9.35%, final{pct(repair["accuracy"]["overall"])}; best530/1,027=51.61%. Eight supplied-full-key controls pass8,216chars. Two true-start120s diagnostics remain nonexact; components mutable, not fixed-oracle rungs. |\n'
      '| Matched nulls give a recovery decision threshold. |8random no-double exact-opening-tree nulls, same A/CP/B/channel settings; per-case concentration and LM distributions. | **CALIBRATION ONLY:**Acoverage64.36–69.52%null versus71.67–80.33%plants; posthoccut.71 gives8/8plants,0/8null flags. Projected ngrams can favor nulls; no readable-text threshold/gate. Clean exact model rejects8/8nulls. |\n\n'
      f'Research checkpoint **{cp["active_seconds"]:.3f} awake seconds**; closeout remains under the same4hcap. All writes/temp/cache repository-local; no installation/download, private fixture/historical answer, game/saves/login/contact/external research post, other-process intervention, settings or power/event logs. '
      f'**NEXT:** {NEXT} New direction required; not started here. Suppression counter stays retired.\n\n'
      '## Previous daily summary: lag83 and progressive form\n\n')
    p=ROOT/'notes/IDEAS.md';old=p.read_bytes();p.write_bytes((daily+block).encode()+old)
    p=ROOT/'README.md';old=p.read_bytes();i=old.index(b'**Unsolved;')
    new=(f'**Unsolved; pure coordinate recovery works, noisy plaintext recovery remains weak.** The [progressive decomposition report]({report}) recovers7of8pure coordinate maps with exact constraints. '
      'The edited-source pure texts reach98.00%characters but0exact; unedited natural controls recover5of8texts. The near-class coordinate/naming pipeline reaches14.17%projected accuracy, falling from20.21%near reset to9.79%after100characters. '
      f'Two physical repair passes each recover0of8exact/valid texts (final{pct(repair["accuracy"]["overall"])}). Random controls have lower concentration but can score better as projected language. '
      f'No Eye input is read, hashed or fitted, no gate is passed/drafted, and no family is excluded. Next proposed task: {NEXT}\n\n## Earlier October27 lag83 audit\n\n')
    p.write_bytes(old[:i]+new.encode()+old[i:])
    p=ROOT/'AGENTS.md';old=p.read_bytes();i=old.index(b'# Completed: lag83 and progressive form, October 27, 2026.')
    new=(
      '# Completed: progressive decomposition, October 27, 2026.\n\n'
      'Owner/orchestrator Tier1; conservative start15:59:00UTC, four-hour measured awake cap.\n'
      'Fresh pure4EN4FI: concentration tempering3/8exact phi; exact independent-bank\n'
      'constraints7/8 in.351–.637s, all positions in trueX; six selected phi unique,\n'
      'two admit alternatives. Separate naming0/8exact,98.00%characters; seven\n'
      'correct-coordinate wrong rare-name fits outscore true names. Unedited natural\n'
      'controls5/8exact phi/text,98.73%characters. Pure exact coordinates revealed\n'
      'before fixed-source tempering companion; no tuning/regrading, no gate credit.\n'
      'Fresh half-active83cycle4EN4FI: robust CP0/8exact phi,9–55/83correct sites;\n'
      'all8Aconcentration fits outscore planted coordinates. Best fixed CP/name\n'
      'pipeline14.17%projected,21.94%before/12.83%after divergence; resetfirst20\n'
      '20.21%,after1009.79%. Best repaired individual51.61%; no high-accuracy gate draft.\n'
      f'Global repeated-action physical repair two240s/case passes each0/8exact/valid;\n'
      f'first9.35%, final{pct(repair["accuracy"]["overall"])}. Eight full-key controls pass; two true-start\n'
      'diagnostics are not fixed-component rungs. Eight matched no-double nulls have\n'
      'lower Acoverage64.36–69.52% versus71.67–80.33%; projected ngrams may favor\n'
      'nulls. Posthoc.71coverage cut needs fresh validation, supplies no cipher SIGNAL.\n'
      f'Research checkpoint{cp["active_seconds"]:.3f}awake seconds; closeout under same4hcap.\n'
      'All writes/temp/cache repository-local; no Eye read/hash/fit, private fixture/\n'
      'historical answer/game/saves/login/download/install/contact/external research\n'
      'post/other-process intervention/settings/power or event logs. Historical pins\n'
      'and owner exact-plaintext gate preserved; no new Tier2 or recovery-gate credit.\n'
      'Report: notes/PROGRESSIVE_DECOMPOSITION_20261027.md; compact receipts under\n'
      'results/progressive_decomposition_20261027/. Finish map/tests/artifact budget/\n'
      f'commit/push. Single proposed NEXT: {NEXT}\n'
      'Requires new direction; do not start here. Suppression counter stays retired.\n\n')
    p.write_bytes(old[:i]+new.encode()+old[i:])
    d.put(OUT/'DOCUMENT_PRESERVATION.json',dict(owner_gate_prefix_unchanged=p.read_bytes()[:i]==old[:i],
        original_snapshots=[d.pin(GEN/'source_versions'/n) for n in ['AGENTS.md','README.md','IDEAS.md']],
        scope='New completion/status block inserted; all older AGENTS sections and IDEA/README entries preserved as byte substrings. Historical source/receipt pins separately checked.',clock=d.clock('Documentation update checkpoint')))

if __name__=='__main__':globals()[sys.argv[1]]()
