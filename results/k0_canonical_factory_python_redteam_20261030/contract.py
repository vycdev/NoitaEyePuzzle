"""Exact-path contract freezer; named imports only, no directory discovery."""
import ast
import datetime as dt
import hashlib
import json
import re
from pathlib import Path
import factory as F
P=Path(__file__).resolve().parent
PROD=F.PRODUCER_ROOT/'results/k0_source_side_lateness_20261030'

def pin(path):
    path=Path(path);b=path.read_bytes()
    return dict(path=str(path),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def freeze():
    old=json.loads((PROD/'INPUTS.json').read_bytes())['paths']
    allowed={z['path']:z for z in old}
    # Enumerate exactly named JS imports from the pinned JS specification files.
    # Lazy imports outside INPUTS are listed, never opened or executed.
    js=[Path(z['path']) for z in old if z['path'].endswith('.cjs')]
    js += [PROD/n for n in ('source.cjs','tc109.cjs','encoders.cjs','worker.cjs')]
    pins=[];imports=[]
    for path in sorted(set(js)):
        z=pin(path)
        if str(path) in allowed:assert z==allowed[str(path)]
        pins.append(z);s=path.read_text()
        names=[]
        # Include ROOT/root+literal and direct literal imports; no glob traversal.
        for m in re.finditer(r"require\((?:(ROOT|root)\s*\+\s*)?(['\"])([^'\"]+)\2\)",s):
            base,literal=m.group(1),m.group(3)
            resolved=str((F.PRODUCER_ROOT/literal.lstrip('/')).resolve()) if base else str((path.parent/literal).resolve()) if literal.startswith('.') else None
            names.append(dict(literal=literal,root_expression=base,resolved=resolved,in_INPUTS=resolved in allowed if resolved else None))
        imports.append(dict(path=str(path),named_imports=names))
    for relative in ('results/fingerprint_catalogue_20261029/PROTOCOL.json','results/canonical_saved_card_census_20261029/counters.py','results/threshold_neighbourhood_census_20261030/graph.py'):
        z=pin(F.PRODUCER_ROOT/relative);assert z==allowed[z['path']];pins.append(z)
        local=pin(F.ROOT/relative);assert local['sha256']==z['sha256']
    for name in ('INPUTS.json','PILOT_PROTOCOL.json','GENERATED_MANIFEST.json','REPRODUCE.md','PILOT_FREEZE.json','pilot.py'):
        pins.append(pin(PROD/name))
    # Read only inventory metadata now, never the sealed historical payloads.
    manifest=json.loads((PROD/'GENERATED_MANIFEST.json').read_bytes())
    history=[]
    for rel in ('generated/pilot/packets.jsonl','generated/pilot/scores.jsonl'):
        history.append(next(z for z in manifest['files'] if z['path']==str(PROD/rel)))
    history.append(dict(path=str(PROD/'PILOT.json'),read_only_after_seal=True))
    books=F.Books()
    contract=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),status='FROZEN',mechanical_laws='Shared specification, fresh Python reconstruction; no independently invented law claim',ids=F.HISTORICAL_IDS,pilot=F.HISTORICAL_IDS[:2],development_ids=list(range(410000000,410000009)),factory_pins=pins,named_imports=imports,book_pins=books.pins,historical_expected_inventory=history,route=['fingerprint P.source(dose=0) natural base/tree/12% substitutions','mixing confirmation totalEye(.6) copied motifs including discarded body1/2 membership draws','source.editedSource(TB3): seed [271000000,"source","TB3",trial], 3-symbol edits, whole-plan tree rejection','mixing_dial_flatness(16) read from family cyclebase and full discarded action reconstruction','TC109 level3/c=.015673386/m16 tagged seed [109000000,"key",16,3,trial]','RA12 core8 tagged seed [271000000,"core8",trial], ordered possibly overlapping eight swaps with rejection','K0 H=0, fixed readers, tapes copied from core_pairs, emit before gather pull, reset each body'],serialization=dict(comparison='UTF-8 sorted-key compact JSON, ensure_ascii=False, allow_nan=False, one LF after each JSONL record; physical projection excludes metadata',producer_digest='UTF-8 insertion-order compact JSON with factory insertion order matching JSON.stringify on finite factory domains; SHA256',seed='SHA256 of compact insertion-order JSON array, first four bytes unsigned little-endian; Mulberry32 >>>0/imul semantics, below=floor(word/2^32*n)',normalization='raw UTF8 replacement decoding, no universal newline conversion; trim Gutenberg START/END, Unicode uppercase, collapse maximal nonalphabet runs to ASCII space, trim'),physical_fields=['trial','pt','key','S'],companion_fields=['book','language','source_hash','base_source_hash','histograms','base_histograms','key_hash','gap','source_attempts','Q'],measurement='SHARED: canonical marathon8b detector definitions isolated in require-free VM; 172 counters.py; 368/382 graph.py cap70 and tri-state reducer. Python scalar adapter implements producer score projection without importing study.py.',success='MATCH only for every named physical field canonical byte and semantic equality, complete ordered IDs, exact all keyed score projections and NAT summary; first substantive mismatch DISCREPANCY and stop; missing files/time cap INCOMPLETE; no after-comparison tuning',forbidden='No non-NAT generation, null generation, Eye inputs/hashes, source repairs, downloads, recovery/gate attempt, structured-key search, or excluded running outputs')
    (P/'CONTRACT.json').write_bytes(json.dumps(contract,indent=2,ensure_ascii=False).encode()+b'\n')
    return contract
if __name__=='__main__':print(json.dumps(dict(status=freeze()['status'])))
