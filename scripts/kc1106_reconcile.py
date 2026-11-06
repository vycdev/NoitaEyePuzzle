"""Preserve colliding call wrappers and restore byte-exact sealed packets.

Scientific ciphertexts and solver outputs are unchanged. Original call receipts
remain immutable; the correction maps each original (path,hash) to its preserved
wrapper while the initial packet path again contains its frozen packet bytes.
"""
from kc1106_common import *
def main():
    clock('stage6_path_reconciliation_before')
    assert all(read(p)['complete'] for p in [R/'POWER_K2_1106.json',R/'POWER_K3_1106.json'])
    calls=[json.loads(s) for s in (G/'calls.jsonl').read_text().splitlines()]
    rows=[];packets={}
    for K in [2,3]:
        for row in read(R/f'POWER_INPUT_SEAL_K{K}_1106.json')['rows']:packets[row['input']['path']]=row['input']
    archive=G/'audit/calls_before_path_reconciliation.jsonl';archive.parent.mkdir(parents=True,exist_ok=True)
    if not archive.exists():archive.write_bytes((G/'calls.jsonl').read_bytes())
    for c in calls:
        if c['input']['path'] not in packets:continue
        original=ROOT/c['input']['path'];saved=G/'input_wrappers'/original.name;saved.parent.mkdir(parents=True,exist_ok=True)
        if saved.exists():assert sha(saved)==c['input']['sha256']
        else:
            assert sha(original)==c['input']['sha256'];saved.write_bytes(original.read_bytes())
        wrapped=read(saved);restored=dict(ciphertext=wrapped['ciphertext'])
        packet_bytes=(json.dumps(restored,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
        assert hashlib.sha256(packet_bytes).hexdigest()==packets[c['input']['path']]['sha256']
        original.write_bytes(packet_bytes);assert sha(original)==packets[c['input']['path']]['sha256']
        rows.append(dict(logical_input=c['input'],preserved_wrapper=pin(saved),restored_frozen_packet=pin(original),ciphertext_unchanged=True,label=c['label']))
    assert len(rows)==len(packets)
    write(R/'PATH_CORRECTION1106.json',dict(status='RESTORED_AND_PRESERVED',rows=rows,original_call_journal=pin(archive),original_receipts_unchanged=True,solver_outputs_unchanged=True,anatomy='The frozen solver journal used the same input path as the packet generator. After solving, it added model/naming fields at that path. Ciphertext arrays never changed. Every original wrapper is preserved byte-for-byte; each pre-call packet is restored by its exact pre-call hash. Original path/hash pairs resolve through this correction, rather than silently rewriting historical receipts. No gate/actual-input result exists.',replay='python -B scripts/kc1106_reconcile.py after the frozen power pilot, before final verification.'))
    clock('stage6_path_reconciliation_complete',packets=len(rows));checkpoint('preserve call wrappers restore sealed packet hashes and document path collision')
if __name__=='__main__':main()
