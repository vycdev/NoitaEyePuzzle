"""Keep explicit key cubes and certificates; retain plaintext bulk ignored."""
from common725 import *
p=D/'ACCEPTED_KEYS.json';full=read(p)
if all(not rows or 'pt' in rows[0] for rows in full.values()):
    save(G/'accepted_keys_full.json',full)
    compact={}
    for name,rows in full.items():
        group='gate' if name.startswith('gate_') else 'coverage' if name.startswith('coverage_') else 'nulls'
        compact[name]=[]
        for i,q in enumerate(rows):
            r={k:v for k,v in q.items() if k!='pt'}
            r.update(decoded_indices={'path':f'generated/{group}/{name}/result.json','key_index':i,'canonical_plaintext_sha256':hashlib.sha256(canonical(q['pt']).encode()).hexdigest(),'body_lengths':list(map(len,q['pt']))},independent_physical_certificate=True,free_selector_rule='every -1 is an independent legal unused selector bit, not enumerated')
            compact[name].append(r)
    save(p,compact)
    save(D/'KEY_STORAGE.json',{'all_candidate_cubes_explicit':True,'all_full_index_text_retained_ignored':True,'bulk_path':'generated/accepted_keys_full.json','bulk_bytes':(G/'accepted_keys_full.json').stat().st_size,'bulk_sha256':sha(G/'accepted_keys_full.json'),'compact_bytes':p.stat().st_size,'reason':'keep planted plaintext/index bulk under ignored generated storage; frozen solver outputs and their seals are unchanged'})
