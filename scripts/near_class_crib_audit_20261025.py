"""Independent replay, scientific-source equivalence and compact closeout receipts."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import sys
sys.dont_write_bytecode=True
import near_class_crib_feasibility_20261025 as G
import near_class_crib_analysis_20261025 as A

def import_path(name,path):
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def sources():
    G.clock('Audit: frozen and current scientific constraints');sys.path.insert(0,str(G.GEN/'python'))
    import z3
    old=import_path('crib_old',G.GEN/'source_versions'/'solver_benchmark_reconstructed.py');new=import_path('crib_new',G.ROOT/'scripts/near_class_crib_solver_20261025.py')
    rows=[];solver_class=type(z3.Solver());original=solver_class.check;reason=solver_class.reason_unknown
    try:
        for ident in ['en_01','fi_01']:
            for kind in ['full','opening']:
                packet=G.read(G.GEN/'solver'/f'{ident}_{kind}.json');captures=[]
                def check(s,*args):
                    h=hashlib.sha256();assertions=s.assertions()
                    for expr in assertions:h.update(expr.sexpr().encode());h.update(b'\n')
                    captures.append(dict(assertions=len(assertions),sha256=h.hexdigest()));return z3.unknown
                solver_class.check=check;solver_class.reason_unknown=lambda s:'AUDIT_NO_SEARCH'
                for mod in [old,new]:mod.solve(packet,600,G.SEED%1000000,'uf')
                assert captures[0]==captures[1],captures
                rows.append(dict(id=ident,kind=kind,**captures[0]))
    finally:solver_class.check=original;solver_class.reason_unknown=reason
    freeze=G.read(G.OUT/'BENCHMARK_PROTOCOL.json');assert G.pin(G.GEN/'source_versions'/'solver_benchmark_reconstructed.py')['sha256']==freeze['solver']['sha256']
    G.put(G.OUT/'SCIENTIFIC_SOURCE_AUDIT.json',dict(status='PASS',rows=rows,original_frozen_source=G.pin(G.GEN/'source_versions'/'solver_benchmark_reconstructed.py'),current_source=G.pin(G.ROOT/'scripts/near_class_crib_solver_20261025.py'),scope='Exact ordered SMT assertion strings match on full/opening EN/FI controls. Adding unused CP/SMT/mux/latent branches did not alter the frozen UF benchmark constraints. Original launch seals recorded source at completion rather than process start; late hashes can name a later file revision. Do not treat those as exact startup-byte attestations. Frozen source reconstructed byte-for-byte, and scientific constraints audited. New launcher snapshots source before Popen. No fresh recovery gate credit.'))
    G.clock('Audit scientific source checkpoint')

def replay():
    G.clock('Audit: fresh witnesses, language outputs and sealed files');G.load_functions();rows=[];checks=0
    for p in sorted(G.OUT.glob('SEAL_*.json')):
        seal=G.read(p)
        for label in ['output','packet']:assert G.pin(G.ROOT/seal[label]['path'])==seal[label]
        checks+=1
    complete=[]
    for item in G.read(G.OUT/'INPUTS.json')['cases']:
        ident=item['id'];truth=G.read(G.GEN/'evaluator'/f'{ident}.json');pt=truth['plaintext'];k=truth['key'];packet=G.read(G.GEN/'solver'/f'{ident}_full.json');n=83
        assert G.legal(k) and G.physical(k,pt)==packet['ciphertext'];q=[0]*n
        for i,v in enumerate(k['S']):q[v]=i
        path_checks=0
        # Verify every exact-SMT path equation directly using an inverse-position
        # witness, independently of the physical deck encryption representation.
        for text,cipher in zip(pt,packet['ciphertext']):
            for t,(b,c) in enumerate(zip(text,cipher)):
                pos=c
                for previous in text[:t]:pos=A.swap(q[pos],k['transpositions'][previous]);path_checks+=1
                assert pos==k['read'][b]
        fullfamily=int(next(r for r in G.read(G.OUT/'WITNESSES.json')['rows'] if r['id']==ident)['grid'][-1]['fixed_S_read_swap_family_lower_bound'])
        known=[p[:l] for p,l in zip(pt,G.CRIBS)];seen=set(itertools.chain.from_iterable(known));u=len(k['read'])-len(seen)
        complete.append(dict(id=ident,consistent_full_ciphertext_key_lower_bound=str(fullfamily*math.factorial(u)),full_trace_swap_subfamily=str(fullfamily),crib_fixed_letter_renamings=str(math.factorial(u))))
        rows.append(dict(id=ident,characters=1027,path_equations=path_checks,structural_legal=True,full_physical_reencryption=True))
    language=[]
    for seal in G.read(G.OUT/'ORACLE_LANGUAGE_ALL_SEALED.json')['outputs']:
        truth=G.read(G.GEN/'evaluator'/f'{seal["id"]}.json');out=G.read(G.ROOT/seal['output']['path']);pt=truth['plaintext'];a=len(truth['alphabet']);pi={}
        for p,q in zip(pt,out['plaintext']):
            for u,v in zip(p,q):assert u not in pi or pi[u]==v;pi[u]=v
        assert len(set(pi.values()))==len(pi)
        for u,v in zip(sorted(set(range(a))-set(pi)),sorted(set(range(a))-set(pi.values()))):pi[u]=v
        kk=A.renamed(truth['key'],[pi[i] for i in range(a)]);ct=G.read(G.GEN/'solver'/f'{seal["id"]}_full.json')['ciphertext'];assert G.legal(kk) and G.physical(kk,out['plaintext'])==ct
        widths=G.CRIBS if seal['width']=='opening' else [136 if seal['width']=='full' else seal['width']]*9
        assert [p[:l] for p,l in zip(out['plaintext'],widths)]==[p[:l] for p,l in zip(pt,widths)]
        language.append(dict(id=seal['id'],width=seal['width'],full_physical_reencryption=True,exact_plaintext=pt==out['plaintext']))
    G.put(G.OUT/'FULL_CONSISTENT_WITNESSES.json',dict(rows=complete,proof='Take the certified fixed-S/read swap subfamily that preserves FULL planted plaintext and ciphertext, not the larger prefix-only subfamily. Independently permute all letters absent from the cribs, applying that permutation to plaintext/read/action names. Distinct permutations have distinct ordered read banks, so these subfamilies are disjoint and the product count is certified for the full ciphertext plus crib problem. Distinct plaintext count is separately u!/(u-v)!, where v absent letters occur later. This supplies lower bounds, not exhaustive counts.'))
    G.put(G.OUT/'INDEPENDENT_REPLAY.json',dict(status='PASS',sealed_pin_checks=checks,full_witnesses=rows,full_witness_characters=sum(r['characters'] for r in rows),path_equations=sum(r['path_equations'] for r in rows),language_oracle=language,language_characters=80*1027,scope='All80oracle language outputs admit complete legal re-encrypting renamed keys, including the wrong texts. These keys are evaluator witnesses built with fresh truth, never unknown-key solver successes. No Eye/private/historical answer access.'))
    G.clock('Audit independent replay checkpoint')

def preservation():
    G.clock('Audit: historical preservation and owned generated manifest')
    scope=G.read(G.OUT/'SCOPE.json');pins=[]
    for old in scope['historical_pins']:
        assert G.pin(G.ROOT/old['path'])==old;pins.append(old)
    G.put(G.OUT/'PRESERVATION.json',dict(status='PASS',pins=pins,scope='Exact allowlisted historical sources, model tables and receipts only; no historical answer, private fixture, Eye or game/save input opened or hashed.'))
    files=[]
    for p in sorted(G.GEN.rglob('*')):
        if p.is_file() and p.name!='MANIFEST_ALL.json':files.append(G.pin(p))
    full=G.GEN/'MANIFEST_ALL.json';G.put(full,dict(files=files))
    groups={}
    for name in ['python','python-cp','pip-cache','tmp','solver','evaluator','development','source_versions']:
        subset=[v for v in files if v['path'].startswith((G.GEN/name).relative_to(G.ROOT).as_posix()+'/')]
        groups[name]=dict(files=len(subset),bytes=sum(v['bytes'] for v in subset),entries_sha256=hashlib.sha256(json.dumps(subset,sort_keys=True,separators=(',',':')).encode()).hexdigest())
    G.put(G.OUT/'GENERATED_MANIFEST.json',dict(created_utc=G.stamp(),files=len(files),bytes=sum(v['bytes'] for v in files),groups=groups,full_ignored_manifest=G.pin(full),scope='Enumerated only this newly owned task-generated tree. Dependencies, caches, binaries, plaintext/key dumps and bulk solver outputs remain ignored.'))
    G.clock('Audit preservation and manifest checkpoint')

def summary():
    G.clock('Stage4 consolidate completed research')
    old=G.read(G.OUT/'BENCHMARK_FULL.json')['rows'];full=[r for r in old if r['status']!='ERROR']+G.read(G.OUT/'REPLACEMENT_BENCHMARK.json')['rows']
    prefix=G.read(G.OUT/'BENCHMARK_OPENING.json')['rows'];latent=G.read(G.OUT/'LATENT_BENCHMARK.json')['rows']
    assert len(full)==len(prefix)==len(latent)==8 and all(r['status']=='UNKNOWN' for r in full+prefix+latent)
    outputs=[]
    for p in sorted((G.GEN/'solver').glob('*.out.json')):
        v=G.read(p);outputs.append(dict(name=p.name,status=v.get('status','LANGUAGE_OUTPUT'),recorded_seconds=v.get('awake_seconds',v.get('seconds',0))))
    clockrows=[json.loads(x) for x in (G.OUT/'CLOCK.jsonl').read_text().splitlines()]
    finish=next(r for r in clockrows if r['stage']=='All research completed; documentation and closeout only')
    G.put(G.OUT/'SUMMARY.json',dict(created_utc=G.stamp(),research_finish=finish,
        known_plaintext=dict(completed_cases=8,recovered=0,status='All UNKNOWN/timeouts',seconds_per_case=240,native_awake_seconds=sum(r['awake_seconds'] for r in full),case_ids=[r['id'] for r in full],additional_interrupted_cases=[r['id'] for r in old if r['status']=='ERROR']),
        prefix_only=dict(cases=8,SAT_keys=0,seconds_per_case=120,native_awake_seconds=sum(r['awake_seconds'] for r in prefix)),
        full_ciphertext_partial=dict(cases=8,SAT_keys=0,seconds_per_case=120,native_awake_seconds=sum(r['awake_seconds'] for r in latent),known_positions=151,latent_positions=876),
        oracle_language=G.read(G.OUT/'ORACLE_LANGUAGE.json')['summary'],false_cribs=G.read(G.OUT/'FALSE_CRIBS.json')['groups'],
        key_solution_lower_bounds=G.read(G.OUT/'FULL_CONSISTENT_WITNESSES.json')['rows'],
        operational_minimum_crib='UNKNOWN; no full-size recovered key. Stronger token oracle first tested6/8 at64characters/body,8/8 at96; not an actual attack or validated minimum.',
        solver_output_timing=dict(outputs=len(outputs),sum_recorded_child_seconds=sum(r['recorded_seconds'] for r in outputs),interrupted_child_seconds_unreported='Preserved ERRORs. Controller awake bounds approximately213.323 and76.340s. Overall awake budget accounts all of them.',scope='Sum overlaps concurrent child clocks and is not the global elapsed budget. Language timing is elapsed seconds on runs with no recorded suspension.'),
        gate_credit=0,eye_reads_hashes_fits=0,new_cipher_signal=False,tier2_promotion=False,
        verdict='Exact encoding/key inference is not practical in these bounds; even supplied-key equality probes can cap. Opening-length naming/source ambiguity independently prevents reliable exact continuation under the frozen synthetic law. No family exclusion. No viable Eye attack demonstrated.',
        cost='1000 timed-out30-120s filters:8.3-33.3worker-hours;100000:34.7-138.9worker-days before extension. Campaign success/extension cost unknown.',
        next='Build a direct inverse-action propagator with a fast full-size supplied-key witness control before another fresh known-plaintext benchmark. New direction required.'))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['sources','replay','preservation','summary']);args=p.parse_args();globals()[args.stage]()
